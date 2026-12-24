# Discrepancies of slice 37-leftovers

## Remaining refusal: `db_ready_link` (`DISC-022`)

`db_ready_link` (`@bundle`, `["ready", "--json"]` on `DATABASE_LINK`, where `.beads/beads.db` is a symlink to `real.db`) is left refused under `DISC-022`.

### Line-by-line reason in `br`'s source and `legacy/oracle.py`

1. `br-src/src/storage/sqlite.rs:18056-18069` (`StableSchemaSource::open_optional`): before opening the SQLite database file, `br` calls `std::fs::symlink_metadata(path)` and returns `Err(BeadsError::SyncConflict { message: "Refusing schema preflight because the ... path is not a regular file" })` (exit 7) whenever `initial_metadata.file_type().is_symlink() || !initial_metadata.is_file()`.
2. `br-src/src/storage/sqlite.rs:18086-18098`: on Unix, `br` opens the file with `libc::O_NOFOLLOW | libc::O_CLOEXEC`, again rejecting any symlink with `BeadsError::SyncConflict` (exit 7).
3. `br-src/src/storage/sqlite.rs:18130-18145` (`StableSchemaSource::verify_path`): `br` re-verifies `path_metadata.file_type().is_symlink()` and rejects symlinks.
4. `legacy/oracle.py:62,330,397`: `WITHOUT_DATABASE = ("ready", "blocked")`; when capturing goldens for `br`, `oracle.py` computes `no_db = clock is not None and not (args and args[0] not in WITHOUT_DATABASE)`, so `oracle.py` injects `--no-db` when running `br` on `["ready", "--json"]` (`br --no-db ready --json`, which bypasses SQLite and exits 0), while invoking the port WITHOUT `--no-db` (`beads ready --json`).
5. Verified live against `br 0.7.6` (`left_db_ready_link_direct`: `["@bundle", "--json", "ready"]`, where `args[0] == "--json"` avoids `oracle.py`'s `WITHOUT_DATABASE` injection): real `br` exits 7, matching the port. When `--no-db` is actually passed (`left_db_ready_link_nodb`: `["@bundle", "ready", "--no-db", "--json"]`), both `br` and the port exit 0.

Making the port silently accept a symlinked `beads.db` without `--no-db` would diverge from real `br 0.7.6` on `br --json ready`, `br list --json`, and every direct `br ready --json` invocation outside `oracle.py`. Therefore `db_ready_link` remains under `DISC-022`.
