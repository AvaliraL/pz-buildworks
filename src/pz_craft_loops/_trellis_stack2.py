# Two-storey trellis, second try: the small trellis (63) on a NEIGHBOUR square one level up. N face: lower 62 (as drawn) with
# 63 as drawn on square (x+1, y) or (x, y-1); W face: lower 62 mirrored with 63 mirrored on (x, y+1) or (x-1, y).
# Screen offset of a square (dx, dy, dz): ((dx - dy) * 64, (dx + dy) * 32 - 192 * dz). _trellis_stack2.png (x2).
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageOps, ImageDraw
import tikitown_decor_batch as tdb
import debug_test_walls as D

cache = os.path.join(os.path.dirname(os.path.abspath(__file__)), "_cache_walloverlays")
p62 = Image.open(os.path.join(cache, "%s_62.png" % tdb.P5)).convert("RGBA")
p63 = Image.open(os.path.join(cache, "%s_63.png" % tdb.P5)).convert("RGBA")
dbg = {j: im for j, im, _p in D.tiles()[0]}
opts = [("N", p62, p63, (1, 0)), ("N", p62, p63, (0, -1)),
        ("W", ImageOps.mirror(p62), ImageOps.mirror(p63), (0, 1)), ("W", ImageOps.mirror(p62), ImageOps.mirror(p63), (-1, 0))]
out = Image.new("RGBA", (4 * 300, 600), (40, 40, 40, 255))
d = ImageDraw.Draw(out)
for c, (face, lo, up, (dx, dy)) in enumerate(opts):
    ox, oy = c * 300 + 90, 300
    wall = dbg[1 if face == "N" else 0]
    for (wx, wy, wz) in ((0, 0, 0), (0, 0, 1), (dx, dy, 1)):
        out.alpha_composite(wall, (ox + (wx - wy) * 64, oy + (wx + wy) * 32 - 192 * wz))
    out.alpha_composite(up, (ox + (dx - dy) * 64, oy + (dx + dy) * 32 - 192))
    out.alpha_composite(lo, (ox, oy))
    d.text((c * 300 + 4, 4), "%s: upper on (%+d, %+d, +1)" % (face, dx, dy), fill=(255, 255, 255, 255))
out = out.resize((out.width * 2 // 2, out.height), Image.NEAREST)
out.save(os.path.join(os.path.dirname(os.path.abspath(__file__)), "_trellis_stack2.png"))
print("ok")
