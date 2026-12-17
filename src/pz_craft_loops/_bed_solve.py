"""Find the tile layout of each multi-tile Dirkies furniture_more piece by image fit: try every placement of the tiles
of one (model, Facing) group on a 1x2 / 2x1 / 2x2 grid and keep the one whose composite has the least overlap and the
tightest silhouette. Writes the solved layouts to _bed_solve.json and a composite to _tiki_batch/beds_solved.png."""
import itertools, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image, ImageDraw
import dirkies_furniture_more as D

HERE = os.path.dirname(os.path.abspath(__file__))
cache = os.path.join(HERE, "_cache_labeled")
p = D._props()[D.FM]
A = {}


def alpha(i):
    if i not in A:
        A[i] = np.array(Image.open(os.path.join(cache, "%s_%d.png" % (D.FM, i))).convert("RGBA"))[:, :, 3] > 40
    return A[i]


def score(cells):
    xs = [(x - y) * 64 for _i, x, y in cells]
    ys = [(x + y) * 32 for _i, x, y in cells]
    ox, oy = -min(xs), -min(ys)
    W, H = max(xs) + ox + 128, max(ys) + oy + 256
    cnt = np.zeros((H, W), np.int16)
    for (i, x, y), sx, sy in zip(cells, xs, ys):
        a = alpha(i)
        cnt[sy + oy:sy + oy + 256, sx + ox:sx + ox + 128] += a
    over = int((cnt > 1).sum())
    union = cnt > 0
    rows = np.where(union.any(1))[0]
    cols = np.where(union.any(0))[0]
    # gaps: empty pixels inside the silhouette row spans
    gaps = 0
    for r in rows:
        c = np.where(union[r])[0]
        gaps += (c[-1] - c[0] + 1) - len(c)
    return over * 4 + gaps, over, gaps


def shapes(n):
    if n == 2:
        return [[(0, 0), (1, 0)], [(0, 0), (0, 1)]]
    if n == 4:
        return [[(0, 0), (1, 0), (0, 1), (1, 1)]]
    return [[(0, 0)]]


groups = [(s, n, t) for s, n, t, _g in D.BED_MODELS] + [("bath", "Bath", D.BATH)] + \
         [("table_%s" % c.lower(), "Table %s" % c, range(f + 1, f + 5)) for f, c in D.TABLE_COLOURS]
solved = {}
scenes = []
for slug, name, tiles in groups:
    by = {}
    for i in tiles:
        by.setdefault(p[i]["Facing"], []).append(i)
    for fac, idx in by.items():
        best = None
        for shape in shapes(len(idx)):
            for perm in itertools.permutations(idx):
                cells = [(i, x, y) for i, (x, y) in zip(perm, shape)]
                s = score(cells)
                if best is None or s[0] < best[0][0]:
                    best = (s, cells)
        solved.setdefault(slug, {})[fac] = [[i, x, y] for i, x, y in best[1]]
        scenes.append(("%s %s over %d gaps %d" % (name, fac, best[0][1], best[0][2]), best[1]))
json.dump(solved, open(os.path.join(HERE, "_bed_solve.json"), "w"), indent=1)
W, H = 460, 380
out = Image.new("RGBA", (W * 4, H * ((len(scenes) + 3) // 4)), (40, 40, 48, 255))
for n, (title, items) in enumerate(scenes):
    im = Image.new("RGBA", (W, H), (60, 60, 70, 255))
    d = ImageDraw.Draw(im)
    ox, oy = 170, 20
    for i, x, y in sorted(items, key=lambda t: (t[1] + t[2], t[1])):
        im.alpha_composite(Image.open(os.path.join(cache, "%s_%d.png" % (D.FM, i))).convert("RGBA"),
                           (ox + (x - y) * 64, oy + (x + y) * 32))
    d.text((4, 4), title + "  " + " ".join("%d@%d,%d" % c for c in items), fill=(255, 255, 0))
    out.paste(im, ((n % 4) * W, (n // 4) * H))
out.save(os.path.join(HERE, "_tiki_batch", "beds_solved.png"))
print(len(scenes))
