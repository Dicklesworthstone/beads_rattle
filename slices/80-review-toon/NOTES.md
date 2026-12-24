# Slice 80-review-toon (`revtoon_`) — Notes

## Scope
Round-2 adversarial review of slices `16-toon` (S36), `18-toon-reads` (S37), `19-env-format` (S38), and `31-toon-start` (S50):
TOON encoding (`tru 0.2.5`, `write_toon_list_page_to_writer`), `--format`, `--toon` (not a CLI flag in `br`, exit 2), `BR_OUTPUT_FORMAT`, `TOON_DEFAULT_FORMAT`, `--json`, `--robot`, `-q`, `--stats`, `@tty`, string quoting/escaping/sanitization, uniform vs non-uniform arrays, nested objects/key folding, length markers, empty results, and every read/write command in `br`.

Prefix: `revtoon_`. Base: `join-37`. Cases: 266 (243 answered by `br`, 21 clap exit-2 checks, 1 invalid-label rejection, 1 `DISC-025`).
New discrepancy numbers opened: **0**.
Existing agreed discrepancies exercised: `DISC-025` (1 case: `revtoon_wr_update_capwarn_toon`), `DISC-041` (3 cases: `revtoon_tty_where_{text,plain,csv}`).

## Differences Found Against `br` (7 Distinct Root Causes Fixed)
Unmodified `join-37` baseline failed **12** cases on `run` (11 fixable + 1 existing `DISC-025`), **2 additional** cases on `dbafter revtoon_` (plus `sync --merge` rich TTY conflict/merge output), and **5** cases on `random 1000 7` — **7 distinct root causes fixed** (zero edits needed to `beads_rattle` core):

1. **`shell/src/setting.rt:226` — `BR_OUTPUT_FORMAT=text|plain|csv` on `@tty` forced `OutMode::Plain` (S38.2 wrong)**:
   - `br`'s `OutputContext::detect_mode_with_env` falls through to `OutputMode::Rich` on a TTY for `text`/`plain`/`csv`.
   - Failed 6 baseline cases: `revtoon_tty_where_{text,plain,csv}`, `revtoon_tty_ver_text`, `revtoon_tty_info_thanks_text`, `revtoon_tty_cfg_list_text`.
   - Fix: merged `EnvFmt::Text | EnvFmt::None` in `shell/src/setting.rt::detect_mode` (`ver_text`, `info_thanks_text`, `cfg_list_text` now pass rich output; `where_{text,plain,csv}` enter `OutMode::Rich` and hit existing agreed `DISC-041`).
2. **`shell/src/dbwrite.rt`, `importing.rt`, `syncrest.rt` — `sync` rendered rich TTY panels under `BR_OUTPUT_FORMAT=toon` (S36.6 incomplete)**:
   - `sync --flush-only` (and `--manifest`), `sync --import-only` (and `--no-db`/`--skip-invalid-records`), and `sync --merge` checked `!json && !quiet && tty.is_rich` without `!env_is_toon()`.
   - Failed baseline cases: `revtoon_tty_sync_flush_toon`, `revtoon_tty_sync_import_toon` (plus `revtoon_tty_sync_merge_toon`).
   - Fix: guarded every `sync` rich-TTY branch with `!env_is_toon()` (`crate::toon::env_format() != Some(Format::Toon)`).
3. **`shell/src/examining.rt:4773, 4788` — `doctor` and `doctor --repair` did not suppress `BR_OUTPUT_FORMAT=json` under `-q` (S35 / S38 missing)**:
   - `br` checks `args.quiet` before `env_output_format`, so `BR_OUTPUT_FORMAT=json br doctor -q` prints empty quiet stdout.
   - Failed baseline case: `revtoon_cmd_doc_env_json_q`.
   - Fix: changed stdout `is_json` to `(!f.is_quiet && env_is_json())` while preserving `f.err_json` for error envelopes.
4. **`shell/src/dbwrite.rt:1272, 1383, 1423` — `gate report` still refused TOON with exit 7 (S38.3 / S42.3 missing)**:
   - `run_gate_report` explicitly rejected `setup::is_in_another_format()` instead of emitting TOON.
   - Failed 2 baseline cases: `revtoon_wr_gate_report_toon`, `revtoon_wr_gate_report_toondef`.
   - Fix: removed refusal, passed `it.json || it.toon` to `gate_report`, and emitted via `crate::toon::print_plain(&reported.out)` when `it.toon`.
5. **`shell/src/lib.rt:4013` — `close` partial batch (`CloseIncomplete`, exit 3) dropped DB mutation (`dbafter`, S100.3 missing)**:
   - On `CloseIncomplete` without `--no-db`, `br` commits closed rows dirty in `beads.db` and skips auto-flush (`issues.jsonl` unchanged). The port left `done.file = None` and updated neither `issues.jsonl` nor `beads.db`.
   - Failed `dbafter revtoon_`: `revtoon_wr_close_partial_toon` (`list --json` saw `a-1` still `open`).
   - Fix: in `shell/src/lib.rt::closing`, when `done.status == 3 && done.file.is_none() && !it.no_db`, compute closed JSONL and commit dirty state to `beads.db` via `commit_deferred_db`.
6. **`shell/src/starting.rt:426` — `init` did not create `.beads/beads.db` with `config.issue_prefix` (`dbafter`, S50 / S100.3 missing)**:
   - `br init --prefix <P>` creates `beads.db` with `config.issue_prefix = <lower(P)>` (while `# issue_prefix` is commented in `config.yaml`). Without `beads.db`, subsequent DB-backed `config list` defaulted to `br`.
   - Failed `dbafter revtoon_`: `revtoon_wr_init_toon` (`config list` reported `"br"` instead of `"007abc"`).
   - Fix: in `shell/src/starting.rt::run`, create `.beads/beads.db` via `sqlwrite::db_empty()` + `db_set_config(b"issue_prefix", &prefix)` (or update on `--force`).
7. **`shell/src/lib.rt:4843` — `sync --status` bypassed label validation via `sync_external_info` fallback (`random 1000 7`, S100.3 missing)**:
   - `outgoing_in` fell back to `sync_external_info` whenever `fast::read` failed, accepting invalid label characters (`a,b`, `[x]`, `é`) that `br sync --status` rejects with exit 7.
   - Failed 5 cases in `random 1000 7` (cases 218, 254, 316, 339, 453); added deterministic case `revtoon_cmd_sync_status_bad_label_toon`.
   - Fix: require `contains(b"external:", text) && jsonl_labels_valid(text)` before using `sync_external_info` in `outgoing_in`.

## Gates Status
- `cases`: `266 cases of the slice; 243 are answered by br` (`exit 0`, 100% deterministic, `revtoon_cmd_cfg_path_env_toon` isolated with its own `home` bundle)
- `spec`: `{"verdict": "ADMITTED", "status": 0, "modules": 33, "declarations": 1631, "not_admitted": 0, "left_to_the_build": [], "only_equations": 58, "stand_in_types": true, "seconds": 1.01, "project": null}` (`exit 0`)
- `build`: `BUILT AND PROVED: bazel build //... exit 0` (`exit 0`)
- `run`: `{"verdict": "PART", "passed": 262, "refused_as_agreed": 4, "failed": 0, "unclear": 0, "pending": 0, "cases": 266, "left_out": 21947, "stderr": false}` (`exit 0`)
- `dbafter revtoon_`: `{"cases": 77, "equal": 77, "differ": 0, "by_place": []}` (`exit 0`)
- `errors all`: `{"verdict": "FAIL", "cases": 7033, "same": 7002, "differ": 31, "answered": 6974, "answered_differ": 1, "answered_not_captured": 0, "not_captured": 79}` (`exit 1`)
  - Single `answered_differ` explained: `dmgr_alias_show_later_json` (`show a-1 --json` on damaged `_P_SCHEMA_ALIAS` DB from slice 36/67; `br` returns status 2 `DATABASE_ERROR` JSON, port returns status 7). Pre-existing in `join-37`; slice 80 never touched `conflict.rt`, `doctordb.rt`, `store/`, or the `show` read path in `lib.rt`.
- `random 1000 7`: `{"verdict": "PASS", "cases": 1000, "seed": 7, "statuses": {"0": 993, "7": 5, "2": 2}, "asked": {}, "differing": [], "refused": 0, "refused_cases": [], "stderr": false}` (`exit 0`)
- `random 1000 42`: `{"verdict": "PASS", "cases": 1000, "seed": 42, "statuses": {"0": 987, "7": 8, "2": 4, "1": 1}, "asked": {}, "differing": [], "refused": 0, "refused_cases": [], "stderr": false}` (`exit 0`)
- `run-all`: `{"verdict": "FAIL", "passed": 22192, "refused_as_agreed": 15, "failed": 6, "unclear": 0, "pending": 0, "cases": 22213, "left_out": 0, "stderr": false}` (`exit 1`)
  - All 6 failures are the known stray-home `config path` cases (`setting_cfg_path_text`, `setting_cfg_path_no_tracker`, `setting_cfg_path_no_project_file`, `setting_cfg_path_toon`, `setting_cfg_path_tty`, `envfmt_cfg_path_toon`), seeing stray `$ORACLE_WS/home/.config/beads/config.yaml` on the build host. Zero regressions from slice 80.
- `ready`: `gates not run: 0, stale: 0` (`exit 0`)
