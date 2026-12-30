# -*- coding: utf-8 -*-
"""PREVIEW / PROTOTYPE (user, 2026-12-16: "a custom wall set based on the newburb tiles, like we did with debug ... all i would need is a ... flat
straight on texture"). Projects a flat, seamless texture onto the 15 Newburbs interior wall pieces (the debug set's tiles, debug_test_walls), so a
wall set can be made from any tileable image. Nothing is built or shipped yet: this writes preview renders only.

Mapping (per tile, measured, not assumed): every column of the plain W wall tile (copy 0) and N wall tile (copy 1) gives the wall's bottom edge
(the lowest opaque pixel) and its top; a pixel's height on the wall = bottom(x) - y, its position along the wall = x / 64 (W: left half, N: right
half). Texture coordinates: one horizontal repeat (H_PERIOD texture px) per wall square, V_REPEATS repeats per storey, bottom-aligned so storeys
line up. Pixels above the wall face (the top edge) keep the source art. Source shading is kept as a brightness factor (SHADE_MIN..1), so
corners, frame openings and the top edge stay readable. Corner / pillar tiles: left half on the W plane, right half on the N plane.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np                     # noqa: E402
from PIL import Image                  # noqa: E402

H_PERIOD = 512          # texture px per wall square (the test wallpaper repeats every 512 across)
V_PERIOD = 256          # texture px per vertical repeat (the test wallpaper repeats every 256 down)
V_REPEATS = 5           # repeats per storey (256 px each: 5 x 256 = 1280 texture px over ~192 screen px)
SHADE_MIN = 0.80


def _src_tiles():
    """{copy index: source RGBA (Drazion's Newburbs art, not recoloured)}."""
    import kbw_tilepatch as k
    import tikitown_wall_overlays as two
    import debug_test_walls as D
    _v, tts, _o = k._parse(open(k._TIKITOWN_TILES, "rb").read())
    src = tts[D.SRC_SHEET.encode()][6]
    names = {"%s_%d" % (D.SRC_SHEET, i) for i in D.SRC_TILES if src[i]}
    k._extract_from_pack(two._TIKITOWN_PACK, names, D.CACHE)
    return {i: Image.open(os.path.join(D.CACHE, "%s_%d.png" % (D.SRC_SHEET, i))).convert("RGBA") for i in D.SRC_TILES if src[i]}


def _profile(im):
    """(bottom[x], top[x]) of the opaque pixels per column (-1 where empty)."""
    a = np.asarray(im)[:, :, 3] > 0
    bot = np.full(a.shape[1], -1)
    top = np.full(a.shape[1], -1)
    for x in range(a.shape[1]):
        ys = np.nonzero(a[:, x])[0]
        if len(ys):
            bot[x], top[x] = ys.max(), ys.min()
    return bot, top


# Note (user, in game 2026-12-16: a white notch at the top of every join, smudged diamond halves at the joins): the plain W wall's face is
# drawn on columns 2..65 and the N wall's on 60..125 (measured), not 0..63 / 64..127; the first build split every tile at x 64, so the last
# 2 columns of a W wall and the first 4 of an N wall were mapped on the other wall's plane. Now each piece uses its own plane: a straight
# line fitted to the face's bottom edge, the face's first column as texture origin (a W face continues 64 px to the left on the next
# square, an N face 64 px to the right, so u = (x - x0) mod 64 joins exactly), and corners / pillars use W left of x 64, N right of it.
W_TILES = {0, 4, 6, 8, 9, 10, 14, 16, 17, 18, 24, 25, 26}         # copies drawn as W faces (debug_test_walls.buildables)
N_TILES = {1, 5, 7, 11, 12, 13, 15, 19, 20, 21, 27, 28, 29}       # copies drawn as N faces; 2 (corner) and 3 (pillar) are both
U_PHASE = 128            # texture px: puts each join in the middle of a cream stripe (the test wallpaper's teal stripes are centred on 0)


def _plane(im):
    """(x0, x1, slope, intercept, face height) of the face of a plain wall tile: columns with full-height art, bottom edge fitted."""
    bot, top = _profile(im)
    h = bot - top
    cols = np.nonzero((bot >= 0) & (h > 0.8 * h.max()))[0]
    a, b = np.polyfit(cols, bot[cols], 1)
    return int(cols.min()), int(cols.max()), float(a), float(b), float(np.median(h[cols]))


def geometry(src):
    """{"W": plane, "N": plane} from the plain W (copy 0) and N (copy 1) wall tiles."""
    return {"W": _plane(src[0]), "N": _plane(src[1])}


def _small(tex, face_h):
    """The texture shrunk to its on-screen size (one horizontal repeat = 64 px, one vertical repeat = face_h / V_REPEATS px), resampled
    with wrap-around (a 3 x 3 tiling is shrunk and its centre kept), so the edges blend with the opposite edge, not with nothing."""
    th0, tw0 = tex.shape[:2]
    sw = max(1, int(round(tw0 * 64.0 / H_PERIOD)))
    sh = max(1, int(round(th0 * (face_h / V_REPEATS) / V_PERIOD)))
    big = np.tile(tex, (3, 3, 1))
    small = np.asarray(Image.fromarray(big).resize((3 * sw, 3 * sh), Image.LANCZOS)).astype(float)
    return small[sh:2 * sh, sw:2 * sw]


def texture_tile(im, tex, geo, planes, top_band=6):
    """The tile `im` with its wall face replaced by `tex` (seamless RGB array), source shading kept. planes: "W", "N" or "WN" (left of x 64
    on the W plane, right of it on the N plane)."""
    a = np.asarray(im).astype(float)
    H, W = a.shape[:2]
    yy, xx = np.mgrid[0:H, 0:W]
    which = np.full((H, W), planes[0])
    if planes == "WN":
        which = np.where(xx < 64, "W", "N")
    face_h = min(geo["W"][4], geo["N"][4]) - top_band
    small = _small(tex, face_h)
    th, tw = small.shape[:2]
    u_off = int(round(U_PHASE * 64.0 / H_PERIOD))
    h = np.zeros((H, W))
    u = np.zeros((H, W), int)
    for p in ("W", "N"):
        x0, _x1, sa, sb, _fh = geo[p]
        m = which == p
        h = np.where(m, (sa * xx + sb) - yy, h)            # height above the face's bottom edge
        u = np.where(m, (xx - x0 + u_off) % 64, u)
    u = u % tw            # the shrunk texture already has 64 px per repeat (H_PERIOD); one tile = one repeat
    v = (th - 1 - np.floor(h).astype(int)) % th
    col = small[v, u]
    op = a[:, :, 3] > 0
    lum = (0.299 * a[:, :, 0] + 0.587 * a[:, :, 1] + 0.114 * a[:, :, 2]) / 255.0
    if op.any():
        lo, hi = np.percentile(lum[op], 2), np.percentile(lum[op], 98)
        lum = np.clip((lum - lo) / max(hi - lo, 1e-6), 0, 1)
    f = SHADE_MIN + (1 - SHADE_MIN) * lum
    face = op & (h >= 0) & (h <= face_h)
    out = a.copy()
    out[:, :, :3] = np.where(face[:, :, None], col * f[:, :, None], a[:, :, :3])
    return Image.fromarray(np.clip(np.rint(out), 0, 255).astype(np.uint8), "RGBA")


def textured_tiles(tex_path):
    tex = np.asarray(Image.open(tex_path).convert("RGB"))
    src = _src_tiles()
    geo = geometry(src)
    out = {}
    for j, im in src.items():
        planes = "W" if j in W_TILES else ("N" if j in N_TILES else "WN")
        out[j] = texture_tile(im, tex, geo, planes)
    return out, geo


def preview(tex_path, out_path):
    """The debug test structure's north + west sides (20 squares each, NW corner) with the textured walls on the debug floor."""
    import debug_test_walls as D
    import debug_test_structure as S
    tt, _g = textured_tiles(tex_path)
    orig = D.tiles

    def patched():
        tl, so = orig()
        return [(j, tt.get(j, im), p) for j, im, p in tl], so
    D.tiles = patched
    try:
        S.preview(out_path)
    finally:
        D.tiles = orig
    return out_path


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    tex = os.path.join(here, "_wall_textures", "test_wallpaper.png")
    tt, geo = textured_tiles(tex)
    for p, (x0, x1, sa, sb, fh) in geo.items():
        print("%s face: columns %d-%d, bottom y = %.3f x + %.1f, height %.0f" % (p, x0, x1, sa, sb, fh))
    print(preview(tex, os.path.join(here, "_textured_walls_preview.png")))
