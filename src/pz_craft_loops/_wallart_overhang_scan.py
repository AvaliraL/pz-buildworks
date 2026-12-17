# Wall-hung TikiTown pieces whose art is not inside the wall's own footprint in the tile (user, 2026-12-14: "a large number of the
# tikitown decorations dont sit in the middle of the tile, and thus overlap partly into the next wall, which then causes it to clip
# behind"). Per face tile of every overlay / wall-hung piece of the test bundle: art px (alpha > 40) outside the wall silhouette of its edge
# (vanilla wall preset depth cell), the art's x range and how far it is from centred on the wall. Read-only.
import json, os, sys
from collections import defaultdict
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image
import kbw_tilepatch as k
import store_assets as A
import tikitown_wall_overlays as two

B = (r"C:\Users\josep\Zomboid\Workshop\TikiTownCommunityTest\Contents\mods\TikiTownCommunityTest\42\media\KnoxBuildworks"
     r"\definitions\90_merged_test_all.json")
CACHE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "_cache_walloverlays")
SIL = {e: A._wall_silhouette(e) for e in "WN"}
cols = {e: np.nonzero(SIL[e].any(axis=0))[0] for e in "WN"}
print("wall silhouette x range: W %d-%d  N %d-%d" % (cols["W"].min(), cols["W"].max(), cols["N"].min(), cols["N"].max()))
m = json.load(open(B, encoding="utf-8"))["buildables"]
_v, tt, _o = k._parse(open(k._TIKITOWN_TILES, "rb").read())


def sprites(node, out):
    if isinstance(node, dict):
        for kk, v in node.items():
            sprites(v, out)
    elif isinstance(node, list):
        for x in node:
            sprites(x, out)
    elif isinstance(node, str) and "_" in node:
        out.append(node)


rows = []
need = set()
pieces = []
for b in m:
    if not b["id"].startswith(("worldessentials.tikitown.", "tikitown.")):
        continue
    pl = b.get("placement") or {}
    if not (pl.get("kind") == "overlay" or (pl.get("needToBeAgainstWall") and pl.get("kind") == "object")):
        continue
    faces = (b["stages"][0].get("geometry") or {}).get("faces") or {}
    for f, face in faces.items():
        ss = []
        sprites(face, ss)
        for s in ss:
            sh, _, i = s.rpartition("_")
            if sh.encode() in tt and i.isdigit():
                need.add(s)
                pieces.append((b, f, s, len(ss)))
missing = [s for s in need if not os.path.isfile(os.path.join(CACHE, s + ".png"))]
if missing:
    k._extract_from_pack(two._TIKITOWN_PACK, set(missing), CACHE)
stat = {}
for s in need:
    p = os.path.join(CACHE, s + ".png")
    if not os.path.isfile(p):
        continue
    a = np.asarray(Image.open(p).convert("RGBA"))[:, :, 3] > 40
    if not a.any():
        continue
    sh, _, i = s.rpartition("_")
    props = {x.decode() for x, _b in tt[sh.encode()][6][int(i)]}
    edge = "N" if props & {"attachedN", "attachedS"} else "W" if props & {"attachedW", "attachedE"} else None
    if edge is None:
        continue
    out = a & ~SIL[edge]
    ys, xs = np.nonzero(a)
    lo, hi = cols[edge].min(), cols[edge].max()
    stat[s] = dict(edge=edge, total=int(a.sum()), outside=int(out.sum()), x0=int(xs.min()), x1=int(xs.max()), lo=int(lo), hi=int(hi))
bad = defaultdict(list)
allp = defaultdict(int)
for b, f, s, n in pieces:
    st = stat.get(s)
    if not st:
        continue
    sub = "%s / %s" % (b.get("category", "?").split(" - ")[0], b.get("subcategory"))
    allp[sub] += 1
    if st["outside"] > 0.02 * st["total"]:
        bad[sub].append((b["id"].split(".")[-1], f, s, n, st))
print("faces measured by subcategory:", dict(allp))
for sub, lst in sorted(bad.items(), key=lambda kv: -len(kv[1])):
    print("== %s: %d face tiles over the wall footprint by > 2%%" % (sub, len(lst)))
    for pid, f, s, n, st in lst[:6]:
        print("   %-44s %s %-36s tiles/face %d  art x %3d-%3d  wall x %3d-%3d  outside %4d of %4d (%.0f%%)" % (
            pid, f, s, n, st["x0"], st["x1"], st["lo"], st["hi"], st["outside"], st["total"], 100.0 * st["outside"] / st["total"]))
tot = sum(len(v) for v in bad.values())
print("TOTAL face tiles over:", tot, "of", sum(allp.values()))
json.dump({s: v for s, v in stat.items()}, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "_wallart_overhang.json"), "w"))
