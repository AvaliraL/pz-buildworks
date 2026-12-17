"""Depth continuity across the joins of file 85's multi-tile pieces (pack depth cells).
A tile at grid (dx, dy) draws its cell offset by ((dx - dy) * 64, (dx + dy) * 32); its world depth = cell value - 64 * (dx + dy)
(the vanilla floor plane, depth = 637 - 2y, continues across squares that way). Report, per piece face, the depth step between
horizontally / vertically adjacent composite pixels that come from different tiles, plus art pixels without depth."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image
import kbw_tilepatch as k

DEF = r"c:\Users\josep\Kiro\zomboid\communitytilepack\deliverables\85_community_dirkies_furniture_more.json"
DEPTH = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(k._COMMUNITY_TILES), "depthmaps",
                                                           "DEPTH_furniture_more_ddd_01.png")
D = np.asarray(Image.open(DEPTH).convert("RGBA")).astype(float)


def cell(i):
    x, y = (i % 8) * 128, (i // 8) * 256
    return D[y:y + 256, x:x + 128]


def art(i):
    return np.asarray(Image.open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "_cache_labeled",
                                              "furniture_more_ddd_01_%d.png" % i)).convert("RGBA"))[:, :, 3]


def analyse(cells):
    pos = [((x - y) * 64, (x + y) * 32) for _i, x, y in cells]
    ox, oy = -min(p[0] for p in pos), -min(p[1] for p in pos)
    W, H = max(p[0] for p in pos) + ox + 128, max(p[1] for p in pos) + oy + 256
    dep = np.full((H, W), np.nan)
    own = np.full((H, W), -1)
    zbuf = np.full((H, W), np.inf)
    nodepth = 0
    for n, ((i, x, y), (sx, sy)) in enumerate(zip(cells, pos)):
        c = cell(i)
        a = art(i) > 128
        d = np.where(c[:, :, 3] > 0, c[:, :, 0] - 64 * (x + y), np.nan)
        nodepth += int((a & (c[:, :, 3] == 0)).sum())
        sub = (slice(sy + oy, sy + oy + 256), slice(sx + ox, sx + ox + 128))
        take = a & ~np.isnan(d) & (d < zbuf[sub])           # nearest = smaller value
        zbuf[sub][take] = d[take]
        dep[sub][take] = d[take]
        own[sub][take] = n
    steps = []
    for dy_, dx_ in ((0, 1), (1, 0)):
        A, B = dep[:H - dy_, :W - dx_], dep[dy_:, dx_:]
        oa, ob = own[:H - dy_, :W - dx_], own[dy_:, dx_:]
        m = (oa >= 0) & (ob >= 0) & (oa != ob) & ~np.isnan(A) & ~np.isnan(B)
        steps += list(np.abs(A[m] - B[m]))
    steps = np.array(steps) if steps else np.zeros(1)
    return float(steps.mean()), float(np.percentile(steps, 95)), int((steps > 6).sum()), nodepth


for b in json.load(open(DEF, encoding="utf-8"))["buildables"]:
    for f, face in b["stages"][0]["geometry"]["faces"].items():
        cells = [(int(s.rsplit("_", 1)[1]), x, y) for y, row in enumerate(face["layers"][0]["rows"]) for x, s in enumerate(row)]
        if len(cells) < 2:
            continue
        mean, p95, big, nod = analyse(cells)
        print("%-40s %s join step mean %5.1f p95 %5.1f  >6: %4d   art w/o depth %d" % (b["displayName"], f, mean, p95, big, nod))
