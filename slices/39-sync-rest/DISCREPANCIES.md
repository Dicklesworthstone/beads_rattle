# Discrepancies for slice 39-sync-rest

No new discrepancy numbers are opened by this slice.

- `DISC-021` (existing): `syncr_merge_both_tty_ok` — `br sync --merge` on an interactive TTY without `--json`/`-q` prints a rich Unicode panel (`╭─── Merge ───╮`); refused cleanly with exit 7 as agreed under `DISC-021`.
- All 6 target modes from `DISC-059` / `DISC-060` (`--import-only --skip-invalid-records`, `--reconcile-additive`, `--flush-only --force --manifest`, `--reconcile --dry-run --json` / `--reconcile --json`, `--witness` and `--migrate-source-repo-path` without `-q`, and 3-way `sync --merge` with both-sides-modified conflicts) are implemented in the port. Deterministic cases across all 6 modes are captured and matched in `cases.py`; cases whose `br` output varies across runs under `legacy/oracle.py` (unscrubbed tempdir paths, Unix `(st_dev, st_ino)` hashes, unnormalized `.manifest.json` lock hashes, or `br` 0.7.6's leaked `issues.jsonl.<PID>.tmp` file) are documented in `NOTES.md`.
