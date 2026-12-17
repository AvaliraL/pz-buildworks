# Red striped deck chair (furniture_seating_outdoor_ddd_01 0-7): which two tiles form one 2-tile lounger, and how they sit.
# For each facing pair, render the 4 layouts (second tile at +x / +y, either order) on the debug green. _deck_solve.png.
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw
import kbw_tilepatch as k

SO = "furniture_seating_outdoor_ddd_01"
cache = os.path.join(os.path.dirname(os.path.abspath(__file__)), "_cache_labeled")
k._extract_from_pack(k._DECOR_PACK, {"%s_%d" % (SO, i) for i in range(8)}, cache)
art = {i: Image.open(os.path.join(cache, "%s_%d.png" % (SO, i))).convert("RGBA") for i in range(8)}
pairs = [(0, 1), (2, 3), (4, 5), (6, 7)]
lay = [("a(0,0) b(1,0)", (0, 0), (1, 0)), ("b(0,0) a(1,0)", (1, 0), (0, 0)),
       ("a(0,0) b(0,1)", (0, 0), (0, 1)), ("b(0,0) a(0,1)", (0, 1), (0, 0))]
cw, ch = 300, 330
out = Image.new("RGBA", (cw * 4, ch * 4), (0, 200, 0, 255))
d = ImageDraw.Draw(out)
for r, (a, b) in enumerate(pairs):
    for c, (lab, pa, pb) in enumerate(lay):
        ox, oy = c * cw + 90, r * ch + 30
        for t, (gx, gy) in sorted(((a, pa), (b, pb)), key=lambda q: q[1][0] + q[1][1]):
            out.alpha_composite(art[t], (ox + (gx - gy) * 64, oy + (gx + gy) * 32))
        d.text((c * cw + 5, r * ch + 5), "%d+%d %s" % (a, b, lab), fill=(0, 0, 0, 255))
out.save(os.path.join(os.path.dirname(os.path.abspath(__file__)), "_deck_solve.png"))
print("ok")
