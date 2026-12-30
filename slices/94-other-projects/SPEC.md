## S114. Links to other projects (slice 94-other-projects)

An issue may wait for `external:PROJECT:CAPABILITY`. The setting `external_projects.PROJECT` names the folder of that project. This says when `br` asks
the tracker there, what it does in it, and which answers depend on it. S47.2 says how such a link is written, stored and shown.

- **S114.1** PROJECT provides CAPABILITY if a closed issue in the database of its tracker has the label `provides:CAPABILITY`, letter by letter. Such a target
  is met. A target that isn't is pending, and so is one whose project isn't named, isn't there, or has no database that can be read.
  Cases: extproj_ready_json, extproj_show_json, extproj_show_not_met, extproj_deps_not_met, extproj_place_none_*, extproj_place_nowhere_*,
  extproj_place_no_tracker_*, extproj_place_no_database_*, extproj_place_damaged_*, extproj_unnamed_*

- **S114.2** The name is that of the settings as it is written, but for white space around it: capitals, hyphens, dots and letters beyond ASCII count, and
  `my-app` isn't `my_app`. A name that YAML reads as a number names no project. The word before it may be `external_projects` or `external-projects`, in
  any case, with the names below it or behind a dot. The project's settings may stand in every file of settings. Where two names differ only
  in their letters' case, each has its own path.
  Cases: extproj_name_*, extproj_show_other_case, extproj_place_hyphen_*, extproj_place_capitals_*, extproj_place_dotted_*, extproj_place_capital_*,
  extproj_place_both_*, extproj_place_home_*

- **S114.3** The path, without the white space around it, starts at the folder that holds the tracker here. A blank one names nothing. The tracker is the
  folder itself if it is a `.beads` or `_beads`, else its `_beads`, else its `.beads`. The database is the one that `metadata.json` there names, whatever
  `config.yaml` there says, and also if nobody can read that one.
  Cases: extproj_place_parent_*, extproj_place_spaces_*, extproj_place_blank_*, extproj_place_tracker_*, extproj_place_under_*, extproj_place_itself_*,
  extproj_place_broken_*, extproj_place_prefix_*, extproj_place_policy_*

- **S114.4** Nobody is asked unless some link in the tracker here, a closed issue's too, is of the type `blocks`, `conditional-blocks` or `waits-for` and leads to
  another project. With `related` links alone all targets are pending. `show --no-db` asks all the same.
  Cases: extproj_related_*, extproj_show_no_db*

- **S114.5** A met target holds nobody up. So `ready`, `blocked` and `scheduler` answer as if the link didn't block (S4.1), with every filter, order and limit, and
  so does `ready_issues` of `stats` and `status`. `blocked_issues` there, and `ready` and `blocked` in the workspace of `coordination status`, count only
  what holds an issue up here (S16.8), whether a target is met or not: an issue that waits for a pending target alone is in neither count of `stats`,
  and is ready for `coordination status`.
  Cases: extproj_ready_*, extproj_blocked_*, extproj_scheduler_*, extproj_stats_*, extproj_status, extproj_coordination_*

- **S114.6** `show`, `dep list` and `dep tree` show a met target with the title `✓ PROJECT:CAPABILITY` and the status `closed`, where links of every type count. In the
  tree it is sorted by these (S26.5), so it can stand elsewhere than a pending one.
  Cases: extproj_show*, extproj_deps*, extproj_tree*

- **S114.7** `list`, `count`, `graph`, `epic status`, `lint` and `stale` ask nobody, and no write does. `close --suggest-next` is S110.9.
  Cases: extproj_list_*, extproj_count_*, extproj_graph_*, extproj_epic_*, extproj_lint_*, extproj_stale_json, extproj_stale_text, extproj_stale_quiet,
  extproj_write_*

- **S114.8** Before it asks, a command loads its merged configuration, and ends with 7 at an unusable prefix (S111.4). `blocked` does so wherever a link blocks,
  `ready`, `scheduler`, `stats` and `status` only once they have found an issue that could be ready if nothing held it up. `show`, `dep list` and `dep
  tree` load it anyway.
  Cases: extproj_prefix_*

- **S114.9** First each project that the settings name stores what others did to its file, unless the command or the settings here say that nothing is to be
  imported (`--no-auto-import`, `--allow-stale`, `--no-db`, `no-auto-import`, `no-db`). A tracker there with neither database nor file is left alone. Where there is no
  database it is made. Both write locks there are held for it, and `.write.lock` stays. What goes wrong is passed over without a word, and the
  database there is asked as it is: a file with a broken line, an unusable prefix, settings that can't be read, a refused policy, `no-db` there, a link
  on the way to the tracker, a path with `..`, a lock that isn't free in time. Only where there is no database yet, a refused policy doesn't keep `br`
  from making one with the file's issues. An empty database file is given its tables. Once the tracker there is open, stderr warns of the keys of
  its policy that `br` doesn't know.
  Cases: extproj_stale_ready, extproj_stale_deps, extproj_stale_stats, extproj_setting_*, extproj_no_db_setting_* show what isn't stored. NOTES.md says how the
  storing itself was compared.
