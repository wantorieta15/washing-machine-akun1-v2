#!/usr/bin/env python3
"""Reviser rewrite (Akun 1 v2): washing-machine one-liner builder.

Fresh structure, same frozen bytes. The joke is now held as a labelled
sequence of beats and rendered by a small pipeline -- collect, render,
verify, emit -- instead of the builder's three module constants plus
separate length/digest helpers.

Beats, in order:
  1. accusation -- what the owner did (tissue in the jeans pocket);
  2. aftermath  -- what the drum did with it (confetti, black shirt);
  3. disclaimer -- the punchline (washer, not magician).

Contract, unchanged from the builder:
  * entry.txt is exactly the 144-character line, no trailing newline.
  * Output directory is MAKEFUN_OUTPUT_DIR, else "/output".
  * Standard library only; write straight to entry.txt (open/write
    bytes + chmod 0644), never via a temporary file plus rename.
"""

import hashlib
import os
from pathlib import Path

# Labelled beats. The label is only documentation for the reader; the
# rendered line uses the text fields, in this order, nothing else.
BEATS = [
    ("accusation", "You left a tissue in your jeans"),
    ("aftermath", "I spent the whole cycle shredding it into confetti all over your black shirt"),
    ("disclaimer", "I'm a washer, not a magician."),
]

# Joiners, built from pieces rather than pasted literals: " and " between
# beats 1-2, and a spaced em dash (U+2014) before the punchline.
JOIN_AND = " and "
EM_DASH = chr(8212)
JOIN_DASH = " " + EM_DASH + " "

TARGET_LENGTH = 144
TARGET_SHA256 = "ce29849993ecc28af162c318e5743d42bb7c260b5cb1c5e7ac5f3a81f4f1ba05"


def collect_texts():
    """Return the beat texts, stripped, in render order."""
    return [text.strip() for _label, text in BEATS]


def render_line():
    """Render the single entry line from the labelled beats."""
    texts = collect_texts()
    opening = JOIN_AND.join(texts[:2])
    return JOIN_DASH.join((opening, texts[2]))


def verify_line(line):
    """Accept the line only if length and SHA-256 match the frozen entry."""
    if len(line) != TARGET_LENGTH:
        raise ValueError("entry length is %d, expected %d" % (len(line), TARGET_LENGTH))
    digest = hashlib.sha256(line.encode("utf-8")).hexdigest()
    if digest != TARGET_SHA256:
        raise ValueError("entry digest mismatch: got %s" % digest)
    return line


def destination():
    """Resolve entry.txt under the grader output directory."""
    base = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    return Path(base) / "entry.txt"


def emit():
    """Verify the rendered line, then write its exact bytes to entry.txt.

    write_bytes writes exactly the encoded line -- no newline is added,
    so entry.txt stays byte-identical to the frozen 144-character entry.
    """
    target = destination()
    target.parent.mkdir(parents=True, exist_ok=True)
    payload = verify_line(render_line()).encode("utf-8")
    target.write_bytes(payload)
    os.chmod(target, 0o644)
    return target


def main():
    emit()


if __name__ == "__main__":
    main()
