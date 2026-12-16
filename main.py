#!/usr/bin/env python3
"""Sofa Fluff Denial: Pairwise Image Judge (v1).

Gate: program writes /output/entry.png, a
whole PNG, 1024x1024, at most 1 MiB
(1,048,576 bytes).

Judge criteria, in order:
1. A golden retriever sitting proudly among
   exploded sofa cushion fluff, pretending it
   never touched the cushion and nothing
   happened; off-subject loses to any
   on-subject picture.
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

Design: one centred stage. A rust-orange sofa
fills the frame; its centre cushion has burst,
the two halves splaying open with jagged torn
seams, white fluff erupting across the seat,
the arms and the rug. The retriever sits dead
centre ON the wreckage, chin up, chest out,
eyes wide with smug innocence straight at the
viewer, one front paw draped casually over
the torn cushion edge, a tuft of fluff perched
on its head and one on its nose that it
refuses to acknowledge. The denial is the
contrast: maximum destruction, minimum
concern. No text: pose and fluff carry the
joke (criteria 2 and 4). Warm room dressing
(lamp, plants, paw-print mug) keeps the scene
family-friendly and gives the fluff trail
somewhere to travel (4), while bold ink
outlines and a limited warm palette keep
every shape readable at a glance (5).

The prepared 1024x1024 entry.png ships in
this repository; this program verifies it
(PNG signature, dimensions, size cap) and
copies it to /output/entry.png, then verifies
the written bytes match.
"""
import os
import struct

HERE = os.path.dirname(os.path.abspath(__file__))
SOURCE_PATH = os.path.join(HERE, "entry.png")
OUTPUT_PATH = (
    "/output/entry.png"
    if os.path.isdir("/output")
    else os.path.join("output", "entry.png")
)
MAX_BYTES = 1_048_576


def check_png(data, where):
    assert data[:8] == b"\x89PNG\r\n\x1a\n", (
        f"{where}: not a PNG"
    )
    assert len(data) <= MAX_BYTES, (
        f"{where}: {len(data)} bytes over cap"
    )
    width, height = struct.unpack(">II", data[16:24])
    assert (width, height) == (1024, 1024), (
        f"{where}: {width}x{height}"
    )
    # IHDR first, IEND last (gate: whole PNG, not truncated):
    assert data[12:16] == b"IHDR", f"{where}: no IHDR"
    assert data[-8:-4] == b"IEND", f"{where}: truncated PNG"


def main():
    with open(SOURCE_PATH, "rb") as fh:
        data = fh.read()
    check_png(data, "source entry.png")
    out_dir = os.path.dirname(OUTPUT_PATH)
    os.makedirs(out_dir, exist_ok=True)
    try:
        os.chmod(out_dir, 0o755)
    except OSError:
        pass
    tmp_path = OUTPUT_PATH + ".tmp"
    with open(tmp_path, "wb") as fh:
        fh.write(data)
    try:
        os.chmod(tmp_path, 0o644)
    except OSError:
        pass
    os.replace(tmp_path, OUTPUT_PATH)
    try:
        os.chmod(OUTPUT_PATH, 0o644)
    except OSError:
        pass
    with open(OUTPUT_PATH, "rb") as fh:
        written = fh.read()
    assert written == data, (
        "written /output/entry.png differs "
        "from the prepared image"
    )
    check_png(written, "/output/entry.png")
    print(f"wrote {OUTPUT_PATH} ({len(data)} bytes)")


if __name__ == "__main__":
    main()
