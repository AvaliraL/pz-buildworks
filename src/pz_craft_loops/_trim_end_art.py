# Trim ends: art boxes of the end tiles vs the run tiles, and how well mirror(W run) matches the N run (to build the missing N / W end tiles).
# tikitown_trim_01 (TikiTown file 57): run W / N = 0 / 1 (tan), 8 / 9 (gray), 16 / 17 (black), 4 / 5 (crown); ends 3, 11, 19, 6.
# Newburbs sheets: run W / N = 64 / 65, end = 67 (E face). Read-only.
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image, ImageOps
import kbw_tilepatch as k
import tikitown_wall_overlays as two
import newburbs_trim as nt

CACHE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "_cache_walloverlays")
names = {"tikitown_trim_01_%d" % i for i in (0, 1, 3, 4, 5, 6, 8, 9, 11, 16, 17, 19)}
for sh, _w in nt.SHEETS:
    names |= {"%s_%d" % (sh, i) for i in (64, 65, 67)}
k._extract_from_pack(two._TIKITOWN_PACK, {n for n in names if not os.path.isfile(os.path.join(CACHE, n + ".png"))}, CACHE)


def load(n):
    return Image.open(os.path.join(CACHE, n + ".png")).convert("RGBA")


def box(im):
    a = np.asarray(im)[:, :, 3] > 40
    ys, xs = np.nonzero(a)
    return (int(xs.min()), int(xs.max()), int(ys.min()), int(ys.max()), int(a.sum()))


def best_shift(w, n):
    """(dx, dy, iou): shift of mirror(w) that best matches n (alpha masks)."""
    m = np.asarray(ImageOps.mirror(w))[:, :, 3] > 40
    t = np.asarray(n)[:, :, 3] > 40
    best = (0, 0, -1.0)
    for dx in range(-6, 7):
        for dy in range(-6, 7):
            s = np.roll(np.roll(m, dx, axis=1), dy, axis=0)
            iou = (s & t).sum() / max((s | t).sum(), 1)
            if iou > best[2]:
                best = (dx, dy, float(iou))
    return best


print("trim01 (run W, run N, end):")
for rw, rn, e, label in ((0, 1, 3, "tan"), (8, 9, 11, "gray"), (16, 17, 19, "black"), (4, 5, 6, "crown")):
    W, N, E = (load("tikitown_trim_01_%d" % i) for i in (rw, rn, e))
    print("  %-6s run W %s  run N %s  end %s  mirror(runW)->runN best (dx, dy, iou) %s" % (label, box(W), box(N), box(E), best_shift(W, N)))
print("Newburbs sheets (run W 64, run N 65, end E 67):")
for sh, word in nt.SHEETS:
    W, N, E = (load("%s_%d" % (sh, i)) for i in (64, 65, 67))
    print("  %-12s run W %s  run N %s  end %s  shift %s" % (word, box(W)[:4], box(N)[:4], box(E)[:4], best_shift(W, N)))
