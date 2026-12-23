# S53 (and S34.9 update): `query run` non-ASCII case folding (DISC-114 part), other options, and two-error inputs.

# Deterministic patch against stored clean/beads.db:
# Clears issues/events/jsonl_content_hash (so auto-import loads issues.jsonl) and adds 14 saved_query:* rows:
#   all, plain, café (status=CAFÉ, type_=CAFÉ), s_idot (status=İTEM), s_kelvin (status=BLOCKED),
#   s_sigma (status=ΟΣ), s_desc (all, desc_contains=İ), s_notes (all, notes_contains=ΟΣ),
#   s_type (all, type_=TASK), s_title (all, title_contains=CAFÉ), s_longs (all, desc_contains=ſ),
#   s_bad_st (status=UNKNOWN_É), s_bad_sort (status=UNKNOWN_É, sort=bogus), bad_json ({not json).
_QTEXT_PATCH = "27=02|95=02|4100=001000000000|8018=0000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000a000000001000000000|12281=000000000000000a000000001000000000|16376=00000000000000000a000000001000000000|20475=00000000000a000000001000000000|24568=0000000000000000|28676=001000000000|32739=00000000000000000000000000000000000000000000000000000000000a000000001000000000|36835=00000000000000000000000000000000000000000000000000000000000a000000001000000000|40891=000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000|65540=001000000000|69596=0000000000000000000000000000000000000000000000000000000000000000000000000a000000001000000000|73692=0000000000000000000000000000000000000000000000000000000000000000000000000a000000001000000000|77793=00000000000000000000000000000000000000000000000000000000000000|163844=0f0987000fed0f890f2c0ea70e350dbb0d480cc70c400bc10b390ab50a3a09a90987|166279=200f03351f73617665645f71756572793a6261645f6a736f6e7b6e6f74206a736f6e810e0e0439817573617665645f71756572793a735f6261645f736f72747b226e616d65223a2022735f6261645f736f7274222c2022637265617465645f6174223a2022323032362d30312d30325430333a30343a30355a222c202266696c74657273223a207b22737461747573223a205b22554e4b4e4f574e5fc389225d2c2022736f7274223a2022626f677573227d7d790d0435814f73617665645f71756572793a735f6261645f73747b226e616d65223a2022735f6261645f7374222c2022637265617465645f6174223a2022323032362d30312d30325430333a30343a30355a222c202266696c74657273223a207b22737461747573223a205b22554e4b4e4f574e5fc389225d7d7d81010c0433816173617665645f71756572793a735f6c6f6e67737b226e616d65223a2022735f6c6f6e6773222c2022637265617465645f6174223a2022323032362d30312d30325430333a30343a30355a222c202266696c74657273223a207b22616c6c223a20747275652c2022646573635f636f6e7461696e73223a2022c5bf227d7d81050b0433816973617665645f71756572793a735f7469746c657b226e616d65223a2022735f7469746c65222c2022637265617465645f6174223a2022323032362d30312d30325430333a30343a30355a222c202266696c74657273223a207b22616c6c223a20747275652c20227469746c655f636f6e7461696e73223a2022434146c389227d7d7d0a0431815b73617665645f71756572793a735f747970657b226e616d65223a2022735f74797065222c2022637265617465645f6174223a2022323032362d30312d30325430333a30343a30355a222c202266696c74657273223a207b22616c6c223a20747275652c2022747970655f223a205b22544153e284aa225d7d7d8104090433816773617665645f71756572793a735f6e6f7465737b226e616d65223a2022735f6e6f746573222c2022637265617465645f6174223a2022323032362d30312d30325430333a30343a30355a222c202266696c74657273223a207b22616c6c223a20747275652c20226e6f7465735f636f6e7461696e73223a2022ce9fcea3227d7d7f080431815f73617665645f71756572793a735f646573637b226e616d65223a2022735f64657363222c2022637265617465645f6174223a2022323032362d30312d30325430333a30343a30355a222c202266696c74657273223a207b22616c6c223a20747275652c2022646573635f636f6e7461696e73223a2022c4b0227d7d71070433814173617665645f71756572793a735f7369676d617b226e616d65223a2022735f7369676d61222c2022637265617465645f6174223a2022323032362d30312d30325430333a30343a30355a222c202266696c74657273223a207b22737461747573223a205b22ce9fcea3225d7d7d78060435814d73617665645f71756572793a735f6b656c76696e7b226e616d65223a2022735f6b656c76696e222c2022637265617465645f6174223a2022323032362d30312d30325430333a30343a30355a222c202266696c74657273223a207b22737461747573223a205b22424c4f43e284aa4544225d7d7d70050431814173617665645f71756572793a735f69646f747b226e616d65223a2022735f69646f74222c2022637265617465645f6174223a2022323032362d30312d30325430333a30343a30355a222c202266696c74657273223a207b22737461747573223a205b22c4b054454d225d7d7d810204042f816773617665645f71756572793a636166c3a97b226e616d65223a2022636166c3a9222c2022637265617465645f6174223a2022323032362d30312d30325430333a30343a30355a222c202266696c74657273223a207b22737461747573223a205b22434146c389225d2c2022747970655f223a205b22434146c389225d7d7d5b03042f811973617665645f71756572793a706c61696e7b226e616d65223a2022706c61696e222c2022637265617465645f6174223a2022323032362d30312d30325430333a30343a30355a222c202266696c74657273223a207b7d7d6202042b812b73617665645f71756572793a616c6c7b226e616d65223a2022616c6c222c2022637265617465645f6174223a2022323032362d30312d30325430333a30343a30355a222c202266696c74657273223a207b22616c6c223a20747275657d7d|167940=0f0ea5000ff00fdc0ea50fb00fc60ebe0ed90f510f990f800ef20f390f680f0a0f22|171685=1803350173617665645f71756572793a6261645f6a736f6e0f1a03390173617665645f71756572793a735f6261645f736f72740e1803350173617665645f71756572793a735f6261645f73740d1703330173617665645f71756572793a735f6c6f6e67730c1703330173617665645f71756572793a735f7469746c650b1603310173617665645f71756572793a735f747970650a1703330173617665645f71756572793a735f6e6f746573091603310173617665645f71756572793a735f64657363081703330173617665645f71756572793a735f7369676d61071803350173617665645f71756572793a735f6b656c76696e061603310173617665645f71756572793a735f69646f740515032f0173617665645f71756572793a636166c3a90415032f0173617665645f71756572793a706c61696e0313032b0173617665645f71756572793a616c6c02|172033=0f7b000b0d38000fe80fd30f480f370f220ef40e7b0dd80d780d590d38|175995=00000058000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000|176129=0fd2000b0ef5000fe90fbb0fab0f960f780f690f4d0f380f230f130ef5|180178=0000001700000000000000000000000000000000000000"

_QTEXT_DB = DATABASES["clean"]["beads.db"] + "|" + _QTEXT_PATCH
_QTEXT_NO_WS = json.dumps({".beads": "not-a-dir"})

_QTEXT_CORPUS = jsonl(
    issue("a-1", title="caf\u00e9", status="CAF\u00c9", issue_type="CAF\u00c9", priority=1, assignee="\u00c9va",
          owner="carol", labels=["fe", "urgent"], description="Has i\u0307 dot and \u00e9",
          notes="Greek \u03bf\u03c2 end", due_at="2026-01-01T00:00:00Z",
          created_at="2026-01-01T00:00:00Z", updated_at="2026-01-05T00:00:00Z",
          dependencies=[dep("a-1", "a-1.1")]),
    issue("a-1.1", title="=Formula child", status="closed", issue_type="task", priority=2, labels=["fe"],
          description="Child \u00e9 closed", closed_at="2026-01-05T00:00:00+02:00",
          created_at="2026-01-02T00:00:00+02:00", updated_at="2026-01-05T00:00:00+02:00"),
    issue("a-1.10", title="Child \"10\"\x07bell", status="open", issue_type="task", priority=2,
          description="Child 10 \u00e9 overdue", due_at="2026-01-02T00:00:00Z",
          created_at="2026-01-02T00:00:01.25Z", updated_at="2026-01-02T00:00:01.25Z"),
    issue("a-2", title="\u00c9 upper", status="\u0130tem", issue_type="\u0130tem", priority=2, assignee="",
          description="Has \u0130 capital and plain s", notes="Greek \u03bf\u03c3 mid and \u03bc mu",
          created_at="2026-01-02T03:04:05Z", updated_at="2026-01-02T03:04:05Z"),
    issue("a-3", title="k title", status="blocked", issue_type="task", priority=0,
          description="Has k and \u017f long s", notes="Has \u212a kelvin and \u00b5 micro",
          created_at="2026-01-02T03:04:05Z", updated_at="2026-01-02T03:04:05Z"),
    issue("a-4", title="z title", status="\u023abc", issue_type="\u2c62ab", priority=3,
          description="Has \u2c65 and \u026b and \u00df", notes="Has \u03a3\u0391 start",
          created_at="2026-01-02T03:04:05Z", updated_at="2026-01-02T03:04:05Z"),
    issue("a-5", title="B title", status="\u039f\u03a3", issue_type="\u03a3\u0391", priority=2,
          description="Has \ua7cf and \U00016ebb", notes="Has \u1e9e sharp",
          created_at="2026-01-02T03:04:05Z", updated_at="2026-01-02T03:04:05Z"),
    issue("a-6", title="a title", status="s", issue_type="s", priority=2,
          description="Has plain i only", notes="Has \u017f long s",
          created_at="2026-01-02T03:04:05Z", updated_at="2026-01-02T03:04:05Z"),
    issue("a-7", title="Def", status="deferred", issue_type="\u017f", priority=1,
          defer_until="2027-01-01T00:00:00Z", due_at="2026-01-03T00:00:00Z",
          description="Has \u00e9 deferred", notes="Has \u039f\u03a3",
          created_at="2026-01-02T03:04:05Z", updated_at="2026-01-02T03:04:05Z"),
    issue("a-8", title="Mu", status="\u00b5", issue_type="\u03bc", priority=4,
          description="Has \u023a and \u2c62", notes="Has \ua7ce",
          created_at="2026-01-02T03:04:05Z", updated_at="2026-01-02T03:04:05Z"),
    issue("a-9", title="Sharp", status="\u00df", issue_type="\u00df", priority=2,
          description="Only plain", notes="Only plain",
          created_at="2026-01-02T03:04:05Z", updated_at="2026-01-02T03:04:05Z"),
    issue("a-10", title="U17 bmp", status="\ua7ce", issue_type="\ua7ce", priority=2,
          description="u17 bmp", notes="u17 bmp",
          created_at="2026-01-02T03:04:05Z", updated_at="2026-01-02T03:04:05Z"),
    issue("a-11", title="Template only", status="\u023eest", is_template=True,
          created_at="2026-01-02T03:04:05Z", updated_at="2026-01-02T03:04:05Z"),
    issue("a-12", title="Shrink status", status="\u2c62ab", issue_type="\u023abc", priority=3,
          description="shrink", notes="shrink",
          created_at="2026-01-02T03:04:05Z", updated_at="2026-01-02T03:04:05Z"),
    issue("a-13", title="Tombstone", status="tombstone", deleted_at="2026-01-05T00:00:00Z",
          description="Tomb \u00e9", created_at="2026-01-04T00:00:00Z", updated_at="2026-01-05T00:00:00Z"),
    issue("a-14", title="U17 supp", status="\U00016ea0", issue_type="\U00016ea0", priority=2,
          description="u17 supp", notes="u17 supp",
          created_at="2026-01-02T03:04:05Z", updated_at="2026-01-02T03:04:05Z"),
)

_QTEXT_ONE = jsonl(
    issue("a-1", title="caf\u00e9", status="CAF\u00c9", issue_type="CAF\u00c9",
          description="Has \u0130", notes="Has \u039f\u03a3"),
)

QTEXT_RUN = bundle(**{"issues.jsonl": _QTEXT_CORPUS, "beads.db": _QTEXT_DB})
QTEXT_EMPTY = bundle(**{"issues.jsonl": "", "beads.db": _QTEXT_DB})
QTEXT_ONE = bundle(**{"issues.jsonl": _QTEXT_ONE, "beads.db": _QTEXT_DB})
QTEXT_BAD_JSONL = bundle(**{"issues.jsonl": "{\n", "beads.db": _QTEXT_DB})

# ---- S53.1: `--status` Unicode 17.0 `uni_lower` folding and validation in `query run`
for _name, _args in (
    ("st_cafe_json", ["query", "run", "all", "-s", "CAF\u00c9", "--json"]),
    ("st_cafe_text", ["query", "run", "all", "-s", "CAF\u00c9"]),
    ("st_cafe_long", ["query", "run", "all", "-s", "CAF\u00c9", "--long"]),
    ("st_cafe_pretty", ["query", "run", "all", "-s", "CAF\u00c9", "--pretty"]),
    ("st_cafe_csv", ["query", "run", "all", "-s", "CAF\u00c9", "--format", "csv"]),
    ("st_cafe_toon", ["query", "run", "all", "-s", "CAF\u00c9", "--format", "toon"]),
    ("st_cafe_toon_stats", ["query", "run", "all", "-s", "CAF\u00c9", "--format", "toon", "--stats"]),
    ("st_cafe_toon_fields", ["query", "run", "all", "-s", "CAF\u00c9", "--format", "toon", "--fields", "id,status"]),
    ("st_idot_grow_up", ["query", "run", "all", "-s", "\u0130TEM", "--json"]),
    ("st_idot_grow_lo", ["query", "run", "all", "-s", "i\u0307tem", "--json"]),
    ("st_idot_plain_err", ["query", "run", "all", "-s", "ITEM", "--json"]),
    ("st_astroke_grow", ["query", "run", "all", "-s", "\u023aBC", "--json"]),
    ("st_kelvin_shrink_builtin", ["query", "run", "all", "-s", "BLOC\u212aED", "--json"]),
    ("st_ltilde_shrink", ["query", "run", "all", "-s", "\u2c62AB", "--json"]),
    ("st_sigma_final", ["query", "run", "all", "-s", "\u039f\u03a3", "--json"]),
    ("st_sigma_mid_err", ["query", "run", "all", "-s", "\u03bf\u03c3", "--json"]),
    ("st_longs_no_fold_err", ["query", "run", "all", "-s", "\u017f", "--json"]),
    ("st_micro_exact", ["query", "run", "all", "-s", "\u00b5", "--json"]),
    ("st_mu_no_fold_err", ["query", "run", "all", "-s", "\u03bc", "--json"]),
    ("st_sharp_s", ["query", "run", "all", "-s", "\u1e9e", "--json"]),
    ("st_sharp_ss_err", ["query", "run", "all", "-s", "ss", "--json"]),
    ("st_u17_bmp", ["query", "run", "all", "-s", "\ua7ce", "--json"]),
    ("st_u17_supp", ["query", "run", "all", "-s", "\U00016ea0", "--json"]),
    ("st_all_nbsp", ["query", "run", "plain", "-s", " \u00a0ALL\t ", "--json"]),
    ("st_all_nbsp_client", ["query", "run", "plain", "-s", " \u00a0ALL\t ", "--desc-contains", "\u00e9", "--json"]),
    ("st_def_nbsp_err", ["query", "run", "plain", "-s", "\u00a0deferred\u00a0", "--json"]),
    ("st_empty_err", ["query", "run", "all", "-s", "", "--json"]),
    ("st_saved_idot", ["query", "run", "s_idot", "--json"]),
    ("st_saved_kelvin", ["query", "run", "s_kelvin", "--json"]),
    ("st_saved_sigma", ["query", "run", "s_sigma", "--json"]),
    ("st_saved_override_ok", ["query", "run", "s_bad_st", "-s", "CAF\u00c9", "--json"]),
    ("st_closed_and_nonascii", ["query", "run", "plain", "-s", "CAF\u00c9", "-s", "CLOSED", "--json"]),
    ("st_tombstone_and_nonascii", ["query", "run", "plain", "-s", "CAF\u00c9", "-s", "TOMBSTONE", "--json"]),
    ("st_template_validates_empty", ["query", "run", "all", "-s", "\u023eEST", "--json"]),
):
    case(f"qtext_{_name}", QTEXT_RUN, ["@bundle", *_args])

case("qtext_st_empty_tracker_builtin", QTEXT_EMPTY, ["@bundle", "query", "run", "all", "-s", "BLOC\u212aED", "--json"])
case("qtext_st_empty_tracker_custom_err", QTEXT_EMPTY, ["@bundle", "query", "run", "all", "-s", "CAF\u00c9", "--json"])
case("qtext_st_one_tracker", QTEXT_ONE, ["@bundle", "query", "run", "all", "-s", "CAF\u00c9", "--json"])

# ---- S53.2: `--type` Unicode 17.0 `uni_lower` folding in `query run`
for _name, _args in (
    ("tp_cafe_json", ["query", "run", "all", "-t", "CAF\u00c9", "--json"]),
    ("tp_cafe_text", ["query", "run", "all", "-t", "CAF\u00c9"]),
    ("tp_idot_grow", ["query", "run", "all", "-t", "\u0130TEM", "--json"]),
    ("tp_kelvin_shrink_task", ["query", "run", "all", "-t", "TAS\u212a", "--json"]),
    ("tp_ltilde_shrink", ["query", "run", "all", "-t", "\u2c62AB", "--json"]),
    ("tp_astroke_grow", ["query", "run", "all", "-t", "\u023aBC", "--json"]),
    ("tp_sigma_init", ["query", "run", "all", "-t", "\u03a3\u0391", "--json"]),
    ("tp_longs_no_fold", ["query", "run", "all", "-t", "\u017f", "--json"]),
    ("tp_micro_no_fold", ["query", "run", "all", "-t", "\u00b5", "--json"]),
    ("tp_sharp_s", ["query", "run", "all", "-t", "\u1e9e", "--json"]),
    ("tp_u17_bmp", ["query", "run", "all", "-t", "\ua7ce", "--json"]),
    ("tp_u17_supp", ["query", "run", "all", "-t", "\U00016ea0", "--json"]),
    ("tp_unknown_empty", ["query", "run", "all", "-t", "\u2c66est", "--json"]),
    ("tp_saved_kelvin", ["query", "run", "s_type", "--json"]),
):
    case(f"qtext_{_name}", QTEXT_RUN, ["@bundle", *_args])

case("qtext_tp_empty_tracker", QTEXT_EMPTY, ["@bundle", "query", "run", "all", "-t", "CAF\u00c9", "--json"])

# ---- S53.3: `--desc-contains` and `--notes-contains` Unicode 17.0 `uni_lower` folding in `query run`
for _name, _args in (
    ("desc_cafe_json", ["query", "run", "all", "--desc-contains", "\u00c9", "--json"]),
    ("desc_cafe_text", ["query", "run", "all", "--desc-contains", "\u00c9"]),
    ("desc_cafe_csv", ["query", "run", "all", "--desc-contains", "\u00c9", "--format", "csv"]),
    ("desc_cafe_toon", ["query", "run", "all", "--desc-contains", "\u00c9", "--format", "toon"]),
    ("desc_idot", ["query", "run", "all", "--desc-contains", "\u0130", "--json"]),
    ("desc_i_in_idot", ["query", "run", "all", "--desc-contains", "i", "--json"]),
    ("desc_kelvin", ["query", "run", "all", "--desc-contains", "\u212a", "--json"]),
    ("desc_longs_no_fold", ["query", "run", "all", "--desc-contains", "\u017f", "--json"]),
    ("desc_astroke_grow", ["query", "run", "all", "--desc-contains", "\u023a", "--json"]),
    ("desc_ltilde_shrink", ["query", "run", "all", "--desc-contains", "\u2c62", "--json"]),
    ("desc_sharp_s", ["query", "run", "all", "--desc-contains", "\u1e9e", "--json"]),
    ("desc_u17_bmp", ["query", "run", "all", "--desc-contains", "\ua7ce", "--json"]),
    ("desc_u17_supp", ["query", "run", "all", "--desc-contains", "\U00016ea0", "--json"]),
    ("desc_saved_idot", ["query", "run", "s_desc", "--json"]),
    ("desc_saved_longs", ["query", "run", "s_longs", "--json"]),
    ("desc_empty_needle", ["query", "run", "all", "--desc-contains", "", "--json", "--fields", "id"]),
    ("notes_sigma_final", ["query", "run", "all", "--notes-contains", "\u039f\u03a3", "--json"]),
    ("notes_sigma_alone", ["query", "run", "all", "--notes-contains", "\u03a3", "--json"]),
    ("notes_micro_no_fold", ["query", "run", "all", "--notes-contains", "\u00b5", "--json"]),
    ("notes_kelvin_from_k", ["query", "run", "all", "--notes-contains", "k", "--json"]),
    ("notes_sharp_s", ["query", "run", "all", "--notes-contains", "\u00df", "--json"]),
    ("notes_u17_bmp", ["query", "run", "all", "--notes-contains", "\ua7cf", "--json"]),
    ("notes_saved_sigma", ["query", "run", "s_notes", "--json"]),
    ("desc_tree_dotted", ["query", "run", "all", "--desc-contains", "\u00e9", "--tree"]),
    ("desc_overdue_clock", ["@clock=1790000000", "query", "run", "plain", "--desc-contains", "\u00e9", "--overdue", "--json"]),
    ("desc_quiet_text", ["query", "run", "all", "--desc-contains", "\u00e9", "-q"]),
    ("desc_quiet_json", ["query", "run", "all", "--desc-contains", "\u00e9", "-q", "--json"]),
):
    case(f"qtext_{_name}", QTEXT_RUN, ["@bundle", *_args])

case("qtext_desc_empty_tracker", QTEXT_EMPTY, ["@bundle", "query", "run", "all", "--desc-contains", "\u00e9", "--json"])
case("qtext_notes_empty_tracker", QTEXT_EMPTY, ["@bundle", "query", "run", "all", "--notes-contains", "\u00e9", "--json"])

# ---- S53.4: Other `query run` options with non-ASCII / Unicode whitespace and `--assignee ""`
for _name, _args in (
    ("title_ascii_only_cafe", ["query", "run", "all", "--title-contains", "CAF\u00c9", "--json"]),
    ("title_ascii_only_kelvin", ["query", "run", "all", "--title-contains", "\u212a", "--json"]),
    ("title_exact_nonascii", ["query", "run", "all", "--title-contains", "caf\u00e9", "--json"]),
    ("title_saved_cafe", ["query", "run", "s_title", "--json"]),
    ("sort_title_noclient", ["query", "run", "all", "--sort", "title", "--json", "--fields", "id,title"]),
    ("sort_title_client", ["query", "run", "all", "--sort", "title", "--desc-contains", "", "--json", "--fields", "id,title"]),
    ("sort_title_client_rev", ["query", "run", "all", "--sort", "title", "-r", "--desc-contains", "", "--json", "--fields", "id,title"]),
    ("name_nonascii_trim", ["query", "run", "\u00a0caf\u00e9\u3000", "--json", "--fields", "id"]),
    ("assignee_empty_only", ["query", "run", "all", "--assignee", "", "--json", "--fields", "id,assignee"]),
    ("assignee_nonascii_exact", ["query", "run", "all", "--assignee", "\u00c9va", "--json", "--fields", "id"]),
    ("assignee_nonascii_case_miss", ["query", "run", "all", "--assignee", "\u00e9va", "--json", "--fields", "id"]),
    ("label_nonascii_miss", ["query", "run", "all", "-l", "\u00c9tiq", "--json", "--fields", "id"]),
    ("prio_nbsp", ["query", "run", "all", "-p", "\u00a0P1\u00a0", "--json", "--fields", "id"]),
    ("fields_nbsp_json", ["query", "run", "all", "--json", "--fields", "\u00a0id\u00a0, title"]),
    ("fields_nbsp_csv", ["query", "run", "all", "--format", "csv", "--fields", "\u00a0id\u00a0, title"]),
    ("fields_nonascii_text_ok", ["query", "run", "all", "--format", "text", "--fields", "id,\u00e9"]),
    ("fields_nonascii_csv_skip", ["query", "run", "all", "--format", "csv", "--fields", "id,\u00e9"]),
    ("fields_nonascii_json_err", ["query", "run", "all", "--json", "--fields", "id,\u00e9"]),
    ("limit_offset_nonascii", ["query", "run", "all", "--desc-contains", "i", "--limit", "2", "--offset", "1", "--json", "--fields", "id"]),
):
    case(f"qtext_{_name}", QTEXT_RUN, ["@bundle", *_args])

# ---- S53.5: Two errors in one input & error precedence with non-ASCII options
for _name, _args in (
    ("err2_bad_st_and_all_ok", ["query", "run", "all", "-s", "unknown_\u00e9", "-s", "all", "--json", "--fields", "id"]),
    ("err2_bad_st_and_sort", ["query", "run", "s_bad_sort", "--json"]),
    ("err2_bad_st_and_prio", ["query", "run", "all", "-s", "unknown_\u00e9", "-p", "9", "--json"]),
    ("err2_bad_st_and_fields", ["query", "run", "all", "-s", "unknown_\u00e9", "--fields", "bogus", "--json"]),
    ("err2_bad_st_and_pmin", ["query", "run", "all", "-s", "unknown_\u00e9", "--priority-min", "9", "--json"]),
    ("err2_bad_st_quiet", ["query", "run", "all", "-s", "unknown_\u00e9", "-q", "--json"]),
    ("err2_valid_st_bad_sort", ["query", "run", "all", "-s", "CAF\u00c9", "--sort", "bogus", "--json"]),
    ("err2_valid_st_bad_fields", ["query", "run", "all", "-s", "CAF\u00c9", "--fields", "bogus", "--json"]),
    ("err2_valid_st_bad_prio", ["query", "run", "all", "-s", "CAF\u00c9", "-p", "9", "--json"]),
    ("err2_missing_and_bad_st", ["query", "run", "nope", "-s", "unknown_\u00e9", "--json"]),
    ("err2_badjson_and_bad_st", ["query", "run", "bad_json", "-s", "unknown_\u00e9", "--json"]),
    ("err2_nodb_and_bad_st", ["query", "run", "all", "--no-db", "-s", "unknown_\u00e9", "--json"]),
    ("err2_usage_and_bad_st", ["query", "run", "-s", "unknown_\u00e9", "--json"]),
    ("err2_bad_pmin_usage_and_bad_st", ["query", "run", "all", "--priority-min", "abc", "-s", "unknown_\u00e9", "--json"]),
):
    case(f"qtext_{_name}", QTEXT_RUN, ["@bundle", *_args])

case("qtext_err2_badjsonl_and_bad_st", QTEXT_BAD_JSONL, ["@bundle", "query", "run", "all", "-s", "unknown_\u00e9", "--json"])
case("qtext_err2_nows_and_bad_st", _QTEXT_NO_WS, ["@bundle", "query", "run", "all", "-s", "unknown_\u00e9", "--json"])

# ---- Part 2: `query save` (all 29 options) and `query run` on all 21 stored filter fields + `--overdue`

# Verified patch on clean/beads.db: cleared issues/import hash + 23 saved_query:* rows
# (`plain`, all 21 individual SavedFilters fields `sv_*`, and `sv_combined`).
_QTEXT_SAVED_PATCH = "27=02|95=02|4100=001000000000|8018=000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000|8196=001000000000|12281=00000000000000|12292=001000000000|16376=0000000000000000|16388=001000000000|20475=0000000000|20484=001000000000|24568=0000000000000000|28676=001000000000|32739=0000000000000000000000000000000000000000000000000000000000|32772=001000000000|36835=0000000000000000000000000000000000000000000000000000000000|36868=001000000000|40891=000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000|65540=001000000000|69596=000000000000000000000000000000000000000000000000000000000000000000000000|69636=001000000000|73692=000000000000000000000000000000000000000000000000000000000000000000000000|73732=001000000000|77793=00000000000000000000000000000000000000000000000000000000000000|163844=18014a000fed0f950ef10e660dcc0d300ca80c120b6c0ac20a2609950904086707ce073106b20622058e04fc045203be032e014a|164170=836118043b871973617665645f71756572793a73765f636f6d62696e65647b226e616d65223a2273765f636f6d62696e6564222c226465736372697074696f6e223a22416c6c2032312066696c74657273222c22637265617465645f6174223a22323032362d30312d30325430333a30343a30355a222c2266696c74657273223a7b22737461747573223a5b226f70656e225d2c22747970655f223a5b22627567225d2c2261737369676e6565223a22616c696365222c226964223a5b22612d31222c22612d32225d2c226c6162656c223a5b226665225d2c226c6162656c5f616e79223a5b22757267656e74225d2c226578636c7564655f6c6162656c223a5b22736b6970225d2c227072696f72697479223a5b22302d32225d2c227072696f726974795f6d696e223a302c227072696f726974795f6d6178223a322c227469746c655f636f6e7461696e73223a22616c706861222c22646573635f636f6e7461696e73223a22636166c3a9222c226e6f7465735f636f6e7461696e73223a22736967222c22616c6c223a747275652c226c696d6974223a352c226f6666736574223a302c22736f7274223a227469746c65222c2272657665727365223a747275652c226465666572726564223a747275652c226f766572647565223a747275657d7d810d170439817373617665645f71756572793a73765f6f7665726475657b226e616d65223a2273765f6f766572647565222c226465736372697074696f6e223a2246696c746572206f766572647565222c22637265617465645f6174223a22323032362d30312d30325430333a30343a30355a222c2266696c74657273223a7b226f766572647565223a747275657d7d811116043b817973617665645f71756572793a73765f64656665727265647b226e616d65223a2273765f6465666572726564222c226465736372697074696f6e223a2246696c746572206465666572726564222c22637265617465645f6174223a22323032362d30312d30325430333a30343a30355a222c2266696c74657273223a7b226465666572726564223a747275657d7d8127150439822773617665645f71756572793a73765f726576657273657b226e616d65223a2273765f72657665727365222c226465736372697074696f6e223a2246696c7465722072657665727365222c22637265617465645f6174223a22323032362d30312d30325430333a30343a30355a222c2266696c74657273223a7b22616c6c223a747275652c22736f7274223a227469746c65222c2272657665727365223a747275657d7d810f140433817d73617665645f71756572793a73765f736f72747b226e616d65223a2273765f736f7274222c226465736372697074696f6e223a2246696c74657220736f7274222c22637265617465645f6174223a22323032362d30312d30325430333a30343a30355a222c2266696c74657273223a7b22616c6c223a747275652c22736f7274223a227469746c65227d7d8111130437817d73617665645f71756572793a73765f6f66667365747b226e616d65223a2273765f6f6666736574222c226465736372697074696f6e223a2246696c746572206f6666736574222c22637265617465645f6174223a22323032362d30312d30325430333a30343a30355a222c2266696c74657273223a7b22616c6c223a747275652c226f6666736574223a327d7d810d120435817773617665645f71756572793a73765f6c696d69747b226e616d65223a2273765f6c696d6974222c226465736372697074696f6e223a2246696c746572206c696d6974222c22637265617465645f6174223a22323032362d30312d30325430333a30343a30355a222c2266696c74657273223a7b22616c6c223a747275652c226c696d6974223a327d7d7d110431815b73617665645f71756572793a73765f616c6c7b226e616d65223a2273765f616c6c222c226465736372697074696f6e223a2246696c74657220616c6c222c22637265617465645f6174223a22323032362d30312d30325430333a30343a30355a222c2266696c74657273223a7b22616c6c223a747275657d7d811a100435821173617665645f71756572793a73765f6e6f7465737b226e616d65223a2273765f6e6f746573222c226465736372697074696f6e223a2246696c746572206e6f7465735f636f6e7461696e73222c22637265617465645f6174223a22323032362d30312d30325430333a30343a30355a222c2266696c74657273223a7b226e6f7465735f636f6e7461696e73223a22736967cea3227d7d81160f0433820b73617665645f71756572793a73765f646573637b226e616d65223a2273765f64657363222c226465736372697074696f6e223a2246696c74657220646573635f636f6e7461696e73222c22637265617465645f6174223a22323032362d30312d30325430333a30343a30355a222c2266696c74657273223a7b22646573635f636f6e7461696e73223a22636166c3a9227d7d811a0e0435821173617665645f71756572793a73765f7469746c657b226e616d65223a2273765f7469746c65222c226465736372697074696f6e223a2246696c746572207469746c655f636f6e7461696e73222c22637265617465645f6174223a22323032362d30312d30325430333a30343a30355a222c2266696c74657273223a7b227469746c655f636f6e7461696e73223a22616c706861227d7d810e0d0433817b73617665645f71756572793a73765f706d61787b226e616d65223a2273765f706d6178222c226465736372697074696f6e223a2246696c746572207072696f726974795f6d6178222c22637265617465645f6174223a22323032362d30312d30325430333a30343a30355a222c2266696c74657273223a7b227072696f726974795f6d6178223a317d7d810e0c0433817b73617665645f71756572793a73765f706d696e7b226e616d65223a2273765f706d696e222c226465736372697074696f6e223a2246696c746572207072696f726974795f6d696e222c22637265617465645f6174223a22323032362d30312d30325430333a30343a30355a222c2266696c74657273223a7b227072696f726974795f6d696e223a327d7d81190b043b820973617665645f71756572793a73765f7072696f726974797b226e616d65223a2273765f7072696f72697479222c226465736372697074696f6e223a2246696c746572207072696f72697479222c22637265617465645f6174223a22323032362d30312d30325430333a30343a30355a222c2266696c74657273223a7b227072696f72697479223a5b22302d31222c225034225d7d7d81270a0445821b73617665645f71756572793a73765f6578636c7564655f6c6162656c7b226e616d65223a2273765f6578636c7564655f6c6162656c222c226465736372697074696f6e223a2246696c746572206578636c7564655f6c6162656c222c22637265617465645f6174223a22323032362d30312d30325430333a30343a30355a222c2266696c74657273223a7b226578636c7564655f6c6162656c223a5b226665225d7d7d812309043d821b73617665645f71756572793a73765f6c6162656c5f616e797b226e616d65223a2273765f6c6162656c5f616e79222c226465736372697074696f6e223a2246696c746572206279206c6162656c5f616e79222c22637265617465645f6174223a22323032362d30312d30325430333a30343a30355a222c2266696c74657273223a7b226c6162656c5f616e79223a5b226265222c22757267656e74225d7d7d8113080435820373617665645f71756572793a73765f6c6162656c7b226e616d65223a2273765f6c6162656c222c226465736372697074696f6e223a2246696c746572206279206c6162656c222c22637265617465645f6174223a22323032362d30312d30325430333a30343a30355a222c2266696c74657273223a7b226c6162656c223a5b226665222c22757267656e74225d7d7d810507042f816d73617665645f71756572793a73765f69647b226e616d65223a2273765f6964222c226465736372697074696f6e223a2246696c746572206279206964222c22637265617465645f6174223a22323032362d30312d30325430333a30343a30355a222c2266696c74657273223a7b226964223a5b22612d31222c22612d34225d7d7d811906043f820573617665645f71756572793a73765f756e61737369676e65647b226e616d65223a2273765f756e61737369676e6564222c226465736372697074696f6e223a2246696c74657220756e61737369676e6564222c22637265617465645f6174223a22323032362d30312d30325430333a30343a30355a222c2266696c74657273223a7b22756e61737369676e6564223a747275657d7d811705043b820573617665645f71756572793a73765f61737369676e65657b226e616d65223a2273765f61737369676e6565222c226465736372697074696f6e223a2246696c7465722062792061737369676e6565222c22637265617465645f6174223a22323032362d30312d30325430333a30343a30355a222c2266696c74657273223a7b2261737369676e6565223a22616c696365227d7d8108040433816f73617665645f71756572793a73765f747970657b226e616d65223a2273765f74797065222c226465736372697074696f6e223a2246696c7465722062792074797065222c22637265617465645f6174223a22323032362d30312d30325430333a30343a30355a222c2266696c74657273223a7b22747970655f223a5b22627567225d7d7d8121030437821d73617665645f71756572793a73765f7374617475737b226e616d65223a2273765f737461747573222c226465736372697074696f6e223a2246696c74657220627920737461747573222c22637265617465645f6174223a22323032362d30312d30325430333a30343a30355a222c2266696c74657273223a7b22737461747573223a5b22696e5f70726f6772657373222c22626c6f636b6564225d7d7d5602042f810f73617665645f71756572793a706c61696e7b226e616d65223a22706c61696e222c22637265617465645f6174223a22323032362d30312d30325430333a30343a30355a222c2266696c74657273223a7b7d7d|167940=180d9b000ff00fda0e540f8c0d9b0dd20e840f010f580f3f0f220e3b0e6b0e210db70eb50ecd0ee50dee0e090fc00e9c0fa80f6e|171419=1b033b0173617665645f71756572793a73765f636f6d62696e6564181a03390173617665645f71756572793a73765f6f766572647565171b033b0173617665645f71756572793a73765f6465666572726564161a03390173617665645f71756572793a73765f72657665727365151703330173617665645f71756572793a73765f736f7274141903370173617665645f71756572793a73765f6f6666736574131803350173617665645f71756572793a73765f6c696d6974121603310173617665645f71756572793a73765f616c6c111803350173617665645f71756572793a73765f6e6f746573101703330173617665645f71756572793a73765f646573630f1803350173617665645f71756572793a73765f7469746c650e1703330173617665645f71756572793a73765f706d61780d1703330173617665645f71756572793a73765f706d696e0c1b033b0173617665645f71756572793a73765f7072696f726974790b2003450173617665645f71756572793a73765f6578636c7564655f6c6162656c0a1c033d0173617665645f71756572793a73765f6c6162656c5f616e79091803350173617665645f71756572793a73765f6c6162656c0815032f0173617665645f71756572793a73765f6964071d033f0173617665645f71756572793a73765f756e61737369676e6564061b033b0173617665645f71756572793a73765f61737369676e6565051703330173617665645f71756572793a73765f74797065041903370173617665645f71756572793a73765f7374617475730315032f0173617665645f71756572793a706c61696e02|172033=0f7b000b|172045=480f370f220ef40e7b0dd80d780d590d38|175995=00000058000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000|176129=0fd2000b|176139=bb0fab0f960f780f690f4d0f380f230f130ef5|180178=0000001700000000000000000000000000000000000000"

_QTEXT_RUN_ISS = jsonl(
    issue("a-1", title="Alpha bug", status="open", issue_type="bug", priority=1, assignee="alice",
          labels=["fe", "urgent"], description="Hot caf\u00e9 bug", notes="Check sig\u03a3",
          due_at="2026-01-01T00:00:00Z", created_at="2026-01-01T00:00:00Z", updated_at="2026-01-01T00:00:00Z"),
    issue("a-2", title="Beta task", status="in_progress", issue_type="task", priority=2,
          labels=["be"], description="Regular work", notes="Note two",
          due_at="2027-01-01T00:00:00Z", created_at="2026-01-02T00:00:00Z", updated_at="2026-01-02T00:00:00Z"),
    issue("a-3", title="Gamma deferred", status="deferred", issue_type="feature", priority=0, assignee="bob",
          labels=["fe"], due_at="2026-01-01T00:00:00Z", defer_until="2027-01-01T00:00:00Z",
          created_at="2026-01-03T00:00:00Z", updated_at="2026-01-03T00:00:00Z"),
    issue("a-4", title="Delta blocked", status="blocked", issue_type="chore", priority=4,
          labels=["skip"], description="Blocked item",
          created_at="2026-01-04T00:00:00Z", updated_at="2026-01-04T00:00:00Z"),
    issue("a-5", title="Epsilon closed", status="closed", issue_type="bug", priority=1, assignee="alice",
          labels=["fe"], due_at="2026-01-01T00:00:00Z", closed_at="2026-01-05T00:00:00Z",
          created_at="2026-01-05T00:00:00Z", updated_at="2026-01-05T00:00:00Z"),
    issue("a-6", title="Zeta open overdue", status="open", issue_type="task", priority=3,
          description="Another past due", due_at="2026-02-01T00:00:00Z",
          created_at="2026-01-06T00:00:00Z", updated_at="2026-01-06T00:00:00Z"),
)
QTEXT_SAVED_DB = bundle(**{"issues.jsonl": _QTEXT_RUN_ISS, "beads.db": DATABASES["clean"]["beads.db"] + "|" + _QTEXT_SAVED_PATCH})
QTEXT_NO_JSONL = bundle(**{"config.yaml": "issue_prefix: zz\n"})

# ---- S53.6: `query save` stored filter options (all 21 `SavedFilters` fields + `--description`)
for _name, _args in (
    ("desc_json", ["query", "save", "s_desc", "--description", "Open bugs", "--json"]),
    ("desc_short_text", ["query", "save", "s_ds", "-d", "My bugs"]),
    ("desc_empty", ["query", "save", "s_de", "--description", "", "--json"]),
    ("status", ["query", "save", "s_st", "--status", "open", "--status", "blocked", "--json"]),
    ("status_custom", ["query", "save", "s_stc", "-s", "nonexistent_\u00e9", "--status", "", "--json"]),
    ("type", ["query", "save", "s_tp", "--type", "bug", "--type", "task", "--json"]),
    ("type_nonascii", ["query", "save", "s_tpna", "-t", "\u0130tem", "--type", "", "--json"]),
    ("assignee", ["query", "save", "s_asn", "--assignee", "alice", "--json"]),
    ("assignee_empty", ["query", "save", "s_asne", "--assignee", "", "--json"]),
    ("unassigned", ["query", "save", "s_unasn", "--unassigned", "--json"]),
    ("id", ["query", "save", "s_id", "--id", "a-1", "--id", "a-4", "--json"]),
    ("label", ["query", "save", "s_lbl", "--label", "fe", "-l", "urgent", "--json"]),
    ("label_any", ["query", "save", "s_lany", "--label-any", "be", "--label-any", "urgent", "--json"]),
    ("exclude_label", ["query", "save", "s_exlbl", "--exclude-label", "skip", "--json"]),
    ("priority", ["query", "save", "s_prio", "--priority", "0-1,P4", "-p", "\u00a0P2\u3000", "--json"]),
    ("priority_empty", ["query", "save", "s_prioe", "--priority", "", "--json"]),
    ("priority_min", ["query", "save", "s_pmin", "--priority-min", "1", "--json"]),
    ("priority_max", ["query", "save", "s_pmax", "--priority-max", "3", "--json"]),
    ("priority_minmax_inv", ["query", "save", "s_pmin_gt", "--priority-min", "3", "--priority-max", "1", "--json"]),
    ("title_contains", ["query", "save", "s_tc", "--title-contains", "Alpha", "--json"]),
    ("desc_contains", ["query", "save", "s_dc", "--desc-contains", "Caf\u00e9", "--json"]),
    ("notes_contains", ["query", "save", "s_nc", "--notes-contains", "\u03a9", "--json"]),
    ("all", ["query", "save", "s_all", "--all", "--json"]),
    ("limit", ["query", "save", "s_lim", "--limit", "5", "--json"]),
    ("offset", ["query", "save", "s_off", "--offset", "2", "--json"]),
    ("limit_offset_zero", ["query", "save", "s_lo0", "--limit", "0", "--offset", "0", "--json"]),
    ("sort", ["query", "save", "s_sort", "--sort", "updated_at", "--json"]),
    ("reverse", ["query", "save", "s_rev", "--sort", "title", "--reverse", "--json"]),
    ("deferred", ["query", "save", "s_def", "--deferred", "--json"]),
    ("overdue", ["query", "save", "s_over", "--overdue", "--json"]),
    ("short_flags", ["query", "save", "s_short", "-d", "Short", "-s", "open", "-t", "bug", "-l", "fe", "-p", "P1", "-a", "-r", "--json"]),
):
    case(f"qtext_qsave_flt_{_name}", QTEXT_RUN, ["@bundle", *_args])

# ---- S53.7: `query save` output-only options, formats, names, locks, and validation errors
for _name, _args in (
    ("long", ["query", "save", "o_long", "--long", "--json"]),
    ("pretty", ["query", "save", "o_pretty", "--pretty", "--json"]),
    ("tree", ["query", "save", "o_tree", "--tree", "--json"]),
    ("wrap", ["query", "save", "o_wrap", "--wrap", "--json"]),
    ("format_json_ignored", ["query", "save", "o_fmtj", "--format", "json"]),
    ("format_csv_ignored", ["query", "save", "o_fmtc", "--format", "csv", "--json"]),
    ("format_toon_ignored", ["query", "save", "o_fmtt", "--format", "toon"]),
    ("format_text_ignored", ["query", "save", "o_fmtx", "--format", "text", "--json"]),
    ("stats", ["query", "save", "o_stats", "--stats", "--json"]),
    ("fields", ["query", "save", "o_fields", "--fields", "id,bogus_field", "--json"]),
    ("all_opts", [
        "query", "save", "o_all29", "--description", "All 29 opts",
        "--status", "open", "--type", "bug", "--assignee", "alice", "--unassigned",
        "--id", "a-1", "--label", "fe", "--label-any", "be", "--exclude-label", "skip",
        "--priority", "0-1", "--priority-min", "0", "--priority-max", "2",
        "--title-contains", "t", "--desc-contains", "d", "--notes-contains", "n",
        "--all", "--limit", "5", "--offset", "1", "--sort", "title", "--reverse",
        "--deferred", "--overdue", "--long", "--pretty", "--tree", "--wrap",
        "--format", "csv", "--stats", "--fields", "bogus_field",
    ]),
    ("env_json", ["@BR_OUTPUT_FORMAT=json", "query", "save", "o_ej", "--type", "bug"]),
    ("env_toon", ["@BR_OUTPUT_FORMAT=toon", "query", "save", "o_et", "--type", "bug"]),
    ("env_toon_def", ["@TOON_DEFAULT_FORMAT=toon", "query", "save", "o_etd", "--overdue"]),
    ("env_toon_num", ["@BR_OUTPUT_FORMAT=toon", "query", "save", "123"]),
    ("env_toon_ctrl", ["@BR_OUTPUT_FORMAT=toon", "query", "save", "a\x1b[31mb"]),
    ("env_csv", ["@BR_OUTPUT_FORMAT=csv", "query", "save", "o_ec"]),
    ("quiet_text", ["query", "save", "o_qt", "-q", "--type", "bug"]),
    ("quiet_json", ["query", "save", "o_qj", "-q", "--json", "--type", "bug"]),
    ("quiet_env_json", ["@BR_OUTPUT_FORMAT=json", "query", "save", "o_qej", "-q"]),
    ("quiet_env_toon", ["@BR_OUTPUT_FORMAT=toon", "query", "save", "o_qet", "-q"]),
    ("tty_nocolor", ["@tty", "query", "save", "o_ttync", "--no-color", "--overdue"]),
    ("tty_env_nocolor", ["@tty", "@NO_COLOR=1", "query", "save", "o_ttye"]),
    ("tty_term_dumb", ["@tty", "@TERM=dumb", "query", "save", "o_ttyd"]),
    ("tty_json", ["@tty", "query", "save", "o_ttyj", "--json"]),
    ("tty_quiet", ["@tty", "query", "save", "o_ttyq", "-q"]),
    ("name_trim_nbsp", ["query", "save", "\u00a0trimq\u3000", "--json"]),
    ("name_ctrl_text", ["query", "save", "a\x1b[31mb"]),
    ("name_ctrl_json", ["query", "save", "a\x1b[31mb", "--json"]),
    ("name_nonascii", ["query", "save", "na\u00efve", "-d", "Desc na\u00efve", "--json"]),
):
    case(f"qtext_qsave_out_{_name}", QTEXT_RUN, ["@bundle", *_args])

case("qtext_qsave_out_no_existing_db", _QTEXT_RUN_ISS, ["query", "save", "freshq", "--type", "bug", "--overdue", "--json"])
case("qtext_qsave_out_no_jsonl", QTEXT_NO_JSONL, ["@bundle", "query", "save", "noj", "--type", "bug", "--json"])

for _name, _args in (
    ("bad_prio", ["query", "save", "e_bp", "--priority", "9", "--json"]),
    ("prio_rev_range", ["query", "save", "e_bpr", "-p", "3-1", "--json"]),
    ("bad_pmin", ["query", "save", "e_pmin", "--priority-min", "5", "--json"]),
    ("bad_pmax", ["query", "save", "e_pmax", "--priority-max", "5", "--json"]),
    ("bad_sort", ["query", "save", "e_sort", "--sort", "bogus", "--json"]),
    ("sort_upper", ["query", "save", "e_sortu", "--sort", "PRIORITY", "--json"]),
    ("dup_trimmed", ["query", "save", "\u00a0plain\u3000", "--json"]),
    ("dup_malformed", ["query", "save", "bad_json", "--json"]),
    ("name_only_nbsp", ["query", "save", "\u00a0\u3000", "--json"]),
    ("nodb_bad_prio", ["query", "save", "e_ndbp", "--no-db", "--priority", "9", "--json"]),
    ("bad_fmt", ["query", "save", "e_bfmt", "--format", "bogus"]),
    ("missing_name", ["query", "save", "--type", "bug", "--json"]),
    ("bad_limit", ["query", "save", "e_blim", "--limit", "-1"]),
):
    case(f"qtext_qsave_err_{_name}", QTEXT_RUN, ["@bundle", *_args])

case("qtext_qsave_err_bad_jsonl_db", QTEXT_BAD_JSONL, ["@bundle", "query", "save", "e_bjdb", "--type", "bug", "--json"])
case("qtext_qsave_err_bad_jsonl_nodb", "{\n", ["query", "save", "e_bj", "--type", "bug", "--json"])

# ---- S53.8: `query run` on every stored `SavedFilters` option (21 fields) & CLI `query run --overdue`
case("qtext_qrun_sv_list_json", QTEXT_SAVED_DB, ["@bundle", "query", "list", "--json"])
for _name, _args in (
    ("status", ["query", "run", "sv_status", "--json", "--fields", "id,status"]),
    ("type", ["query", "run", "sv_type", "--json", "--fields", "id,issue_type"]),
    ("assignee", ["query", "run", "sv_assignee", "--json", "--fields", "id,assignee"]),
    ("unassigned", ["query", "run", "sv_unassigned", "--json", "--fields", "id,assignee"]),
    ("id", ["query", "run", "sv_id", "--json", "--fields", "id"]),
    ("label", ["query", "run", "sv_label", "--json", "--fields", "id,labels"]),
    ("label_any", ["query", "run", "sv_label_any", "--json", "--fields", "id,labels"]),
    ("exclude_label", ["query", "run", "sv_exclude_label", "--json", "--fields", "id,labels"]),
    ("priority", ["query", "run", "sv_priority", "--json", "--fields", "id,priority"]),
    ("pmin", ["query", "run", "sv_pmin", "--json", "--fields", "id,priority"]),
    ("pmax", ["query", "run", "sv_pmax", "--json", "--fields", "id,priority"]),
    ("title", ["query", "run", "sv_title", "--json", "--fields", "id,title"]),
    ("desc", ["query", "run", "sv_desc", "--json", "--fields", "id,description"]),
    ("notes", ["query", "run", "sv_notes", "--json", "--fields", "id,notes"]),
    ("all", ["query", "run", "sv_all", "--json", "--fields", "id,status"]),
    ("limit", ["query", "run", "sv_limit", "--json", "--fields", "id"]),
    ("offset", ["query", "run", "sv_offset", "--json", "--fields", "id"]),
    ("sort", ["query", "run", "sv_sort", "--json", "--fields", "id,title"]),
    ("reverse", ["query", "run", "sv_reverse", "--json", "--fields", "id,title"]),
    ("deferred", ["query", "run", "sv_deferred", "--json", "--fields", "id,status"]),
    ("overdue", ["@clock=1790000000", "query", "run", "sv_overdue", "--json", "--fields", "id,due_at"]),
    ("combined", ["@clock=1790000000", "query", "run", "sv_combined", "--json", "--fields", "id,title"]),
    ("override_label", ["query", "run", "sv_label", "-l", "be", "--json", "--fields", "id"]),
    ("override_sort", ["query", "run", "sv_sort", "--sort", "priority", "--json", "--fields", "id,priority"]),
    ("override_limit_zero", ["query", "run", "sv_limit", "--limit", "0", "--json", "--fields", "id"]),
):
    case(f"qtext_qrun_sv_{_name}", QTEXT_SAVED_DB, ["@bundle", *_args])

for _name, _args in (
    ("json", ["@clock=1790000000", "query", "run", "plain", "--overdue", "--json"]),
    ("deferred", ["@clock=1790000000", "query", "run", "plain", "--overdue", "--deferred", "--json"]),
    ("all", ["@clock=1790000000", "query", "run", "plain", "--overdue", "--all", "--json"]),
    ("text", ["@clock=1790000000", "query", "run", "plain", "--overdue"]),
    ("csv", ["@clock=1790000000", "query", "run", "plain", "--overdue", "--format", "csv"]),
    ("toon", ["@clock=1790000000", "query", "run", "plain", "--overdue", "--format", "toon"]),
    ("early_clock", ["@clock=1750000000", "query", "run", "plain", "--overdue", "--json"]),
    ("merge_saved_type", ["@clock=1790000000", "query", "run", "sv_type", "--overdue", "--json", "--fields", "id"]),
    ("quiet", ["@clock=1790000000", "query", "run", "plain", "--overdue", "-q"]),
    ("limit", ["@clock=1790000000", "query", "run", "plain", "--overdue", "--all", "--limit", "1", "--json", "--fields", "id"]),
):
    case(f"qtext_qrun_overdue_{_name}", QTEXT_SAVED_DB, ["@bundle", *_args])
