# List every file-57 poster piece: name, faces, art x range per face tile, art width / height, outside-footprint share. Read-only.
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image
import store_assets as A
import kbw_tilepatch as k
import tikitown_wall_overlays as two

CACHE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "_cache_walloverlays")
SIL = {e: A._wall_silhouette(e) for e in "WN"}
doc = json.load(open(r"c:\Users\josep\Kiro\zomboid\tikitown\57_tikitown_decor_batch.json", encoding="utf-8"))
need = set()
for b in doc["buildables"]:
    if b.get("subcategory") == "Posters":
        for face in b["stages"][0]["geometry"]["faces"].values():
            for row in face["layers"][0]["rows"]:
                need.update(row)
k._extract_from_pack(two._TIKITOWN_PACK, {s for s in need if not os.path.isfile(os.path.join(CACHE, s + ".png"))}, CACHE)
for b in doc["buildables"]:
    if b.get("subcategory") != "Posters":
        continue
    parts = []
    for f in ("N", "W"):
        rows = b["stages"][0]["geometry"]["faces"][f]["layers"][0]["rows"]
        for r, row in enumerate(rows):
            for c, s in enumerate(row):
                a = np.asarray(Image.open(os.path.join(CACHE, s + ".png")).convert("RGBA"))[:, :, 3] > 40
                ys, xs = np.nonzero(a)
                out = int((a & ~SIL[f]).sum())
                parts.append("%s[%d,%d] x%3d-%3d y%3d-%3d w%2d h%3d out%d" % (f, r, c, xs.min(), xs.max(), ys.min(), ys.max(),
                                                                                xs.max() - xs.min() + 1, ys.max() - ys.min() + 1, out))
    print("%-34s %-34s | %s" % (b["id"].split(".")[-1], b["displayName"], " | ".join(parts)))
