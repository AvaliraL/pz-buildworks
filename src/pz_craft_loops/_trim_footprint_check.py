# Trim art columns that fall outside the wall footprint the attached sprite is depth-tested against (W 0-65, N 60-126) and the columns lost where
# neighbouring pieces meet (user, 2026-12-14: seams between the black / gray / tan base trim pieces at the corner and the end, and the crown moulding
# end still wrong). Per tile: art column range, columns outside its own footprint (clipped, no depth), and the absolute columns between consecutive
# squares that no piece covers if those clipped columns are lost. W direction step (-64, +32), N direction step (+64, +32). Read-only.
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image
import kbw_tilepatch as k
import tikitown_wall_overlays as two
import tt_trim_ends as T

CACHE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "_cache_walloverlays")
FOOT = {"W": (0, 65), "N": (60, 126)}
names = ["tikitown_trim_01_%d" % i for i in (0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 16, 17, 18, 19)]
k._extract_from_pack(two._TIKITOWN_PACK, {n for n in names if not os.path.isfile(os.path.join(CACHE, n + ".png"))}, CACHE)


def cols(n):
    a = np.asarray(Image.open(os.path.join(CACHE, n + ".png")).convert("RGBA"))[:, :, 3] > 40
    c = np.nonzero(a.any(axis=0))[0]
    return int(c.min()), int(c.max()), a


for label, run_w, run_n, corner, end in (("tan", 0, 1, 2, 3), ("gray", 8, 9, 10, 11), ("black", 16, 17, 18, 19), ("crown", 4, 5, 7, 6)):
    print("== %s" % label)
    for role, i, edge in (("run W", run_w, "W"), ("run N", run_n, "N"), ("corner", corner, "NW"), ("end", end, "W")):
        lo, hi, a = cols("tikitown_trim_01_%d" % i)
        if edge == "NW":
            print("   %-7s art x %3d-%3d (corner, object: footprint of preset 6 not measured here)" % (role, lo, hi))
            continue
        f0, f1 = FOOT[edge]
        out = [x for x in range(lo, hi + 1) if (x < f0 or x > f1) and a[:, x].any()]
        print("   %-7s art x %3d-%3d  footprint %d-%d  columns outside (clipped): %s" % (
            role, lo, hi, f0, f1, ("%d-%d (%d)" % (out[0], out[-1], len(out))) if out else "none"))
    # gaps between consecutive squares if the clipped columns are lost (W: tile k+1 sits 64 px to the left of tile k)
    lo, hi, a = cols("tikitown_trim_01_%d" % run_w)
    kept = {x for x in range(lo, hi + 1) if 0 <= x <= 65 and a[:, x].any()}
    cover = set()
    for kk in range(3):
        cover |= {x - 64 * kk for x in kept}
    span = range(min(cover), max(cover) + 1)
    print("   W run, 3 squares: columns with no art if col > 65 is clipped: %s" % ([x for x in span if x not in cover] or "none"))
