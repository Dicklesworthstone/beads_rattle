## S112. Rows that leave out their own number (slice 92-unslotted)

In the tables `comments` and `events` the first column is the row's number. SQLite keeps that beside the row, and the row itself has an empty value in
the column's place. Older versions of `br` wrote rows without that empty value, so that each value stands one place before its column. `br` 0.7.6
reads both kinds.

- **S112.1** A row has a place for its number if it has as many values as the table has columns, or if the value in that place is empty, or if there are
  fewer values than columns and the one in that place is the row's own number. Any other row is read with its number put there. So `comments
  list`, `show`, `search`, `audit log` and `audit summary` answer as beside a row of the usual kind.
  Cases: unslotted_comments, unslotted_comments_text, unslotted_show*, unslotted_audit_*, unslotted_list*, unslotted_count*, unslotted_search*

- **S112.2** A write keeps these rows, their numbers and their dates, and a new comment gets the number after the greatest. The export has the comments
  as ever, and `sync --status` finds nothing to do.
  Cases: unslotted_comments_add, unslotted_update, unslotted_close, unslotted_delete, unslotted_flush_force, unslotted_status, unslotted_rebuild,
  unslotted_merge, unslotted_create_new
