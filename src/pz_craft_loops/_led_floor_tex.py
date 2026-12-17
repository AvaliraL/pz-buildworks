# Note 166 (read-only): the LED bar floor textures. Which vanilla packs hold recreational_01_88..94 and any lit / unlit twins
# (recreational_01_on_*), extracted side by side into _led_floor_tex.png, with each texture's mean colour.
import glob, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image
import kbw_tilepatch as k

TP = r"C:\Program Files (x86)\Steam\steamapps\common\ProjectZomboid\media\texturepacks"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "_cache_ledfloor")
want = re.compile(rb"recreational_01(?:_on)?_(?:8[89]|9[0-4])(?![0-9])")
hits = {}
for p in sorted(glob.glob(os.path.join(TP, "*.pack"))):
    data = open(p, "rb").read()
    names = sorted({m.group(0).decode() for m in want.finditer(data)})
    if names:
        hits[os.path.basename(p)] = names
        print(os.path.basename(p), names)
rows = []
for pack, names in hits.items():
    d = os.path.join(OUT, pack[:-5])
    os.makedirs(d, exist_ok=True)
    try:
        k._extract_from_pack(os.path.join(TP, pack), set(names), d)
    except Exception as e:      # noqa: BLE001
        print("extract failed", pack, e)
        continue
    ims = []
    for n in names:
        f = os.path.join(d, n + ".png")
        if os.path.isfile(f):
            im = Image.open(f).convert("RGBA")
            a = np.asarray(im).astype(float)
            on = a[:, :, 3] > 0
            print("  %-28s %-24s size %s mean rgb %s" % (pack, n, im.size, tuple(int(v) for v in a[on][:, :3].mean(0)) if on.any() else None))
            ims.append(im)
    if ims:
        W = sum(i.width for i in ims)
        H = max(i.height for i in ims)
        row = Image.new("RGBA", (W, H), (40, 40, 40, 255))
        x = 0
        for i in ims:
            row.alpha_composite(i, (x, 0))
            x += i.width
        rows.append(row)
if rows:
    W, H = max(r.width for r in rows), sum(r.height for r in rows)
    out = Image.new("RGBA", (W, H), (40, 40, 40, 255))
    y = 0
    for r in rows:
        out.alpha_composite(r, (0, y))
        y += r.height
    out.save(os.path.join(os.path.dirname(os.path.abspath(__file__)), "_led_floor_tex.png"))
