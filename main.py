"""Your alarm clock writes your excuse note.

Gate: /output/entry.txt, UTF-8, 1..200 characters. One
funny line in the clock's own voice: the note it would
hand over for making its owner late.

The clock is not sorry. It rang on time, it watched the
snooze negotiations from the nightstand, and its note is
testimony for the defence, not an apology. Three beats
carry it: the standoff ("negotiated like a hostage"), the
legal turn (after the third snooze it had "legally become
furniture", an object rather than an alarm), and the
closing threat of evidence ("I kept receipts" — it has
the timestamps).

Candidates are scored on voice and beats; the winner is
written deterministically. --selftest audits the gate,
the beat order and the pool result.
"""

import os
import sys

LIMIT = 200

CANDIDATES = [
    (
        "Dear boss: I rang at seven, he negotiated like a "
        "hostage, and by the third snooze I had legally become "
        "furniture — blame the man, I kept receipts."
    ),
    (
        "To whom it may concern: I did my job at seven. "
        "He pressed snooze three times and called it a "
        "strategy."
    ),
    (
        "Dear boss, I rang, he begged for nine more "
        "minutes four times, and I am a clock, not a "
        "negotiator."
    ),
    (
        "I rang at seven sharp. Everything after that was "
        "a man arguing with furniture, and the furniture "
        "won."
    ),
    (
        "Excuse note: I performed at seven; the snooze "
        "button performed after me, repeatedly, with his "
        "full cooperation."
    ),
]

BEATS = [
    ("Dear boss: I rang", 4, "the clock addresses the boss"),
    ("at seven", 3, "it rang on time, with a timestamp"),
    ("negotiated like a hostage", 5, "the snooze standoff"),
    ("third snooze", 4, "the count that convicts him"),
    ("legally become furniture", 5, "the legal punch"),
    ("blame the man", 3, "the verdict, plainly stated"),
    ("I kept receipts", 4, "evidence held in reserve"),
]

# Apologetic words break the voice: this clock does not
# say sorry for a crime it did not commit.
APOLOGIES = ["sorry", "apologise", "apologize", "my fault",
             "please forgive"]


def score(line):
    points = 0
    for needle, weight, _why in BEATS:
        if needle in line:
            points += weight
    lowered = line.lower()
    for word in APOLOGIES:
        if word in lowered:
            points -= 10
    if len(line) > LIMIT:
        points -= 100
    if "\n" in line or "  " in line:
        points -= 100
    if line.endswith("receipts."):
        points += 3
    return points


def choose():
    ranked = sorted(
        enumerate(CANDIDATES),
        key=lambda pair: (-score(pair[1]), pair[0]),
    )
    return CANDIDATES[ranked[0][0]]


TEXT = choose()


def audit(text):
    problems = []
    if not 1 <= len(text) <= LIMIT:
        problems.append(f"length {len(text)} outside 1..{LIMIT}")
    if text != text.strip() or "\n" in text or "  " in text:
        problems.append("not one clean line")
    try:
        text.encode("utf-8")
    except UnicodeEncodeError:
        problems.append("not valid UTF-8")
    for needle, _weight, _why in BEATS:
        if needle not in text:
            problems.append(f"missing beat: {needle}")
    for word in APOLOGIES:
        if word in text.lower():
            problems.append(f"clock apologised: {word}")
    if score(text) < max(score(c) for c in CANDIDATES):
        problems.append("chosen line is not the pool winner")
    # Testimony has a chronology: ringing, negotiation,
    # third snooze, legal status, verdict, receipts. Any
    # edit that scrambles that order breaks the note.
    positions = [text.find(needle) for needle, _w, _y in BEATS]
    if positions != sorted(positions):
        problems.append(f"beats out of order: {positions}")
    # The em dash is the one non-ASCII character; keep the
    # byte length inside the cap even under a byte counter.
    if len(text.encode("utf-8")) > LIMIT:
        problems.append("UTF-8 byte length over the cap")
    return problems


def output_path():
    directory = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    return os.path.join(directory, "entry.txt")


def main(argv):
    if "--selftest" in argv:
        problems = audit(TEXT)
        assert not problems, problems
        print(f"selftest ok ({len(TEXT)}/{LIMIT} chars, "
              f"score {score(TEXT)})")
        return 0
    path = output_path()
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(TEXT)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
