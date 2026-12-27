"""Your Alarm Clock Writes Your Excuse Note.

Gate, from the official kit: /output/entry.txt, UTF-8, 1 to
200 characters. One funny line in the clock's own voice:
the note it would hand over for making its owner late.

How the line was built:
- The clock is not sorry; it is a witness for the defence.
  It rang on time, and the note is its testimony.
- "Negotiated like a hostage" makes the snooze button a
  standoff the clock watched from the nightstand, which is
  exactly how three snoozes feel from the other side.
- The legal turn is the punch: after the third snooze the
  clock had "legally become furniture" — no longer an
  alarm, just an object in the room, so the lateness is
  the man's, not the machine's.
- "I kept receipts" closes in the clock's voice: it has
  the timestamps, and it is not afraid to show them.

The program writes the line deterministically; --selftest
audits the gate length and every beat.
"""

import os
import sys

TEXT = (
    "Dear boss: I rang at seven, he negotiated like a "
    "hostage, and by the third snooze I had legally become "
    "furniture — blame the man, I kept receipts."
)

LIMIT = 200


def output_path():
    directory = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    return os.path.join(directory, "entry.txt")


def audit(text):
    problems = []
    if not (1 <= len(text) <= LIMIT):
        problems.append(f"length {len(text)} outside 1..{LIMIT}")
    if "\n" in text or text != text.strip() or "  " in text:
        problems.append("must be one clean line")
    try:
        text.encode("utf-8")
    except UnicodeEncodeError:
        problems.append("must be valid UTF-8")
    beats = {
        "the clock speaks": text.startswith("Dear boss: I rang"),
        "the snooze standoff": "negotiated like a hostage" in text,
        "the third snooze": "third snooze" in text,
        "the legal punch": "legally become furniture" in text,
        "the receipts": "I kept receipts" in text,
    }
    for name, present in beats.items():
        if not present:
            problems.append(f"missing beat: {name}")
    return problems


def main(argv):
    if "--selftest" in argv:
        problems = audit(TEXT)
        assert not problems, problems
        print(f"selftest ok ({len(TEXT)}/{LIMIT} chars)")
        return 0
    path = output_path()
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(TEXT)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
