# LED wall lights (tikitown_whatthefun_01 44-47 N, 49-52 W): props, Drazion depth assignment, art box and alpha centroid
# vs the wall's centre (W wall art x 0-65 -> 32.5, N wall x 60-124 -> 92, as the graffiti centring). Composite on a vanilla
# interior wall: _led_check.png. Read-only.
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image
import kbw_tilepatch as k
import tikitown_wall_overlays as two
import tikitown_decor_batch as tdb

W = tdb.WTF
cache = os.path.join(os.path.dirname(os.path.abspath(__file__)), "_cache_walloverlays")
tiles = [n for _s, _c, n, w in tdb.LEDS] + [w for _s, _c, n, w in tdb.LEDS]
k._extract_from_pack(two._TIKITOWN_PACK, {"%s_%d" % (W, i) for i in tiles} | {"tt_newburbs_interiors_01_0", "tt_newburbs_interiors_01_1"}, cache)
_v, ts, _o = k._parse(open(k._TIKITOWN_TILES, "rb").read())
dz = {}
for line in open(os.path.join(os.path.dirname(os.path.dirname(two._TIKITOWN_PACK)), two.DEPTH_ASSIGNMENTS), encoding="utf-8", errors="replace"):
    m = line.strip().rstrip(",").split("=")
    if len(m) == 2:
        dz[m[0].strip()] = m[1].strip()
out = Image.new("RGBA", (128 * len(tiles), 256), (40, 40, 40, 255))
for c, i in enumerate(tiles):
    name = "%s_%d" % (W, i)
    im = Image.open(os.path.join(cache, name + ".png")).convert("RGBA")
    a = np.asarray(im)[:, :, 3].astype(float)
    ys, xs = np.nonzero(a > 0)
    cx = (a.sum(0) * np.arange(128)).sum() / a.sum()
    cy = (a.sum(1) * np.arange(256)).sum() / a.sum()
    face = "N" if i in [n for _s, _c, n, _w in tdb.LEDS] else "W"
    props = {p.decode(): v.decode() for p, v in ts[W.encode()][6][i]}
    print(i, face, "box x %d-%d y %d-%d, centroid x %.1f y %.1f (target x %.1f)" % (
        xs.min(), xs.max(), ys.min(), ys.max(), cx, cy, 92.0 if face == "N" else 32.5), dz.get(name), props)
    wall = Image.open(os.path.join(cache, "tt_newburbs_interiors_01_%d.png" % (1 if face == "N" else 0))).convert("RGBA")
    out.alpha_composite(wall, (c * 128, 0))
    out.alpha_composite(im, (c * 128, 0))
out.save(os.path.join(os.path.dirname(os.path.abspath(__file__)), "_led_check.png"))
