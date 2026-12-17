# Crown moulding: run W / N, end W / N copies (tt_trim_depth), enlarged, alpha classes printed per column band. Writes _crown_end_view.png.
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image
import kbw_tilepatch as k
import tt_trim_depth as ttd
import tikitown_wall_overlays as two

cache = os.path.join(os.path.dirname(os.path.abspath(__file__)), "_cache_walloverlays")
_v, ts, _o = k._parse(open(k._TIKITOWN_TILES, "rb").read())
need = [s for s in ttd.source_names() if not os.path.isfile(os.path.join(cache, s + ".png"))]
if need:
    k._extract_from_pack(two._TIKITOWN_PACK, set(need), cache)
t = ttd.tiles(ts, cache)
keys = [("run", "crown_white", "W"), ("end", "crown_white", "W"), ("run", "crown_white", "N"), ("end", "crown_white", "N")]
panels = []
for key in keys:
    n, im, props, cell = t[ttd.COPY_KEYS.index(key)]
    a = np.asarray(im)
    al = a[:, :, 3]
    ys, xs = np.nonzero(al)
    print(key, n, "box x", xs.min(), xs.max(), "y", ys.min(), ys.max(), "alpha<255 px", int(((al > 0) & (al < 255)).sum()), "props", props)
    for y in range(ys.min(), ys.max() + 1):
        row = "".join("#" if v >= 200 else ("+" if v > 40 else ("." if v else " ")) for v in al[y, 40:90])
        print("   %3d %s" % (y, row))
    panels.append(im)
W = sum(p.width for p in panels) + 30
out = Image.new("RGBA", (W, 256), (90, 140, 90, 255))
x = 0
for p in panels:
    out.alpha_composite(p, (x, 0))
    x += p.width + 10
out.crop((0, 0, W, 256)).resize((W * 3, 768), Image.NEAREST).save(os.path.join(os.path.dirname(os.path.abspath(__file__)), "_crown_end_view.png"))
