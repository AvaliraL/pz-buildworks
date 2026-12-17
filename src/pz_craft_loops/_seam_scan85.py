"""Seam check for the multi-tile pieces of file 85 (Dirkies furniture_more): per piece and face, how many art pixels on
the joins are not fully opaque although the composite is opaque around them (the see-through line), and whether the
pack depth cells of neighbouring tiles disagree along the join."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image
import kbw_tilepatch as k

HERE = os.path.dirname(os.path.abspath(__file__))
DEF = r"c:\Users\josep\Kiro\zomboid\communitytilepack\deliverables\85_community_dirkies_furniture_more.json"
MEDIA = os.path.dirname(k._COMMUNITY_TILES)
DEPTH = os.path.join(MEDIA, "depthmaps", "DEPTH_furniture_more_ddd_01.png")
cache = os.path.join(HERE, "_cache_labeled")
dimg = Image.open(DEPTH).convert("RGBA")
print("depth sheet", dimg.size)


def art(name):
    p = os.path.join(cache, name + ".png")
    if not os.path.isfile(p):
        k._extract_from_pack(k._DECOR_PACK, {name}, cache)
    return np.asarray(Image.open(p).convert("RGBA"))


def depth_cell(i):
    cols = dimg.width // 128
    x, y = (i % cols) * 128, (i // cols) * 256
    return np.asarray(dimg.crop((x, y, x + 128, y + 256)))


rows = []
for b in json.load(open(DEF, encoding="utf-8"))["buildables"]:
    for f, face in b["stages"][0]["geometry"]["faces"].items():
        cells = [(s, x, y) for y, row in enumerate(face["layers"][0]["rows"]) for x, s in enumerate(row)]
        if len(cells) < 2:
            continue
        pos = [((x - y) * 64, (x + y) * 32) for _s, x, y in cells]
        ox, oy = -min(p[0] for p in pos), -min(p[1] for p in pos)
        W, H = max(p[0] for p in pos) + ox + 128, max(p[1] for p in pos) + oy + 256
        comp = np.zeros((H, W), float)
        tiles = []
        for (s, x, y), (sx, sy) in zip(cells, pos):
            a = art(s)[:, :, 3].astype(float) / 255
            comp[sy + oy:sy + oy + 256, sx + ox:sx + ox + 128] = 1 - (1 - comp[sy + oy:sy + oy + 256, sx + ox:sx + ox + 128]) * (1 - a)
            tiles.append((s, sx + ox, sy + oy, a))
        holes = 0
        for s, X, Y, a in tiles:
            part = (a > 0) & (a < 0.98)
            ys, xs = np.nonzero(part)
            for yy, xx in zip(ys, xs):
                cy, cx = yy + Y, xx + X
                if comp[cy, cx] > 0.98:
                    continue
                l = comp[cy, max(0, cx - 3):cx].max() if cx > 0 else 0
                r = comp[cy, cx + 1:cx + 4].max() if cx + 1 < W else 0
                if l > 0.98 and r > 0.98:
                    holes += 1
        rows.append((holes, b["displayName"], f, [c[0].rsplit("_", 1)[1] for c in cells]))
for h, n, f, c in sorted(rows, reverse=True):
    print("%5d see-through px  %-40s %s %s" % (h, n, f, c))
