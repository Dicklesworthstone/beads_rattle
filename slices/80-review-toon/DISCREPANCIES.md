# Slice 80-review-toon Discrepancies

No new discrepancies (`DISC-180`, `DISC-280`, ...) were opened; every TOON and output-format difference discovered in this review was fixed in-tree.

## Existing Agreed Discrepancies Exercised

Join-45: none of the four is refused any more. Slice 79 took out the refusals of `where`'s panel (DISC-041) and of capacity on `update`
(DISC-025), and the port's answers to the four equal br's goldens (`setup/agreed-check.sh join-44`: PASS 4 of 4). Their rows went from
`differences.tsv`; what follows is what the slice found.

- `revtoon_tty_where_text`, `revtoon_tty_where_plain`, `revtoon_tty_where_csv` (`@tty` + `BR_OUTPUT_FORMAT=text|plain|csv` on `where`): now correctly enter `OutMode::Rich` (fixing `S38.2`), where `shell/src/setting.rt::run_where` refuses rich panel rendering under existing agreed discrepancy **DISC-041** (same as `setting_where_tty` and `ttyp_where`; `ver_text`, `info_thanks_text`, and `cfg_list_text` all render rich TTY panels and pass).
- `revtoon_wr_update_capwarn_toon` (`.beads/policy.yaml` with `workflow.capacity.statuses.in_progress.soft: 1` on `update`): refused under existing agreed discrepancy **DISC-025** (`.beads/policy.yaml` workflow capacity enforcement on `create`/`update`, matching `envk_sess_pol_*` in `slices/42-env-keys/differences.tsv`).
