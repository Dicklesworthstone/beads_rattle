"""For compare_random.py: each field with each kind of value, one at a time, for three questions. Its length is
the count to ask for:

python3 -I field_cases.py

With WRITES=1 in the environment the two questions are a comment, with the database and without, whose answer has the whole file as
it is afterwards. With WRITES=links they are three: a new link, one taken away, and a `reopen`, where the issue has a link and two
others stand behind it. Then both programs run in legacy/oracle.py, and compare_random.py needs --state-after 1e.
"""
import itertools
import json
import os

T = "2026-01-02T03:04:05Z"
QUESTIONS = [["ready", "--json"], ["show", "a-1", "--json"], ["list", "--json", "--all"]]
if os.environ.get("WRITES"):
    QUESTIONS = [["comments", "add", "a-1", "hi", "--json"], ["comments", "add", "a-1", "hi", "--json", "--no-db"]]
LINKS = os.environ.get("WRITES") == "links"
if LINKS:
    QUESTIONS = [["dep", "add", "a-1", "a-3", "--json"], ["dep", "remove", "a-1", "a-2", "--json"], ["reopen", "a-1", "--json"]]
ISSUE = """id title status issue_type description design acceptance_criteria prerequisites notes assignee owner created_by external_ref
source_system source_repo source_repo_path agent_context close_reason closed_by_session closed_by closed_by_agent_name closed_by_harness
closed_by_model bypass_reason deleted_by delete_reason original_type compacted_at_commit sender closed_at due_at defer_until deleted_at
compacted_at created_at updated_at priority estimated_minutes compaction_level original_size ephemeral pinned is_template bypassed_policy
labels dependencies comments policy_gates_fired content_hash revision something""".split()
DEPENDENCY = "issue_id depends_on_id type created_at created_by metadata thread_id something".split()
COMMENT = "id issue_id author text created_at revision something".split()
VALUES = ["", " ", "a", "a-1", " a ", "\u00a0", "\u00e9", "\n", "null", "{}", "0", "x" * 50, "x" * 51, "x" * 200, "x" * 201, "x" * 5000,
          T, "2025-01-01T00:00:00Z", "2027-01-01T00:00:00.123456789+01:00", 0, 1, 4, 5, -1, 2147483647, 2147483648, 1.0, 1.5, True,
          False, None, [], [""], ["a"], ["a", "a"], [None], [1], [[]], [{}], {}, {"a": 1}]
# The third has what other fields wait for: the reason and the gates count only beside `bypassed_policy`.
STATES = [{"status": "open"}, {"status": "closed"}, {"status": "closed", "closed_at": T, "bypassed_policy": True}]


def rows():
    for state in STATES:
        for key, value in itertools.product(ISSUE, VALUES):
            yield [{"id": "a-1", "title": "T"} | state | {"created_at": T, "updated_at": T} | {key: value}]
    for key, value in itertools.product(DEPENDENCY, VALUES):
        one = {"issue_id": "a-1", "depends_on_id": "a-2", "type": "blocks", "created_at": T} | {key: value}
        yield [{"id": "a-1", "title": "T", "created_at": T, "updated_at": T, "dependencies": [one]},
               {"id": "a-2", "title": "T", "created_at": T, "updated_at": T}]
    for key, value in itertools.product(COMMENT, VALUES):
        one = {"id": 1, "issue_id": "a-1", "author": "a", "text": "t", "created_at": T} | {key: value}
        yield [{"id": "a-1", "title": "T", "created_at": T, "updated_at": T, "comments": [one]}]


def among_others(tracker):
    """The issue with a link, if the table says nothing of its links, and two more issues."""
    link = {"issue_id": "a-1", "depends_on_id": "a-2", "type": "related", "created_at": T}
    return [{"dependencies": [link]} | tracker[0], *({"id": name, "title": "T", "created_at": T, "updated_at": T} for name in ("a-2", "a-3"))]


table = list(itertools.product(QUESTIONS, map(among_others, rows()) if LINKS else rows()))
calls = itertools.count()


def case(_rng, _folder):
    question, tracker = table[next(calls) % len(table)]
    return question, "".join(json.dumps(row) + "\n" for row in tracker).encode()


if __name__ == "__main__":
    print(len(table))
