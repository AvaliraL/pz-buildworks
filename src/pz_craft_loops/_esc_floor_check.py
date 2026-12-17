# Do same-level floors win over the escalator rails? For each rail tile, the art pixels whose depth (vanilla's assigned
# cell) is FARTHER than the floor plane at that screen pixel (637 - 2y in the cell's own coordinates, the encoding of
# dirkies_furniture_depth; lower = nearer). A floor on that pixel's square then draws over the rail. Read-only.
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image
import kbw_tilepatch as k

SHEET = "fixtures_escalators_01"
M = r"C:\Program Files (x86)\Steam\steamapps\common\ProjectZomboid\media"
cache = os.path.join(os.path.dirname(os.path.abspath(__file__)), "_cache_escalator")
idx = [16, 17, 19, 20, 21, 24, 25, 26, 27, 28, 29, 32, 33, 34, 36, 37, 40, 41, 42, 43, 44, 45]
dep = np.asarray(Image.open(os.path.join(M, "depthmaps", "DEPTH_%s.png" % SHEET)).convert("RGBA")).astype(float)
dcols = dep.shape[1] // 128
assign = {}
for line in open(os.path.join(M, "tileDepthTextureAssignments.txt"), encoding="utf-8", errors="replace"):
    p = line.strip().rstrip(",").split("=")
    if len(p) == 2:
        assign[p[0].strip()] = p[1].strip()
Y = np.mgrid[0:256, 0:128][0].astype(float)
floor = 637.0 - 2.0 * Y
for i in idx:
    name = "%s_%d" % (SHEET, i)
    a = np.asarray(Image.open(os.path.join(cache, name + ".png")).convert("RGBA"))[:, :, 3] > 0
    j = int(assign.get(name, name).rsplit("_", 1)[1])
    c = dep[(j // dcols) * 256:(j // dcols) * 256 + 256, (j % dcols) * 128:(j % dcols) * 128 + 128]
    v = c[:, :, 0]
    behind = a & (c[:, :, 3] > 0) & (v > floor + 0.5)
    ys, xs = np.nonzero(a)
    print("%2d (cell %2d) art %5d px, rows %3d-%3d, behind the floor plane %5d px (%.0f%%), worst %.0f" % (
        i, j, a.sum(), ys.min(), ys.max(), behind.sum(), 100.0 * behind.sum() / a.sum(),
        (v - floor)[behind].max() if behind.any() else 0))
