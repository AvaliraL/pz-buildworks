# Fish tank copy (KBWTikiTownPolish 36 / 37): the art enlarged with its alpha classes coloured (red = opaque >= 200, yellow = glass 41-199,
# blue = faint 1-40, black = empty) and its depth cell beside it, plus the pack tile, to find what the see-through triangle at the back-top is.
# Writes _fishtank_px.png. Read-only otherwise.
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image
import tt_polish_copies as P

t = {n: (im, c) for n, im, _p, c in P.tiles()}
rows = []
for s in ("tikitown-props-05_8", "tikitown-props-05_9"):
    im, cell = t[P.copy_name(s)]
    a = np.asarray(im)
    al = a[:, :, 3]
    cls = np.zeros(a.shape[:2] + (3,), np.uint8)
    cls[(al >= 200)] = (220, 40, 40)
    cls[(al >= 41) & (al < 200)] = (240, 220, 40)
    cls[(al > 0) & (al < 41)] = (40, 80, 240)
    raw = np.asarray(P._raw(s))
    ys, xs = np.nonzero(al > 0)
    y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    d = np.asarray(cell)[:, :, 0]
    panels = [Image.fromarray(a[y0:y1, x0:x1]), Image.fromarray(cls[y0:y1, x0:x1]),
              Image.fromarray(np.dstack([d, d, d])[y0:y1, x0:x1].astype(np.uint8))]
    rows.append(panels)
    # alpha histogram of the upper third of the art box
    up = al[y0:y0 + (y1 - y0) // 3, x0:x1]
    print(s, "box", (x0, x1, y0, y1), "upper third: opaque", int((up >= 200).sum()), "glass", int(((up >= 41) & (up < 200)).sum()),
          "faint", int(((up > 0) & (up < 41)).sum()), "empty", int((up == 0).sum()))
    # raw pack alpha in the same window (before our halo clear): how many faint px were cleared
    rr = np.asarray(P._raw(s))[:, :, 3]
    print("   pack tile alpha classes (whole art): opaque", int((rr >= 200).sum()), "glass", int(((rr >= 41) & (rr < 200)).sum()),
          "faint", int(((rr > 0) & (rr < 41)).sum()))
W = max(sum(p.width for p in r) + 20 for r in rows)
H = sum(max(p.height for p in r) for r in rows) + 20
out = Image.new("RGB", (W, H), (60, 60, 60))
y = 0
for r in rows:
    x = 0
    for p in r:
        out.paste(p.convert("RGB"), (x, y))
        x += p.width + 10
    y += max(p.height for p in r) + 10
out = out.resize((out.width * 4, out.height * 4), Image.NEAREST)
out.save(os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fishtank_px.png"))
