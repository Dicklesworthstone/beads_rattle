"""Slice 76-review-doctor: review of doctor, init, vcs-status, and upgrade (S96)."""

PREFIXES = ("revdoc_",)
MODULE = "VectorsRevDoc"
HEAD = """
from std.Bool use true
from std.Path use refl, ◌≡◌

pub revdoc_placeholder : true ≡ true
revdoc_placeholder = refl
"""


def equation(name, arguments, text, case, is_agreed_refusal):
    return None
