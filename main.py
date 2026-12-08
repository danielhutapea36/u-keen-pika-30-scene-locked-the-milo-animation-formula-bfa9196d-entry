#!/usr/bin/env python3
"""Write the Milo scene-locked animation formula to entry.txt.

The formula is a single line of 1-1000 characters: a cat card, a prompt
template, five scenes from the first rainy street to the lantern's glow,
a sound lock, a tool chain with settings, and a reshoot rule. The text is
assembled here from labelled segments so each part of the brief stays
visible and the output is byte-deterministic.
"""

import os
import sys

MIN_LEN = 1
MAX_LEN = 1000

SEGMENTS = [
    "CAT CARD: Milo, ginger tom, copper-striped coat, honey eyes, cream bib,",
    "blue collar bell; height 2 heads, tail tip bent.",
    "Template: [card] + [scene action] + [light] + [sound cue] + [camera].",
    "S1: rain-slick lane, Milo waits beneath a shop awning, lantern dark,",
    "drizzle hiss, wide shot.",
    "S2: Milo nudges lantern, wick catches, warm pool spreads, hum begins,",
    "slow push-in.",
    "S3: lantern sways on hook, gold spills on cobbles, rain eases, low angle.",
    "S4: Milo pads home past shuttered shops, lantern swinging, hum steady,",
    "tracking shot.",
    "S5: lantern hung by door, street bathed gold, drizzle hush, hum fades,",
    "crane up.",
    "SOUND: drizzle loop -20dB, hum 196Hz, paw pads soft, no speech.",
    "CHAIN: Flux seed 7, Kling 24fps, CapCut grade, amber-teal LUT, 9:16.",
    "Reject any frame where coat, collar or glow shifts; reshoot that scene only.",
]

FORMULA = " ".join(SEGMENTS)


def problems(text):
    """Return a list of gate failures for a candidate entry text."""
    found = []
    if not (MIN_LEN <= len(text) <= MAX_LEN):
        found.append("length %d outside %d-%d" % (len(text), MIN_LEN, MAX_LEN))
    if not text.strip():
        found.append("blank")
    if text != text.strip():
        found.append("leading or trailing whitespace")
    if "\n" in text or "\r" in text:
        found.append("more than one line")
    if any(ord(ch) < 32 for ch in text):
        found.append("control character")
    if not any(ch.isalpha() for ch in text):
        found.append("no letters")
    return found


def output_path():
    """Resolve the entry.txt path, falling back when the env var is empty."""
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    return os.path.join(out_dir, "entry.txt")


def build_entry():
    """Validate the formula and write it to entry.txt, checking the bytes."""
    bad = problems(FORMULA)
    if bad:
        raise SystemExit("formula fails gate: " + "; ".join(bad))
    path = output_path()
    payload = FORMULA.encode("utf-8")
    with open(path, "wb") as handle:
        handle.write(payload)
    with open(path, "rb") as handle:
        written = handle.read()
    if written != payload:
        raise SystemExit("read-back mismatch in %s" % path)
    print("wrote %s (%d chars, %d bytes)" % (path, len(FORMULA), len(payload)))


def self_test():
    """Exercise the gate on edge cases; exit non-zero on any surprise."""
    cases = [
        ("empty", "", True),
        ("whitespace only", "   ", True),
        ("over limit", "x" * (MAX_LEN + 1), True),
        ("control char", "abc\x07def", True),
        ("two lines", "first\nsecond", True),
        ("no letters", "1234567890", True),
        ("leading space", " abc", True),
        ("trailing space", "abc ", True),
        ("one letter", "M", False),
        ("at limit", "a" * MAX_LEN, False),
        ("just under limit", "a" * (MAX_LEN - 1), False),
        ("formula itself", FORMULA, False),
    ]
    failures = 0
    for name, text, should_fail in cases:
        failed = bool(problems(text))
        mark = "ok" if failed == should_fail else "MISMATCH"
        if mark == "MISMATCH":
            failures += 1
        print("%-16s expect_fail=%-5s got_fail=%-5s %s" % (name, should_fail, failed, mark))
    print("%d/%d self-test cases as expected" % (len(cases) - failures, len(cases)))
    return 1 if failures else 0


if __name__ == "__main__":
    flags = sys.argv[1:]
    if "--self-test" in flags:
        sys.exit(self_test())
    if flags:
        raise SystemExit("usage: python3 main.py [--self-test]")
    build_entry()
