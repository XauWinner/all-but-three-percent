"""Emit one guarded one-liner: the battery's final report.

The battery does not beg for the charger and does not shout. It files
accounts. The reply would have taken 2 minutes; avoiding it took
6 hours, 47 tabs, and all but 3% of the battery itself. That ledger
is the verdict, and this program's whole job is to validate the line
against the sealed gate and write it, byte for byte, to the output
file the grader reads. No network, no randomness, no clock: two runs
produce identical bytes by construction.
"""

import os
import sys

# The line. The small number opens (2 minutes, the cost of doing the
# thing), the numbers climb (6 hours, 47 tabs, the cost of avoiding
# it), and the battery closes the account with its own body: all but
# 3% of me. One everyday moment, no charger complaint, no explained
# joke; the arithmetic is the judgement.
LINE = (
    "The reply would have taken 2 minutes; avoiding it took 6 hours, "
    "47 tabs, and all but 3% of me."
)

# Sealed gate ceiling: the entry text is 1 to 200 characters.
CHARACTER_CEILING = 200

# Where the line lands when nobody overrides the destination.
DEFAULT_DESTINATION = "/output/entry.txt"


def assert_line_is_publishable(candidate):
    """Refuse anything that is not one clean, bounded line.

    The sealed gate accepts UTF-8 text of 1 to 200 characters that
    is not only white space. This guard is stricter on purpose, so a
    future edit to the line can never slip a malformed entry past
    it: the candidate must be a non-empty string, must not be made
    only of whitespace, must carry no padding whitespace at either
    end, must contain no line breaks of either flavour and no other
    control characters (the C0 range, DEL, and the C1 range
    127-159, so no invisible control can ride along unseen), must
    fit under the character ceiling, and must encode as UTF-8.
    Anything else raises before a single byte is written, so the
    output file only ever holds a valid line.
    """
    if not isinstance(candidate, str):
        raise TypeError("the line must be text, not %r" % type(candidate))
    if not candidate or not candidate.strip():
        raise ValueError("an empty line reports nothing")
    if candidate != candidate.strip():
        raise ValueError("the line must carry no padding whitespace")
    if "\n" in candidate or "\r" in candidate:
        raise ValueError("the line must stay on a single line")
    if any(ord(character) < 32 or 127 <= ord(character) <= 159
           for character in candidate):
        raise ValueError("the line must carry no control characters")
    if len(candidate) > CHARACTER_CEILING:
        raise ValueError(
            "line runs %d characters; ceiling is %d"
            % (len(candidate), CHARACTER_CEILING)
        )
    candidate.encode("utf-8")  # raises if the text cannot be encoded


def main():
    """Validate the line, then write it out with no trailing newline."""
    assert_line_is_publishable(LINE)
    destination = os.environ.get("ENTRY_OUTPUT") or DEFAULT_DESTINATION
    parent_folder = os.path.dirname(os.path.abspath(destination))
    os.makedirs(parent_folder, exist_ok=True)
    with open(destination, "w", encoding="utf-8", newline="") as handle:
        handle.write(LINE)
    return 0


if __name__ == "__main__":
    sys.exit(main())
