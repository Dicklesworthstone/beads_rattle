# Slice 50-source-path (`srcpath_`): persisting machine-local `source_repo_path` in SQLite
# on `create`, `create --file`, `create --no-auto-flush`, and `update --source-repo-path`.

MD_TWO = "## First Task\n\nBody one.\n\n## Second Task\n\nBody two.\n"

# 1. Fresh-workspace auto-flushed `create` (no pre-existing beads.db)
case("srcpath_create_fresh_json", bundle(**{"issues.jsonl": ONE, "config.yaml": "issue_prefix: zz\n"}),
     ["@bundle", "create", "Fresh", "--json"])
case("srcpath_create_fresh_text", bundle(**{"issues.jsonl": ONE, "config.yaml": "issue_prefix: zz\n"}),
     ["@bundle", "create", "Fresh"])
case("srcpath_create_empty_ws", bundle(), ["@bundle", "create", "Lonely", "--json"])

# 2. Existing database: preserve pre-existing `source_repo_path` (`/w` on a-1 in `lived`), assign `<folder>` to new issue
case("srcpath_create_db_clean_json", stored("clean", ONE), ["@bundle", "create", "Beside Clean", "--json"])
case("srcpath_create_db_lived_preserve", stored("lived", None), ["@bundle", "create", "Beside Lived", "--json"])

# 3. Deferred (`--no-auto-flush`) `create` on fresh workspace and existing DB
case("srcpath_create_noflush_fresh_json", bundle(**{"issues.jsonl": ONE, "config.yaml": "issue_prefix: zz\n"}),
     ["@bundle", "create", "Deferred", "--no-auto-flush", "--json"])
case("srcpath_create_noflush_lived_json", stored("lived", None),
     ["@bundle", "create", "Deferred Lived", "--no-auto-flush", "--json"])

# 4. Modes that must NOT write `beads.db` / `source_repo_path` (`--no-db`, `no-db: true`, `--dry-run`, `q`)
case("srcpath_create_nodb_flag_json", bundle(**{"issues.jsonl": ONE, "config.yaml": "issue_prefix: zz\n"}),
     ["@bundle", "create", "NoDb", "--no-db", "--json"])
case("srcpath_create_nodb_cfg_json", bundle(**{"issues.jsonl": ONE, "config.yaml": "issue_prefix: zz\nno-db: true\n"}),
     ["@bundle", "create", "NoDbCfg", "--json"])
case("srcpath_create_dryrun_json", bundle(**{"issues.jsonl": ONE, "config.yaml": "issue_prefix: zz\n"}),
     ["@bundle", "create", "Dry", "--dry-run", "--json"])
case("srcpath_q_no_path_json", bundle(**{"issues.jsonl": ONE, "config.yaml": "issue_prefix: zz\n"}),
     ["@bundle", "q", "Quick Item", "--json"])

# 5. Multi-issue `create --file` (auto-flush and `--no-auto-flush`)
case("srcpath_create_file_multi_json",
     bundle(root={"tasks.md": MD_TWO}, **{"issues.jsonl": ONE, "config.yaml": "issue_prefix: zz\n"}),
     ["@bundle", "create", "--file", "tasks.md", "--json"])
case("srcpath_create_file_multi_text",
     bundle(root={"tasks.md": MD_TWO}, **{"issues.jsonl": ONE, "config.yaml": "issue_prefix: zz\n"}),
     ["@bundle", "create", "--file", "tasks.md"])
case("srcpath_create_file_noflush_json",
     bundle(root={"tasks.md": MD_TWO}, **{"issues.jsonl": ONE, "config.yaml": "issue_prefix: zz\n"}),
     ["@bundle", "create", "--file", "tasks.md", "--no-auto-flush", "--json"])

# 6. Workspace layout canonicalization (`_beads/`, redirect, `BEADS_DIR`, `@in=sub`, symlinked subdir)
case("srcpath_create_underscore_beads",
     bundle(root={"_beads/issues.jsonl": ONE, "_beads/config.yaml": "issue_prefix: zz\n"}),
     ["@bundle", "create", "Under", "--json"])
case("srcpath_create_redirect",
     bundle(root={"other/.beads/issues.jsonl": ONE, "other/.beads/config.yaml": "issue_prefix: zz\n"},
            **{"redirect": "../other/.beads\n"}),
     ["@bundle", "create", "Redir", "--json"])
case("srcpath_create_beads_dir_env",
     bundle(root={"alt/.beads/issues.jsonl": ONE, "alt/.beads/config.yaml": "issue_prefix: zz\n"}),
     ["@bundle", "@BEADS_DIR=alt/.beads", "create", "EnvDir", "--json"])
case("srcpath_create_in_subdir",
     bundle(root={"sub/.keep": ""}, **{"issues.jsonl": ONE, "config.yaml": "issue_prefix: zz\n"}),
     ["@bundle", "@in=sub", "create", "Sub", "--json"])
case("srcpath_create_symlink_cwd",
     bundle(root={"real/.beads/issues.jsonl": ONE, "real/.beads/config.yaml": "issue_prefix: zz\n", "lnk": "link:real"}),
     ["@bundle", "@in=lnk", "create", "Sym", "--json"])

# 7. `update --source-repo-path` (set, clear, deferred `--no-auto-flush`, and preservation on non-path updates)
case("srcpath_update_set_text", bundle(**{"issues.jsonl": ONE, "config.yaml": "issue_prefix: zz\n"}),
     ["@bundle", "update", "a-1", "--source-repo-path", "/custom/repo"])
case("srcpath_update_set_json", bundle(**{"issues.jsonl": ONE, "config.yaml": "issue_prefix: zz\n"}),
     ["@bundle", "update", "a-1", "--source-repo-path", "/custom/repo", "--json"])
case("srcpath_update_set_noflush", bundle(**{"issues.jsonl": ONE, "config.yaml": "issue_prefix: zz\n"}),
     ["@bundle", "update", "a-1", "--source-repo-path", "/custom/repo", "--no-auto-flush", "--json"])
case("srcpath_update_clear_lived", stored("lived", None),
     ["@bundle", "update", "a-1", "--source-repo-path", "", "--json"])
case("srcpath_update_set_other_lived", stored("lived", None),
     ["@bundle", "update", "a-2", "--source-repo-path", "/other/path", "--json"])
case("srcpath_update_noflush_preserves_lived", stored("lived", None),
     ["@bundle", "update", "a-1", "--title", "Renamed", "--no-auto-flush", "--json"])
