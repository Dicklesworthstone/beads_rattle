# Discrepancies of slice 42-env-keys

No new discrepancy number is introduced:
- `envk_sess_pol_one_s1`, `envk_sess_pol_two_def`, and `envk_sess_pol_two_blank` (`.beads/policy.yaml` with `workflow.capacity.scopes.session` on `update`) are refused under existing **DISC-025** (`.beads/policy.yaml` rules).
- `envk_scache_list_on` (`BR_STARTUP_CACHE=1` on `list --json`) and `envk_sess_pol_coord` (`coordination status --json` with `policy.yaml`) are now answered identically to `br` on join-21.
- The 6 older **DISC-015** cases (`update_inherited`, `close_inherited`, `create_inherited`, `link_inherited`, `unlink_inherited`, `reopen_inherited`) are already answered by slice 22-setup (`slices/22-setup/answered.txt`); `slices/42-env-keys/answered.txt` is empty (0 overlaps).
