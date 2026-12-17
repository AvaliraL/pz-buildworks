# Print the semi-transparent pixels of the BLOCKTRASHER Wall Sign (3 Wide) copies, by tile, and save an alpha-boosted view of
# each tile (alpha < 255 shown bright red) _bt_sign_px.png. Read-only.
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image
import store_data as D
import store_assets as A

p = [p for p in D.PIECES if p["slug"] == "bt.sign_large"][0]
keys = [k for rows in p["faces"].values() for row in rows for k in row]
out = Image.new("RGBA", (128 * len(keys) * 2, 512), (60, 0, 60, 255))
for c, key in enumerate(keys):
    a = np.array(A._art(key))
    part = (a[:, :, 3] > 0) & (a[:, :, 3] < 250)
    ys, xs = np.nonzero(part)
    hist = np.bincount(a[:, :, 3][part] // 32, minlength=8)
    print(key, D.copy_name(key), "partial px", int(part.sum()), "alpha /32 histogram", hist.tolist(),
          "x range of partials", (xs.min(), xs.max()) if len(xs) else None)
    v = a.copy()
    v[part] = (255, 0, 0, 255)
    out.alpha_composite(Image.fromarray(v, "RGBA").resize((256, 512), Image.NEAREST), (c * 256, 0))
out.save(os.path.join(os.path.dirname(os.path.abspath(__file__)), "_bt_sign_px.png"))
