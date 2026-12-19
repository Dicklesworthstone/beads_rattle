"""For compare_random.py: each field with each kind of value, one at a time, for three questions. Its length is
the count to ask for:

python3 -I field_cases.py
"""
import itertools
import json

T = "2026-01-02T03:04:05Z"
QUESTIONS = [["ready", "--json"], ["show", "a-1", "--json"], ["list", "--json", "--all"]]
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


def rows():
    for status in ("open", "closed"):
        for key, value in itertools.product(ISSUE, VALUES):
            yield [{"id": "a-1", "title": "T", "status": status, "created_at": T, "updated_at": T} | {key: value}]
    for key, value in itertools.product(DEPENDENCY, VALUES):
        one = {"issue_id": "a-1", "depends_on_id": "a-2", "type": "blocks", "created_at": T} | {key: value}
        yield [{"id": "a-1", "title": "T", "created_at": T, "updated_at": T, "dependencies": [one]},
               {"id": "a-2", "title": "T", "created_at": T, "updated_at": T}]
    for key, value in itertools.product(COMMENT, VALUES):
        one = {"id": 1, "issue_id": "a-1", "author": "a", "text": "t", "created_at": T} | {key: value}
        yield [{"id": "a-1", "title": "T", "created_at": T, "updated_at": T, "comments": [one]}]


table = list(itertools.product(QUESTIONS, rows()))
calls = itertools.count()


def case(_rng, _folder):
    question, tracker = table[next(calls) % len(table)]
    return question, "".join(json.dumps(row) + "\n" for row in tracker).encode()


if __name__ == "__main__":
    print(len(table))
