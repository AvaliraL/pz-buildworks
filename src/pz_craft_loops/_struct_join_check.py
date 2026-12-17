# Which way round do the 3-wide debug pieces join? Renders each L/C/R set on a W wall (along y) and an N wall (along x)
# in both orders, on the iso grid (2x tiles: screen x = (x - y) * 64, y = (x + y) * 32). Output _struct_join_check.png.
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw
import debug_test_walls as D

tl, _s = D.tiles()
art = {j: im for j, im, _p in tl}
SETS = {"wide": ((8, 9, 10), (13, 12, 11)), "widetall": ((16, 17, 18), (21, 20, 19)), "garage": ((24, 25, 26), (29, 28, 27))}
cw, ch = 520, 420
out = Image.new("RGBA", (cw * 4, ch * len(SETS)), (40, 40, 40, 255))
d = ImageDraw.Draw(out)
for r, (name, (wl, nl)) in enumerate(SETS.items()):
    for c, (face, tiles) in enumerate((("W", wl), ("W", wl[::-1]), ("N", nl), ("N", nl[::-1]))):
        ox, oy = c * cw + 200, r * ch + 40
        for k, j in enumerate(tiles):     # k = 0, 1, 2 along +y (W wall) or +x (N wall)
            x, y = (0, k) if face == "W" else (k, 0)
            out.alpha_composite(art[j], (ox + (x - y) * 64, oy + (x + y) * 32))
        d.text((c * cw + 10, r * ch + 10), "%s %s: +%s order %s" % (name, face, "y" if face == "W" else "x", tiles), fill=(255, 255, 255, 255))
out.save(os.path.join(os.path.dirname(os.path.abspath(__file__)), "_struct_join_check.png"))
print("ok")
