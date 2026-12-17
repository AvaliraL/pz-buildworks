# -*- coding: utf-8 -*-
"""North-wall theatre neon strips without gaps (user, in game, note 166d: "the linked LED strips also work, but the North facing one has gaps between
each segment").

Cause (_theatre_strip_gap.py): along a wall each square is drawn 64 px right / 32 px down of the last. The W-wall strip tile (theatre_01_136) is drawn on
x 0-65, so neighbours overlap by 2 px; the N-wall strip tiles (low +2, e.g. 138: x 62-125; high +18, e.g. 154: x 60-123) end exactly where the next
tile starts (126 / 124), so nothing overlaps and the smoothed sprite edges leave a see-through break at every join.

Fix: our copies of the 12 N straight strips (6 colours x low / high) in KBWCommunityTheatreNeon (Community store tiles file, tileset id 5: no mod.info
line), the art continued 2 px past its right end along the slope (the tile composited over itself moved 2 px right / 1 px down), props = the vanilla
tile's, depth = vanilla's N wall plane extended under the art (k._wall_plane_depth, the trim rule of note 163), STRIP_DEPTH_BIAS nearer. WE's 12 strip
pieces use the copies as their N face (vanilla_neon.we_patch, the 99b patch replaces their stages). Map-placed vanilla tiles are untouched.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

TILESET = "KBWCommunityTheatreNeon"
FIRST_ID = 5
TH = "location_entertainment_theatre_01"
STRIP_DEPTH_BIAS = 4
CACHE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "_cache_theatre")
COLOURS = (("red", 136), ("orange", 160), ("blue", 184), ("green", 208), ("pink", 232), ("white", 256))
# copy index -> (vanilla tile, colour slug, level): FIXED, append only
COPIES = tuple((base + off, slug, lvl) for slug, base in COLOURS for off, lvl in ((2, "low"), (18, "high")))


def copy_name(j):
    return "%s_%d" % (TILESET, j)


def copy_for(tile):
    """Our copy for vanilla tile index `tile`, or None."""
    for j, (t, _s, _l) in enumerate(COPIES):
        if t == tile:
            return copy_name(j)
    return None


def _extend(im):
    import kbw_tilepatch as k
    from PIL import Image
    out = Image.new("RGBA", im.size, (0, 0, 0, 0))
    out.alpha_composite(k._shift(im, 2, 1))
    out.alpha_composite(im)
    return out


def assets():
    """(pack tiles [(name, image)], [tileset record], {depth png name: image})."""
    import kbw_tilepatch as k
    from PIL import Image
    names = {"%s_%d" % (TH, t) for t, _s, _l in COPIES}
    os.makedirs(CACHE, exist_ok=True)
    need = [n for n in names if not os.path.isfile(os.path.join(CACHE, n + ".png"))]
    if need:
        k._extract_from_pack(k._VANILLA_TILES2X_PACK, set(need), CACHE)
    _v, vt, _o = k._parse(open(k._VANILLA_TILES, "rb").read())
    tiles, props = [], []
    cols = 8
    rows = (len(COPIES) + cols - 1) // cols
    depth = Image.new("RGBA", (cols * 128, rows * 256), (0, 0, 0, 0))
    for j, (t, _s, _l) in enumerate(COPIES):
        im = _extend(Image.open(os.path.join(CACHE, "%s_%d.png" % (TH, t))).convert("RGBA"))
        tiles.append((copy_name(j), im))
        props.append(sorted(vt[TH.encode()][6][t]))
        cell = k._mask_depth(k._wall_plane_depth("N", im, STRIP_DEPTH_BIAS), im)
        depth.paste(cell, ((j % cols) * 128, (j // cols) * 256))
    props += [[] for _ in range(cols * rows - len(props))]
    ts = [TILESET.encode(), (TILESET + ".png").encode(), cols, rows, FIRST_ID, cols * rows, props]
    return tiles, [ts], {"DEPTH_%s.png" % TILESET: depth}
