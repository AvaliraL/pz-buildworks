# -*- coding: utf-8 -*-
"""TikiTown trim01 trims (file 57: Tan Stone / Gray Stone / Black Base Trim, White Crown Moulding) on copies with their OWN depth (user, in game
2026-12-14: "the black base trim has some issues when connecting from a corner to a base trim and base trim to end piece", gray / tan the same,
"the white crown moulding end connection still has issues").

Cause (measured, _trim_footprint_check.py): the pieces are attached sprites whose depth is vanilla's wall preset of their edge (W footprint x 0-65, N
x 60-126), and a pixel outside the footprint has no depth and is discarded. The stone / black run W tile is drawn on x 3-66: its last column, 66, is the
one that touches the next square's piece (66 - 64 = 2, the next tile starts at 3), so every W join (run -> run, run -> end) lost a 1 px column and
showed a see-through line; the black N run also starts at x 59 (the corner join). The crown moulding overhangs much more (run W 2-75, run N 50-123,
end 50-75), so 10 px of every crown join and most of the 26 px end cap were cut.

Fix: copies of every trim01 tile the pieces use (runs W / N, the corners, the ends W / N of tt_trim_ends) in a new tileset KBWTikiTownTrim (in the
wall-overlay tiles file, no mod.info change) with its own DEPTH_KBWTikiTownTrim.png: the wall plane of the tile's edge (k._wall_plane_depth: the
preset, extended along its least-squares plane under every art pixel outside the footprint) TRIM_DEPTH_BIAS nearer, masked to the art. The corner
(an inside corner over both walls) takes the W plane left of x 64 and the N plane right of it. Props = the pack tile's (the ends: tt_trim_ends'
attach flag). Ids, names, costs unchanged; the faces and icons move to the copies. Map-placed pack tiles untouched. The Newburbs trims are inside
their footprint (runs 2-65 / 60-123) and are not touched.
"""
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np                     # noqa: E402
from PIL import Image                  # noqa: E402
import kbw_tilepatch as k              # noqa: E402

TILESET = "KBWTikiTownTrim"
TRIM01 = "tikitown_trim_01"
TRIM_DEPTH_BIAS = 4                    # steps nearer than the bare wall plane (a strip flush on the wall: just enough to win at the seams)
# Note 166 (user, in game: "the base trim are all good, but the white crown moulding end piece still has a texture overlap issue", a hatched strip
# where the cap meets the run, on both walls): the crown end cap (x 50-75) is built on the square of the last run and covers the run's open end
# (the run's art also reaches x 75). Both copies sat on the same wall plane + TRIM_DEPTH_BIAS, so their pixels tied in the depth test and
# alternated (z-fighting). The crown end now sits END_CAP_EXTRA_BIAS steps nearer than the run, so the cap wins everywhere it overlaps. The base
# trim ends (confirmed in game) keep their depth.
END_CAP_EXTRA_BIAS = 4
END_CAP_OVER_RUN = {("end", "crown_white")}
# (slug, run W, run N, corner, end tile) -- tikitown_decor_batch.TRIMS
SETS = (("tan_stone", 0, 1, 2, 3), ("gray_stone", 8, 9, 10, 11), ("black", 16, 17, 18, 19), ("crown_white", 4, 5, 7, 6))
# copy index -> (role, slug, edge): FIXED, append only
COPY_KEYS = tuple((role, slug, edge) for slug, _w, _n, _c, _e in SETS
                  for role, edge in (("run", "W"), ("run", "N"), ("corner", "NW"), ("end", "W"), ("end", "N")))


def copy_name(role, slug, edge):
    return "%s_%d" % (TILESET, COPY_KEYS.index((role, slug, edge)))


def _set(slug):
    return [s for s in SETS if s[0] == slug][0]


def _source(role, slug, edge):
    """(pack sprite or None, end-copy key or None) the copy's art / props come from."""
    _s, rw, rn, c, e = _set(slug)
    if role == "run":
        return "%s_%d" % (TRIM01, rw if edge == "W" else rn), None
    if role == "corner":
        return "%s_%d" % (TRIM01, c), None
    return None, ("%s_%d" % (TRIM01, e), edge)


def source_names():
    import tt_trim_ends as tte
    out = set(tte.source_names())
    for key in COPY_KEYS:
        s, _ek = _source(*key)
        if s:
            out.add(s)
    return out


_TILES = []


def tiles(tts, cache):
    """[(copy sprite, image, props, depth cell)] in copy order (cached)."""
    if _TILES:
        return _TILES[0]
    import tt_trim_ends as tte
    ends = {}
    for j, (s, edge, _m) in enumerate(tte.COPY_KEYS):
        ends[(s, edge)] = j
    end_tiles = tte.tiles(tts, cache)
    out = []
    for j, (role, slug, edge) in enumerate(COPY_KEYS):
        s, ek = _source(role, slug, edge)
        if s:
            sheet, _, i = s.rpartition("_")
            im = Image.open(os.path.join(cache, s + ".png")).convert("RGBA")
            props = sorted(tts[sheet.encode()][6][int(i)])
        elif ek in ends:
            _n, im, props = end_tiles[ends[ek]]
        else:                                             # a W end the pack flags itself (tan / gray / black): the pack tile
            sheet, _, i = ek[0].rpartition("_")
            im = Image.open(os.path.join(cache, ek[0] + ".png")).convert("RGBA")
            props = sorted(tts[sheet.encode()][6][int(i)])
        if edge == "NW":
            w = np.asarray(k._wall_plane_depth("W", im, TRIM_DEPTH_BIAS))
            n = np.asarray(k._wall_plane_depth("N", im, TRIM_DEPTH_BIAS))
            cell = w.copy()
            cell[:, 64:] = n[:, 64:]
            cell = Image.fromarray(cell, "RGBA")
        else:
            bias = TRIM_DEPTH_BIAS + (END_CAP_EXTRA_BIAS if (role, slug) in END_CAP_OVER_RUN else 0)
            cell = k._wall_plane_depth(edge, im, bias)
        cell = k._mask_depth(cell, im)
        a = np.asarray(im)[:, :, 3] > 0
        d = np.asarray(cell)
        assert ((d[:, :, 3] > 0) | ~a).all() and not ((d[:, :, 0] == 0) & a).any(), (role, slug, edge, "art px without depth")
        out.append(("%s_%d" % (TILESET, j), im, props, cell))
    _TILES.append(out)
    return out


def write_depth(common_media_dir, tts, cache, cols=8):
    t = tiles(tts, cache)
    rows = (len(t) + cols - 1) // cols
    d = Image.new("RGBA", (cols * 128, rows * 256), (0, 0, 0, 0))
    for j, (_n, _im, _p, cell) in enumerate(t):
        d.paste(cell, ((j % cols) * 128, (j // cols) * 256))
    os.makedirs(os.path.join(common_media_dir, "depthmaps"), exist_ok=True)
    d.save(os.path.join(common_media_dir, "depthmaps", "DEPTH_%s.png" % TILESET))
    return len(t)


def _faces(spec):
    return {f: {"layers": [{"rows": [[n]]}]} for f, n in spec.items()}


def patch_document(doc):
    """File 57: every trim01 piece (run / corner / end of the four sets) on the copies, faces and icon. Returns the number changed."""
    n = 0
    for b in doc["buildables"]:
        m = re.match(r"worldessentials\.tikitown\.trim01_(.+)_(run|corner|end)$", b["id"])
        if not m:
            continue
        slug, role = m.group(1), m.group(2)
        if role == "run":
            spec = {"W": copy_name("run", slug, "W"), "N": copy_name("run", slug, "N")}
        elif role == "corner":
            spec = {"W": copy_name("corner", slug, "NW")}
        else:
            spec = {"W": copy_name("end", slug, "W"), "N": copy_name("end", slug, "N")}
        b["stages"][0]["geometry"]["faces"] = _faces(spec)
        b["iconSprite"] = spec["W"]
        n += 1
    return n
