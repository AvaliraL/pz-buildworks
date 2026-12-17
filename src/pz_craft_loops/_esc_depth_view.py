# Escalator rail tiles (fixtures_escalators_01_16-45): art next to the depth cell vanilla draws each with
# (tileDepthTextureAssignments -> DEPTH_fixtures_escalators_01 cell), plus the art pixels that have NO depth (red).
# Output _esc_depth_view.png. Read-only.
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image, ImageDraw
import kbw_tilepatch as k

SHEET = "fixtures_escalators_01"
M = r"C:\Program Files (x86)\Steam\steamapps\common\ProjectZomboid\media"
cache = os.path.join(os.path.dirname(os.path.abspath(__file__)), "_cache_escalator")
idx = [16, 17, 19, 20, 21, 24, 25, 26, 27, 28, 29, 32, 33, 34, 36, 37, 40, 41, 42, 43, 44, 45]   # the rail tiles file 11 uses
k._extract_from_pack(k._VANILLA_TILES2X_PACK, {"%s_%d" % (SHEET, i) for i in idx}, cache)
dep = Image.open(os.path.join(M, "depthmaps", "DEPTH_%s.png" % SHEET)).convert("RGBA")
dcols = dep.size[0] // 128
assign = {}
for line in open(os.path.join(M, "tileDepthTextureAssignments.txt"), encoding="utf-8", errors="replace"):
    p = line.strip().rstrip(",").split("=")
    if len(p) == 2 and p[0].strip().startswith(SHEET + "_"):
        assign[p[0].strip()] = p[1].strip()
out = Image.new("RGBA", (len(idx) * 260, 300), (40, 40, 40, 255))
d = ImageDraw.Draw(out)
for c, i in enumerate(idx):
    name = "%s_%d" % (SHEET, i)
    art = Image.open(os.path.join(cache, name + ".png")).convert("RGBA")
    tgt = assign.get(name, name)
    if tgt.startswith(SHEET + "_"):
        j = int(tgt.rsplit("_", 1)[1])
        cell = dep.crop(((j % dcols) * 128, (j // dcols) * 256, (j % dcols) * 128 + 128, (j // dcols) * 256 + 256))
    else:
        cell = Image.new("RGBA", (128, 256), (0, 0, 255, 255))
    a = np.asarray(art)
    dc = np.asarray(cell)
    miss = (a[:, :, 3] > 0) & (dc[:, :, 3] == 0)
    m = np.array(cell.convert("RGBA"))
    m[miss] = (255, 0, 0, 255)
    out.alpha_composite(art, (c * 260, 30))
    out.alpha_composite(Image.fromarray(m), (c * 260 + 130, 30))
    d.text((c * 260, 5), "%d -> %s  miss %d" % (i, tgt.replace(SHEET, "e"), int(miss.sum())), fill=(255, 255, 255, 255))
out.save(os.path.join(os.path.dirname(os.path.abspath(__file__)), "_esc_depth_view.png"))
print({i: assign.get("%s_%d" % (SHEET, i), "own") for i in idx})
