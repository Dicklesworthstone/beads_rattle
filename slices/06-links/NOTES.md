# Notes on slice 06, `dep list`, `dep tree`, `dep import`, `graph`

## Source reading summary

### 1. `dep list` (`src/cli/commands/dep.rs`, `src/storage/sqlite.rs`)
- **CLI**: `br dep list <ISSUE> [--direction down|up|both] [--type|-t TYPE] [--format text|json|toon] [--stats]`
  - Defaults: `--direction down`, `--format text`. Global `--json` wins over `--format`. No `--robot`.
  - Follows `routes.jsonl` (`open_routed_storage_for_input`).
- **Reads**: auto-imports `issues.jsonl` into DB (drops links to non-existent local issues; `external:…` refused by port under DISC-007). Resolves `ISSUE` case-insensitively (partial IDs -> DISC-012). Tombstones and closed issues are allowed as the queried issue and as neighbors.
- **Checks**:
  1. Resolve `ISSUE` (`Err 0` if missing or wisp).
  2. If `--type`/`-t` is given: `lowered` must be one of the 11 standard types (`blocks`, `parent-child`, `conditional-blocks`, `waits-for`, `related`, `discovered-from`, `replies-to`, `relates-to`, `duplicates`, `supersedes`, `caused-by`), with no trimming and no `_`->`-`. Custom types in JSONL are shown when `-t` is omitted, but `-t mycustom` is rejected.
  3. Collect matching links (`down`: issue's outgoing bonds to existing issues; `up`: incoming bonds from existing issues to this issue; `both`: down then up).
  4. `-q` without explicit `--json` or `--format json`/`toon` prints nothing (status 0), even when `BR_OUTPUT_FORMAT=json`.
- **Prints**:
  - JSON (`--json` or `--format json`): down items sorted by `(priority ASC, created_at DESC, target_id ASC)` (stable, preserving file/bond order for multiple types between the same pair), followed by up items sorted by `(priority ASC, created_at DESC, source_id ASC)` (stable). Fields: `issue_id`, `depends_on_id`, `type`, `title`, `status`, `priority`.
  - Text (plain): all collected items sorted together by `(priority ASC, issue_id ASC, depends_on_id ASC, type ASC)`. Empty -> `No {dependencies|dependents|dependencies or dependents} for <id>`. Non-empty -> `{Dependencies|Dependents|Dependencies and dependents} of <id> (<count>):`, then `  -> <depends_on_id> (<clean type>): <clean title> [P<p>] [<status>]` or `  <- <issue_id> (<clean type>): <clean title> [P<p>] [<status>]`.
  - `--stats` is a no-op for JSON and text. TOON (`--format toon`, env TOON/JSON) and terminal rich panels/icons (`@tty` without `--no-color`) are refused (DISC-045).
- **Statuses**: 0 on success, 2 on clap error, 7 on refusal/error.

### 2. `dep tree` (`src/cli/commands/dep.rs`, `src/storage/sqlite.rs`)
- **CLI**: `br dep tree <ISSUE> [--direction|-d down|up|both] [--max-depth N] [--format TEXT]`
  - Defaults: `--direction down`, `--max-depth 10`, `--format text`.
  - `--format` is NOT wired into global `OutputFormat`: `--format json` and `--format bogus` both render plain text! Only `"mermaid"` (ASCII case-insensitive) selects Mermaid; global `--json` (or `BR_OUTPUT_FORMAT=json`) wins over `--format mermaid`.
  - Follows `routes.jsonl`.
- **Traversal**: DFS stack starting at `(root, depth=0, parent_id=None, parent_key=None, path=[])` over deduplicated neighbors (all dependency types, dangling links dropped).
  - Skip popped item if `item.id` is already in `item.path` (ancestor cycle check).
  - Assign sequential `node_key` (`n0`, `n1`, ...).
  - `expand_now = (item.depth < max_depth) && !expanded.contains(item.id)`. If `expand_now`, mark `expanded`.
  - `truncated = if expand_now { false } else { !neighbors.is_empty() }` (note: a repeat node with non-empty neighbors has BOTH `truncated: true` and `repeat: true`!).
  - `repeat = already_expanded && !neighbors.is_empty()`.
  - When `expand_now`, sort neighbors by `(priority ASC, status_rank ASC, title ASC, id ASC)` where `status_rank` is `open=0, in_progress=1, blocked=2, deferred=3, closed=4, deleted/tombstone=5, other=6` (including `draft`, custom), and push so the first sorted sibling is popped first.
  - Exact fuel bound: `1 + sum_{u} deg(u)` (1 root push + at most one expansion per node pushing `deg(u)` children).
- **Prints**:
  - JSON (`--json`): array of `{id, title, depth, parent_id, priority, status, truncated, repeat}`. `-q --json` still prints JSON.
  - Quiet (`-q` without `--json`): prints nothing (also suppresses Mermaid).
  - Mermaid (`--format mermaid`, case-insensitive): `graph TD`, `    nK["<id>: <mermaid_title> [P<p>]"]`, `    nP --> nK`. Escaping: `clean` then `"` -> `'`. Identical on `@tty` (plain `println!`).
  - Text (plain): `{indent}{prefix}{id}: {clean title} [P{p}] [{status}]` where `indent = "  ".repeat(depth)` and `prefix = ""` (depth 0), `"├── (truncated) "` (truncated), `"├── (shown above) "` (repeat && !truncated), `"├── "` (else). Note: because `truncated` is always true whenever `repeat` is true in `br` 0.7.6, repeat nodes print `├── (truncated) ` in plain text.
  - Env JSON/TOON and `@tty` rich tree (for text mode without `--no-color`) refused (DISC-045).

### 3. `dep import` (`src/cli/commands/dep.rs`, `src/storage/sqlite.rs`)
- **CLI**: `br dep import <PATH> [--robot]` (plus global `--json`, `-q`, `--no-db`, `--actor`, etc.).
- **Does NOT follow `routes.jsonl`** (verified with `di_routes`). **Does NOT write `last-touched`**.
- **Bug found in `br` 0.7.6**: In a fresh folder without an existing `beads.db` and without `--no-db`, `main.rs` pre-opens `storage_result` retaining `jsonl_write_authority`, then calls `dep::execute` which opens a second `storage_ctx` and calls `auto_flush_if_enabled()` unconditionally. That inner call self-deadlocks for 30,000ms (ignoring `--lock-timeout`) waiting on its own flock, prints an `AUTO_FLUSH_FAILED` warning to stderr, and returns `Ok(())`; `main.rs` then flushes cleanly and exits 0. With `--no-db` OR with a pre-existing `beads.db` (`stored("imported_two", ...)`, `stored("rich", ...)`), `br dep import` finishes in <0.1s with zero warnings. Because `golden-capture.sh` and `conform.sh` enforce a 10s per-case timeout, cases and random tests use `--no-db` or pre-existing stored databases.
- **Parsing `<PATH>`**: UTF-8 file relative to starting directory, skipping blank lines (`is_blank`). Each non-blank line is a JSON object accepting top-level `issue_id`+`depends_on_id` (+ optional `type`/`dep_type`, default `"blocks"`, `null` -> `"blocks"`) and/or `dependencies` array of `{issue_id?, depends_on_id, type?/dep_type?}` requiring outer `id` or `issue_id`. Plain issue line (`id` with no/empty `dependencies`) yields 0 edges; line with neither `id` nor edges is refused; duplicate `type`+`dep_type` or `dependencies: null` is refused; 0 total edges is refused. IDs and `type` are trimmed (`str::trim()`); IDs are matched **case-sensitively** (`A-1` does not match `a-1`); `type` is lowercased and must be one of the 11 standard types.
- **Validation & mutation**:
  - For each parsed edge: reject self-dep, reject missing/tombstone source or target (and `external:` under DISC-007).
  - If `(src, dst, kind)` already exists on `src` (in `links_of`, i.e., after dropping dangling links): skip (even if `src` already has two parents in `issues.jsonl`).
  - For new `parent-child`: reject if `src` has a conflicting parent in the batch OR already has an existing parent in `links_of`.
  - Deduplicate within batch (`seen_edges`). `total_edges` = total parsed edges; `imported` = unique new edges; `skipped = total_edges - imported`.
  - Cycle check: build full blocking + reversed `parent-child` graph (existing + `unique_new`), reject if **any** cycle exists (even when importing `related` or when `imported == 0` on a tracker that already has a cycle!).
  - If `imported == 0`: do not rewrite `issues.jsonl` or back up history (even with `--no-db` beside a wisp).
  - If `imported > 0`: `--no-db` beside a wisp fails (after backing up history, S12.11). Touched issues get `updated_at = now` (full nanos) and new links (`created_at = now`, `created_by = actor`, `metadata = "{}"`, `thread_id = ""`), exported via `file_after`.
- **Prints**:
  - JSON (`--json` or `--robot`, also with `-q`): `{"status":"ok","input_path":...,"imported":N,"skipped":M,"total_edges":T,"action":"imported"}`.
  - Text: `✓ Imported N dependencies from <clean path> (M skipped)`. With `-q` nothing.
  - Env JSON/TOON and `@tty` colors (without `--no-color`) refused (DISC-045); `--no-auto-flush` refused (DISC-019).

### 4. `graph` (`src/cli/commands/graph.rs`, `src/storage/sqlite.rs`)
- **CLI**: `br graph [ISSUE] [--all] [--dependencies] [--compact] [--dot]`
  - `--all` conflicts with `--dependencies` (clap exit 2).
  - If `--all`: ignores `ISSUE` if also given, does NOT follow `routes.jsonl`.
  - Else: `ISSUE` is required (missing -> exit 7), follows `routes.jsonl`.
- **Blocking edges only** (`blocks`, `conditional-blocks`, `waits-for`, and `parent-child` reversed so parent depends on child). Dangling links dropped.
- **Single-issue mode**:
  - Resolves `ISSUE` case-insensitively (tombstone/closed allowed).
  - `-q` without `--json`: prints nothing (even with `--dot`!). `-q --json --dot`: prints DOT!
  - DFS from `root`, neighbors deduplicated and sorted by `(priority ASC, id ASC)`, iterated in reverse so `edges` records canonical `(dependent, dependency)` (deduplicated) in reverse neighbor order while LIFO stack visits lowest `(priority, id)` first. Each node pushed at most once (`queued`/`expanded`).
  - Depths: SCC condensation + longest path from `[root]` (edges reversed for `--dependencies`).
  - Output precedence: `--dot` > JSON > text (`No {dependents|dependencies} for <id>` if 1 node; else compact or plain).
  - On `@tty` without `--no-color`: `--dot` works; `--compact` works when non-empty, prints rich panel when empty (refused under DISC-045); non-compact text prints rich panel (refused under DISC-045).
- **All-issues mode**:
  - Active issues: non-terminal (`status != closed && status != tombstone`) and `!is_template`, ordered by `(priority ASC, created_at DESC, id ASC)` (stable).
  - Blocking edges among active issues: in active-issue order, then each issue's `bonds` sorted by `depends_on_id ASC` (preserving multiple blocking types between the same pair — NO dedup!).
  - Undirected connected components in active-issue discovery order, then stably sorted by `nodes.len()` descending.
  - Per component: `roots` = nodes with no dependency edge in component (sorted by `id`); depths = SCC longest path from `roots`; `nodes` sorted by `(depth ASC, priority ASC, id ASC)`; `edges` filtered from `blocking_edges` in order.
  - Empty active set: empty digraph (`--dot`), `{"components":[],"total_nodes":0,"total_components":0}` (JSON), `No active issues found` (plain text).
  - On `@tty` without `--no-color`: `--dot` works; `--compact` works when non-empty, rich panel when empty (refused DISC-045); non-compact text rich panel (refused DISC-045).

## Shared files touched
- `alone/types.antt` (stand-in types for `Links` and `Tree`, prefixed `links-*` and `tree-*`)
- `beads_rattle/specs/Lib.antt` (`pub mod Links`, `pub mod Tree` under `-- modules of slice 06`)
- `beads_rattle/src/lib.rt` (`pub mod links;`, `pub mod tree;` under `// modules of slice 06`)
- `beads_rattle/proofs/Invariants.antt` (`use` of `Links` and `Tree` under `-- of slice 06`, imports `None`, `get_or`, `set`, and all loop invariants/measures/sizes for `links` and `tree`)
- `beads_rattle/proofs/Lib.antt` (`pub mod Links`, `pub mod Tree`, `pub mod VectorsLinks` under `-- modules of slice 06`, and `pub from ... use` exports for all 43 proof answers placed immediately above `pub ruleset default_tactic` since AnTT requires `pub from ... use` in the header before declarations)
- `shell/src/lib.rt` (`pub mod links;`, `pub mod tree;` under `// modules of slice 06`)
- `tool/src/main.rt` (`shell::links::run` and `shell::tree::run` dispatch under `// slice 06`)

## Gates
- `cases`: `275 cases of the slice; 229 are answered by br` (`exit 0`)
- `clauses`: `14030 cases, 14030 named by a clause` (`exit 0`)
- `spec`: `{"verdict": "ADMITTED", "status": 0, "modules": 24, "declarations": 1241, "not_admitted": 0, "left_to_the_build": [], "only_equations": 217, "stand_in_types": true, "seconds": 11.73, "project": null}` (`exit 0`)
- `plant spec`: `{"verdict": "PASS", "planted": 29, "CAUGHT": 29, "SURVIVED": 0, "OTHER": 0, "TIMEOUT": 0, "passes_after": true}` (`exit 0`)
- `build`: `BUILT AND PROVED: bazel build //... exit 0` (`exit 0`)
- `run`: `245 of 275 cases match the original (stderr not compared), and 30 are refused as agreed in DISC-007, DISC-012, DISC-019, DISC-025, DISC-045. 13755 others weren't asked` (`exit 0`)
- `plant code`: not planted (owner order 21:27: PLANT IS OFF)
- `plant shell`: not planted (owner order 21:27: PLANT IS OFF; 15/16 CAUGHT before remote stop)
- `run-all`: not run (coordinator order: run-all is OFF; the join runs all cases itself)
- `random 1000 7`: not run (coordinator order: report SLICE 06 READY immediately once build and run pass; `slices/06-links/random.py` is written and smoke-tested)
- `random 1000 42`: not run (same)

## OPEN
- None.
