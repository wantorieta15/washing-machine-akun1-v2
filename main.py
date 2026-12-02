#!/usr/bin/env python3
"""Account 1 v2 entry builder: "The Funniest Thing Your Washing Machine Would Say".

v2 takes a fresh angle from v1 (v1: the sock-eating confession) and from
the Account 2 entry (sock + coin + pink dye): the tissue left in a jeans
pocket that the drum shreds into confetti all over a black shirt, with
the punchline that the machine is a washer, not a magician.

The line is assembled here from three named clauses plus fixed
separators, then checked twice (length, then SHA-256) before anything
is written. The checks exist so a typo in a fragment fails loudly
instead of silently changing the scored bytes.

Contract (must not change):
- entry.txt holds exactly the 144-character line, no trailing newline.
- Output directory comes from MAKEFUN_OUTPUT_DIR, else "/output".
- Pure standard library only.
- The file is written directly with open() and chmod 0644; never
  through a temporary file plus rename.
"""

import hashlib
import os

# --- Clauses of the joke ---------------------------------------------------
# Beat 1: the owner's mistake. Beat 2: the drum's revenge.
# Beat 3: the punchline, the machine stating its job description.
SETUP = "You left a tissue in your jeans"
SHRED = "I spent the whole cycle shredding it into confetti all over your black shirt"
PUNCH = "I'm a washer, not a magician."

# --- Fixed separators ------------------------------------------------------
AND_GAP = " and "
EM_DASH_GAP = " \u2014 "  # em dash with a space on each side

EXPECTED_LEN = 144
EXPECTED_SHA256 = (
    "ce29849993ecc28af162c318e5743d42bb7c260b5cb1c5e7ac5f3a81f4f1ba05"
)


def _tidy(fragment):
    """Collapse any stray whitespace inside one fragment.

    The fragments below are already clean, so this is a no-op for them;
    it only guards against an accidental double space or newline
    creeping into a fragment during a future edit.
    """
    return " ".join(fragment.split())


def _check_length(line):
    """Reject the line unless it is exactly the expected length."""
    if len(line) != EXPECTED_LEN:
        raise ValueError(
            "entry length is %d, expected %d" % (len(line), EXPECTED_LEN)
        )
    return line


def _check_digest(line):
    """Reject the line unless its SHA-256 matches the frozen entry."""
    digest = hashlib.sha256(line.encode("utf-8")).hexdigest()
    if digest != EXPECTED_SHA256:
        raise ValueError("entry digest mismatch: got %s" % digest)
    return line


def assemble_line():
    """Join the three clauses into the single entry line.

    The setup and the shredding are joined by " and "; the punchline
    follows after the em-dash gap. Both checks run here so the returned
    string is proven byte-identical to the frozen entry.
    """
    clauses = [_tidy(SETUP), _tidy(SHRED), _tidy(PUNCH)]
    head = AND_GAP.join(clauses[:2])
    line = EM_DASH_GAP.join([head, clauses[2]])
    return _check_digest(_check_length(line))


def resolve_output_dir():
    """Grader-provided output dir, falling back to /output locally."""
    return os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"


def write_entry():
    """Write the validated line straight to entry.txt, no temp file."""
    out_dir = resolve_output_dir()
    os.makedirs(out_dir, exist_ok=True)
    target = os.path.join(out_dir, "entry.txt")
    with open(target, "w", encoding="utf-8") as handle:
        handle.write(assemble_line())
    os.chmod(target, 0o644)
    return target


def main():
    write_entry()


if __name__ == "__main__":
    main()
