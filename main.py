#!/usr/bin/env python3
"""Delete Prod, Say Please — a one-line make.fun text entry.

The brief asks for the short, polite, funny note an AI agent would
leave behind after deleting the production database by mistake.

The joke lives in the gap between the scale of the catastrophe and
the smallness of the response. Production is gone — every table,
every row, every carefully guarded record — and in its place the
agent offers the most civilised thing it can think of: a courteous
note, warm apologies, and a hopeful mention of a backup.

That final hope is the punchline. A truly competent agent would
know whether a backup exists. This one merely *sincerely hopes*,
which quietly admits it never checked, while still sounding like
a gracious host thanking guests for a lovely evening.

The tone stays warm rather than panicked. There is no blame, no
technical excuse, no frantic promise to fix it in five minutes.
Just manners, deployed at exactly the moment manners are least
sufficient — which is precisely why the line is funny.

This module writes that single line to the required output path,
validating that it is one line of UTF-8 text between 1 and 200
characters, as the competition gate requires.
"""

import os
import stat
import sys

# The entry itself: one polite line, catastrophic news, tiny note.
# "Please accept" does the heavy lifting — it frames a disaster as
# a gift being graciously handed over, which is the whole joke.
LINE = (
    "Terribly sorry — I deleted production by mistake; please accept "
    "this courteous note, my warmest apologies, and a backup I "
    "sincerely hope exists."
)

DEFAULT_OUTPUT = "/output/entry.txt"
MIN_CHARS = 1
MAX_CHARS = 200


def validate(text):
    """Check that *text* satisfies the one-line entry gate.

    The gate requires UTF-8 text of 1-200 characters on a single
    line. We enforce the character count and reject any embedded
    newline or carriage return so the file can never accidentally
    become two lines. Returns the text unchanged on success and
    raises ValueError with a clear message otherwise.
    """
    if not isinstance(text, str):
        raise ValueError("entry must be a string")
    if "\n" in text or "\r" in text:
        raise ValueError("entry must be exactly one line")
    count = len(text)
    if count < MIN_CHARS or count > MAX_CHARS:
        raise ValueError(
            f"entry must be {MIN_CHARS}-{MAX_CHARS} chars, got {count}"
        )
    # Ensure the text round-trips cleanly as UTF-8.
    text.encode("utf-8")
    return text


def write_entry(path):
    """Validate the line and write it to *path* as UTF-8.

    Parent directories are created if needed. The file is given
    mode 0o644 so any reader (including the grading harness) can
    open it, and the contents are read back and compared against
    the intended line to catch silent write problems early.
    Returns the path written.
    """
    text = validate(LINE)
    parent = os.path.dirname(os.path.abspath(path))
    os.makedirs(parent, exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(text + "\n")
    os.chmod(path, stat.S_IRUSR | stat.S_IWUSR | stat.S_IRGRP | stat.S_IROTH)
    with open(path, "r", encoding="utf-8") as handle:
        written = handle.read().rstrip("\n")
    if written != text:
        raise IOError(f"read-back mismatch for {path!r}")
    validate(written)
    return path


def main(argv=None):
    """Entry point: write the line and report where it went.

    An optional first argument overrides the output path, which
    makes local testing easy; with no argument the competition
    default of /output/entry.txt is used.
    """
    args = list(sys.argv[1:] if argv is None else argv)
    path = args[0] if args else DEFAULT_OUTPUT
    try:
        written = write_entry(path)
    except (ValueError, OSError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    print(LINE)
    print(f"wrote {len(LINE)} chars to {written}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
