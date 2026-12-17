# Note 166d (read-only): the theatre neon strip faces (WE's red low straight strip, theatre_01_136): per face the tile, its art box, and how its
# depth cell (vanilla DEPTH map / assignment) covers the art: art px without depth are dropped by the engine (note 163).
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image
import kbw_tilepatch as k
import container_capacity_audit as cca

WE = r"C:\Program Files (x86)\Steam\steamapps\workshop\content\108600\3733324672\mods\World Essentials - Knox Buildworks Expansion\42\media\KnoxBuildworks\definitions"
P = cca.tile_props()
b = [b for b in json.load(open(os.path.join(WE, "06_furniture.json"), encoding="utf-8-sig"))["buildables"] if b["id"].endswith("theatre_01_136")][0]
faces = {f: [c for L in v["layers"] for r in L["rows"] for c in r if c] for f, v in b["stages"][0]["geometry"]["faces"].items()}
print("faces", faces)
cache = os.path.join(os.path.dirname(os.path.abspath(__file__)), "_cache_theatre")
os.makedirs(cache, exist_ok=True)
names = {s for v in faces.values() for s in v} | {"location_entertainment_theatre_01_%d" % i for i in range(136, 160)}
k._extract_from_pack(k._VANILLA_TILES2X_PACK, names, cache)
M = r"C:\Program Files (x86)\Steam\steamapps\common\ProjectZomboid\media"
print("depth map file:", [f for f in os.listdir(os.path.join(M, "depthmaps")) if "theatre" in f.lower()][:5] if os.path.isdir(os.path.join(M, "depthmaps")) else "no media/depthmaps")
for i in range(136, 160):
    s = "location_entertainment_theatre_01_%d" % i
    f = os.path.join(cache, s + ".png")
    if not os.path.isfile(f):
        continue
    a = np.asarray(Image.open(f).convert("RGBA"))[:, :, 3]
    ys, xs = np.nonzero(a)
    p = P.get(s, {})
    att = [x for x in p if x.startswith("attached") or x == "FasciaEdge"]
    print("%3d box x %3d-%3d y %3d-%3d  %s" % (i, xs.min(), xs.max(), ys.min(), ys.max(), att))
