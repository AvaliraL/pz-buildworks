# Alpha map of the bath / table composites (pack tiles, ghost order): partly transparent pixels in red (brighter = more
# transparent), opaque grey. Output _fm_alpha_view.png (x3). Read-only.
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image
import dirkies_fm_copies as C

want = sys.argv[1:] or ["Large Deluxe Bathtub", "Large Red Dining Table (2 Wide)"]
panels = []
for name, f, cells in C.FACES:
    if name not in want:
        continue
    pos = {i: ((x - y) * 64, (x + y) * 32) for i, x, y in cells}
    minx = min(p[0] for p in pos.values()); miny = min(p[1] for p in pos.values())
    W = max(p[0] for p in pos.values()) - minx + 128; H = max(p[1] for p in pos.values()) - miny + 256
    a = np.zeros((H, W))
    for i, x, y in cells:
        sx, sy = pos[i][0] - minx, pos[i][1] - miny
        t = C._rgba(i)[:, :, 3] / 255.0
        a[sy:sy + 256, sx:sx + 128] = 1 - (1 - a[sy:sy + 256, sx:sx + 128]) * (1 - t)
    img = np.zeros((H, W, 3))
    img[a > 0.98] = (150, 150, 150)
    part = (a > 0) & (a <= 0.98)
    img[part, 0] = 80 + 175 * (1 - a[part])
    panels.append(Image.fromarray(img.astype(np.uint8)))
    print(name, f, "partly transparent px:", int(part.sum()))
Wt = sum(p.width for p in panels) * 3
out = Image.new("RGB", (Wt, max(p.height for p in panels) * 3))
x = 0
for p in panels:
    out.paste(p.resize((p.width * 3, p.height * 3), Image.NEAREST), (x, 0))
    x += p.width * 3
out.save(os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fm_alpha_view.png"))
