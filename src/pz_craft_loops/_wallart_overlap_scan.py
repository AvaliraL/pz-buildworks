# Wall-hung TikiTown art that reaches the columns where neighbouring wall footprints overlap (the wall preset footprint is 67 px wide but wall
# squares step 64 px, so N walls overlap their neighbours on x 60-62 and 124-126, W walls on x 0-1 and 64-65): a pixel there loses the depth test
# against the neighbouring wall and is cut off (user, 2026-12-14: Abstract Clocks lost its right frame). Safe interval: N 63-123, W 2-63.
# Single-tile W / N faces of everything wall-hung EXCEPT the edge-to-edge strips (trim, base / crown / garage / window trim), which must join.
# Read-only.
import json, os, sys
from collections import defaultdict
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image
import kbw_tilepatch as k
import tikitown_wall_overlays as two

B = (r"C:\Users\josep\Zomboid\Workshop\TikiTownCommunityTest\Contents\mods\TikiTownCommunityTest\42\media\KnoxBuildworks"
     r"\definitions\90_merged_test_all.json")
CACHE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "_cache_walloverlays")
SAFE = {"N": (63, 123), "W": (2, 63)}
STRIP = ("trim", "Trim", "Wall Trim", "Moulding")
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


todo, need = [], set()
for b in m:
    if not b["id"].startswith(("worldessentials.tikitown.", "tikitown.")):
        continue
    pl = b.get("placement") or {}
    if pl.get("kind") in ("wall", "floor", "wallCovering"):
        continue
    sub = b.get("subcategory") or ""
    if sub in ("Wall Trim", "Newburbs Trim") or "trim" in b["id"] or "Trim" in (b.get("displayName") or "") \
            or "Moulding" in (b.get("displayName") or ""):
        continue
    for f, face in ((b["stages"][0].get("geometry") or {}).get("faces") or {}).items():
        if f not in SAFE:
            continue
        ss = []
        sprites(face, ss)
        if len(ss) != 1:
            continue
        sh, _, i = ss[0].rpartition("_")
        if sh.encode() in tt and i.isdigit() and int(i) < len(tt[sh.encode()][6]):
            props = {x.decode() for x, _b in tt[sh.encode()][6][int(i)]}
            if props & {"attachedN", "attachedW", "attachedE", "attachedS", "WallOverlay"}:     # a wall-hung tile
                need.add(ss[0])
                todo.append((b, f, ss[0]))
k._extract_from_pack(two._TIKITOWN_PACK, {s for s in need if not os.path.isfile(os.path.join(CACHE, s + ".png"))}, CACHE)
res, pieces = {}, defaultdict(list)
for b, f, s in todo:
    a = np.asarray(Image.open(os.path.join(CACHE, s + ".png")).convert("RGBA"))[:, :, 3] > 40
    if not a.any():
        continue
    ys, xs = np.nonzero(a)
    lo, hi = SAFE[f]
    width = int(xs.max() - xs.min() + 1)
    bad = int(a[:, :lo].sum() + a[:, hi + 1:].sum())
    res[s] = (f, int(xs.min()), int(xs.max()), width, bad)
    if bad:
        pieces[b["id"]].append((f, s, int(xs.min()), int(xs.max()), width, bad, b.get("displayName"), b.get("subcategory")))
KEEP = ("Decorations", "Lighting", "Vegetation", "Appliances", "Furniture", "Windows", "Wall Paint & Cladding")
pieces = defaultdict(list, {bid: v for bid, v in pieces.items() if v[0][7] in KEEP and "roof" not in bid})
print("pieces with art in the overlap columns:", len(pieces), "| sprites:", sum(len(v) for v in pieces.values()))
by_sub = defaultdict(int)
for v in pieces.values():
    by_sub[v[0][7]] += 1
print("by subcategory:", dict(by_sub))
wide = [(bid, x) for bid, v in pieces.items() for x in v if x[4] > SAFE[x[0]][1] - SAFE[x[0]][0] + 1]
print("faces wider than the safe interval (cannot be centred without scaling):", len(wide))
for bid, x in wide[:10]:
    print("   ", bid.split(".")[-1], x)
for bid, v in sorted(pieces.items())[:60]:
    print("  %-44s %-34s %s" % (bid.split(".")[-1][:44], v[0][6], "; ".join("%s x%d-%d w%d" % (x[0], x[2], x[3], x[4]) for x in v)))
