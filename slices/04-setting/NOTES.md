# Notes on slice 04, `where`, `info`, `version`, `config`

Status: Ready (`build` exit 0, `run` exit 0; `plant shell` stopped per owner order).

## Source analysis (`br` 0.7.6) & live probes (`try.py` rounds 1-4)

### Dispatch & startup (`src/main.rs`)
- `should_auto_import`: `false` for `Where`, `Info`, `Version`, `Config`.
- `is_mutating_command`: `false` for all of these.
- `needs_write_lock`: `true` for `Where`, `Info`, `Config List/Get/Set/Delete`; `false` for `Version`, `Config Path/Edit/Schema`.
- `command_must_refuse_during_pending_merge`: `true` for `Config Set`, `Config Delete`, `Config Edit`. Because of this, when `.beads` exists, `main.rs` takes `.write.lock` + `.br-db-write-<path-hash>.lock` even with `--no-db` and even before argument errors like `config set` with 0 args!
- `OutputContext::detect_mode`: `--json` > `-q` > `BR_OUTPUT_FORMAT`/`TOON_DEFAULT_FORMAT` > `--no-color`/non-tty/`NO_COLOR`/`TERM=dumb` > Rich.
- `config list/get/path/set/delete` ignore TOON (print plain text on `BR_OUTPUT_FORMAT=toon`, JSON on `BR_OUTPUT_FORMAT=json`). `config path` and `config schema` also ignore `@tty` (print plain text even on a TTY). `config schema` ignores `-q` in text mode, and `--format` defaults to `Text` which overrides `BR_OUTPUT_FORMAT=toon`, while `BR_OUTPUT_FORMAT=json` wins over `--format text`.

### `where` (`src/cli/commands/where.rs`, 3,032 calls / 30d)
- Discovers candidate via `--db` / `BD_DB`/`BD_DATABASE`/`BEADS_DB` / `BEADS_DIR` / walk-up `.beads` or `_beads` / linked git worktree (`.git` file + `commondir`).
- Follows redirects up to 10 hops (`read_redirect` max 4096 bytes, valid UTF-8, relative to `.beads` itself; self-redirect breaks; loop / missing / non-`.beads`/`_beads` fails with 7).
- Quirk confirmed live: `redirected_from = if final_dir == source_dir { None } else { Some(canonicalize_lossy(source_dir)) }`. When `BEADS_DIR` or `--db` is relative, `source_dir` is relative while `final_dir` is canonicalized, so `redirected_from` is set to canonicalized `source_dir` (same as `path`).
- Resolves paths via `load_startup_config_with_paths` (so malformed YAML or `metadata.json` fails with 7).
- Prefix detection:
  1. Startup merged runtime map (`issue_prefix`, `issue-prefix`, `prefix`, trimmed, non-empty).
  2. JSONL scan (`inspect_jsonl_prefix`): skips blank lines, invalid JSON, `status == "tombstone"`, unparseable IDs (`parse_id` requires lowercase ASCII prefix + base36 hash + numeric child segments). Single unique prefix -> DB `config` prefix or JSONL prefix; mixed -> DB `config` prefix only; missing -> DB `config` prefix or first DB `issues` rowid parsed via `parse_id`.
- Output: JSON `{path, redirected_from?, prefix?, database_path, jsonl_path}\n`; text `<path>\n[  (via redirect from ...)\n][  prefix: ...\n]  database: ...\n  jsonl: ...\n` sanitized with `sanitize_terminal_inline` (`update::clean`). Quiet prints nothing unless `--json`. Read-only `.beads` fails without `--no-db` (lock), succeeds with `--no-db`.

### `version` (`src/cli/commands/version.rs`, 6 calls / 30d)
- Pinned binary constants confirmed live:
  - text: `br version 0.7.6 (release) (HEAD@ad4212f)\n`
  - json: `{"version":"0.7.6","build":"release","commit":"ad4212f562ca59864946b8620c1361f0933ee4a8","branch":"HEAD","rust_version":"1.100.0-nightly","target":"x86_64-unknown-linux-gnu","features":["self_update"]}\n`
- `--short` / `-s` wins over `--check`, `--json`, TOON, and `@tty`; prints `0.7.6\n` (nothing if `-q`).
- `--check` / `-c` (without `--short`) spawns `curl` to GitHub API -> refused (DISC-042).

### `info` (`src/cli/commands/info.rs`, 75 calls / 30d)
- `--whats-new` / `--thanks` (mutually exclusive): no tracker required.
- Otherwise requires tracker; reads DB read-only (`store.rt` inspect helper across schema versions 12, 18, 19, 20) without modifying/creating DB.
- Note on `sole_opener_lease`: without `--no-db` when `beads.db` exists, `main.rs` opens `beads.db` during startup and creates `.br-db-openers-<path-hash>.lock` (varies per temp folder in JSON stdout unless `--no-db` or an earlier lease file is present; in text mode it prints `lease free`).
- Note on `info --json` `config`: `HashMap<String, String>` in `br` has random iteration order when >= 2 rows exist in DB `config` table; deterministic with 0 or 1 rows.
- `format_bytes`: exact round-half-to-even `bytes * 10 / unit` matches `f64` `{:.1}` for all sizes up to 9 PB.
- `age_s`: uses `now - mtime` (or `null` if `mtime > now`), matching `br` under `FIXED_CLOCK` / `--now`.

### `config` (`src/cli/commands/config.rs`)
- `config path` (2 calls): optional tracker; checks `$HOME/.config/beads/config.yaml`, fallback `$HOME/.config/bd/config.yaml`, `$HOME/.beads/config.yaml`, `<beads_dir>/config.yaml`. Plain text even on `@tty` / TOON.
- `config schema` (17 calls): 16 `KNOWN_CONFIG_KEYS` entries; text table (28/10/8 cols, ignores `-q`) or JSON (`--json` / `--format json` / `BR_OUTPUT_FORMAT=json`); `--format toon` refused (DISC-041).
- `config list` (109 calls): `--project`, `--user`, or merged 8 layers (`Default`, `Jsonl`, `Db`, `LegacyUser`, `User`, `Project`, `Environment`, `Cli`) + computed values (`prefix`, `min_hash_length`, `max_hash_length`, `actor`). `--json` adds `"json":"true"` from CLI layer! `BD_*` env vars insert raw lowercase, `_`->`.`, and `_`->`-` variants.
- `config get KEY` (60 calls): canonical lookup in merged layers; JSON always exits 0 (`value: null` if missing; `db` key adds `effective_path` and `exists`); text exits 7 if missing.
- `config set ARGS` (24 calls): 1 (`k=v`) or 2 (`k v`) args (0 args -> exit 7 with locks left!). Validates `issue_prefix`, warns on stderr & JSON `"warning"` for unknown keys with up to 3 `nearest_config_keys`. Writes project `config.yaml` if workspace exists, else user config (use dummy `~/` file in bundle for isolated `HOME`!). Plain YAML forms answered, non-plain refused (DISC-104).
- `config delete KEY` / `unset` (0 calls): answered with `--no-db` or outside a workspace; refused without `--no-db` inside a workspace since `br` opens/mutates SQLite `config` table (DISC-104).
- `config edit` (2 calls): spawns `$EDITOR`/`$VISUAL`/`vi` (hangs without TTY in `br`!). Refused with status 7 (DISC-042).

## Discrepancies planned
- `DISC-041`: TOON output and Rich/color terminal panels/tables on slice 04 commands.
- `DISC-042`: External process commands (`config edit`, `version --check`).
- `DISC-104`: Non-plain YAML forms in `config`, non-plain values in `config set`, `config delete` without `--no-db` inside a workspace, and unreadable/unrecognized DB files in `info`/`where`/`config`.

## Open
- None.
- Note on `answered.txt`: verified 0 of 13,755 older cases in `cases.tsv` and `differences-base.tsv` invoke `where`, `info`, `version`, or `config` (`cli_version*` is `--version`/`-V`, slice 14), so no `answered.txt` entries are required.
- Note on `plant shell` / `run-all` / `random`: `plant shell` (`lane-04-setting-plant-22210231`) was already running on the build host when the owner order arrived ("no more planted bugs. Stop any plant step you are in or waiting for ... write 'not planted' in NOTES ... When build and run pass, print SLICE NN READY with their last lines"). Stopped waiting on `plant shell` immediately; `slices/04-setting/random.py` and `shell-bugs.toml` are in place, and `build` + `run` + `plant spec` + `plant code` all passed with zero code edits afterward.

## Shared files touched
- `alone/types.antt`: added 17 stand-in records `setting-*` for slice 04 core types.
- `beads_rattle/specs/Lib.antt`: added `pub mod Setting` under slice 04 mark.
- `beads_rattle/proofs/Lib.antt`: added `pub mod Setting` and `pub mod VectorsSetting` under slice 04 module mark, and exported slice 04's 20 proof answers (`pub from Rattle.beads_rattle.crate.proofs.Setting {𝓁} use ...`) above `pub ruleset default_tactic` (AnTT requires `pub from ... use` in the module header before declarations).
- `beads_rattle/proofs/Invariants.antt`: added `use Rattle.beads_rattle.specs.Setting as setting` and slice 04 loop invariants and recursive measures under slice 04 marks.
- `beads_rattle/src/lib.rt`: added `pub mod setting;` under slice 04 mark.
- `shell/src/store.rt`: added `pub mod inspect;` (1-line insertion; child module reads private helpers of `store.rt`).
- `shell/src/lib.rt`: added `pub mod setting;` under slice 04 mark.
- `tool/src/main.rt`: added `if let Some(status) = shell::setting::run(&line) { return status; }` under slice 04 mark.

## Gates
- `cases`: `289 cases of the slice; 248 are answered by br` (`[lane 04-setting cases: exit 0]`)
- `clauses`: `14044 cases, 14044 named by a clause` (`[lane 04-setting clauses: exit 0]`)
- `spec`: `{"verdict": "ADMITTED", "status": 0, "modules": 23, "declarations": 1343, "not_admitted": 0, "left_to_the_build": [], "only_equations": 219, "stand_in_types": true, "seconds": 2.26, "project": null}` (`[lane 04-setting spec: exit 0]`)
- `plant spec`: `{"verdict": "PASS", "planted": 40, "CAUGHT": 40, "SURVIVED": 0, "OTHER": 0, "TIMEOUT": 0, "passes_after": true}` (`[lane 04-setting wait: exit 0]`)
- `build`: `BUILT AND PROVED: bazel build //... exit 0` (`[lane 04-setting build: exit 0]`)
- `run`: `272 of 289 cases match the original (stderr not compared), and 17 are refused as agreed in DISC-041, DISC-104. 13755 others weren't asked` / `{"verdict": "PART", "passed": 272, "refused_as_agreed": 17, "failed": 0, "unclear": 0, "pending": 0, "cases": 289, "left_out": 13755, "stderr": false, ...}` (`[lane 04-setting run: exit 0]`)
- `plant code`: `{"verdict": "PASS", "planted": 8, "CAUGHT": 8, "SURVIVED": 0, "OTHER": 0, "TIMEOUT": 0, "passes_after": true}` (`[lane 04-setting wait: exit 0]`)
- `plant shell`: not planted (stopped waiting per owner order; `lane-04-setting-plant-22210231` still in flight on build host)
- `run-all` / `random`: not run (slice lane held by pre-order `lane-04-setting-plant-22210231`; verified 0 older cases in `cases.tsv`/`differences-base.tsv` use slice 04 commands; `random.py` written)
