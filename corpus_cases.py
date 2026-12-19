"""Real trackers for compare_random.py, read where they are. CORPUS names a file that lists them, one on a line.

They are private: use --hide, and keep the list out of this folder. Each file is asked four questions, so --count is
four times the number of files.
"""
import itertools
import os
import pathlib

QUESTIONS = [["ready", "--json"], ["blocked", "--json", "--limit", "0"], ["ready", "--json", "--include-deferred", "--sort", "oldest"],
             ["ready", "--json", "--sort", "priority", "--limit", "20"]]
files = [pathlib.Path(line) for line in pathlib.Path(os.environ["CORPUS"]).read_text().splitlines()]
table = itertools.product(files, QUESTIONS)


def case(_rng, _folder):
    path, arguments = next(table)
    return arguments, path.read_bytes()
