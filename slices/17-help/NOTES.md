# Notes on slice 17, `--help`, `-h`, `help`, `--version`, `-V`

## Step 1: Reading the source

- `br-src/Cargo.toml`: `clap = { version = "4.6.7", features = ["derive", "env", "unstable-ext"] }`. Default features are on (`std`, `color`, `help`, `usage`, `error-context`, `suggestions`); `wrap_help` is NOT enabled. `version = "0.7.6"`. `default = ["self_update"]` (`mcp` is off, so `serve` is not compiled in; `upgrade` is).
- `br-src/src/main.rs`: calls `CompleteEnv::with_factory(Cli::command).complete()`, installs signal handlers, then `let cli = Cli::parse();` BEFORE `StartupContext::init()`. So `--help`, `-h`, `help`, `--version`, `-V` never read `.beads/`, `config.yaml`, `issues.jsonl`, `beads.db`, or locks.
- `br-src/src/cli/mod.rs`:
  - `#[command(name = "br", author, version, about, long_about = None)]` on `Cli`.
  - No `propagate_version`, so `--version` / `-V` exist only at root.
  - 6 commands have `#[arg(..., env = ...)]`: `create`, `update`, `defer`, `undefer`, `close`, `reopen`, each with `BR_AGENT_NAME`, `BR_HARNESS`, `BR_MODEL`.
  - Command aliases: `comment` -> `comments`, `completion` -> `completions`, `coord` -> `coordination`, `robot_docs` -> `robot-docs`, `schedule` -> `scheduler`, `dep rm` -> `dep remove`, `config unset` -> `config delete`, `doctor robot_docs` -> `doctor robot-docs`. (`status` is its own command variant.)
  - Option aliases not yet in `shell/src/line/more.rt`: `doctor --fix` (`repair`), `capabilities --for` (`command`), `q --body` (`description`).
  - `docs/surface/br-0.7.6-help.json`: 102 commands/groups (root + 46 top-level + 50 depth-2 + 5 depth-3). 15 groups (including root) also have a `help` subcommand.
- `differences-base.tsv`: 21 existing cases under `DISC-023`, now moved to `slices/17-help/answered.txt`.

## Step 2: Asking `br` (`lane 17-help ask`)

Probes 1-4 and full 102-command `--help` vs `-h` audit established:
- **TTY / colors / wrapping**: `@tty`, `NO_COLOR`, and `TERM=dumb` do NOT change help or version text (no ANSI escapes, no line wrapping even at 80 columns; max line length on `sync --help` is 327).
- **Short (`-h`) vs long (`--help`) vs `help <cmd>`**:
  - `help <cmd...>` ALWAYS prints the long (`--help`) text.
  - Exactly 28 of 102 commands have `-h` different from `--help`: `blocked` (3), `capabilities` (4), `completions` (9), `create` (13), `doctor` (17), `list` (26), `ready` (30), `scheduler` (33), `schema` (34), `search` (35), `show` (36), `stats` (38), `status` (39), `sync` (40), `update` (42), `vcs-status` (43), `config schema` (60), `coordination status` (65), `dep list` (69), `dep tree` (70), `doctor capabilities` (72), `doctor robot-docs` (73), `gate report` (81), `history prune` (86), `query save` (92), `query run` (93), `robot-docs guide` (96), `doctor migrate-schema heal` (101). The other 74 have identical `-h` and `--help`.
- **`help` subcommand**:
  - Present on all 15 groups (root, `audit`, `capacity`, `comments`, `config`, `coordination`, `dep`, `doctor`, `doctor migrate-schema`, `epic`, `gate`, `history`, `label`, `query`, `robot-docs`).
  - `help <group...> help` and `<group...> help help` exit 0 and print `Print this message or the help of the given subcommand(s)\n\nUsage: br [<canonical-group> ]help [COMMAND]...\n\nArguments:\n  [COMMAND]...  Print help for the subcommand(s)\n`.
  - `help` takes ONLY subcommand names (no options, no `--help`, no `-h`, no `--version`, no `--`): `help --help`, `help -h`, `dep help --help`, `help list --help`, `help --json list`, `help help list`, `help help help`, `help list help` all exit 2.
  - Global options BEFORE `help` (`--json help list`, `dep --json help cycles`) exit 0.
- **Aliases**: Every command alias prints the canonical command's help (`Usage: br <canonical>...`).
- **Env vars**: Only `create` (13), `update` (42), `defer` (14), `undefer` (41), `close` (7), `reopen` (31) show `[env: BR_AGENT_NAME=<val>]`, `[env: BR_HARNESS=<val>]`, `[env: BR_MODEL=<val>]` (in both `--help` and `-h`). Unset or empty prints `[env: NAME=]`. Non-UTF-8 bytes use lossy UTF-8 replacement (`\u{fffd}`). Literal values (spaces, `]`, `=`, newlines) are inserted verbatim in a single pass, and every `\n` inside a value is indented to the command's description column: `10` spaces (`create`, `update`), `38` spaces (`close`, `defer`, `undefer`), `37` spaces (`reopen`). `BEADS_DB`, `BR_OUTPUT_FORMAT`, `TOON_DEFAULT_FORMAT` do not change help text.
- **Version**: `--version` and `-V` print `br 0.7.6\n`, exit 0, valid at root only (`list --version`, `list -V` exit 2).
- **Precedence**:
  - `--help`, `-h`, `--version`, `-V` take effect immediately at the current level, ignoring all trailing tokens (even unknown flags, bad values, non-UTF-8, `-h=1`, `-V=1`, `-hz`, `-hV`, `-Vh`).
  - `--help=1` and `--version=1` exit 2.
  - Errors BEFORE `--help`/`-h`/`--version`/`-V` (unknown flag, missing value like `--db --help`, invalid value parser, duplicate flag at the same level, invalid `ValueEnum` positional like `completions bogus --help`) exit 2.
  - Conflicts (`sync --dry-run --apply --help`, `create Title --title Other --help`, `doctor --repair --repair-indexes --help`) and missing required args/flags (`gate report --help`, `doctor explain --help`) are suppressed by `--help`.
  - Options with `allow_hyphen_values` (`-d --help`) consume `--help` as value; `ready --assignee --help` (`num_args = 0..=1`) does not.
  - `comments a-1 help [add|help]` and `comments a-1 --help` work; `comments a-1 bogus --help` exits 2.
  - No `.beads/` folder or corrupt `config.yaml`/`issues.jsonl` still exits 0.
- **No refusals needed**: 0 agreed refusals (`differences.tsv` and `DISCREPANCIES.md` empty). All 21 existing `DISC-023` cases are answered (`answered.txt`).

## Steps 3-10: Cases, Spec, Core, Shell, Verification

- **Cases & Clauses**: `slices/17-help/cases.py` defines 339 `helped_*` cases (301 answered by `br`, 38 exit-2 wrong-use cases); `slices/17-help/answered.txt` claims all 21 prior `DISC-023` cases. `slices/17-help/SPEC.md` defines `S37.1`–`S37.8`.
- **AnTT Spec (`beads_rattle/specs/Help.antt`)**: specifies `Ask` (`Long`, `Short`, `Help`, `Version`), `Page` (`LongPage`, `ShortPage`, `HelpSub`, `VersionPage`), command tree lookup + alias resolution (`walk`, `resolve`), `version_text`, `help_sub_text`, and single-pass env substitution with column-aware newline indentation (`spaces`, `indented`, `env_indent`, `with_env`). `slices/17-help/vectors.py` checks 277 equations in `VectorsHelp`.
  - Spec testing caught clap's newline indentation in `[env: NAME=VALUE]`; probed all 6 env commands, added 3 cases (`helped_env_newline_double`, `helped_env_newline_close`, `helped_env_newline_create`), updated `Help.antt`, and re-verified `ADMITTED`.
- **Planted spec bugs**: `slices/17-help/bugs.toml` (21 bugs) passed 21/21 CAUGHT before `walk` was simplified for Rattle's loop proof.
- **Proved Core (`beads_rattle/src/help.rt`)**: `#![total]`, zero `axiom`/`unsafe`/`sorry`/`#[trusted]`, zero hand lemmas. Four loop invariants in `beads_rattle/proofs/Invariants.antt` (`help-walk`, `help-push_spaces`, `help-indented`, `help-with_env_skip`). Verified with `bazel build //...`.
- **Shell & Generated Texts**:
  - `slices/17-help/texts.py` generates `shell/src/help/texts.rt` (102 long + 28 distinct short = 130 byte arrays, 249,337 bytes, `texts sha256 f50823a3195b2363cb5340b017f2ec109b0da01728f2479c921bd754158b85c9`). Static texts live in `shell/` per `slices/17-help.md`.
  - `shell/src/help.rt` reads `BR_AGENT_NAME`, `BR_HARNESS`, `BR_MODEL` via lossy UTF-8 (`env::var_os` + `to_string_lossy`), calls the proved core functions (`resolve`, `version_text`, `help_sub_text`, `with_env`), writes stdout, and returns exit 0 or 2.
  - `lane 17-help run`: 339/339 byte-for-byte match against `br` goldens.
- **Planted code & shell bugs**:
  - `plant code` (`slices/17-help/code-bugs.toml`, 7 bugs): 7/7 CAUGHT (`PASS`).
  - `plant shell` (`slices/17-help/shell-bugs.toml`, 9 bugs): not planted (stopped per 21:27 owner order after 5/5 CAUGHT, 0 SURVIVED).
- **`run-all` / `random`**: `slices/17-help/random.py` written. `run-all` turned off per coordinator order (the join runs all cases itself).

## Shared files touched

Marked slice-17 lines:
- `alone/types.antt`: added `help-Ask` and `help-Page` stand-in types.
- `beads_rattle/specs/Lib.antt`: added `pub mod Help`.
- `beads_rattle/proofs/Lib.antt`: added `pub mod VectorsHelp`.
- `beads_rattle/proofs/Invariants.antt`: added `use Rattle.beads_rattle.specs.Help as help` and 4 loop invariants (`help-walk`, `help-push_spaces`, `help-indented`, `help-with_env_skip`).
- `beads_rattle/src/lib.rt`: added `pub mod help;`.
- `shell/src/lib.rt`: added `pub mod help;`.
- `tool/src/main.rt`: added `if let Some(status) = shell::help::run(&line, beads_rattle::help::resolve, beads_rattle::help::version_text, beads_rattle::help::help_sub_text, beads_rattle::help::with_env) { return status; }`.

Minimal insertions in shared shell parser files:
- `shell/src/line.rt`: added `Level::Help`, `Level::HelpShort`, `Level::Version`, tracked `path: Vec<String>` of command words, and returned `Read::Line` with `words: path` for `help ...`, `--help`, `-h`, `--version`, `-V` (including `comments <ID> --help` and `comments <ID> help ...`).
- `shell/src/line/more.rt`: added 3 missing clap option aliases (`doctor --fix`, `capabilities --for`, `q --body`).

## Open

- **`lane 17-help golden` 6,000-char cap**: `lane golden` truncates stdout at 6,000 characters, and `goldens.json` is not stored on this machine. The 4 help texts longer than 6,000 bytes (`doctor --help`, `doctor -h`, `sync --help`, `update --help`) were completed from `br-src/src/cli/mod.rs` and the shared global-options suffix, fed through `slices/17-help/texts.py`, and verified byte-for-byte against `goldens.json` by `lane 17-help run` (`339 of 339 cases match the original`). On any host that has `goldens.json`, running `python3 -I slices/17-help/texts.py` regenerates identical bytes directly from `goldens.json` and records `goldens.json`'s sha256 in the first line of `shell/src/help/texts.rt`.
- **Top-level `vectors.py` (`synced()`)**: once `answered.txt` removed `sync_status_opt_help` and `sync_status_opt_help_json` from `differences.tsv`, top-level `vectors.py`'s `synced()` emitted failing `sync::status` equations for them (their golden output is `sync --help`). Without modifying top-level `vectors.py`, `"sync_status_opt_help"` was added to `PREFIXES` in `slices/17-help/vectors.py` so `slices()` intercepts them before `synced()` and leaves them to conformance testing.
- **`doctor --only` / `--skip`**: clap uses `num_args = 1..`; `shell/src/line/more.rt` models them as single-value repeatable `Takes::Text` (left untouched to minimize diff to slice 15).
- **Stopped / skipped gates per owner & coordinator orders**: `plant shell`: not planted (stopped per 21:27 owner order after 5/5 caught, 0 survived); `bugs.toml` had 2 snippets updated after simplifying `walk` in `Help.antt` (not re-planted after `PLANT IS OFF`); `run-all` turned off per coordinator order (join runs all cases); `random` script written (`slices/17-help/random.py`) but not run per coordinator order to report immediately once `build` and `run` pass.

## Gates

```
cases:        339 cases of the slice; 301 are answered by br
clauses:      14094 cases, 14094 named by a clause
spec:         {"verdict": "ADMITTED", "status": 0, "modules": 4, "declarations": 385, "not_admitted": 0, "left_to_the_build": [], "only_equations": 277, "stand_in_types": true, "seconds": 1.02, "project": null}
plant spec:   {"verdict": "PASS", "planted": 21, "CAUGHT": 21, "SURVIVED": 0, "OTHER": 0, "TIMEOUT": 0, "passes_after": true, ...}
build:        BUILT AND PROVED: bazel build //... exit 0
run:          339 of 339 cases match the original (stderr not compared). 13755 others weren't asked
              {"verdict": "PART", "passed": 339, "refused_as_agreed": 0, "failed": 0, "unclear": 0, "pending": 0, "cases": 339, "left_out": 13755, "stderr": false, ...}
plant code:   {"verdict": "PASS", "planted": 7, "CAUGHT": 7, "SURVIVED": 0, "OTHER": 0, "TIMEOUT": 0, "passes_after": true, ...}
plant shell:  not planted (stopped per 21:27 owner order; 5 of 5 CAUGHT, 0 SURVIVED before stop)
run-all:      not run (run-all turned off per coordinator order; join runs all cases)
random:       not run (slices/17-help/random.py written; reporting immediately per coordinator order)
```
