# Read-only: vanilla appliances_com_01 152-163 (Knox VE's "Security Spotlight" 154 / 158) side by side with their props. Writes _walk_sign_view.png.
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image
import kbw_tilepatch as k
import container_capacity_audit as cca

cache = os.path.join(os.path.dirname(os.path.abspath(__file__)), "_cache_walksign")
os.makedirs(cache, exist_ok=True)
names = ["appliances_com_01_%d" % i for i in range(152, 160)]
k._extract_from_pack(k._VANILLA_TILES2X_PACK, set(names), cache)
P = cca.tile_props()
out = Image.new("RGBA", (128 * len(names), 256), (60, 60, 60, 255))
for j, n in enumerate(names):
    f = os.path.join(cache, n + ".png")
    if os.path.isfile(f):
        out.alpha_composite(Image.open(f).convert("RGBA"), (128 * j, 0))
    print(n, P.get(n))
out.crop((0, 0, out.width, 160)).save(os.path.join(os.path.dirname(os.path.abspath(__file__)), "_walk_sign_view.png"))
