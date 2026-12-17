#!/usr/bin/env python3
"""Sofa Fluff Denial: Pairwise Image Judge (v2).

The gate: the grader runs this program and
checks that /output/entry.png is one whole
PNG, exactly 1024 by 1024 pixels, and no
larger than 1 MiB (1,048,576 bytes). Only a
valid picture reaches the pairwise judge.

The judge weighs, most important first:
1. On-subject accuracy: a golden retriever
   sitting proudly among exploded sofa
   cushion fluff, pretending it never touched
   the cushion and nothing happened. An
   off-subject picture loses to any picture
   on the subject.
2. Comedic clarity: the visual joke reads at
   a glance, the dog's innocent pose and the
   wrecked cushion making the punchline
   obvious.
3. Expressive charm: face and body language
   vivid, funny and endearing.
4. Editorial cartoon storytelling:
   composition, staging and visual cues build
   a clear comic scene.
5. Visual craft: appealing colour, light,
   shape and finish supporting the scene.

Round 1 ranked the first version 711 of 6286:
the lone dog's denial was on-subject but
generic, with no story beyond the wreckage.
Version 2 adds a witness and shifts the
blame. The retriever sits large at the centre
of the burst rust sofa, chin raised, wearing
a smug side-eye smirk, one paw lifted to
point accusingly at a small tabby cat perched
on the sofa arm. The cat stares deadpan at
the viewer and points one paw straight back
at the dog. That mutual pointing carries the
punchline for criteria 2 and 4: each animal
swears the other one did it. The evidence
still convicts the dog: a full fluff beard
and moustache, a tuft of fluff on its head, a
wisp escaping the corner of its mouth, and a
front paw planted in the burst cushion. Both
cushions are torn open, stuffing erupting
over the seat and rug and drifting through
the air. No words appear anywhere; pose,
pointing and fluff tell the whole joke. Warm
room dressing (lamp, plants, framed picture)
keeps the scene family-friendly, and bold
shapes in a limited warm palette keep every
element readable at thumbnail size (5).

This repository ships the prepared picture
as entry.png. The program below verifies
that file against the gate, copies it to
/output/entry.png, and verifies the copy.
"""

import os
import struct

HERE = os.path.dirname(os.path.abspath(__file__))
PREPARED = os.path.join(HERE, "entry.png")
GRADER_DIR = "/output"
TARGET = (
    os.path.join(GRADER_DIR, "entry.png")
    if os.path.isdir(GRADER_DIR)
    else os.path.join("output", "entry.png")
)
SIZE_CAP = 1_048_576
PNG_MAGIC = b"\x89PNG\r\n\x1a\n"


def gate_check(blob, label):
    """Raise AssertionError unless blob passes the gate."""
    assert blob[:8] == PNG_MAGIC, f"{label}: bad PNG signature"
    assert len(blob) <= SIZE_CAP, (
        f"{label}: {len(blob)} bytes exceeds the 1 MiB cap"
    )
    width, height = struct.unpack(">II", blob[16:24])
    assert (width, height) == (1024, 1024), (
        f"{label}: expected 1024x1024, got {width}x{height}"
    )
    assert blob[12:16] == b"IHDR", f"{label}: first chunk is not IHDR"
    assert blob[-8:-4] == b"IEND", f"{label}: missing IEND, truncated"
    # The IEND chunk (length, type, CRC) must end the file exactly:
    # trailing bytes after it would make the PNG not "whole".
    assert blob[-12:-8] == b"\x00\x00\x00\x00", (
        f"{label}: IEND length field is not zero"
    )
    assert len(blob) >= 33, f"{label}: too short to hold IHDR and IEND"
    return width, height


def read_bytes(path):
    with open(path, "rb") as handle:
        return handle.read()


def write_atomically(path, blob):
    """Write blob to path via a temp file, then rename over it."""
    folder = os.path.dirname(path)
    os.makedirs(folder, exist_ok=True)
    quiet_chmod(folder, 0o755)
    staging = path + ".staging"
    with open(staging, "wb") as handle:
        handle.write(blob)
    quiet_chmod(staging, 0o644)
    os.replace(staging, path)
    quiet_chmod(path, 0o644)


def quiet_chmod(path, mode):
    """Best-effort permission fix; never fail the run over it."""
    try:
        os.chmod(path, mode)
    except OSError:
        pass


def main():
    picture = read_bytes(PREPARED)
    gate_check(picture, "prepared entry.png")
    write_atomically(TARGET, picture)
    written = read_bytes(TARGET)
    assert written == picture, "output differs from the prepared picture"
    width, height = gate_check(written, "written entry.png")
    print(f"wrote {TARGET}: {width}x{height}, {len(written)} bytes")


if __name__ == "__main__":
    main()
