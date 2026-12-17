# Which wall direction is each trim end tile drawn for? On a W wall the top edge of the art rises to the right ("/", y falls as x grows), on an N wall it
# falls to the right ("\"). Fit the slope of the top edge (min opaque y per column, linear fit) for the runs and the end tiles, and render the
# tiles + our copies side by side on magenta (_trim_end_slope.png). Read-only apart from the png.
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image
import kbw_tilepatch as k
import tikitown_wall_overlays as two
import tt_trim_ends as T

CACHE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "_cache_walloverlays")
want = {"tikitown_trim_01_%d" % i for i in (3, 4, 5, 6, 7, 11, 19)} | {"tt_newburbs_trim_08_black_%d" % i for i in (64, 65, 67)}
k._extract_from_pack(two._TIKITOWN_PACK, {n for n in want if not os.path.isfile(os.path.join(CACHE, n + ".png"))}, CACHE)
_v, tt, _o = k._parse(open(k._TIKITOWN_TILES, "rb").read())


def slope(im):
    a = np.asarray(im.convert("RGBA"))[:, :, 3] > 40
    xs = [x for x in range(a.shape[1]) if a[:, x].any()]
    ys = [int(np.nonzero(a[:, x])[0].min()) for x in xs]
    if len(xs) < 3:
        return None
    return float(np.polyfit(xs, ys, 1)[0]), xs[0], xs[-1]


def props(n):
    sh, _, i = n.rpartition("_")
    return sorted(a.decode() for a, _b in tt[sh.encode()][6][int(i)])


print("top-edge slope dy/dx (negative = rises to the right '/' = W wall, positive = falls '\\' = N wall)")
for n in sorted(want):
    s = slope(Image.open(os.path.join(CACHE, n + ".png")))
    print("  %-34s %-26s slope %s" % (n, props(n), None if s is None else "%+.2f  x %d-%d" % s))
print("our copies:")
tiles = {nm: im for nm, im, _p in T.tiles(tt, CACHE)}
for j, (s, edge, mdx) in enumerate(T.COPY_KEYS[:5] + T.COPY_KEYS[5:7]):
    nm = "%s_%d" % (T.TILESET, T.BASE + j)
    sl = slope(tiles[nm])
    print("  %-22s <- %-24s edge %s mirror %s  slope %s" % (nm, s, edge, mdx, None if sl is None else "%+.2f x %d-%d" % sl))
# render
order = ["tikitown_trim_01_4", "tikitown_trim_01_5", "tikitown_trim_01_6"]
out = Image.new("RGBA", (128 * 7, 256), (200, 0, 200, 255))
x = 0
for n in order:
    out.alpha_composite(Image.open(os.path.join(CACHE, n + ".png")).convert("RGBA"), (x, 0))
    x += 128
for j in (3, 4):
    out.alpha_composite(tiles["%s_%d" % (T.TILESET, T.BASE + j)], (x, 0))
    x += 128
out.crop((0, 0, x, 120)).resize((x * 2, 240), Image.NEAREST).save(os.path.join(os.path.dirname(os.path.abspath(__file__)), "_trim_end_slope.png"))
