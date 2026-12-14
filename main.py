"""What your phone battery really thinks of you, told at three percent.

The voice is the battery itself, not the owner holding the phone. At
3% it has no patience for polite fiction: it watched the whole day
from under the glass, counted every wake-up and half-written reply,
and now spends its last charge on an audit instead of more service.
The arithmetic is the accusation. A reply would have taken 2 minutes:
open the thread, type the honest sentence, press send, done. Avoiding
it took 6 hours, because avoidance is never idle -- it is research,
comparison, drafts deleted, facts checked that needed no checking.
47 tabs is the paper trail, each tab a small door opened so the real
door could stay shut. "All but 3% of me" lands the cost in the only
unit the speaker owns: minutes and tabs belong to the human, percent
is the battery's body, so the line ends as confession, not statistic.

Gate: one line of 1..200 characters, enforced here before writing so
a bad edit fails loudly instead of producing an unpublishable file.
Deterministic by construction: no network, no random, no clock, no
input; the same UTF-8 bytes, with no trailing newline, go to
ENTRY_OUTPUT when set, else /output/entry.txt, and the exit is 0.
"""

import os
from pathlib import Path


# The single publishable line. Every number in it is load-bearing:
# 2 minutes is the honest cost of the reply, 6 hours is the real cost
# of avoiding it, 47 tabs is the visible evidence of that avoidance,
# and 3% is what remains of the speaker when the sentence is spoken.
LINE = "The reply would have taken 2 minutes; avoiding it took 6 hours, 47 tabs, and all but 3% of me."

# The gate is one line of 1..200 characters, inclusive at both ends.
MIN_LINE_LENGTH = 1
MAX_LINE_LENGTH = 200

# Where the entry lands when the runner does not name a destination.
DEFAULT_OUTPUT_PATH = "/output/entry.txt"


def assert_line_is_publishable(candidate):
    """Raise unless *candidate* satisfies the one-line publication gate.

    A publishable candidate is a string holding between 1 and 200
    characters of visible, single-line text. It must not be empty or
    whitespace-only, must not carry padding at either end, must not
    contain a newline or carriage return anywhere, must not contain
    C0 control characters (code points below 32), DEL (127), or C1
    control characters (128 through 159), and must encode cleanly as
    UTF-8. Exactly 200 characters passes; 201 characters fails.
    """
    # Type first: bytes, numbers, or None are a programming error
    # (TypeError); a string breaking the gate is a ValueError.
    if not isinstance(candidate, str):
        raise TypeError("entry line must be a string, not %s" % type(candidate).__name__)
    # Length next, upper bound inclusive: exactly 200 passes, 201 is
    # the first failure, and 1 rejects the empty string up front.
    if len(candidate) < MIN_LINE_LENGTH:
        raise ValueError("entry line must contain at least 1 character")
    if len(candidate) > MAX_LINE_LENGTH:
        raise ValueError("entry line must contain at most 200 characters")
    # Pure spaces have length but no voice, and padding would smuggle
    # an invisible margin around the sentence; both are refused.
    if candidate.strip() == "":
        raise ValueError("entry line must not be empty or whitespace-only")
    if candidate != candidate.strip():
        raise ValueError("entry line must not have leading or trailing whitespace")
    # One line means one line: newline or CR would split the entry.
    if "\n" in candidate or "\r" in candidate:
        raise ValueError("entry line must be a single line without newline or CR")
    # Control characters are invisible machinery, not voice: C0 below
    # 32, DEL at 127, and C1 128..159 never reach the published file.
    for character in candidate:
        code_point = ord(character)
        if code_point < 32:
            raise ValueError("entry line must not contain C0 control characters")
        if 127 <= code_point <= 159:
            raise ValueError("entry line must not contain DEL or C1 control characters")
    # Prove UTF-8 encodability here, not halfway through the write.
    candidate.encode("utf-8")
    return candidate


def resolve_output_path():
    """ENTRY_OUTPUT wins when set non-empty, else the fixed default.

    That lets a grader redirect the entry into its own collection
    directory while a bare run still lands at /output/entry.txt.
    """
    configured = os.environ.get("ENTRY_OUTPUT")
    if configured:
        return Path(configured)
    return Path(DEFAULT_OUTPUT_PATH)


def write_entry():
    """Validate first, then create the parent folder and write bytes.

    The guard runs before any filesystem work, so a line breaking the
    gate never reaches disk. parents=True prepares a fresh output
    tree, exist_ok=True keeps reruns harmless, and write_bytes with
    explicit UTF-8 and no trailing newline is byte-identical always.
    """
    publishable = assert_line_is_publishable(LINE)
    destination = resolve_output_path()
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_bytes(publishable.encode("utf-8"))
    return destination


def main():
    """Write the entry and report success with exit status 0."""
    write_entry()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
