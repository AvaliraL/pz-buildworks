# Two-storey Vine Trellis Ladder: the tall ladder copy (KBWTikiTownExtras 4 = N, 5 = W) with each small-trellis candidate
# (pack 63 as drawn, and mirrored) one level up (192 px at 2x), over an N / W debug wall on both levels. _trellis_stack.png.
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageOps, ImageDraw
import kbw_tilepatch as k
import tikitown_wall_overlays as two
import tikitown_decor_batch as tdb
import debug_test_walls as D

cache = os.path.join(os.path.dirname(os.path.abspath(__file__)), "_cache_walloverlays")
k._extract_from_pack(two._TIKITOWN_PACK, {"%s_%d" % (tdb.P5, i) for i in (62, 63)}, cache)
p62 = Image.open(os.path.join(cache, "%s_62.png" % tdb.P5)).convert("RGBA")
p63 = Image.open(os.path.join(cache, "%s_63.png" % tdb.P5)).convert("RGBA")
dbg = {j: im for j, im, _p in D.tiles()[0]}
low = {"N": p62, "W": ImageOps.mirror(p62)}           # copies 4 / 5
cand = {"63 as drawn": p63, "63 mirrored": ImageOps.mirror(p63)}
out = Image.new("RGBA", (4 * 200, 560), (40, 40, 40, 255))
d = ImageDraw.Draw(out)
c = 0
for face, lo in low.items():
    for lab, up in cand.items():
        ox = c * 200 + 36
        wall = dbg[1 if face == "N" else 0]
        out.alpha_composite(wall, (ox, 100))          # upper level wall
        out.alpha_composite(wall, (ox, 292))          # lower level wall
        out.alpha_composite(up, (ox, 100))
        out.alpha_composite(lo, (ox, 292))
        d.text((c * 200 + 4, 4), "%s wall: lower 62%s" % (face, "" if face == "N" else " mirrored"), fill=(255, 255, 255, 255))
        d.text((c * 200 + 4, 18), "upper " + lab, fill=(255, 255, 255, 255))
        c += 1
out.save(os.path.join(os.path.dirname(os.path.abspath(__file__)), "_trellis_stack.png"))
print("ok")
