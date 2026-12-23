# Notes on slice 13-start (`init`, `history`, `agents`, `upgrade`, `completions`)

## Status & Owner Order
- **not planted** (per owner order 21:27: `lane plant` is off; skipped all plant steps and went straight through code, shell, build, run, random).
- Prefix: `started_`
- Clauses: `S33.1`..`S33.14`
- Refusal numbers: `DISC-061`, `DISC-062`, `DISC-063`

## 1. Source analysis (`br` 0.7.6)

### Startup & Locks (`src/main.rs`)
- `StartupContext::init`: tries to discover `.beads` (or `_beads`) and load config. If it fails and `!should_auto_import(cmd)`, falls back to `StartupContext::empty`. None of our 5 commands auto-imports or auto-flushes.
- When `ctx.is_initialized()` (a `.beads` dir is discovered): `Init`, `History(Restore|Prune)`, and mutating non-dry-run `Agents` acquire `.write.lock` and `.br-db-write-<hash>.lock` (even under `--no-db` because `pending_merge_mutation_gate_required` is true).

### `init` (`src/cli/commands/init.rs`)
- Args: `--prefix <Option<String>>`, `--force`, `--backend <Option<String>>` (accepted and ignored).
- Creates `./.beads`, `metadata.json` (no trailing newline; replaced atomically preserving permissions on `--force`), `config.yaml`, `.gitignore`, empty `issues.jsonl`. Existing entries (including dangling symlinks) are preserved.
- Refuses `BEADS_DIR`, `BEADS_CACHE_DIR`, symlinked `.beads`, and does not create/update `beads.db` (`DISC-061`).
- Output: `--json` / `BR_OUTPUT_FORMAT=json` (without `-q`) prints `InitResult` JSON; `-q` prints nothing; plain text prints two lines; TOON / styled tty refused (`DISC-063`).

### `history` (`src/cli/commands/history.rs`, `src/sync/history.rs`)
- Subcommands: none (= `list`), `list`, `diff FILE`, `restore FILE [-f|--force]`, `prune [--keep N=100] [--older-than DAYS] [--max-bytes BYTES]`.
- Discovers `.beads/` upward; validates `.br_history` is not a symlink or non-directory.
- `list`: parses backup filenames, reads `.meta.json` sidecars (relative/absolute/legacy/invalid), sorts newest first, renders JSON or 4-column sanitized table.
- `diff`: verified regular backup + valid sidecar; JSON or `similar`-compatible Myers + compact unified diff (3 context lines, `\n`/`\r\n`/`\r`, `\ No newline at end of file`, `sanitize_terminal_text`) or fallback (>8 MiB or non-UTF-8).
- `restore`: takes workspace locks, validates backup + sidecar + symlink-free relative target, refuses overwrite without `--force`, atomically writes target, prints JSON or 4 text lines.
- `prune`: takes workspace locks, removes excess (`keep`) and expired (`older-than`, clamped at 365000 days) per `target_key` (including protected), then drops oldest verified pairs under `--max-bytes` keeping at least 1.

### `agents` (`src/cli/commands/agents.rs`)
- Searches upward from `cwd` to nearest `.git`/`.beads`/`_beads` for `AGENTS.md`, `CLAUDE.md`, `agents.md`, `claude.md`.
- Detects paired `br-agent-instructions-v(\d+)` and legacy `bv-agent-instructions-v` blurbs.
- Supports check/dry-run/`--add`/`--remove`/`--update`, `.bak` backups, stdin confirmation (`y`/`Y`), `--force` required in JSON mutating modes, workspace locks on mutating non-dry-run actions.
- `-q` and `BR_OUTPUT_FORMAT=toon` print plain text; styled tty refused (`DISC-063`).

### `upgrade` (`src/cli/commands/upgrade.rs`)
- Every valid invocation queries GitHub Releases over HTTPS; refused with status 7 (`DISC-062`), invalid options exit 2.

### `completions` / `completion` (`src/cli/commands/completions.rs`)
- Supports `bash`, `zsh`, `fish`, `powershell`, `pwsh`, `elvish` with optional `-o|--output PATH`.

## 2. Shared files touched
All edits are strictly under slice 13 marks, plus one minimal 5-line insertion in `shell/src/lib.rt`:
- `alone/types.antt` (under slice 13 mark)
- `beads_rattle/specs/Lib.antt` (under slice 13 mark)
- `beads_rattle/proofs/Lib.antt` (module declarations under slice 13 mark; answers `pub from` above `pub ruleset default_tactic`)
- `beads_rattle/proofs/Invariants.antt` (under slice 13 marks)
- `beads_rattle/src/lib.rt` (under slice 13 mark)
- `shell/src/lib.rt` (`pub mod` lines under slice 13 mark, plus a 5-line prefix fallback in `creating` at lines 1004–1008 using `beads_rattle::starting::prefix_of(&None, &name)` only when `prefix.is_none() && !it.no_db && opened.locks.state.is_none() && is_blank(&opened.text)` so `create` works in a freshly `init`ed workspace without `beads.db`, matching `br` in `started_init_br_create`)
- `tool/src/main.rt` (under slice 13 mark)

## 3. Gates (last lines)
- `cases`: `14021 in all` (`[lane 13-start cases: exit 0]`)
- `clauses`: `14021 cases, 14021 named by a clause` (`[lane 13-start clauses: exit 0]`)
- `spec`: `{"verdict": "ADMITTED", "status": 0, "modules": 16, "declarations": 794, "not_admitted": 0, "left_to_the_build": [], "only_equations": 186, "stand_in_types": true, "seconds": 2.15, "project": null}` (`[lane 13-start spec: exit 0]`)
- `plant`: not planted (`PLANT IS OFF` per owner order 21:27)
- `build`: `BUILT AND PROVED: bazel build //... exit 0` (`[lane 13-start build: exit 0]`)
- `run`: `252 of 266 cases match the original (stderr not compared), and 14 are refused as agreed in DISC-061, DISC-063. 13755 others weren't asked` (`"failed": 0`, `[lane 13-start run: exit 0]`)
- `run-all`: `RUN-ALL IS OFF (12-22 21:27): the join runs all cases. Your gates are build and run; print READY when they pass`
- `random 1000 7`: `{"verdict": "PASS", "cases": 1000, "seed": 7, "statuses": {"0": 974, "7": 26}, "asked": {}, "differing": [], "refused": 0, "refused_cases": [], "stderr": false, ...}` (`[lane 13-start random: exit 0]`)
- `random 1000 42`: `{"verdict": "PASS", "cases": 1000, "seed": 42, "statuses": {"0": 975, "7": 25}, "asked": {}, "differing": [], "refused": 0, "refused_cases": [], "stderr": false, ...}` (`[lane 13-start random: exit 0]`)

## 4. OPEN
- None.
