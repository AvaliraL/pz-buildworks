# Light colour of every 8-tile block of location_entertainment_theatre_01 136-279 (strips + end caps), the lit-twin colour (mean rgb of the _on art),
# and the props of the unbuilt end caps (144-151 ...). Read-only.
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image
import kbw_tilepatch as k

CACHE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "_cache_vanilla_neon")
_v, vt, _o = k._parse(open(k._VANILLA_TILES, "rb").read())
S = "location_entertainment_theatre_01"
t = vt[S.encode()][6]
import glob
packs = glob.glob(r"C:\Program Files (x86)\Steam\steamapps\common\ProjectZomboid\media\texturepacks\Tiles2x*.pack")
on = {"%s_on_%d" % (S, i) for i in range(136, 280)}
for p in packs:
    miss = {n for n in on if not os.path.isfile(os.path.join(CACHE, n + ".png"))}
    if not miss:
        break
    try:
        k._extract_from_pack(p, miss, CACHE)
    except Exception:      # noqa: BLE001
        pass
for b0 in range(136, 280, 8):
    d = {a.decode(): v.decode() for a, v in t[b0]}
    p = os.path.join(CACHE, "%s_on_%d.png" % (S, b0))
    col = "-"
    if os.path.isfile(p):
        a = np.asarray(Image.open(p).convert("RGBA")).astype(float)
        m = a[:, :, 3] > 100
        if m.any():
            col = tuple(int(x) for x in a[m, :3].mean(axis=0))
    unbuilt = b0 in range(144, 280, 24) or (b0 - 144) % 24 == 0
    print("%d-%d  light %s/%s/%s r%s  lit art mean %s  %s" % (b0, b0 + 7, d.get("lightR"), d.get("lightG"), d.get("lightB"),
                                                             d.get("LightRadius"), col, "END CAPS (unbuilt)" if unbuilt else ""))
for i in range(144, 152):
    print("  cap", i, sorted(a.decode() + ("=" + v.decode() if v else "") for a, v in t[i]))
