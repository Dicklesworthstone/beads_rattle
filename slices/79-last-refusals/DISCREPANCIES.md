# Discrepancies for slice 79-last-refusals

No new discrepancy numbers are introduced (`DISC-179`/`DISC-279` unused).

- **Answered in full — `DISC-041` (all 7 remaining cases)**: `setting_where_tty`, `setting_info_tty`, `setting_cfg_set_tty`, `ttyp_where`, `ttyp_info`, `ttyp_cfg_set_new`, `ttyp_cfg_set_update` (`where`, `info`, and `config set` rich `@tty` panels, plus `info --projections` rich rendering).
- **Answered in full — `DISC-025` (all 3 remaining cases)**: `envk_sess_pol_one_s1`, `envk_sess_pol_two_def`, `envk_sess_pol_two_blank` (`update` under `.beads/policy.yaml` `workflow.capacity` and `BR_SESSION`, including repository/scoped limits, exemptions, soft warnings, and structured `WORKFLOW_CAPACITY_EXCEEDED` errors).
- **Remaining refusal (1 of 11) — `db_ready_link` (`DISC-022`)**:
  `db_ready_link` (`cases.py:1642`: `DATABASE_LINK`, `["@bundle", "ready", "--json"]`, where `.beads/beads.db` is a symbolic link `link:real.db`) remains refused under `DISC-022`:
  1. `br-src/src/storage/sqlite.rs:18056-18098` (`StableSchemaSource::open_optional`): `br 0.7.6` checks `std::fs::symlink_metadata(path)` and opens with `O_NOFOLLOW | O_CLOEXEC`, refusing any symlinked `beads.db` with `SyncConflict` (exit 7) whenever `--no-db` is not passed.
  2. `legacy/oracle.py:72,330,397`: `WITHOUT_DATABASE = ("ready", "blocked")` makes `oracle.py` compute `no_db = clock is not None and not (args and args[0] not in WITHOUT_DATABASE)` — injecting `--no-db` **only** when running `br` on `["ready", "--json"]` (so `br --no-db ready --json` bypasses SQLite and exits 0), while invoking the port without `--no-db` (`beads ready --json`).
  3. Verified live against `br 0.7.6` in `left_db_ready_link_direct` and `lastref_ready_link_direct_json` (`["@bundle", "--json", "ready"]`, where `args[0] == "--json"` avoids `oracle.py`'s `WITHOUT_DATABASE` injection): real `br 0.7.6` exits 7, matching the port; when `--no-db` is actually passed (`left_db_ready_link_nodb`, `lastref_ready_link_nodb_json`), both `br` and the port exit 0.
  Answering `db_ready_link` without modifying `legacy/oracle.py` (forbidden) would break `left_db_ready_link_direct` / `lastref_ready_link_direct_json` and diverge from real `br 0.7.6`.
