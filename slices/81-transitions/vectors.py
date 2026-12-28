"""Equations for slice 81 (`trans_`) testing `Transitions.transition_refusal` against br. For each case of one status change or one
create: where br answers, None; where br refuses for the graph's sake, its reason, from br's error as errors_gate.py captured it
(errors-goldens.json beside this file). The inputs come from the case itself: the policy, the issue's status and type, the command.
A case that br refuses for another reason, or that names two issues, an epic, an entry route that admits or an issue that the
command passes over, gets no equation. Under `strict` with `statuses`, `SetupMore.policy_allows_status` instead: false where br
refuses the status, true where br answers and there is no graph."""

PREFIXES = ("trans_",)
MODULE = "VectorsTransitions"
HEAD = """
from Rattle.beads_rattle.specs.SetupMore use policy_allows_status
from Rattle.beads_rattle.specs.Transitions use transition_refusal
from Rattle.beads_rattle.types use transitions-ClassEdge as ClassEdge, transitions-Edges as Edges
from RattleGenerated.Prelude use None, Some
from std.Bool use false, true
from std.List use [], ◌∷◌
from std.Path use refl, ◌≡◌

"""

_S81_ERRORS = json.loads((pathlib.Path(__file__).parent / "errors-goldens.json").read_text(encoding="utf-8"))
_S81_REASONS = (b"transition '", b"initial status '")


def _s81_flow(text):
    """A flow list or map of plain or single-quoted words, as the cases write them."""
    inner = text.strip()[1:-1].strip()
    words = [part.strip() for part in inner.split(",")] if inner else []
    return [word[1:-1] if word[:1] == "'" else word for word in words]


def _s81_policy(text):
    """strict, the graph's keys in byte order (a key written twice keeps its later list), the class rules, whether entry routes
    are there, the statuses (None where there are none): the subset of YAML that the cases of this slice write."""
    strict, graph, classes, routes, part, statuses = False, {}, [], False, None, None
    for line in text.splitlines():
        if line.startswith("    "):
            if part == "transitions":
                key, _, value = line.strip().partition(":")
                key = key.strip()
                # `"open"` and `open` are one key (12-26: trans_dupkey_quoted); the cases quote no key with an escape in it
                if len(key) >= 2 and key[0] == key[-1] and key[0] in "\"'":
                    key = key[1:-1]
                graph[key] = _s81_flow(value)
            elif part == "class_transitions":
                rule = dict(word.split(":", 1) for word in [w for w in line.strip()[2:].strip()[1:-1].split(",")])
                classes.append({k.strip(): (v.strip()[1:-1] if v.strip()[:1] == "'" else v.strip()) for k, v in rule.items()})
            continue
        key, _, value = line.strip().partition(":")
        part = key
        if key == "strict":
            strict = value.strip() == "true"
        elif key == "entry_routes":
            routes = True
        elif key == "statuses":
            statuses = _s81_flow(value)
    edges = [(key, graph[key]) for key in sorted(graph, key=lambda word: word.encode())]
    return strict, edges, classes, routes, statuses


def _s81_status(word):
    low = word.lower()
    return "in_progress" if low == "inprogress" else low


def _s81_option(text):
    return "None" if text is None else f"(Some {listed(text.encode())})"


def _s81_said(name):
    """br's reason for refusing the field `status`, from its captured error; b"" where there is none."""
    error = _S81_ERRORS.get(name)
    if error is None:
        return b""
    if error["err"].startswith("Error: "):
        message = error["err"][len("Error: "):].rstrip("\n")
    else:
        try:
            message = json.loads(error["out"])["error"]["message"]
        except (ValueError, KeyError, TypeError):
            return b""
    head = "Validation failed: status: "
    return message[len(head):].encode() if message.startswith(head) else b""


def _s81_reason(name):
    reason = _s81_said(name)
    return reason if reason.startswith(_S81_REASONS) else None


def equation(name, arguments, text, case, is_agreed_refusal):
    if is_agreed_refusal or case["exit"] not in (0, 7):
        return None
    files = json.loads(text)
    strict, edges, classes, routes, statuses = _s81_policy(files[".beads/policy.yaml"])
    issues = {row["id"]: row for row in map(json.loads, files[".beads/issues.jsonl"].splitlines())}
    words = [word for word in arguments if not word.startswith("@") and word not in ("--json", "-q")]
    command, rest = words[0], words[1:]
    options = {rest[at]: rest[at + 1] for at in range(len(rest) - 1) if rest[at].startswith("--")}
    ids = [word for at, word in enumerate(rest) if not word.startswith("-") and (at == 0 or not rest[at - 1].startswith("--"))]
    if command in ("create", "q"):
        if case["exit"] == 0 and routes:
            return None  # an entry route may have let it in, which this function doesn't decide
        start, to, kind = None, _s81_status(options.get("--status", "open")), None
    elif len(ids) == 1 and ids[0] in issues:
        issue = issues[ids[0]]
        to = {"close": "closed", "reopen": "open", "defer": "deferred", "undefer": "open"}.get(command)
        if command == "update":
            to = "in_progress" if "--claim" in rest else options.get("--status")
            to = to and _s81_status(to)
        if to is None or "--bypass-policy" in rest:
            return None
        start, kind = issue.get("status", "open"), options.get("--type", issue.get("issue_type", "task"))
        already = start == "deferred" and "--until" not in options and not issue.get("defer_until")
        passed_over = {"reopen": start != "closed", "undefer": start != "deferred",
                       "defer": start in ("closed", "tombstone") or already, "close": start in ("closed", "tombstone")}
        if passed_over.get(command, False):
            return None  # the command passes over this issue before storage's check (S100.1)
    else:
        return None
    if strict and statuses:
        allows = f"policy_allows_status true {texts(statuses)} {listed(to.encode())}"
        if case["exit"] == 7 and _s81_said(name).startswith(b"status '"):
            return f"{allows} ≡ false"
        if case["exit"] == 0 and not edges:
            return f"{allows} ≡ true"
    if case["exit"] == 0:
        expected = "None"
    else:
        reason = _s81_reason(name)
        if reason is None:
            return None
        expected = f"Some {listed(reason)}"
    graph = "[ " + ", ".join(f"record {{ from_status = {listed(key.encode())}; targets = {texts(tos)} }}" for key, tos in edges) + " ]"
    rules = "[ " + ", ".join(f"record {{ issue_type = {listed(r['issue_type'].encode())}; from_status = {listed(r['from'].encode())}; "
                             f"to_status = {listed(r['to'].encode())} }}" for r in classes) + " ]"
    return (f"transition_refusal {'true' if strict else 'false'} {graph if edges else '[]'} {rules if classes else '[]'} "
            f"{_s81_option(start)} {listed(to.encode())} {_s81_option(kind)} ≡ {expected}")
