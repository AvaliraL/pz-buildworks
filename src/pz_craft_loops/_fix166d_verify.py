# Note 166d checks (read-only, built files): gap-free N theatre strip copies (tiles / pack / depth / overlap with the next square), WE's 12 strips use
# them as their N face (bundle + hand-off patch), the strip link knows them, the fish tank has no glass over the squares behind.
import glob, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image
import kbw_tilepatch as k
import theatre_neon_copies as tnc
import light_group
import tt_polish_copies as P

M = r"c:\Users\josep\Kiro\zomboid\tikitown\merged_test_upload\Contents\mods\TikiTownCommunityTest"
fails = []


def check(ok, msg):
    print(("ok   " if ok else "FAIL ") + msg)
    if not ok:
        fails.append(msg)


_v, ts, order = k._parse(open(os.path.join(M, "42", "media", "kbwcommunity_store.tiles"), "rb").read())
check(tnc.TILESET.encode() in ts and ts[tnc.TILESET.encode()][4] == 5, "bundle store tiles: %s (id 5)" % tnc.TILESET)
check(len({ts[o][4] for o in order}) == len(order), "tileset ids unique %s" % [ts[o][4] for o in order])
pr = [dict((a.decode(), b.decode()) for a, b in p) for p in ts[tnc.TILESET.encode()][6][:12]]
check(all("lightswitch" in p and "attachedN" in p for p in pr), "12 copies keep the vanilla light / attachedN props")
check(all(("FasciaEdge" in p) == (tnc.COPIES[j][2] == "high") for j, p in enumerate(pr)), "high copies keep FasciaEdge, low ones none")
data = open(os.path.join(M, "42", "media", "texturepacks", "KBWCommunityStore.pack"), "rb").read()
check(all(tnc.copy_name(j).encode() in data for j in range(12)), "pack holds the 12 copies")
dep = np.asarray(Image.open(os.path.join(M, "common", "media", "depthmaps", "DEPTH_%s.png" % tnc.TILESET)).convert("RGBA"))
for j, (t, slug, lvl) in enumerate(tnc.assets()[0][:12] and tnc.COPIES):
    im = np.asarray(tnc.assets()[0][j][1])[:, :, 3] if j in (0, 1) else None
    if im is None:
        continue
    cell = dep[(j // 8) * 256:(j // 8) * 256 + 256, (j % 8) * 128:(j % 8) * 128 + 128]
    ys, xs = np.nonzero(im)
    # the next square along the N wall is drawn 64 px right / 32 px down: the copy must reach past x 64 + its own start
    check(xs.max() >= xs.min() + 64 + 1, "%s %s: art x %d-%d overlaps the next square's tile (starts %d)" % (slug, lvl, xs.min(), xs.max(), xs.min() + 64))
    check(((cell[:, :, 3] > 0) == (im > 0)).all(), "%s %s: depth on every art px" % (slug, lvl))
defs = {}
for p in glob.glob(os.path.join(M, "42", "media", "KnoxBuildworks", "definitions", "*.json")):
    d = json.load(open(p, encoding="utf-8-sig"))
    for b in d.get("buildables", []) if isinstance(d, dict) else []:
        defs[b["id"]] = b
patch = json.load(open(os.path.join(r"c:\Users\josep\Kiro\zomboid\WE_submods\work\World Essentials - Knox Buildworks Expansion (our files only)",
                                    "42", "media", "KnoxBuildworks", "definitions", "99b_neon_strip_names.json"), encoding="utf-8"))["patches"]
n_b = n_p = 0
for t, slug, lvl in tnc.COPIES:
    bid = "worldessentials.kbw.location_entertainment_theatre_01_%d" % (t - 2)
    want = tnc.copy_for(t)
    fb = defs[bid]["stages"][0]["geometry"]["faces"]
    n_b += fb["N"]["layers"][0]["rows"] == [[want]] and fb["W"]["layers"][0]["rows"] == [["location_entertainment_theatre_01_%d" % (t - 2)]]
    fp = patch[bid]["stages"][0]["geometry"]["faces"]
    n_p += fp["N"]["layers"][0]["rows"] == [[want]]
check(n_b == 12, "bundle: the 12 WE strips draw their N face from the copy, other faces unchanged (%d)" % n_b)
check(n_p == 12, "hand-off patch: the 12 strips' stages carry the copy (%d)" % n_p)
lua = light_group.lua()
check('"KBWCommunityTheatreNeon_"' in lua, "strip link Lua maps the copies")
for s in ("tikitown-props-05_8", "tikitown-props-05_9"):
    im = [t for t in P.tiles() if t[0] == P.copy_name(s)][0][1]
    surf = 18 if s.endswith("_8") else 20
    check(int(P._behind_glass_mask(im, surf).sum()) == 0, "%s: no glass over the squares behind" % s)
print("FAILURES: %d" % len(fails))
sys.exit(1 if fails else 0)
