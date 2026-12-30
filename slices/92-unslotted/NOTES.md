# Slice 92-unslotted: notes

## What was wrong

The port took each value for the column at its place. Beside rows without the number's place the author of a comment became its issue, the text
its author, and `show` had no comments at all. A write would have exported the issue without them. Another session found it on real trackers: 9
of 94 have such rows. No golden could show it, for each database here had been made by `br` 0.7.6, which writes the usual kind.

`has_slot` of `shell/src/sqlwrite.rt` is the rule of `br`'s engine (`storage_cursor_payload_includes_rowid_alias` in `fsqlite-vdbe` 0.4.10), and
`store.rt` puts it before every reading of a table that has such a column.

## What is tested, and what isn't proved

- The 24 cases here, their error texts and warnings, against `br` 0.7.6. The kind `unslotted` of `legacy/databases/make.py` is a tracker of `br`
  whose rows were written anew under a table's text without its first column, which is then put back: that is how an older engine's rows look.
- The real trackers of the other session, where only the counts were looked at. Nothing of theirs is here.
- Nothing of it is proved. It is the shell's.

## What the cases can't show

- `unslotted_create` gives `create` an `--id`, which it doesn't have. So it is clap's 2, and shows nothing of the rows. `unslotted_create_new` is the case that was meant.
- `unslotted_merge` ends with 6, since there is no `beads.base.jsonl`, before the rows matter.
- A row that has the number's place with a wrong number in it. For that `br` says that the database is malformed (`audit log`, and writes that load the
  issue), where the port answers. That is a difference, and there is a bead for it.
