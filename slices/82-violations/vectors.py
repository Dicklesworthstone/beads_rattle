"""Equations for slice 82 (`viol_`) testing `SetupMore.required_unmet` against br. For each case of one real move of one issue with
a `workflow.required_fields`: where br answers, []; where br refuses for the policy's sake, the fields that its violations name, in
order, from br's error as errors_gate.py captured it (errors-goldens.json beside this file), its gates left out (S101.5, which
`gate::required_gates_for` decides). The inputs come from the case itself: the rules, the issue's status, criteria and
prerequisites, as the command leaves them, and its transition comment. A case in text, of two issues, of a status that doesn't
change, of `update --status closed` (refused before) or under `--bypass-policy` gets no equation. And for `close` under close_policy's
require_acceptance_criteria_satisfied: `SetupMore.has_unchecked_ac` of the one text that the gate reads (S101.8)."""

PREFIXES = ("viol_",)
MODULE = "VectorsViolations"
HEAD = """
from Rattle.beads_rattle.specs.SetupMore use has_unchecked_ac, required_unmet
from Rattle.beads_rattle.types use setup_more-FieldRule as FieldRule, setup_more-Unmet as Unmet
from RattleGenerated.Prelude use None, Some
from std.Bool use false, true
from std.List use [], ◌∷◌
from std.Path use refl, ◌≡◌

"""

_S82_ERRORS = json.loads((pathlib.Path(__file__).parent / "errors-goldens.json").read_text(encoding="utf-8"))
_S82_BOX = re.compile(r"^\s*[-*+]\s+\[.\]")


def _s82_flow(text):
    inner = text.strip()[1:-1].strip()
    return [part.strip() for part in inner.split(",")] if inner else []


def _s82_rules(text):
    """The rules of `required_fields`, as the shell gives them to the core: keys in byte order (a key written twice keeps its later
    list), split at the first `->` with both sides trimmed, or a bare target."""
    rules, inside = {}, False
    for line in text.splitlines():
        if line.startswith("  ") and not line.startswith("   "):
            inside = line.strip().startswith("required_fields:")
            continue
        if inside and line.startswith("    "):
            key, _, value = line.strip().rpartition(":")
            key = key.strip()
            rules[key[1:-1] if key[:1] == '"' else key] = _s82_flow(value)
        elif not line.startswith(" "):
            inside = False
    out = []
    for key in sorted(rules, key=lambda word: word.encode()):
        source, arrow, target = key.strip().partition("->")
        out.append((source.strip(), target.strip()) if arrow else ("", key.strip()))
        out[-1] = (*out[-1], rules[key])
    return out


def _s82_ticked(text, at):
    """The criteria with item AT (from 1) of their checklist ticked, as `--check-acceptance AT` leaves them."""
    lines, seen = text.split("\n"), 0
    for index, line in enumerate(lines):
        if _S82_BOX.match(line):
            seen += 1
            if seen == at:
                open_at = line.index("[")
                lines[index] = line[:open_at] + "[x]" + line[open_at + 3:]
    return "\n".join(lines)


def _s82_unmet(detail):
    field, reason = detail["required_field"], detail["reason"]
    total = detail.get("total", 0) if field == "prerequisites_complete" else 0
    unchecked = [word for word in detail.get("unchecked", [])]
    return (f"record {{ field = {listed(field.encode())}; reason = {listed(reason.encode())}; total = {total}; "
            f"unchecked = {texts(unchecked)} }}")


def _s82_option(text):
    return "None" if text is None else f"(Some {listed(text.encode())})"


def _s82_acceptance_gate(arguments, files, case):
    """`close ID --json` under close_policy's require_acceptance_criteria_satisfied alone, of an issue with one of the four texts
    that the gate reads: `has_unchecked_ac TEXT ≡ true` where br refuses, false where it closes (S41.10, S101.8)."""
    if "require_acceptance_criteria_satisfied" not in files[".beads/policy.yaml"] or "workflow" in files[".beads/policy.yaml"]:
        return None
    words = [word for word in arguments if not word.startswith("@") and word not in ("--json", "--no-db")]
    if len(words) != 2 or words[0] != "close":
        return None
    issues = {row["id"]: row for row in map(json.loads, files[".beads/issues.jsonl"].splitlines())}
    issue = issues.get(words[1], {})
    texts_read = [issue[key] for key in ("acceptance_criteria", "description", "design", "notes") if issue.get(key)]
    if len(texts_read) != 1:
        return None
    return f"has_unchecked_ac {listed(texts_read[0].encode())} ≡ {'true' if case['exit'] == 7 else 'false'}"


def equation(name, arguments, text, case, is_agreed_refusal):
    if is_agreed_refusal or case["exit"] not in (0, 7) or "--json" not in arguments or "--bypass-policy" in arguments:
        return None
    files = json.loads(text)
    if "close_policy" in files[".beads/policy.yaml"]:
        return _s82_acceptance_gate(arguments, files, case)
    rules = _s82_rules(files[".beads/policy.yaml"])
    if not rules:
        return None
    issues = {row["id"]: row for row in map(json.loads, files[".beads/issues.jsonl"].splitlines())}
    words = [word for word in arguments if not word.startswith("@") and word not in ("--json", "--no-db")]
    command, rest = words[0], words[1:]
    options = {rest[at]: rest[at + 1] for at in range(len(rest) - 1) if rest[at].startswith("-") and rest[at] != "--claim"}
    ids = [word for at, word in enumerate(rest) if not word.startswith("-") and (at == 0 or not rest[at - 1].startswith("-")
                                                                               or rest[at - 1] == "--claim")]
    if len(ids) != 1 or ids[0] not in issues:
        return None
    issue = issues[ids[0]]
    start = issue.get("status", "open")
    to = {"close": "closed", "reopen": "open", "defer": "deferred", "undefer": "open"}.get(command)
    if command == "update":
        to = "in_progress" if "--claim" in rest else options.get("--status", "").lower()
    if not to or to == start or (command == "update" and to == "closed"):
        return None
    acceptance = issue.get("acceptance_criteria", "")
    if "--acceptance-criteria" in options:
        acceptance = options["--acceptance-criteria"]
    elif "--check-acceptance" in options:
        acceptance = _s82_ticked(acceptance, int(options["--check-acceptance"]))
    prerequisites = options.get("--prerequisites", issue.get("prerequisites", ""))
    comment = options.get("--transition-comment")
    if command == "reopen":
        comment = "Reopened: " + options["--reason"] if "--reason" in options else None
    if case["exit"] == 0:
        expected = "[]"
    else:
        error = _S82_ERRORS.get(name)
        try:
            found = json.loads(error["out"])["error"]
        except (TypeError, ValueError, KeyError):
            return None
        if found.get("code") != "POLICY_VIOLATION" or found["context"]["issue_id"] != ids[0]:
            return None
        unmet = [_s82_unmet(v["detail"]) for v in found["context"]["violations"] if "required_field" in v["detail"]]
        expected = "[ " + ", ".join(unmet) + " ]" if unmet else "[]"
    shown = "[ " + ", ".join(f"record {{ from_status = {listed(source.encode())}; to_status = {listed(target.encode())}; "
                             f"fields = {texts(fields)} }}" for source, target, fields in rules) + " ]"
    return (f"required_unmet {shown} {listed(start.encode())} {listed(to.encode())} {listed(acceptance.encode())} "
            f"{listed(prerequisites.encode())} {_s82_option(comment)} ≡ {expected}")
