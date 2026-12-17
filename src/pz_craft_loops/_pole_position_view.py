# Pole Position sign (signs_one-off_lights_01 0-15, all Facing S = north wall): render the 16 tiles in rows of 4 along the N wall (next square east =
# +64, +32), lit art (the _on sheet) to read the lettering; plus the 2-tile Show Girls / Live Show signs (E: grid 0,1 / 0,0 along the W wall, S: 0,0 /
# 1,0 along the N wall). Writes _pole_position_view.png. Also prints the bulb items WE's strips use per colour. Read-only otherwise.
import glob, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw
import kbw_tilepatch as k

CACHE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "_cache_vanilla_neon")
S = "signs_one-off_lights_01"
names = {"%s_on_%d" % (S, i) for i in range(32)} | {"%s_%d" % (S, i) for i in range(32)}
for p in glob.glob(r"C:\Program Files (x86)\Steam\steamapps\common\ProjectZomboid\media\texturepacks\Tiles2x*.pack"):
    miss = {n for n in names if not os.path.isfile(os.path.join(CACHE, n + ".png"))}
    if not miss:
        break
    try:
        k._extract_from_pack(p, miss, CACHE)
    except Exception:      # noqa: BLE001
        pass


def tile(i, lit=True):
    p = os.path.join(CACHE, "%s%s_%d.png" % (S, "_on" if lit else "", i))
    if not os.path.isfile(p):
        p = os.path.join(CACHE, "%s_%d.png" % (S, i))
    return Image.open(p).convert("RGBA")


rows = [list(range(0, 4)), list(range(4, 8)), list(range(8, 12)), list(range(12, 16))]
W, H = 128 + 64 * 3, 256 + 32 * 3
out = Image.new("RGBA", (W * 2 + 40, H * 2 + 40), (25, 25, 25, 255))
d = ImageDraw.Draw(out)
for r, idx in enumerate(rows):
    ox, oy = (r % 2) * (W + 40), (r // 2) * (H + 40)
    for kk, i in enumerate(idx):
        out.alpha_composite(tile(i), (ox + 64 * kk, oy + 32 * kk))
    d.text((ox + 4, oy + 4), "tiles %s along the N wall" % idx, fill=(255, 255, 255, 255))
out.save(os.path.join(os.path.dirname(os.path.abspath(__file__)), "_pole_position_view.png"))
# all 16 in one row
big = Image.new("RGBA", (128 + 64 * 15, 256 + 32 * 15), (25, 25, 25, 255))
for kk in range(16):
    big.alpha_composite(tile(kk), (64 * kk, 32 * kk))
big.save(os.path.join(os.path.dirname(os.path.abspath(__file__)), "_pole_position_row.png"))
D = (r"C:\Program Files (x86)\Steam\steamapps\workshop\content\108600\3733324672\mods\World Essentials - Knox Buildworks Expansion"
     r"\42\media\KnoxBuildworks\definitions\06_furniture.json")
for b in json.load(open(D, encoding="utf-8-sig"))["buildables"]:
    if "theatre_01_" in b["id"]:
        items = [x for inp in b["stages"][0]["requirements"]["inputs"] for x in inp.get("items", []) if "Bulb" in x]
        print(b["id"].rsplit("_", 1)[1], items)
