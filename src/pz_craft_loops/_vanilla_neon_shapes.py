# Shapes of the theatre neon tiles: art box per tile of the red set (136-159) and of the first tile of each block, to tell the straight strips, the
# corners, the two blocks per colour (height?) and the end caps apart. Read-only.
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image
import kbw_tilepatch as k

CACHE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "_cache_vanilla_neon")
S = "location_entertainment_theatre_01"
_v, vt, _o = k._parse(open(k._VANILLA_TILES, "rb").read())
t = vt[S.encode()][6]


def box(i, lit=False):
    p = os.path.join(CACHE, "%s%s_%d.png" % (S, "_on" if lit else "", i))
    a = np.asarray(Image.open(p).convert("RGBA"))[:, :, 3] > 40
    ys, xs = np.nonzero(a)
    return (int(xs.min()), int(xs.max()), int(ys.min()), int(ys.max()), int(a.sum())) if len(xs) else None


for i in range(136, 160):
    d = {a.decode(): v.decode() for a, v in t[i]}
    att = [k_ for k_ in d if k_.startswith("attached")]
    print("%d  %-10s %-22s box %s" % (i, ",".join(att), d.get("FasciaEdge", ""), box(i)))
print("first tile of each block (x0, x1, y0, y1, px):")
for b0 in range(136, 280, 8):
    print("  %d %s   %d %s" % (b0, box(b0), b0 + 1, box(b0 + 1)))
