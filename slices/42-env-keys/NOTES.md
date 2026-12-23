# Slice 42-env-keys — Notes

Round 2 slice (`42-env-keys`, prefix `envk_`, clauses `S62.1`–`S62.8`, rebased onto `join-21`, not planted).
Accounts for all **31** previously zero-case environment variables and configuration keys listed in `SURFACE-ENV.md` (15 covered with 192 new cases: 189 answered identically to `br`, 3 refused under `DISC-025`; 9 blocked by `legacy/oracle.py`; and 7 outside what cases compare).

---

## Complete Accounting of All 31 Zero-Case Items from `SURFACE-ENV.md`

### A. 15 Oracle-Testable Items — Covered with Passing Cases (192 `envk_*` cases: 189 matched, 3 refused under DISC-025)

| # | Name | Kind | `br-src/` location | Clause & Cases | Implementation & Bugs Found |
| --- | --- | --- | --- | --- | --- |
| 1 | `BR_DOCTOR_STALE_LOCK_THRESHOLD_SECS` | env | `src/cli/commands/doctor.rs:11132` | **S62.1** (`envk_lock_*`, 23 cases) | Proved `envkeys::stale_lock_threshold` (strict Rust `str::parse::<u64>()`: optional leading `+`, no whitespace trim, default `300`). Fixed two bugs in `shell/src/examining.rt:2626` where `parse_u64_ascii(s.trim())` trimmed `" 900000000 "` and rejected `"+900000000"`. |
| 2 | `BR_STARTUP_CACHE_DIR` | env | `src/config/mod.rs:6438,6717,6796,6838,6844`; `src/cli/commands/doctor.rs:9516` | **S62.2** (`envk_scache_*`, 12 cases: all 12 matched on join-21) | Replaced hardcoded `OK` at `shell/src/examining.rt:4338` with real `check_startup_cache` computing `startup-<sha256_key>.json` under `BR_STARTUP_CACHE_DIR` > `XDG_CACHE_HOME/beads/startup` > `HOME/.cache/beads/startup` > `temp_dir/beads-startup-cache` and formatting warnings via proved `envkeys::startup_cache_warn_msg`. Fixed `BR_STARTUP_CACHE` parsing in `examining.rt` to use proved `envkeys::is_startup_cache_enabled` (`1\|true\|yes\|y\|on`) instead of refusing `=0`/`=false`; preserved join-21 (`22-setup`) `is_set_up_otherwise_db` so `envk_scache_list_on` and `setup_list_startup_cache` are both answered. *(Note on oracle: `BR_STARTUP_CACHE=1` + `BR_STARTUP_CACHE_DIR=scache` on writes creates `scache/startup-<sha256(place)>.json` whose filename hash varies per temp dir because `oracle.py` does not scrub startup-cache hashes, and `doctor --json` prints that path inside `details.poisoned[0].path` on error; `doctor` text mode is deterministic.)* |
| 3 | `BR_DISABLE_READ_ONLY_FAST_OPEN` | env | `src/main.rs:23,1303,1883-1990,2459` | **S62.3** (`envk_fastopen_*`, 52 cases across 18 read commands) | Proved `envkeys::is_fast_open_disabled` (`1\|true\|yes\|on` trimmed ASCII ci). Wired `is_fast_open_disabled_env() && !are_locks_open(name)` into `shell/src/write.rt:is_shut_to_a_read_at` when `beads.db` exists so non-`--no-db` reads exit 7 when `.write.lock` is unreadable (`mode:000:`). |
| 4 | `BR_DISABLE_PARALLEL_JSONL_EXPORT` | env | `src/sync/mod.rs:11190` | **S62.4** (`envk_parexp_*`, 7 cases) | Performance-only toggle for parallel JSONL preparation; verified identical stdout, files, and read-after-write state for `1`, `0`, `false`, unset on 1-issue and 25-issue trackers. |
| 5 | `BR_MCP_READ_SNAPSHOT` | env | `src/mcp/mod.rs:29,299` | **S62.5** (`envk_mcp_*`, 3 cases) | Behind `#[cfg(feature = "mcp")]`; pinned `br 0.7.6` has `build_features.mcp == false` (verified via `capabilities --json`). Verified no CLI change on `list` and `capabilities`. |
| 6 | `BR_SESSION` | env | `src/cli/commands/mod.rs:299`; `src/storage/sqlite.rs:6489,6537,6778,6814` | **S62.6** (`envk_sess_*`, 14 cases: 11 matched, 3 `update` `policy.yaml` cases refused under DISC-025) | Without `.beads/policy.yaml`, `BR_SESSION` only writes SQLite `capacity_occupancy.session` with no stdout/JSONL/read-after-write change (9 cases match `br`, including `dbafter`). With `.beads/policy.yaml` (`session` `in_progress` `hard: 1`), `envk_sess_pol_coord` (`coordination status`) is now answered on join-21, `envk_sess_pol_two_s1` exits 7 on both `br` and the port with matching locks and equal `dbafter`, and adding `pol.has_workflow_gates \|\| pol.has_workflow_other` in `shell/src/lib.rt::updating` keeps the 3 `update` cases under `workflow.capacity` honestly refused under DISC-025. |
| 7 | `inherited_context.enabled` *(+ `BR_INHERITED_CONTEXT`)* | config | `src/inheritance.rs:64-102`; `src/cli/commands/show.rs:269-380`; `src/cli/commands/update.rs:627-668` | **S62.7** (`envk_inh_*`, 46 cases) *(the 6 older DISC-015 cases are already in `slices/22-setup/answered.txt`)* | Implemented and proved full `inherited_context` evaluation and rendering in `beads_rattle/src/envkeys.rt` + `specs/EnvKeys.antt`: nested YAML boolean parser (`yaml_inherited_enabled`), env override precedence (`is_inherited_enabled`), ancestry walk (`collect_blocks` skipping tombstones/blank context and stopping on cycles), Rust `{title:?}` escaping, 2-space order-preserving pretty JSON (`pretty_tokens`), JSON/TOON splicing (`show_json_with_inherited`), sibling-deduped `show` text prefixes (`show_text_prefixes`), and non-deduped `update` text suffix on transition into `in_progress` (`update_inherited_suffix`). On join-21 rebase: kept slice 22's `setup::is_inherited_enabled()` (using `beads_path("config.yaml")` for `BEADS_DIR`), `show_no_db`, and `show_no_db_text`, while wiring `envkeys` proved rendering in `lib.rt` and `saidshow.rt` (fixing pretty JSON, `{title:?}` escaping, transition-only check, and non-deduped multi-id `update`). Also fixed `shell/src/examining.rt:parse_simple_yaml` so `doctor`'s `config.unknown_keys` emits leaf keys only. |
| 8 | `json` | config | `src/config/mod.rs:6221,7376` | **S62.8** (`envk_compat_*`, 35 cases shared across items 8–15) | Tolerated startup key; tested in `config.yaml` and `BD_JSON=true` across `config list`/`get`/`set`/`delete --no-db`, `doctor`, `list` (text stays text), and `create`. Fixed `beads_rattle/src/edge_misc.rt::yaml_delete_ext_key` + `EdgeMisc.antt` to implement `serde_yml::Mapping::remove` (`IndexMap::swap_remove`) sibling ordering instead of shift-remove, fixing `envk_compat_del_json`, `envk_compat_del_no_git_ops`, and `envk_compat_del_no_push`. |
| 9 | `no-git-ops` | config | `src/config/mod.rs:7384` | **S62.8** (`envk_compat_*`) | Tolerated startup key; tested in `config.yaml` and `BD_NO_GIT_OPS=true` across `config list`/`get`/`set`/`delete --no-db`, `doctor`, `list`, `create`. |
| 10 | `no-push` | config | `src/config/mod.rs:7385` | **S62.8** (`envk_compat_*`) | Tolerated startup key; tested in `config.yaml` and `BD_NO_PUSH=true` across `config list`/`get`/`set`/`delete --no-db`, `doctor`, `list`, `create`. |
| 11 | `hierarchy.max-depth` | config | `src/config/mod.rs:7389` | **S62.8** (`envk_compat_*`) | Tolerated startup key; tested in nested `config.yaml` across `config list`/`get`/`set`/`delete --no-db`, `doctor`, `list`, `create`. |
| 12 | `git.*` | config | `src/config/mod.rs:7358` | **S62.8** (`envk_compat_*`) | Tolerated startup namespace (`git.author`); tested across `config list`/`get`/`set`/`delete --no-db`, `doctor`, `list`, `create`. |
| 13 | `routing.*` | config | `src/config/mod.rs:7359` | **S62.8** (`envk_compat_*`) | Tolerated startup namespace (`routing.mode`); tested across `config list`/`get`/`set`/`delete --no-db`, `doctor`, `list`, `create`. |
| 14 | `validation.*` | config | `src/config/mod.rs:7360` | **S62.8** (`envk_compat_*`) | Tolerated startup namespace (`validation.strict`); tested across `config list`/`get`/`set`/`delete --no-db`, `doctor`, `list`, `create`. |
| 15 | `directory.*` | config | `src/config/mod.rs:7361` | **S62.8** (`envk_compat_*`) | Tolerated startup namespace (`directory.root`); tested across `config list`/`get`/`set`/`delete --no-db`, `doctor`, `list`, `create`. Fixing `shell/src/examining.rt:parse_simple_yaml` (leaf-only EOF emit) fixed the false `config.unknown_keys` warning on `directory`. |

---

### B. 9 Items Blocked by `legacy/oracle.py` (Not Modified; What `oracle.py` Would Need)

16. **`TZ`** (`br-src/src/util/time.rs:68,116`): `legacy/oracle.py:84-85` (`ENVIRONMENT` regex) rejects `@TZ=...`, and `legacy/oracle.py:303` pins `"TZ": "UTC"`. *(The port already enforces DISC-068 via `shell/src/zone.rt` when `TZ` is non-UTC.)* **Oracle would need**: allow `TZ` in `ENVIRONMENT` (validating safe POSIX/IANA zone names without `/` escapes or with an allowlist like `America/New_York`, `UTC+5`) so `@TZ=...` overrides the default `"TZ": "UTC"`.
17. **`COLUMNS`** (`br-src/src/format/text.rs:229`; `src/cli/commands/show.rs:1197`): `legacy/oracle.py:84-85` rejects `@COLUMNS=...`, and `@tty` fixes the PTY size to 24x80 (`legacy/oracle.py:254`). *(The port already reads `COLUMNS` in `shell/src/saidshow.rt:56`.)* **Oracle would need**: allow `COLUMNS` in `ENVIRONMENT` (digits-only) and optionally let `@tty` honor `COLUMNS` in `TIOCSWINSZ`.
18. **`XDG_CACHE_HOME`** (`br-src/src/config/mod.rs:6723`): `legacy/oracle.py:84-85` rejects `@XDG_CACHE_HOME=...`. *(The port's `shell/src/examining.rt:startup_cache_dir_from_env` already reads `XDG_CACHE_HOME` at the exact same precedence as `br`.)* **Oracle would need**: allow `XDG_CACHE_HOME` in `ENVIRONMENT` (relative path inside the case folder, just like `BR_STARTUP_CACHE_DIR`) and scrub any temp-path startup-cache hash in JSON output.
19. **`HOME`** (`br-src/src/config/mod.rs:216,231,6268,6286,6729,6867,6889`; `src/cli/commands/config.rs:1514,1529`): `legacy/oracle.py:84-85` rejects `@HOME=...`, and `legacy/oracle.py:303,345` unconditionally overwrites `env["HOME"] = home`. *(49 existing `@bundle` cases implicitly exercise `~/` files inside the oracle's synthetic home directory.)* **Oracle would need**: allow an opt-in `@HOME=` (empty/unset or folder-relative subdir) without overwriting `env["HOME"]` at line 345, while keeping path scrubbing for `<home>`.
20. **`PATH`** (`br-src/src/cli/commands/stats.rs:1045`; `src/cli/commands/doctor.rs:7174`): `legacy/oracle.py:84-85` rejects `@PATH=...`, and `legacy/oracle.py:303` pins `"PATH": "/usr/bin:/bin"`. **Oracle would need**: allow a folder-relative `@PATH=` (e.g., bundling mock/duplicate `br` or `git` entries inside the case folder and prepending them to `/usr/bin:/bin`) and scrub `<folder>` inside `br_path_dupes` details.
21. **`TMPDIR`** (`br-src/src/config/mod.rs:6735`; `src/storage/sqlite.rs:3118`): `legacy/oracle.py:84-85` rejects `@TMPDIR=...`. **Oracle would need**: allow `TMPDIR` in `ENVIRONMENT` (folder-relative subdir) so `std::env::temp_dir()` can be directed into a bundle-controlled directory (and combined with unset `HOME`).
22. **`GIT_CONFIG_SYSTEM`** (`br-src/src/cli/commands/vcs.rs:1799,1811`): `legacy/oracle.py:84-85` rejects `@GIT_CONFIG_SYSTEM=...` (and rejects leading `/` values at line 313). **Oracle would need**: allow `GIT_CONFIG_SYSTEM` in `ENVIRONMENT` pointing to a bundled config file inside the case folder.
23. **`GIT_CONFIG_GLOBAL`** (`br-src/src/cli/commands/vcs.rs:1799,1812`): `legacy/oracle.py:84-85` rejects `@GIT_CONFIG_GLOBAL=...`. **Oracle would need**: allow `GIT_CONFIG_GLOBAL` in `ENVIRONMENT` pointing to a bundled config file inside the case folder.
24. **`GIT_CONFIG_NOSYSTEM`** (`br-src/src/cli/commands/vcs.rs:1799,1813`): `legacy/oracle.py:84-85` rejects `@GIT_CONFIG_NOSYSTEM=...`. **Oracle would need**: allow `GIT_CONFIG_NOSYSTEM` in `ENVIRONMENT`.

---

### C. 7 Items Outside What Cases Compare (One Line Each)

25. **`TOON_STATS`** (`br-src/src/output/context.rs:1123,1196`): prints `[stats]` token-savings summary only to stderr (not compared by the harness) and rejected by `oracle.py:84-85`; the port already reads it in `shell/src/toon.rt:56`.
26. **`RUST_LOG`** (`br-src/src/logging.rs:64`; `src/cli/commands/doctor.rs:9994`): controls tracing output on stderr (not compared) and rejected by `oracle.py:84-85`; the port already implements `doctor`'s `rust_log` check in `beads_rattle/src/examining.rt` and `shell/src/examining.rt`.
27. **`EDITOR`** (`br-src/src/cli/commands/config.rs:594`): launches an interactive editor subprocess for `br config edit` (refused under DISC-042, outside non-interactive case capture) and rejected by `oracle.py:84-85`.
28. **`VISUAL`** (`br-src/src/cli/commands/config.rs:595`): fallback interactive editor subprocess for `br config edit` when `EDITOR` is unset (DISC-042) and rejected by `oracle.py:84-85`.
29. **`GITHUB_TOKEN`** (`br-src/src/cli/commands/upgrade.rs:309`): GitHub API bearer token for network requests in `br upgrade` (offline harness, outside case comparison) and rejected by `oracle.py:84-85`.
30. **`GH_TOKEN`** (`br-src/src/cli/commands/upgrade.rs:310`): fallback GitHub API bearer token for network requests in `br upgrade` (offline harness) and rejected by `oracle.py:84-85`.
31. **`COMPLETE`** (`br-src/src/main.rs:26`; `src/cli/commands/completions.rs:68`): activates `clap_complete` dynamic shell-completion hook before normal CLI dispatch (outside normal command cases) and rejected by `oracle.py:84-85`.

---

## Shared Files Touched
- `alone/types.antt`: added `envkeys-InheritedBlock`.
- `beads_rattle/specs/Lib.antt`: added `pub mod EnvKeys`.
- `beads_rattle/specs/EnvKeys.antt`: new spec module (S62.1, S62.2, S62.3, S62.7).
- `beads_rattle/specs/EdgeMisc.antt`: updated `yaml_delete_ext_key` to `IndexMap::swap_remove` semantics matching `serde_yml::Mapping::remove`.
- `beads_rattle/src/lib.rt`: added `pub mod envkeys;`.
- `beads_rattle/src/envkeys.rt`: new `#![total]` proved core module (all functions proved; 1 tiny lemma in `proofs/EnvKeys.antt`).
- `beads_rattle/src/edge_misc.rt`: updated `yaml_delete_ext_key` with matching proved total `swap_remove` implementation.
- `beads_rattle/proofs/Lib.antt`: added `pub mod EnvKeys`, `pub mod VectorsEnvKeys`, and exported `envkeys-pretty_tokens-returns-in-Number`.
- `beads_rattle/proofs/EnvKeys.antt`: new proof module (1 lemma: `envkeys-pretty_tokens-returns-in-Number`).
- `beads_rattle/proofs/Invariants.antt`: added `envkeys` loop invariants and updated `edge_misc` delete invariants.
- `shell/src/setup.rt`: added `is_startup_cache_enabled()` (used by `examining.rt`); kept join-21 (`22-setup`) `is_inherited_enabled()` (respecting `beads_path("config.yaml")`) and `is_set_up_otherwise_db()`.
- `shell/src/write.rt`: added `is_fast_open_disabled_env()` and wired lock check into `is_shut_to_a_read_at` when `beads.db` exists.
- `shell/src/examining.rt`: used `envkeys::stale_lock_threshold` in `check_orphaned_write_lock`; implemented `check_startup_cache` (replacing hardcoded `OK`); used `setup::is_startup_cache_enabled()` in `collect_for_explain` and `run_flat`; fixed `parse_simple_yaml` to emit open mapping frames only when `within == usize::MAX` (leaf-only).
- `shell/src/lib.rt`: attached `envkeys::show_json_with_inherited` on `Command::Show` (preserving `22-setup`'s `show_no_db`); added `pol.has_workflow_gates || pol.has_workflow_other` guard in `updating` (matching `closing`); wired `envkeys::update_inherited_suffix` on `updating` (text mode on transition into `in_progress`, replacing `22-setup`'s duplicate block).
- `shell/src/saidshow.rt`: attached `envkeys::show_json_with_inherited` on JSON/TOON `show` and `envkeys::show_text_prefixes` on text `show` (preserving `22-setup`'s `effective_no_db` / `show_no_db` / `show_no_db_text`).

## `dbafter envk_` Analysis (join-21)
- 82 write/mutating `envk_` cases checked: **71 equal**, **11 differ**:
  - **11 `create` cases** (`envk_scache_create_off`, `envk_parexp_create_*`, `envk_parexp_many_*`, `envk_sess_create_*`, `envk_inh_create_on`, `envk_compat_all_create_json`): missing `source_repo_path` in `list --json` after DB write — exact same pre-existing base `dbwrite` gap seen in 373 of 755 base `create_` cases (`dbafter create_` verified).
- All `update` (including `envk_sess_pol_two_s1`), `close`, `reopen`, `defer`, `undefer`, `config set`, and `config delete` writes match `br` 100% identically in `dbafter`.

## OPEN
None.

## Gate Results (rebased onto join-21)
- `cases`: `192 cases of the slice; 167 are answered by br` (`192 captured, each 3 times with equal results; 20225 in all`, exit 0)
- `spec`: `{"verdict": "ADMITTED", "status": 0, "modules": 32, "declarations": 2134, "not_admitted": 0, "left_to_the_build": [], "only_equations": 157, "stand_in_types": true, "seconds": 1.83, "project": null}` (exit 0)
- `build`: `BUILT AND PROVED: bazel build //... exit 0` (exit 0)
- `run`: `{"verdict": "PART", "passed": 189, "refused_as_agreed": 3, "failed": 0, "unclear": 0, "pending": 0, "cases": 192, "left_out": 20033, "stderr": false, ...}` (`189 of 192 cases match the original (stderr not compared), and 3 are refused as agreed in DISC-025. 20033 others weren't asked`, exit 0)
- `run-all`: `{"verdict": "PASS", "passed": 20078, "refused_as_agreed": 147, "failed": 0, "unclear": 0, "pending": 0, "cases": 20225, "left_out": 0, "stderr": false, ...}` (`20078 of 20225 cases match the original (stderr not compared), and 147 are refused as agreed ...`, exit 0)
- `dbafter envk_`: `{"cases": 82, "equal": 71, "differ": 11, "by_place": [["list --json", 11]]}` (exit 0)
- `random 1000 7`: `{"verdict": "PASS", "cases": 1000, "seed": 7, "statuses": {"7": 325, "1": 254, "0": 421}, "asked": {}, "differing": [], "refused": 8, "refused_cases": [17, 320, 381, 497, 631, 934, 935, 967], "stderr": false, ...}` (exit 0)
- `random 1000 42`: `{"verdict": "PASS", "cases": 1000, "seed": 42, "statuses": {"0": 465, "7": 310, "1": 225}, "asked": {}, "differing": [], "refused": 3, "refused_cases": [531, 616, 708], "stderr": false, ...}` (exit 0)
