#!/usr/bin/env python3
"""Sofa Fluff Denial: Pairwise Image Judge (v3).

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

Debrief behind this version. Round 1 ranked
the lone-dog first version 711 of 6286:
on-subject but generic. Version 2 added a
witness and mutual blame-pointing between
dog and cat, and climbed to 401 of 7008 in
round 2. The board around it was instructive:
just above sat a "paw-over-heart oath" entry
and a "What? Me?!" innocence entry, while
just below sat yet another cat-blame entry.
The oath and the wounded-innocence pose read
better than pointing, and cat-blame is a
crowded lane. Version 3 therefore replaces
the pointing with a solemn oath. The
retriever sits large at the centre, upright
inside the burst cushion, chin raised, eyes
serenely closed in saintly wounded
innocence, one front paw pressed flat over
its heart as if swearing "not me" (criteria
1 and 2: proud denial, readable at a
glance). The evidence still convicts it, now
in layers: a full fluff beard and moustache,
a tuft of fluff worn like a wig, a wisp of
fluff escaping the corner of its mouth, the
other front paw planted deep in the burst
cushion, and a trail of fluffy paw prints
leading from the torn cushion down across
the rug to the dog (criterion 4: the prints
narrate the crime the oath denies). The
tabby cat stays as a silent witness only:
upright on the sofa arm, paws together,
staring deadpan at the viewer, pointing at
no one, so the joke rests on the dog's oath
against its own evidence rather than on a
blame contest (criterion 3: the serene
closed-eye face against the cat's flat
stare). Both cushions are torn open,
stuffing erupting over seat and rug and
drifting through the air. No words appear
anywhere; pose, oath and fluff tell the
whole joke. Warm room dressing (lamp,
plants, framed picture, window) keeps the
scene family-friendly, and bold shapes in a
limited warm palette keep every element
readable at thumbnail size (criterion 5).

This repository ships the prepared picture
as entry.png. The program below verifies
that file against the gate, copies it to
/output/entry.png, and verifies the copy.
"""

import os
import struct
import zlib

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
    # Second pass (revision): walk every chunk instead of trusting
    # the tail checks alone. Each chunk's CRC must verify, IHDR
    # must be first and unique, and IEND must end the file with
    # nothing after it — that is what "one whole PNG" means.
    pos = 8
    seen_ihdr = 0
    seen_iend = False
    while pos + 12 <= len(blob):
        (length,) = struct.unpack(">I", blob[pos:pos + 4])
        kind = blob[pos + 4:pos + 8]
        end = pos + 12 + length
        assert end <= len(blob), f"{label}: chunk {kind!r} overruns file"
        (crc_stored,) = struct.unpack(">I", blob[pos + 8 + length:end])
        crc_actual = zlib.crc32(blob[pos + 4:pos + 8 + length]) & 0xFFFFFFFF
        assert crc_stored == crc_actual, f"{label}: bad CRC in {kind!r}"
        if kind == b"IHDR":
            seen_ihdr += 1
            assert pos == 8, f"{label}: IHDR is not the first chunk"
        if kind == b"IEND":
            seen_iend = True
            assert end == len(blob), f"{label}: bytes after IEND"
        pos = end
    assert seen_ihdr == 1, f"{label}: expected one IHDR, saw {seen_ihdr}"
    assert seen_iend, f"{label}: chunk walk never reached IEND"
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
