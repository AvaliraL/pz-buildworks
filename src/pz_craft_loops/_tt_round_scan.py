# TikiTown in-game round 2026-12-14 scan: props + Drazion depth assignment of the tiles reported, alpha stats (partly
# transparent px, alpha < 41 halo), and the LED blue tiles' hue. Read-only.
import os, sys, colorsys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image
import kbw_tilepatch as k
import tikitown_wall_overlays as two

_v, ts, _o = k._parse(open(k._TIKITOWN_TILES, "rb").read())
dz = {}
for line in open(os.path.join(os.path.dirname(os.path.dirname(two._TIKITOWN_PACK)), two.DEPTH_ASSIGNMENTS), encoding="utf-8", errors="replace"):
    m = line.strip().rstrip(",").split("=")
    if len(m) == 2:
        dz[m[0].strip()] = m[1].strip()
media = os.path.dirname(os.path.dirname(two._TIKITOWN_PACK))
dfiles = set(os.listdir(os.path.join(media, "depthmaps"))) if os.path.isdir(os.path.join(media, "depthmaps")) else set()
want = [("tikitown-props-05", [8, 9, 10, 11]), ("furniture_seating_outdoor_tterika_01", list(range(0, 8)) + list(range(16, 40))),
        ("tt_flooring_raised_02_ddd_add", [8, 9, 10, 11]), ("tikitown_whatthefun_01", [44, 45, 49, 51])]
cache = os.path.join(os.path.dirname(os.path.abspath(__file__)), "_cache_walloverlays")
k._extract_from_pack(two._TIKITOWN_PACK, {"%s_%d" % (s, i) for s, ii in want for i in ii}, cache)
for sheet, ii in want:
    print("== %s  (own depth map: %s)" % (sheet, ("DEPTH_%s.png" % sheet) in dfiles))
    for i in ii:
        n = "%s_%d" % (sheet, i)
        p = {a.decode(): b.decode() for a, b in ts[sheet.encode()][6][i]}
        a = np.asarray(Image.open(os.path.join(cache, n + ".png")).convert("RGBA"))
        al = a[:, :, 3]
        part = int(((al > 0) & (al < 250)).sum())
        faint = int(((al > 0) & (al < 41)).sum())
        extra = ""
        if sheet == "tikitown_whatthefun_01":
            m = al > 200
            rgb = a[:, :, :3][m].astype(float) / 255
            sat = rgb.max(1) - rgb.min(1)
            sel = rgb[sat > 0.3]
            hues = [colorsys.rgb_to_hsv(*c)[0] * 360 for c in sel]
            extra = " hue median %.0f, mean rgb %s" % (np.median(hues) if hues else -1, np.round(sel.mean(0) * 255).astype(int).tolist() if len(sel) else None)
        print("  %3d partial %4d faint %4d depth %-28s %s%s" % (i, part, faint, dz.get(n, "-"), p, extra))
