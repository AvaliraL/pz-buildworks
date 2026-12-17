# Props of the unbuilt vanilla neon signs (Neon Open, Diner Neon, signs_one-off_lights_01) and their art boxes: facing, attach flag, grid position,
# sprite grid layout, so the faces and multi-tile layouts can be written. Read-only.
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image
import kbw_tilepatch as k

CACHE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "_cache_vanilla_neon")
_v, vt, _o = k._parse(open(k._VANILLA_TILES, "rb").read())
for sh, idx in (("lighting_outdoor_01", (42, 43, 46, 47)), ("location_restaurant_diner_01", range(48, 56)),
                ("signs_one-off_lights_01", range(0, 32))):
    t = vt[sh.encode()][6]
    print("==", sh, "sheet tiles", len(t))
    for i in idx:
        d = {a.decode(): v.decode() for a, v in t[i]}
        p = os.path.join(CACHE, "%s_%d.png" % (sh, i))
        bb = None
        if os.path.isfile(p):
            a = np.asarray(Image.open(p).convert("RGBA"))[:, :, 3] > 40
            ys, xs = np.nonzero(a)
            bb = (int(xs.min()), int(xs.max()), int(ys.min()), int(ys.max())) if len(xs) else None
        keep = {kk: d[kk] for kk in ("GroupName", "CustomName", "Facing", "SpriteGridPos", "MoveType", "PickUpWeight", "lightR",
                                      "lightG", "lightB", "LightRadius") if kk in d}
        flags = sorted(kk for kk in d if kk not in keep)
        print("  %2d %s %s box %s" % (i, keep, flags, bb))
