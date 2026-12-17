# Wall-hung TikiTown art vs the wall it hangs on (user, 2026-12-14: "a large number of the tikitown decorations dont sit in the middle of the
# tile, and thus overlap partly into the next wall, which then causes it to clip behind"). Edge = the FACE the piece is built on (W / N), not the
# tile flags. Per face tile: art px (alpha > 40) outside the wall's footprint (vanilla wall preset depth cell of that edge), the art's x range and
# its centre against the wall's centre. 1-tile faces only (multi-tile pieces join across tiles). Read-only.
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
WC = {e: (np.nonzero(SIL[e].any(axis=0))[0].min(), np.nonzero(SIL[e].any(axis=0))[0].max()) for e in "WN"}
m = json.load(open(B, encoding="utf-8"))["buildables"]
_v, tt, _o = k._parse(open(k._TIKITOWN_TILES, "rb").read())


def sprites(node, out):
    if isinstance(node, dict):
        for v in node.values():
            sprites(v, out)
    elif isinstance(node, list):
        for x in node:
            sprites(x, out)
    elif isinstance(node, str) and "_" in node:
        out.append(node)


items, need = [], set()
for b in m:
    if not b["id"].startswith(("worldessentials.tikitown.", "tikitown.")):
        continue
    pl = b.get("placement") or {}
    if not (pl.get("kind") == "overlay" or (pl.get("needToBeAgainstWall") and pl.get("kind") == "object")):
        continue
    for f, face in ((b["stages"][0].get("geometry") or {}).get("faces") or {}).items():
        if f not in ("W", "N"):
            continue
        ss = []
        sprites(face, ss)
        for s in ss:                 # every tile of the face (multi-tile pieces too): each tile must stay inside its own wall footprint
            sh, _, i = s.rpartition("_")
            if sh.encode() in tt and i.isdigit():
                need.add(s)
                items.append((b, f, s))
miss = {s for s in need if not os.path.isfile(os.path.join(CACHE, s + ".png"))}
if miss:
    k._extract_from_pack(two._TIKITOWN_PACK, miss, CACHE)
res = {}
for b, f, s in items:
    p = os.path.join(CACHE, s + ".png")
    if not os.path.isfile(p):
        continue
    a = np.asarray(Image.open(p).convert("RGBA"))[:, :, 3] > 40
    if not a.any():
        continue
    ys, xs = np.nonzero(a)
    lo, hi = WC[f]
    out = a & ~SIL[f]
    res[(b["id"], f)] = dict(sprite=s, sub="%s / %s" % (b["category"].split(" - ")[0], b.get("subcategory")), name=b.get("displayName"),
                              total=int(a.sum()), out=int(out.sum()), x0=int(xs.min()), x1=int(xs.max()), lo=int(lo), hi=int(hi),
                              off=float((xs.min() + xs.max()) / 2.0 - (lo + hi) / 2.0))
groups = defaultdict(list)
for (bid, f), r in res.items():
    groups[r["sub"]].append((bid, f, r))
print("wall footprint x: W %s  N %s" % (WC["W"], WC["N"]))
for sub, lst in sorted(groups.items(), key=lambda kv: -len(kv[1])):
    over = [x for x in lst if x[2]["out"] > 0.02 * x[2]["total"]]
    print("== %s: %d face tiles, %d with > 2%% of the art outside the wall footprint" % (sub, len(lst), len(over)))
    for bid, f, r in sorted(over, key=lambda x: -x[2]["out"] / x[2]["total"])[:7]:
        print("   %-40s %s %-38s art x %3d-%3d wall %3d-%3d  centre off %+5.1f  outside %4d of %4d (%.0f%%)  %s" % (
            bid.split(".")[-1][:40], f, r["sprite"], r["x0"], r["x1"], r["lo"], r["hi"], r["off"], r["out"], r["total"],
            100.0 * r["out"] / r["total"], r["name"]))
json.dump({"%s|%s" % k_: v for k_, v in res.items()}, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "_wallart_centre.json"), "w"))
