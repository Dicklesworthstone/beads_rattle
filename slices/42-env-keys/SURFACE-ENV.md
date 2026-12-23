# `br 0.7.6` Environment Variable & Config Key Surface Survey

Read-only audit of every environment variable and configuration key read by `br 0.7.6` in `br-src/src/`, cross-referenced against all **19,231** cases in `trees/33-query-text/cases.tsv` (base join-17 corpus; `@ENV=` markers in argv, flattened keys in any `config.yaml` in `@bundle`, `metadata.json` in `@bundle`, and rows in bundled SQLite `config` tables).

## Summary Counts

| Category | Total | With cases | No case (`0`) |
| --- | ---: | ---: | ---: |
| Environment variables (`env`, production reads) | **52** | **30** | **22** *(21 excluding `HOME` implicit `~/` bundles)* |
| Actively read config keys (`config`, `config.yaml` + DB `config` table) | **18** | **17** | **1** (`inherited_context.enabled`) |
| Tolerated startup compatibility keys (`config`, `is_startup_key`, no runtime getter) | **13** | **5** *(2 yaml, 3 env)* | **8** *(11 with no `config.yaml`)* |
| `.beads/metadata.json` keys (`config`) | **4** | **4** | **0** |
| **Combined total** | **87** | **56** | **31** |

Notes on counting:
- `cases.tsv` counts are **unique cases** per row. For config keys, the primary count is `config.yaml` (or DB `config` table for `saved_query:<name>`), with combined `yaml|db` and `yaml|db|BD_*` totals noted inline when higher.
- Only `BR_AGENT_NAME`, `BR_HARNESS`, and `BR_MODEL` are declared with clap `env = "..."` attributes and shown in subcommand `--help`; all other 49 env entries are invisible in `--help`.
- Test-only env vars (`#[cfg(test)]`) are excluded from the 52 production env entries and listed in a footnote at the end.

---

## 1. Environment Variables & Actively Read Config Keys

| name | kind | where read | effect | cases |
| --- | --- | --- | --- | --- |
| `BEADS_DIR` | env | `src/config/mod.rs:691,6862`; `src/cli/commands/init.rs:108` | Overrides `.beads` workspace discovery and `br init` target directory (when non-blank). | 11 |
| `BD_DB` | env | `src/config/mod.rs:679,683` (also `BD_*` -> `db` at `src/config/mod.rs:6081,6869`) | Highest-precedence env override for database file path (`BD_DB > BD_DATABASE > BEADS_DB`). | 4 |
| `BD_DATABASE` | env | `src/config/mod.rs:679,683` (also `BD_*` -> `database` at `src/config/mod.rs:6081,6869`) | Second-precedence env override for database file path (`BD_DB > BD_DATABASE > BEADS_DB`). | 2 |
| `BEADS_DB` | env | `src/config/mod.rs:679,683` | Third-precedence env override for database file path (read only by startup discovery, not injected into `ConfigLayer::from_env`). | 6 |
| `BEADS_JSONL` | env | `src/config/mod.rs:5974,6865`; `src/cli/commands/doctor.rs:12181` | Highest-precedence override for JSONL sync file path (above `metadata.json` and auto-discovery). | 2 |
| `BEADS_CACHE_DIR` | env | `src/util/mod.rs:39,48`; `src/config/mod.rs:6861` | Redirects transient files (`last-touched`, relative DB overrides) away from `.beads/`. | 4 |
| `BD_*` *(wildcard prefix)* | env | `src/config/mod.rs:6081-6087,6869`; `src/cli/commands/doctor_subsystems/selftest.rs:97-105` | Injects every `BD_<KEY>` into `ConfigLayer::from_env()` under lowercased `<key>`, `_`->`.`, and `_`->`-`, overriding YAML/DB config layers. | 45 *(15 distinct `BD_*` names)* |
| `BD_ACTOR` | env | `src/cli/commands/comments.rs:460,468`; `src/config/mod.rs:6081` (`BD_*` -> `actor`) | Highest-precedence comment-author env fallback (`comments add`, exact case) and `actor` config override (any `BD_*` case). | 15 exact *(17 incl. `BD_Actor`, `BD_actor`)* |
| `BEADS_ACTOR` | env | `src/cli/commands/comments.rs:460,468` | Second-precedence comment-author env fallback in `comments add` only (not read by `ConfigLayer::from_env`). | 4 |
| `BEADS_FLUSH_DEBOUNCE` | env | `src/config/mod.rs:6090,6863` | Inserts startup config key `flush-debounce` into `ConfigLayer::from_env()` (visible in `config list`/`get`; no runtime debounce timer reads it). | 1 |
| `BEADS_IDENTITY` | env | `src/config/mod.rs:6093,6864` | Inserts startup config key `identity` into `ConfigLayer::from_env()` (visible in `config list`/`get`; no runtime getter reads it). | 1 |
| `BEADS_REMOTE_SYNC_INTERVAL` | env | `src/config/mod.rs:6096,6866` | Inserts startup config key `remote-sync-interval` into `ConfigLayer::from_env()` (visible in `config list`/`get`; no runtime loop reads it). | 1 |
| `BEADS_AUTO_START_DAEMON` | env | `src/config/mod.rs:6099,6860` | Boolean parsed into inverted `no-daemon` startup config key in `ConfigLayer::from_env()` (visible in `config list`/`get`). | 1 |
| `BR_OUTPUT_FORMAT` | env | `src/cli/mod.rs:1674` | Sets default output format (`text`/`plain`/`json`/`csv`/`toon`); takes precedence over `TOON_DEFAULT_FORMAT`. | 431 |
| `TOON_DEFAULT_FORMAT` | env | `src/cli/mod.rs:1679` | Fallback default output format when `BR_OUTPUT_FORMAT` is unset or invalid. | 74 |
| `TOON_STATS` | env | `src/output/context.rs:1123,1196` | When set (any value, even empty), prints `[stats]` token-savings summary to stderr in TOON mode and disables streamed TOON list output. | **0 (no case)** |
| `NO_COLOR` | env | `src/main.rs:2077`; `src/output/context.rs:765`; `src/config/mod.rs:6993`; `src/logging.rs:29` | When non-empty, disables ANSI colors and forces plain text over Rich output (overrides TTY and `display.color: true`). | 27 |
| `TERM` | env | `src/main.rs:2078`; `src/output/context.rs:766`; `src/config/mod.rs:6994`; `src/logging.rs:30` | When `"dumb"` (ASCII case-insensitive in `output/context.rs`, exact `"dumb"` elsewhere), disables ANSI colors and Rich output. | 33 |
| `COLUMNS` | env | `src/format/text.rs:229`; `src/cli/commands/show.rs:1197` | Overrides terminal wrap width (positive int in `format/text.rs`, `>= 20` in `show.rs` compact layout). | **0 (no case)** |
| `BR_AGENT_NAME` | env | `src/cli/mod.rs:1162,1412,2675,2705,2914,2954`; `src/close_policy.rs:30,2363,2385` | Self-reported agent name for status-mutation event attribution, close metadata, and capacity occupancy *(shown in subcommand `--help`)*. | 24 |
| `BR_HARNESS` | env | `src/cli/mod.rs:1166,1416,2679,2709,2918,2958`; `src/close_policy.rs:32,2368,2385` | Self-reported harness identity for attribution and `harness` capacity scope *(shown in subcommand `--help`)*. | 17 |
| `BR_MODEL` | env | `src/cli/mod.rs:1170,1420,2683,2713,2922,2962`; `src/close_policy.rs:34,2373,2385` | Self-reported model identity for status-mutation event attribution and close metadata *(shown in subcommand `--help`)*. | 16 |
| `BR_SESSION` | env | `src/cli/commands/mod.rs:299` | Self-reported session identity recorded in `capacity_occupancy` and enforced by `session` capacity scope (env-only). | **0 (no case)** |
| `BR_INHERITED_CONTEXT` | env | `src/inheritance.rs:67` | Truthy value (non-empty and not `0`/`false`/`no`) enables inherited ancestor `agent_context` emission on `show`/`update`, overriding `config.yaml`. | 1 |
| `BR_HISTORY_MAX_BYTES` | env | `src/sync/history.rs:712` | Overrides `.beads/.br_history` total byte budget (default 1 GiB) during history pruning. | 2 |
| `BR_HISTORY_MIN_INTERVAL_SECS` | env | `src/config/mod.rs:5672` | Overrides `.beads/.br_history` snapshot throttle interval in seconds (default 5s; `0` disables throttling). | 1 |
| `BR_STARTUP_CACHE` | env | `src/config/mod.rs:6437,6710` | Boolean (`1`/`true`/`yes`/`y`/`on`) enabling the on-disk startup config/path cache. | 1 |
| `BR_STARTUP_CACHE_DIR` | env | `src/config/mod.rs:6438,6717` | Overrides directory for startup cache files (precedence above `XDG_CACHE_HOME` and `HOME`). | **0 (no case)** |
| `XDG_CACHE_HOME` | env | `src/config/mod.rs:6723` | Fallback parent directory (`$XDG_CACHE_HOME/beads/startup`) for startup cache when `BR_STARTUP_CACHE_DIR` is unset. | **0 (no case)** |
| `HOME` | env | `src/config/mod.rs:216,231,6268,6286,6729,6867,6889`; `src/cli/commands/config.rs:1514,1529` | Locates user config (`~/.config/beads/config.yaml`, `~/.config/bd/config.yaml`), legacy user config (`~/.beads/config.yaml`), and default startup cache dir (`~/.cache/beads/startup`). | **0 explicit `@HOME=` (no case)** *(49 `@bundle` cases populate `~/` implicitly)* |
| `USER` | env | `src/config/mod.rs:7121`; `src/cli/commands/comments.rs:460,468`; `src/cli/commands/show.rs:1307` | Fallback actor (`resolve_actor`), 3rd comment-author env fallback, and fallback owner display in `br show` text. | 29 |
| `LOGNAME` | env | `src/cli/commands/comments.rs:460,468` | 4th comment-author env fallback in `comments add` (after `BD_ACTOR`, `BEADS_ACTOR`, `USER`). | 4 |
| `USERNAME` | env | `src/cli/commands/comments.rs:460,468` | 5th comment-author env fallback in `comments add` (after `LOGNAME`). | 3 |
| `BR_DISABLE_READ_ONLY_FAST_OPEN` | env | `src/main.rs:23,2459` | Truthy (`1`/`true`/`yes`/`on`) disables read-only fast-open optimization for read commands (non-test builds). | **0 (no case)** |
| `BR_DISABLE_PARALLEL_JSONL_EXPORT` | env | `src/sync/mod.rs:11190` | When set and not `0`/`false`, disables parallel JSONL export preparation. | **0 (no case)** |
| `BR_DOCTOR_RUNS_DIR` | env | `src/cli/commands/doctor_subsystems/run_dir.rs:54,170,224`; `src/cli/commands/doctor_subsystems/surface.rs:619` | Overrides `.doctor/runs` root directory for `doctor` run artifacts, `doctor ls`, and `doctor undo`. | 2 |
| `BR_DOCTOR_STALE_LOCK_THRESHOLD_SECS` | env | `src/cli/commands/doctor.rs:11132` | Overrides staleness threshold (seconds) for `doctor`'s `.write.lock` check. | **0 (no case)** |
| `BR_MCP_READ_SNAPSHOT` | env | `src/mcp/mod.rs:29,299` | Truthy (`1`/`true`/`yes`/`on`) enables MCP read-snapshot caching (requires optional `mcp` Cargo feature). | **0 (no case)** |
| `FSQLITE_TRUSTED_UNIX_DATABASE` | env | `src/sync/mod.rs:3285`; `src/storage/sqlite.rs:17616` | Opts into shared-group Unix permissions (`0660`) for sibling JSONL exports and skips `0600` mode-healing on validated shared namespace sidecars. | 12 |
| `FSQLITE_TRUSTED_UNIX_GID` | env | `src/storage/sqlite.rs:17617` | Opts into trusted Unix group sidecar validation for fsqlite namespace sidecars. | 10 |
| `EDITOR` | env | `src/cli/commands/config.rs:594` | Preferred allowlisted editor command launched by `br config edit`. | **0 (no case)** |
| `VISUAL` | env | `src/cli/commands/config.rs:595` | Fallback allowlisted editor command launched by `br config edit` when `EDITOR` is unset. | **0 (no case)** |
| `RUST_LOG` | env | `src/logging.rs:64` (`EnvFilter::try_from_default_env`); `src/cli/commands/doctor.rs:9994` | Controls tracing log filter on stderr; `doctor`'s `rust_log` check warns when noisy (`info`/`debug`/`trace`). | **0 (no case)** |
| `PATH` | env | `src/cli/commands/stats.rs:1045`; `src/cli/commands/doctor.rs:7174` | Resolves `git` executable for `stats` activity checks and scans for duplicate `br` binaries in `doctor`'s `br_path_dupes` check. | **0 (no case)** |
| `GITHUB_TOKEN` | env | `src/cli/commands/upgrade.rs:309` | GitHub API bearer token for `br upgrade` release checks/downloads (checked before `GH_TOKEN`). | **0 (no case)** |
| `GH_TOKEN` | env | `src/cli/commands/upgrade.rs:310` | Fallback GitHub API bearer token for `br upgrade` when `GITHUB_TOKEN` is unset. | **0 (no case)** |
| `GIT_CONFIG_SYSTEM` | env | `src/cli/commands/vcs.rs:1799,1811` | Preserved across git env sanitization for effective-config probes in `vcs-status`/doctor git checks. | **0 (no case)** |
| `GIT_CONFIG_GLOBAL` | env | `src/cli/commands/vcs.rs:1799,1812` | Preserved across git env sanitization for effective-config probes in `vcs-status`/doctor git checks. | **0 (no case)** |
| `GIT_CONFIG_NOSYSTEM` | env | `src/cli/commands/vcs.rs:1799,1813` | Preserved across git env sanitization for effective-config probes in `vcs-status`/doctor git checks. | **0 (no case)** |
| `COMPLETE` | env | `src/main.rs:26` (`CompleteEnv::with_factory`); `src/cli/commands/completions.rs:68` | Activates `clap_complete` dynamic shell completion mode at process startup before normal CLI dispatch. | **0 (no case)** |
| `TZ` *(indirect)* | env | `src/util/time.rs:68,116` (`chrono::Local::now`) | Controls local timezone for zoneless dates and relative keywords (`today`, `yesterday`, `tomorrow`, `next-week`). | **0 (no case)** *(oracle pins `TZ=UTC`)* |
| `TMPDIR` *(indirect)* | env | `src/config/mod.rs:6735`; `src/storage/sqlite.rs:3118` (`std::env::temp_dir`) | Fallback directory for startup cache (when `BR_STARTUP_CACHE_DIR`/`XDG_CACHE_HOME`/`HOME` unset) and temporary in-memory/no-DB SQLite files. | **0 (no case)** |
| `issue_prefix` *(aliases: `issue-prefix`, `prefix`)* | config | `src/config/mod.rs:5727,5755,5780,5798,6919,6929,7167`; `src/cli/commands/where.rs:118`; `src/cli/commands/sync.rs:3605`; `src/sync/mod.rs:8827`; `src/mcp/mod.rs:1604` | Default prefix for newly created issue IDs and prefix validation/reporting (default `"br"`). | 10,177 yaml *(10,261 yaml\|db; 10,272 yaml\|db\|env)* |
| `min_hash_length` *(alias: `min-hash-length`)* | config | `src/config/mod.rs:6934,7174` | Shortest hash suffix length tried for newly generated issue IDs (default `3`). | 19 |
| `max_hash_length` *(alias: `max-hash-length`)* | config | `src/config/mod.rs:6935,7181` | Longest hash suffix length tried for newly generated issue IDs (default `8`). | 2 |
| `max_collision_prob` *(alias: `max-collision-prob`)* | config | `src/config/mod.rs:6937,7188` | Collision probability threshold above which a longer ID hash suffix is chosen (default `0.25`). | 2 |
| `default_priority` *(alias: `default-priority`)* | config | `src/config/mod.rs:6953,7195` | Default priority (`0`–`4` or `P0`–`P4`) for `br create` when `--priority` is omitted (default `2`). | 20 yaml *(30 yaml\|db; 31 yaml\|db\|env)* |
| `default_type` *(alias: `default-type`)* | config | `src/config/mod.rs:6963,7202` | Default issue type for `br create` when `--type` is omitted (default `task`). | 25 |
| `display.color` *(aliases: `display-color`, `display_color`)* | config | `src/config/mod.rs:6979-6982,7209` | Forces ANSI color on (`true`) or off (`false`) unless overridden by `NO_COLOR`/`TERM=dumb` (default auto-detect TTY). | 19 yaml *(24 yaml\|env)* |
| `sync.auto_flush` *(aliases: `sync.auto-flush`, `sync.auto.flush`; legacy inverted: `no-auto-flush`, `no_auto_flush`, `no.auto.flush`)* | config | `src/config/mod.rs:5633-5645,7216` | Controls automatic `issues.jsonl` export after successful mutations (default `true`). Canonical key takes precedence over legacy inverted key. | 1 yaml *(1 `sync.auto_flush`, 0 `no-auto-flush`; 3 yaml\|env)* |
| `sync.auto_import` *(aliases: `sync.auto-import`, `sync.auto.import`; legacy inverted: `no-auto-import`, `no_auto_import`, `no.auto.import`)* | config | `src/config/mod.rs:5702-5718,7230` | Controls automatic import of newer `issues.jsonl` before commands run (default `true`). Canonical key takes precedence over legacy inverted key. | 6 yaml *(1 `sync.auto_import`, 5 `no-auto-import`; 7 yaml\|env)* |
| `sync.history_enabled` *(aliases: `sync.history-enabled`, `sync.history.enabled`; legacy inverted: `no-history`, `no_history`, `no.history`)* | config | `src/config/mod.rs:5678-5693,7244` | Controls bounded `.beads/.br_history` snapshot creation on JSONL exports (default `true`). Canonical key takes precedence over legacy inverted key. | 1 yaml *(1 `sync.history_enabled`, 0 `no-history`; 2 yaml\|env)* |
| `no_db` *(aliases: `no-db`, `no.db`)* | config | `src/config/mod.rs:5618-5620,7258`; `src/cli/commands/doctor.rs:13364` | Enables JSONL-only mode without opening SQLite (default `false`). | 7 *(6 `no-db`, 1 `no_db`)* |
| `db` *(alias: `database`)* | config | `src/config/mod.rs:7486-7509,7265` | Overrides database file path (relative paths resolve from cache dir). | 4 yaml *(10 yaml\|env)* |
| `actor` | config | `src/config/mod.rs:7109-7114,7272` | Default actor recorded in audit events when `--actor` is omitted (precedence above `USER`). | 50 yaml *(47 `actor`, 3 `Actor`; 65 yaml\|env)* |
| `claim_exclusive` *(aliases: `claim-exclusive`, `claim.exclusive`)* | config | `src/config/mod.rs:7134-7137,7279`; `src/cli/commands/update.rs:722` | Intended to make `br update --claim` refuse re-claims even by the same actor. *(Quirk in 0.7.6: getter reads `layer.startup` via `get_startup_value`, while `is_startup_key` returns `false`, so YAML/env entries land in `layer.runtime` and the getter returns `false`.)* | 9 yaml *(6 `claim-exclusive`, 2 `claim.exclusive`, 1 `claim_exclusive`; 10 yaml\|env)* |
| `lock_timeout` *(alias: `lock-timeout`)* | config | `src/config/mod.rs:7512-7515,7286` | SQLite busy / write-lock timeout in milliseconds when `--lock-timeout` is omitted. | 1 |
| `external_projects.<name>` *(alias: `external-projects.<name>`)* | config | `src/config/mod.rs:7009-7034,7293` | Maps external project name `<name>` (case-preserved) to workspace/beads path for `external:<name>:<id>` dependencies. | 17 *(16 `external_projects.My-App`, 1 `external-projects.app.v1`)* |
| `inherited_context.enabled` | config | `src/inheritance.rs:64-102` | Direct `.beads/config.yaml` boolean read (not in `KNOWN_CONFIG_KEYS`, so `doctor config.unknown_keys` flags it!): enables inherited ancestor `agent_context` emission on `show`/`update` when `BR_INHERITED_CONTEXT` is unset. | **0 (no case)** *(6 cases have `inherited_context` as a YAML sequence, not `.enabled`)* |
| `saved_query:<name>` | config | `src/cli/commands/query.rs:17,321,383,402,462`; `src/cli/mod.rs:210,242` | SQLite `config` table rows storing JSON `SavedQuery` definitions for `query save`/`run`/`list`/`delete` and shell completions. | 106 db *(0 yaml)* |

---

## 2. Tolerated Startup Compatibility Keys (`is_startup_key`)

Recognized by `src/config/mod.rs:7355-7390` (routes writes in `br config set` to `config.yaml`, filters DB rows out of `ConfigLayer::from_db`, exposes entries in `br config list`/`get`, and suppresses `doctor`'s `config.unknown_keys` warning), but **no runtime getter acts on their values** in `br 0.7.6`:

| name | kind | where read | effect | cases |
| --- | --- | --- | --- | --- |
| `no-daemon` | config | `src/config/mod.rs:6099,6231,7372` | Classic-`bd` compatibility startup key; also populated from `BEADS_AUTO_START_DAEMON` and `--no-daemon`. | 2 yaml *(3 yaml\|env)* |
| `flush-debounce` | config | `src/config/mod.rs:6090,7381` | Classic-`bd` compatibility startup key; also populated from `BEADS_FLUSH_DEBOUNCE`. | 0 yaml *(1 via `BEADS_FLUSH_DEBOUNCE`)* |
| `identity` | config | `src/config/mod.rs:6093,6218,7380` | Classic-`bd` compatibility startup key; also populated from `BEADS_IDENTITY`. | 0 yaml *(1 via `BEADS_IDENTITY`)* |
| `remote-sync-interval` | config | `src/config/mod.rs:6096,7383` | Classic-`bd` compatibility startup key; also populated from `BEADS_REMOTE_SYNC_INTERVAL`. | 0 yaml *(1 via `BEADS_REMOTE_SYNC_INTERVAL`)* |
| `json` | config | `src/config/mod.rs:6221,7376` | Startup key populated by `--json` CLI override; YAML `json:` is accepted into startup layer without changing output format. | **0 (no case)** |
| `sync-branch` / `sync.branch` | config | `src/config/mod.rs:7386-7387` | Classic-`bd` compatibility startup key (tolerated, no runtime effect). | 2 yaml |
| `no-git-ops` | config | `src/config/mod.rs:7384` | Classic-`bd` compatibility startup key (tolerated, no runtime effect). | **0 (no case)** |
| `no-push` | config | `src/config/mod.rs:7385` | Classic-`bd` compatibility startup key (tolerated, no runtime effect). | **0 (no case)** |
| `hierarchy.max-depth` | config | `src/config/mod.rs:7389` | Classic-`bd` compatibility startup key (tolerated, no runtime effect). | **0 (no case)** |
| `git.*` | config | `src/config/mod.rs:7358` | Startup-key namespace prefix (tolerated, no runtime effect). | **0 (no case)** |
| `routing.*` | config | `src/config/mod.rs:7359` | Startup-key namespace prefix (tolerated, no runtime effect). | **0 (no case)** |
| `validation.*` | config | `src/config/mod.rs:7360` | Startup-key namespace prefix (tolerated, no runtime effect). | **0 (no case)** |
| `directory.*` | config | `src/config/mod.rs:7361` | Startup-key namespace prefix (tolerated, no runtime effect). | **0 (no case)** |

---

## 3. `.beads/metadata.json` Keys

Loaded by `Metadata::load` (`src/config/mod.rs:85-138`) alongside `config.yaml` during workspace startup:

| name | kind | where read | effect | cases |
| --- | --- | --- | --- | --- |
| `database` | config (`metadata.json`) | `src/config/mod.rs:89,129,418`; `src/cli/commands/doctor.rs:10501` | Database filename within `.beads/` (default `"beads.db"`); checked for drift by `doctor`. | 17 |
| `jsonl_export` | config (`metadata.json`) | `src/config/mod.rs:91,132`; `src/cli/commands/doctor.rs:10502` | JSONL export filename within `.beads/` (default `"issues.jsonl"`); checked for drift by `doctor`. | 19 |
| `backend` | config (`metadata.json`) | `src/config/mod.rs:93` | Optional backend label deserialized with workspace metadata. | 2 |
| `deletions_retention_days` | config (`metadata.json`) | `src/config/mod.rs:95`; `src/cli/commands/sync.rs:1474` | Retention window (days) for pruning `deletions.jsonl` during `br sync`. | 39 |

---

## 4. Notes & Edge Cases Verified During Audit

- **SQLite `config` table generic reads**: `br config list`/`get` (`src/cli/commands/config.rs:329`), `br info` (`src/cli/commands/info.rs:280`), `ConfigLayer::from_db` (`src/config/mod.rs:6115`), `br doctor` duplicate-key check (`src/cli/commands/doctor.rs:8799`), additive sync hash (`src/sync/mod.rs:6716`), and MCP `get_all_config` (`src/mcp/resources.rs:25`) iterate all rows in `config`. Beyond the runtime config keys above, only `saved_query:<name>` is read with key-specific semantics.
- **Secret-keyword scan on `config.yaml`**: `src/cli/commands/doctor.rs:7207` (`permissions.config_yaml_secrets`) scans world-readable `.beads/config.yaml` content for substrings `token`, `secret`, `password`, `api_key`, `private_key` (2 cases in `cases.tsv` set `api_key` in `config.yaml`).
- **Sanitized child-process env vars (not read to configure `br`)**: `src/cli/commands/vcs.rs:1767,1815` strips all `GIT_*`, `SSH_ASKPASS`, `SSH_ASKPASS_REQUIRE`, and `GCM_INTERACTIVE` when spawning `git` (restoring only `GIT_CONFIG_SYSTEM`/`GIT_CONFIG_GLOBAL`/`GIT_CONFIG_NOSYSTEM` for effective-config probes); `src/cli/commands/doctor_subsystems/selftest.rs:97-105` strips `BD_*`, `BEADS_*`, `BR_OUTPUT*`, `TOON_*` when spawning self-test subprocesses.
- **Other `.beads/` config files (not `config.yaml` / `config` table)**: `.beads/policy.yaml` (`src/close_policy.rs:27,2902`), `.beads/routes.jsonl` (`src/config/routing.rs:335,349`), and `.beads/redirect` (`src/config/mod.rs:6886`) are separate workspace config files.
- **Negative-test env vars in `cases.tsv` that `br 0.7.6` does NOT read**: `BEADS_NO_DB` (3 cases), `BEADS_ISSUE_PREFIX` (2 cases), `BR_ISSUE_PREFIX` (2 cases), `BR_X` (1 case). Similarly, `cases.tsv` contains misnested/ignored YAML keys (`auto_flush`: 3, `history_enabled`: 3, `allow_legacy_ids`: 2, `auto-start-daemon`: 2, `issue.prefix`: 6, `id.prefix`: 1, `defaults.priority`: 1, `inherited_context` sequence: 6).
- **Test-only env vars in `br-src/src/` (excluded from production count)**: `BR_TEST_507_CRASH_STAGE` and `BR_TEST_507_CRASH_DATABASE` (`src/franken_sync/wal_index.rs:1203,1221,2532`), `BR_TEST_ISOLATED_COMPACTION` (`src/config/mod.rs:10536-10537`), `BR_GROUP_JSONL_TEST_DATABASE` (`src/sync/mod.rs:19185`), `BR_PERMISSIONLESS_FS_DIR` (`src/storage/sqlite.rs:24348`), and `CHILD_ENV` (`src/franken_sync.rs:876`, `src/compaction_certificate_tests.rs:329`, `src/cli/commands/doctor.rs:25224`).
