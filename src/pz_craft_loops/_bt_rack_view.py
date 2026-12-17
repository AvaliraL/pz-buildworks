# Block Trasher Display Rack (Block_Trasher 24 / 25) with each candidate vanilla food overlay (food_01_0..3), on the debug
# green. _bt_rack_view.png (x2). Read-only.
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw
import kbw_tilepatch as k
import store_assets as A
import store_data as D

cache = os.path.join(os.path.dirname(os.path.abspath(__file__)), "_cache_escalator")
k._extract_from_pack(r"C:\Program Files (x86)\Steam\steamapps\common\ProjectZomboid\media\texturepacks\Overlays2x.pack", {"food_01_%d" % i for i in range(4)}, cache)
ov = {i: Image.open(os.path.join(cache, "food_01_%d.png" % i)).convert("RGBA") for i in range(4)}
out = Image.new("RGBA", (128 * 9, 256 * 2), (0, 200, 0, 255))
d = ImageDraw.Draw(out)
for r, t in enumerate((24, 25)):
    base = A._art(D.bt(t))
    out.alpha_composite(base, (0, r * 256))
    d.text((2, r * 256 + 2), "BT %d" % t, fill=(0, 0, 0, 255))
    for c in range(4):
        out.alpha_composite(base, ((c + 1) * 128, r * 256))
        out.alpha_composite(ov[c], ((c + 1) * 128, r * 256))
        d.text(((c + 1) * 128 + 2, r * 256 + 2), "food_01_%d" % c, fill=(0, 0, 0, 255))
out = out.resize((out.width * 2, out.height * 2), Image.NEAREST)
out.save(os.path.join(os.path.dirname(os.path.abspath(__file__)), "_bt_rack_view.png"))
print("ok")


