# S80: clap 4.6.7 wrong-use review across all 101 commands (slice 60-review-err-usage)

- **S80.1**: Pending option and positional arguments are scoped per command frame (`ArgMatcher`): invoking the `help` subcommand does not resolve a parent frame's pending argument, and entering a child subcommand resolves and validates the child frame completely before resolving the parent frame's pending argument.
  Cases: revuse_pend_*
- **S80.2**: `did_you_mean` similarity scores match `strsim::jaro` bit-for-bit in IEEE-754 `f64` arithmetic (emulated in `u128`), including tie-breaking when two options share the same rational Jaro value (`sync --exp` -> `--export-parallelism`, not `--help`) and the `> 0.7_f64` boundary (`(25, 10, 10, 3)` rounding to `0.6999999999999998`).
  Cases: revuse_jaro_*
- **S80.3**: When at least one required argument is genuinely missing after `is_missing_required_ok` conflict filtering, the missing-argument list prints every non-present argument in `self.required` (matching clap's `Usage::get_required_usage_from`), including dynamic `requires` entries that conflict with another present flag.
  Cases: revuse_sync_req_conf_plus_*
- **S80.4**: `UnneededAttachedValue` (`--bare-flag=val`) smart usage retains active `ArgGroup` IDs from already-committed arguments in the current frame (matching clap 4.6.7 `parser.rs:828` `.unwrap_or(true)`), formatting active implicit `clap_derive` struct/variant groups and `sync`'s `sync_action` group via `Command::format_group` (`<member1|member2|...>`) and suppressing their members from individual required options and positionals.
  Cases: revuse_list_att_then_att_flag, revuse_uav_*
- **S80.5**: Wrong-use coverage across all 101 commands of `docs/SURFACE.tsv` plus root and global options: option typos and alias suggestions, subcommand typos and `--` tips, subcommand-flag tips (`'sub --flag' exists`), invalid and empty enum/path/integer values, duplicate single-occurrence flags/options (including short clusters and aliases), conflicts, `requires`/`required_unless_present`, missing required arguments, extra positionals, and `help` subcommand errors.
  Cases: revuse_*
