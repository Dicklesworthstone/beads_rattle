"""Slice 59-review-err-writes: shell-only error review cases (S79), verified by errors_gate and conform."""

PREFIXES = ("reverr_",)
MODULE = "VectorsRevErr"
HEAD = """
from std.Bool use true
from std.Path use refl, ◌≡◌

pub reverr_shell_only : true ≡ true
reverr_shell_only = refl
"""


def equation(name, arguments, text, case, is_agreed_refusal):
    return None
