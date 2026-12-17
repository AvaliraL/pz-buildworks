# Contact sheet of vanilla location_entertainment_theatre_01 136-279 (the neon strips), 8 per row as on the sheet, each with its index and a mark when
# WE's Expansion builds it, plus the other unbuilt vanilla neon signs (lighting_outdoor_01 42/43/46/47, location_restaurant_diner_01 48-55,
# signs_one-off_lights_01 0-31). Writes _vanilla_neon_sheet.png. Read-only otherwise.
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw
import kbw_tilepatch as k

CACHE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "_cache_vanilla_neon")
os.makedirs(CACHE, exist_ok=True)
BUILT = {136, 137, 138, 139, 140, 141, 142, 143} | set(range(152, 168)) | set(range(176, 192)) | set(range(200, 216)) | \
    set(range(224, 240)) | set(range(248, 264)) | set(range(272, 280))
groups = [("location_entertainment_theatre_01", list(range(136, 280))),
          ("lighting_outdoor_01", [42, 43, 46, 47]),
          ("location_restaurant_diner_01", list(range(48, 56))),
          ("signs_one-off_lights_01", list(range(0, 32)))]
names = {"%s_%d" % (s, i) for s, idx in groups for i in idx}
pack = getattr(k, "_VANILLA_TILES2X_PACK", None)
packs = [pack] if pack else []
import glob
packs += glob.glob(r"C:\Program Files (x86)\Steam\steamapps\common\ProjectZomboid\media\texturepacks\Tiles2x*.pack")
for p in packs:
    miss = {n for n in names if not os.path.isfile(os.path.join(CACHE, n + ".png"))}
    if not miss:
        break
    try:
        k._extract_from_pack(p, miss, CACHE)
    except Exception as e:      # noqa: BLE001
        print("pack", os.path.basename(p), e)
cw, chh = 96, 150
rows = []
for s, idx in groups:
    for r0 in range(0, len(idx), 8):
        rows.append((s, idx[r0:r0 + 8]))
out = Image.new("RGBA", (8 * cw, len(rows) * chh), (30, 30, 30, 255))
dr = ImageDraw.Draw(out)
missing = 0
for ry, (s, idx) in enumerate(rows):
    for cx, i in enumerate(idx):
        p = os.path.join(CACHE, "%s_%d.png" % (s, i))
        x0, y0 = cx * cw, ry * chh
        if os.path.isfile(p):
            im = Image.open(p).convert("RGBA")
            bb = im.getbbox()
            if bb:
                im = im.crop(bb)
                im.thumbnail((cw - 6, chh - 22))
                out.alpha_composite(im, (x0 + 3, y0 + 18))
        else:
            missing += 1
        built = s.startswith("location_entertainment") and i in BUILT
        dr.text((x0 + 3, y0 + 2), ("%d%s" % (i, " WE" if built else "")) if s.startswith("location_entertainment")
                else "%s %d" % (s.split("_")[0][:6], i), fill=(120, 255, 120, 255) if built else (255, 255, 255, 255))
print("missing art:", missing)
out.save(os.path.join(os.path.dirname(os.path.abspath(__file__)), "_vanilla_neon_sheet.png"))
print(out.size)
