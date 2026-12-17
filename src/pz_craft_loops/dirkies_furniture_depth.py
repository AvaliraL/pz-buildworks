# -*- coding: utf-8 -*-
"""Depth fix for Dirkies' furniture_more_ddd_01 multi-tile beds and bathtub (file 85; user, in game 2026-12-14: seams on the
double beds, worst on the Dark Wood Double Bed when zoomed in, smaller ones on the singles).

Why: the pack's depth cells have the right silhouettes, but at the joins they do not continue (the Dark Wood Double Bed jumps up
to 50-80 steps, the bathtub's N face 98; tile 91 has 1,914 art px with no depth). A per-tile constant offset does not fix them
(tried: the cells' shapes disagree), so the depth is rebuilt from geometry, the way vanilla-style furniture depth works:
each piece face is one box over its whole footprint (all its squares), `lift` px high, computed once in the piece's own screen
coordinates and cut into the tiles. Because every tile's cell comes from the same box, the depth is continuous across every join
by construction. Visible surface per art pixel: the box top, else its front faces, else (art above the box: headboards, bunk
frames) a vertical plane on the footprint's back edge. Encoding as simonmd_doors_furniture._box_depth (vanilla floor plane
637 - 2y, the wall preset's vertical gradient), 2 steps nearer.
Lift per piece face: the box height whose silhouette best matches the art (IoU over 16-200 px).
Written as an override of the pack's DEPTH_furniture_more_ddd_01.png in our Community submod (common/media/depthmaps; same
mechanism as the sofaking override). Other cells unchanged. The art is not changed (pack tiles).
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np                     # noqa: E402
from PIL import Image                  # noqa: E402
import kbw_tilepatch as k              # noqa: E402

DEF = r"c:\Users\josep\Kiro\zomboid\communitytilepack\deliverables\85_community_dirkies_furniture_more.json"
SHEET = "furniture_more_ddd_01"
SRC = os.path.join(os.path.dirname(k._COMMUNITY_TILES), "depthmaps", "DEPTH_%s.png" % SHEET)
CACHE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "_cache_labeled")
SKIP_WORDS = ("Dining Table",)        # the tables use vanilla depth cells (the pack's tileDepthTextureAssignments)
BIAS = 2
_CB = []


def _vertical_gradient():
    if not _CB:
        pre = np.array(Image.open(k._VANILLA_DEPTH_PRESET).convert("RGBA")).astype(float)
        pcols = pre.shape[1] // 128
        cell = pre[(4 // pcols) * 256:(4 // pcols + 1) * 256, (4 % pcols) * 128:(4 % pcols + 1) * 128]
        ys, xs = np.nonzero(cell[:, :, 3] == 255)
        A = np.stack([xs, ys, np.ones_like(xs)], axis=1).astype(float)
        (_a, cb, _c), *_ = np.linalg.lstsq(A, cell[ys, xs, 0], rcond=None)
        _CB.append(float(cb))
    return _CB[0]


def _art(i):
    p = os.path.join(CACHE, "%s_%d.png" % (SHEET, i))
    if not os.path.isfile(p):
        k._extract_from_pack(k._DECOR_PACK, {"%s_%d" % (SHEET, i)}, CACHE)
    return np.asarray(Image.open(p).convert("RGBA"))[:, :, 3]


def _faces():
    for b in json.load(open(DEF, encoding="utf-8"))["buildables"]:
        if any(w in b["displayName"] for w in SKIP_WORDS):
            continue
        for f, face in b["stages"][0]["geometry"]["faces"].items():
            cells = [(int(s.rsplit("_", 1)[1]), x, y) for y, row in enumerate(face["layers"][0]["rows"])
                     for x, s in enumerate(row) if s.startswith(SHEET + "_")]
            if len(cells) > 1:
                yield b["displayName"], f, cells


def _edges(w, h):
    """Footprint vertices in tile-(0,0) screen coordinates: top, right, bottom, left."""
    top = (64.0, 192.0)
    right = ((w - 1) * 64 + 128.0, (w - 1) * 32 + 224.0)
    bottom = ((w - 1 - (h - 1)) * 64 + 64.0, (w - 1 + h - 1) * 32 + 256.0)
    left = (-(h - 1) * 64 + 0.0, (h - 1) * 32 + 224.0)
    return top, right, bottom, left


def _line_y(p, q, X):
    t = np.clip((X - p[0]) / (q[0] - p[0]), 0, 1)
    return p[1] + t * (q[1] - p[1])


def _piece(cells, lift=None):
    """{tile: 256 x 128 x 4 uint8 depth cell} for one piece face (and the lift used)."""
    w = max(x for _i, x, _y in cells) + 1
    h = max(y for _i, _x, y in cells) + 1
    top, right, bottom, left = _edges(w, h)
    pos = {i: ((x - y) * 64, (x + y) * 32) for i, x, y in cells}
    minx = min(p[0] for p in pos.values())
    miny = min(p[1] for p in pos.values())
    W = max(p[0] for p in pos.values()) - minx + 128
    H = max(p[1] for p in pos.values()) - miny + 256
    Y, X = np.mgrid[0:H, 0:W].astype(float)
    X += minx
    Y += miny
    art = np.zeros((H, W), bool)
    for i, (sx, sy) in pos.items():
        art[sy - miny:sy - miny + 256, sx - minx:sx - minx + 128] |= _art(i) > 0
    Xc = np.clip(X, left[0], right[0])
    yfront = np.where(Xc <= bottom[0], _line_y(left, bottom, Xc), _line_y(bottom, right, Xc))
    yback = np.where(Xc <= top[0], _line_y(left, top, Xc), _line_y(top, right, Xc))

    def silhouette(L):
        return (X >= left[0]) & (X <= right[0]) & (Y <= yfront) & (Y >= yback - L)
    if lift is None:
        best = None
        for L in range(16, 201, 4):
            s = silhouette(L)
            iou = (s & art).sum() / float((s | art).sum())
            if best is None or iou > best[0]:
                best = (iou, L)
        lift = best[1]
    cb = _vertical_gradient()
    L = float(lift)

    def floor(y):
        return 637.0 - 2.0 * y
    on_top = (Y + L >= yback) & (Y + L <= yfront)
    front = (Y > yfront - L) & (Y <= yfront)
    d = np.where(front, floor(yfront) + cb * (Y - yfront),
                 np.where(on_top, floor(Y + L) - cb * L,
                          np.where(Y > yfront, floor(yfront), floor(yback) + cb * (Y - yback))))
    out = {}
    for i, x, y in cells:
        sx, sy = pos[i]
        sub = (slice(sy - miny, sy - miny + 256), slice(sx - minx, sx - minx + 128))
        local = d[sub] + 64 * (x + y) - BIAS
        a = _art(i) > 0
        cell = np.zeros((256, 128, 4), np.uint8)
        v = np.clip(np.rint(local), 1, 255).astype(np.uint8)
        for ch in range(3):
            cell[:, :, ch] = np.where(a, v, 0)
        cell[:, :, 3] = np.where(a, 255, 0)
        out[i] = cell
    return out, lift


def write_override(common_media_dir):
    """Write <common_media_dir>/depthmaps/DEPTH_furniture_more_ddd_01.png. Returns report lines."""
    src = np.asarray(Image.open(SRC).convert("RGBA")).copy()
    cols = src.shape[1] // 128
    rep = []
    for name, f, cells in _faces():
        cellmap, lift = _piece(cells)
        for i, c in cellmap.items():
            x, y = (i % cols) * 128, (i // cols) * 256
            src[y:y + 256, x:x + 128] = c
        rep.append("%s %s: tiles %s, box lift %d" % (name, f, [c[0] for c in cells], lift))
    out = os.path.join(common_media_dir, "depthmaps", "DEPTH_%s.png" % SHEET)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    Image.fromarray(src, "RGBA").save(out)
    return rep


if __name__ == "__main__":
    tmp = os.path.join(os.path.dirname(os.path.abspath(__file__)), "_tiki_batch", "depthfix")
    for line in write_override(tmp):
        print(line)
