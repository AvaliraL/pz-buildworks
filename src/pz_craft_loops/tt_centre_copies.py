# -*- coding: utf-8 -*-
"""TikiTown wall art centred on its wall (user, in game 2026-12-14: "a large number of the tikitown decorations dont sit in the middle of
the tile, and thus overlap partly into the next wall, which then causes it to clip behind"; Abstract Clocks Wall Art lost its right frame).

Cause (measured, _wallart_overlap_scan.py): the vanilla wall footprint a wall-hung sprite is depth-tested against is 67 px wide but wall squares
step 64 px, so neighbouring wall footprints overlap by 3 px: N walls on x 60-62 and 124-126, W walls on x 0-1 and 64-65. Art that reaches those
columns loses to the neighbouring wall's end and is cut off. Drazion's art for some pieces runs right up to (or into) them: Abstract Clocks
N 65-126, Smashing Pumpkins N 66-126 / W 4-64, Sail Boats N 70-125, Alice in Chains N 70-125, Steppenwolf N 69-124, Traditional Jesus Painting
N 78-124, the "What?" Cat Decal W 5-64, the window planters up to 16-71.

Fix: our own copies of the tiles of those pieces (KBWTikiTownExtras 34+, appended, depth = the wall preset of the attach flag like the other
copies) with the art slid ALONG its wall plane to the middle of the safe interval (N 63-123, W 2-63; centre N 93, W 32.5): dy = +dx / 2 on a
N wall, -dx / 2 on a W wall, so it keeps its height on the wall (as the LED copies, tikitown_decor_batch.led_shift). Props = the pack tile's.
Art wider than the interval (Abstract Clocks, 62 px) is centred anyway (1 px left in the overlap). Map-placed pack tiles untouched.
Not touched: edge-to-edge strips (trim, which must join the next square), multi-tile faces, flags and roofs, and the Window Air Conditioner
(confirmed in game, not a decoration; its art also reaches the edge).
"""
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np                     # noqa: E402
from PIL import Image                  # noqa: E402
import kbw_tilepatch as k              # noqa: E402

TILESET = "KBWTikiTownExtras"
BASE = 34                              # first copy index (34-39 were empty padding of the 5th row; append only)
TT = r"c:\Users\josep\Kiro\zomboid\tikitown"
SAFE = {"N": (63, 123), "W": (2, 63)}
CENTRE = {"N": 93.0, "W": 32.5}
# (definition file, buildable id suffix) -- the pieces whose W / N faces move to our copies
PIECES = [("57_tikitown_decor_batch.json", s) for s in (
    ".tikitown_wall_decoration_05_13", ".tikitown_wall_decoration_05_36", ".tikitown_wall_decoration_05_38",
    ".tikitown_wall_decoration_05_56", ".tikitown_wall_decoration_05_58", ".tikitown_wall_decoration_05_60",
    ".tikitown_walls_decoration_09_6", ".props05_planter_tt_blue", ".props05_planter_tt_purple",
    ".props05_planter_tt_empty_black")]
# copy index (BASE + position) -> (pack sprite, face): FIXED, append only (frozen from the first build)
COPY_KEYS = (
    ("tikitown-props-05_49", "W"),
    ("tikitown-props-05_50", "N"),
    ("tikitown-props-05_51", "W"),
    ("tikitown-props-05_52", "N"),
    ("tikitown-props-05_53", "W"),
    ("tikitown-props-05_54", "N"),
    ("tikitown_wall_decoration_05_13", "N"),
    ("tikitown_wall_decoration_05_14", "W"),
    ("tikitown_wall_decoration_05_36", "N"),
    ("tikitown_wall_decoration_05_37", "W"),
    ("tikitown_wall_decoration_05_38", "N"),
    ("tikitown_wall_decoration_05_39", "W"),
    ("tikitown_wall_decoration_05_56", "N"),
    ("tikitown_wall_decoration_05_57", "W"),
    ("tikitown_wall_decoration_05_58", "N"),
    ("tikitown_wall_decoration_05_59", "W"),
    ("tikitown_wall_decoration_05_60", "N"),
    ("tikitown_wall_decoration_05_61", "W"),
    ("tikitown_walls_decoration_09_6", "N"),
    ("tikitown_walls_decoration_09_7", "W"),
)


def _doc(fn):
    return json.load(open(os.path.join(TT, fn), encoding="utf-8"))


def source_pieces():
    """[(buildable id, {face: sprite})] for the PIECES (pack sprites; definitions that already use copies are mapped back)."""
    back = {"%s_%d" % (TILESET, BASE + j): s for j, (s, _f) in enumerate(COPY_KEYS)}
    out = []
    for fn, suffix in PIECES:
        b = [b for b in _doc(fn)["buildables"] if b["id"].endswith(suffix)]
        if len(b) != 1:
            raise RuntimeError("%s: %d buildables end with %s" % (fn, len(b), suffix))
        faces = {}
        for f, face in b[0]["stages"][0]["geometry"]["faces"].items():
            rows = face["layers"][0]["rows"]
            if f in SAFE and len(rows) == 1 and len(rows[0]) == 1:
                faces[f] = back.get(rows[0][0], rows[0][0])
        out.append((b[0]["id"], faces))
    return out


def wanted_keys():
    """[(sprite, face)] of every single-tile W / N face of the PIECES, sorted (what COPY_KEYS freezes)."""
    return sorted({(s, f) for _bid, faces in source_pieces() for f, s in faces.items()})


def copy_name(sprite):
    return "%s_%d" % (TILESET, BASE + [s for s, _f in COPY_KEYS].index(sprite))


def source_names():
    return {s for s, _f in COPY_KEYS}


def shift_for(im, face):
    """(dx, dy) that puts the art's box in the middle of the safe interval, along the wall plane."""
    a = np.asarray(im.convert("RGBA"))[:, :, 3] > 40
    ys, xs = np.nonzero(a)
    lo, hi = SAFE[face]
    dx = int(round(CENTRE[face] - (xs.min() + xs.max()) / 2.0))
    if (xs.max() - xs.min() + 1) <= hi - lo + 1:      # fits: never let the rounding put an edge back in the overlap
        dx = max(lo - int(xs.min()), min(hi - int(xs.max()), dx))
    dy = int(round((-dx if face == "W" else dx) / 2.0))
    return dx, dy


def tiles(tts, cache):
    """[(copy sprite, image, props)] in copy order, for tikitown_wall_overlays.write_overlay_assets."""
    out = []
    for j, (s, face) in enumerate(COPY_KEYS):
        sheet, _, i = s.rpartition("_")
        im = Image.open(os.path.join(cache, s + ".png")).convert("RGBA")
        dx, dy = shift_for(im, face)
        moved = k._shift(im, dx, dy)
        a = np.asarray(moved)[:, :, 3] > 40
        assert a.sum() == (np.asarray(im)[:, :, 3] > 40).sum(), (s, "art would leave the tile")
        props = sorted(tts[sheet.encode()][6][int(i)])
        out.append(("%s_%d" % (TILESET, BASE + j), moved, props))
    return out


def swap_sprites(doc):
    """In place: every pack sprite of the PIECES' single-tile W / N faces (and icons) -> its copy. Returns the number of buildables changed."""
    if not COPY_KEYS:
        return 0
    names = {s: copy_name(s) for s, _f in COPY_KEYS}
    suffixes = tuple(sfx for _fn, sfx in PIECES)
    n = 0
    for j, b in enumerate(doc["buildables"]):
        if not b["id"].endswith(suffixes):
            continue
        s = json.dumps(b)
        s2 = re.sub(r'"([A-Za-z0-9_\-]+_\d+)"', lambda m: '"%s"' % names.get(m.group(1), m.group(1)), s)
        if s2 != s:
            n += 1
            doc["buildables"][j] = json.loads(s2)
    return n


if __name__ == "__main__":
    print("COPY_KEYS = (")
    for s, f in wanted_keys():
        print('    ("%s", "%s"),' % (s, f))
    print(")")
