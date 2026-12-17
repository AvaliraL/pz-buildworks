# Double-hung windows (fixtures_windows_ddd_02 8-11 white, 16-19 chrome) in a vanilla window frame (walls_exterior_house_01
# 8 W / 9 N frames), plus the pack's tileDepthTextureAssignments for them. _dh_check.png. Read-only.
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image, ImageDraw
import kbw_tilepatch as k

FS = "fixtures_windows_ddd_02"
cache = os.path.join(os.path.dirname(os.path.abspath(__file__)), "_cache_labeled")
idx = [8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19]
k._extract_from_pack(k._DECOR_PACK, {"%s_%d" % (FS, i) for i in idx}, cache)
frames = {"W": "walls_exterior_house_01_8", "N": "walls_exterior_house_01_9"}
k._extract_from_pack(k._VANILLA_TILES2X_PACK, set(frames.values()), cache)
media = os.path.dirname(k._COMMUNITY_TILES)
assign = {}
p = os.path.join(media, "tileDepthTextureAssignments.txt")
if os.path.isfile(p):
    for line in open(p, encoding="utf-8", errors="replace"):
        q = line.strip().rstrip(",").split("=")
        if len(q) == 2 and q[0].strip().startswith(FS):
            assign[q[0].strip()] = q[1].strip()
dfile = os.path.join(media, "depthmaps", "DEPTH_%s.png" % FS)
print("pack depth file:", os.path.isfile(dfile))
out = Image.new("RGBA", (128 * len(idx), 300), (0, 200, 0, 255))
d = ImageDraw.Draw(out)
for c, i in enumerate(idx):
    face = "W" if i % 2 == 0 else "N"
    im = Image.open(os.path.join(cache, "%s_%d.png" % (FS, i))).convert("RGBA")
    fr = Image.open(os.path.join(cache, frames[face] + ".png")).convert("RGBA")
    out.alpha_composite(fr, (c * 128, 40))
    out.alpha_composite(im, (c * 128, 40))
    a = np.asarray(im)[:, :, 3]
    ys, xs = np.nonzero(a)
    d.text((c * 128 + 2, 2), "%d %s" % (i, face), fill=(0, 0, 0, 255))
    d.text((c * 128 + 2, 14), "x%d-%d" % (xs.min(), xs.max()) if len(xs) else "empty", fill=(0, 0, 0, 255))
    print(i, face, "art x %s-%s y %s-%s" % ((xs.min(), xs.max(), ys.min(), ys.max()) if len(xs) else ("-",) * 4),
          "depth ->", assign.get("%s_%d" % (FS, i), "own" if os.path.isfile(dfile) else "none"))
out.save(os.path.join(os.path.dirname(os.path.abspath(__file__)), "_dh_check.png"))
