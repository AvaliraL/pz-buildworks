# Abstract Clocks (05_36 N) and Graytoned Sail Boats (05_38 N): enlarged render + the alpha / darkness of the last columns, to see whether
# the right frame is in the art and what the wall footprint does to it. Writes _poster_edge_view.png. Read-only otherwise.
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image
import store_assets as A

CACHE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "_cache_walloverlays")
sil = A._wall_silhouette("N")
out = Image.new("RGBA", (128 * 2 * 4 + 20, 256 * 4), (200, 0, 200, 255))
for c, s in enumerate(("tikitown_wall_decoration_05_36", "tikitown_wall_decoration_05_38")):
    im = Image.open(os.path.join(CACHE, s + ".png")).convert("RGBA")
    a = np.asarray(im)
    ys, xs = np.nonzero(a[:, :, 3] > 40)
    print(s, "x", xs.min(), xs.max(), "y", ys.min(), ys.max())
    for x in range(xs.max() - 6, xs.max() + 1):
        col = a[:, x]
        m = col[:, 3] > 40
        print("   col %3d  opaque rows %3d  mean rgb %s  in wall footprint rows %3d of those" % (
            x, int(m.sum()), np.round(col[m, :3].mean(axis=0)).astype(int) if m.any() else "-", int((m & sil[:, x]).sum())))
    big = im.resize((512, 1024), Image.NEAREST)
    out.alpha_composite(big, (c * 532, 0))
out.crop((0, 0, out.width, 800)).save(os.path.join(os.path.dirname(os.path.abspath(__file__)), "_poster_edge_view.png"))
