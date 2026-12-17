# File 85 join study: for a few multi-tile faces, composite the tiles on the iso grid over the debug green, and mark
# (a) pixels both tiles draw (overlap, magenta) and (b) holes inside the silhouette (alpha < 250 with opaque art left and
# right within 3 px, red). Output _fm_join_view.png (x3). Read-only.
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image, ImageDraw
import kbw_tilepatch as k

DEF = r"c:\Users\josep\Kiro\zomboid\communitytilepack\deliverables\85_community_dirkies_furniture_more.json"
cache = os.path.join(os.path.dirname(os.path.abspath(__file__)), "_cache_labeled")
WANT = sys.argv[1:] or ["Large Deluxe Bathtub", "Large Red Dining Table (2 Wide)", "Dark Wood Double Bed", "Wooden Double Bed (Blue Sheets)"]


def art(name):
    p = os.path.join(cache, name + ".png")
    if not os.path.isfile(p):
        k._extract_from_pack(k._DECOR_PACK, {name}, cache)
    return np.asarray(Image.open(p).convert("RGBA")).astype(float)


panels = []
for b in json.load(open(DEF, encoding="utf-8"))["buildables"]:
    if b["displayName"] not in WANT:
        continue
    for f, face in sorted(b["stages"][0]["geometry"]["faces"].items()):
        cells = [(s, x, y) for y, row in enumerate(face["layers"][0]["rows"]) for x, s in enumerate(row)]
        pos = [((x - y) * 64, (x + y) * 32) for _s, x, y in cells]
        ox, oy = -min(p[0] for p in pos), -min(p[1] for p in pos)
        W, H = max(p[0] for p in pos) + ox + 128, max(p[1] for p in pos) + oy + 256
        comp = np.zeros((H, W, 4)); cnt = np.zeros((H, W))
        order = sorted(zip(cells, pos), key=lambda t: t[0][1] + t[0][2])
        for (s, x, y), (sx, sy) in order:
            a = art(s)
            sl = (slice(sy + oy, sy + oy + 256), slice(sx + ox, sx + ox + 128))
            al = a[:, :, 3:4] / 255
            comp[sl][:, :, :3] = a[:, :, :3] * al + comp[sl][:, :, :3] * (1 - al)
            comp[sl][:, :, 3] = 255 * (1 - (1 - comp[sl][:, :, 3] / 255) * (1 - al[:, :, 0]))
            cnt[sl] += a[:, :, 3] > 0
        bg = np.zeros((H, W, 3)); bg[:] = (0, 220, 0)
        al = comp[:, :, 3:4] / 255
        img = comp[:, :, :3] * al + bg * (1 - al)
        A = comp[:, :, 3]
        op = A > 250
        hole = np.zeros_like(op)
        for d in (1, 2, 3):
            pass
        L = np.zeros_like(op); R = np.zeros_like(op)
        for d in (1, 2, 3):
            L[:, d:] |= op[:, :-d]; R[:, :-d] |= op[:, d:]
        hole = (~op) & L & R
        mk = img.copy()
        mk[cnt >= 2] = mk[cnt >= 2] * 0.5 + np.array((255, 0, 255)) * 0.5
        mk[hole] = (255, 0, 0)
        both = np.concatenate([img, mk], axis=1).clip(0, 255).astype(np.uint8)
        panels.append(("%s %s: overlap %d px, holes %d px" % (b["displayName"], f, int((cnt >= 2).sum()), int(hole.sum())),
                       Image.fromarray(both, "RGB")))
Wt = max(p.width for _t, p in panels) * 3
Ht = sum(p.height * 3 + 20 for _t, p in panels)
out = Image.new("RGB", (Wt, Ht), (30, 30, 30))
d = ImageDraw.Draw(out)
y = 0
for t, p in panels:
    d.text((5, y + 3), t, fill=(255, 255, 255))
    out.paste(p.resize((p.width * 3, p.height * 3), Image.NEAREST), (0, y + 20))
    y += p.height * 3 + 20
    print(t)
out.save(os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fm_join_view.png"))
