# Wall-hung TikiTown pieces whose art is clipped in game: art pixels (alpha > 40) where the tile's depth cell (pack assignment, tt_polish_copies
# ._pack_cell) has no depth (alpha 0 or r 0) are discarded by the shader. Per face tile of every overlay / wall-hung TikiTown piece of the test
# bundle (pack sprites only): clipped px, share, and which side of the art they are on. Read-only.
import json, os, sys
from collections import defaultdict
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image
import kbw_tilepatch as k
import tikitown_wall_overlays as two
import tt_polish_copies as P

B = (r"C:\Users\josep\Zomboid\Workshop\TikiTownCommunityTest\Contents\mods\TikiTownCommunityTest\42\media\KnoxBuildworks"
     r"\definitions\90_merged_test_all.json")
CACHE = P.CACHE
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


pieces, need = [], set()
for b in m:
    if not b["id"].startswith(("worldessentials.tikitown.", "tikitown.")):
        continue
    pl = b.get("placement") or {}
    if not (pl.get("kind") == "overlay" or (pl.get("needToBeAgainstWall") and pl.get("kind") == "object")):
        continue
    for f, face in ((b["stages"][0].get("geometry") or {}).get("faces") or {}).items():
        ss = []
        sprites(face, ss)
        for s in ss:
            sh, _, i = s.rpartition("_")
            if sh.encode() in tt and i.isdigit():
                need.add(s)
                pieces.append((b, f, s, len(ss)))
miss = {s for s in need if not os.path.isfile(os.path.join(CACHE, s + ".png"))}
if miss:
    k._extract_from_pack(two._TIKITOWN_PACK, miss, CACHE)
stat = {}
for s in need:
    p = os.path.join(CACHE, s + ".png")
    if not os.path.isfile(p):
        continue
    a = np.asarray(Image.open(p).convert("RGBA"))[:, :, 3] > 40
    if not a.any():
        continue
    d = P._pack_cell(s)
    has = (d[:, :, 3] > 0) & (d[:, :, 0] > 0)
    clip = a & ~has
    ys, xs = np.nonzero(a)
    cx = np.nonzero(clip.any(axis=0))[0]
    stat[s] = dict(total=int(a.sum()), clip=int(clip.sum()), x0=int(xs.min()), x1=int(xs.max()),
                   cx=(int(cx.min()), int(cx.max())) if len(cx) else None, nodepth=not has.any())
by = defaultdict(list)
n_all = defaultdict(int)
for b, f, s, n in pieces:
    st = stat.get(s)
    if not st:
        continue
    sub = "%s / %s" % (b.get("category", "?").split(" - ")[0], b.get("subcategory"))
    n_all[sub] += 1
    if st["clip"] > 0.01 * st["total"]:
        by[sub].append((b["id"].split(".")[-1], f, s, n, st))
for sub, lst in sorted(by.items(), key=lambda kv: -len(kv[1])):
    print("== %s: %d of %d face tiles clipped (> 1%% of the art without depth)" % (sub, len(lst), n_all[sub]))
    seen = set()
    for pid, f, s, n, st in lst:
        key = (s,)
        if key in seen or len(seen) >= 8:
            continue
        seen.add(key)
        print("   %-42s %s %-34s art x %3d-%3d  no-depth x %s  %4d of %4d px (%.0f%%)%s" % (
            pid, f, s, st["x0"], st["x1"], st["cx"], st["clip"], st["total"], 100.0 * st["clip"] / st["total"],
            "  NO DEPTH AT ALL" if st["nodepth"] else ""))
print("TOTAL clipped face tiles:", sum(len(v) for v in by.values()), "of", sum(n_all.values()))
json.dump(stat, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "_wallart_clip.json"), "w"))
