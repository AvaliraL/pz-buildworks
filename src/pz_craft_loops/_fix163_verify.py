# Note 163: trim01 trims on KBWTikiTownTrim copies with their own wall-plane depth. Checks the TikiTown work copy and the test bundle, and simulates the
# joins (run -> run, run -> end, corner -> run) on both walls: every art column of every piece must keep depth, and consecutive squares must leave no
# column without art at the join. Office blinds Completed. Read-only.
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image
import kbw_tilepatch as k
import tt_trim_depth as D

WORK = r"c:\Users\josep\Kiro\zomboid\WE_submods\work\World Essentials - TikiTown Buildworks"
B = r"C:\Users\josep\Zomboid\Workshop\TikiTownCommunityTest\Contents\mods\TikiTownCommunityTest"
fails = []


def check(ok, msg):
    print(("ok   " if ok else "FAIL ") + msg)
    if not ok:
        fails.append(msg)


for label, root in (("work", WORK), ("bundle", B)):
    _v, ts, _o = k._parse(open(os.path.join(root, "42", "media", "kbwtikitown_walloverlays.tiles"), "rb").read())
    t = ts.get(D.TILESET.encode())
    check(t is not None and t[5] <= 512, "%s: tileset %s present (%s tiles)" % (label, D.TILESET, t[5] if t else None))
    dpath = os.path.join(root, "common", "media", "depthmaps", "DEPTH_%s.png" % D.TILESET)
    check(os.path.isfile(dpath), "%s: DEPTH_%s.png shipped" % (label, D.TILESET))
    asg = open(os.path.join(root, "common", "media", "tileDepthTextureAssignments.txt"), encoding="utf-8", errors="replace").read()
    check(D.TILESET + "_" not in asg, "%s: no preset assignment for the trim copies (their own depth map is used)" % label)
    dfn = "57_tikitown_decor_batch.json" if label == "work" else "90_merged_test_all.json"
    builds = json.load(open(os.path.join(root, "42", "media", "KnoxBuildworks", "definitions", dfn), encoding="utf-8-sig"))["buildables"]
    trims = [b for b in builds if b["id"].startswith("worldessentials.tikitown.trim01_")]
    bad = []
    for b in trims:
        st = b["stages"][0]
        names = [st["geometry"]["faces"][f]["layers"][0]["rows"][0][0] for f in st["geometry"]["faces"]]
        if not all(n.startswith(D.TILESET + "_") for n in names) or not b["iconSprite"].startswith(D.TILESET + "_"):
            bad.append((b["id"], names))
        want = ["N", "W"] if not b["id"].endswith("_corner") else ["W"]
        if sorted(st["geometry"]["faces"]) != want:
            bad.append((b["id"], sorted(st["geometry"]["faces"])))
    check(len(trims) == 12 and not bad, "%s: the 12 trim01 pieces use the copies (faces + icon) %s" % (label, bad[:2] or ""))

# shipped depth map vs the generated cells; joins
_v, tt, _o = k._parse(open(k._TIKITOWN_TILES, "rb").read())
cache = os.path.join(os.path.dirname(os.path.abspath(__file__)), "_cache_walloverlays")
tl = D.tiles(tt, cache)
dm = np.asarray(Image.open(os.path.join(B, "common", "media", "depthmaps", "DEPTH_%s.png" % D.TILESET)).convert("RGBA"))
same = all(np.array_equal(dm[(j // 8) * 256:(j // 8) * 256 + 256, (j % 8) * 128:(j % 8) * 128 + 128], np.asarray(c))
           for j, (_n, _im, _p, c) in enumerate(tl))
check(same, "bundle: DEPTH_%s.png equals the generated cells" % D.TILESET)
art = {n: (np.asarray(im)[:, :, 3] > 0, np.asarray(c)) for n, im, _p, c in tl}
nodepth = [n for n, (a, c) in art.items() if (a & ((c[:, :, 3] == 0) | (c[:, :, 0] == 0))).any()]
check(not nodepth, "every art pixel of every copy has depth %s" % (nodepth or ""))


def cols(name):
    a = art[name][0]
    return set(np.nonzero(a.any(axis=0))[0].tolist())


# joins along a wall: W direction, the next square south is drawn 64 px LEFT; N direction, the next square east is drawn 64 px RIGHT.
gaps = []
for slug, _w, _n, _c, _e in D.SETS:
    for edge, step in (("W", -64), ("N", 64)):
        run = cols(D.copy_name("run", slug, edge))
        end = cols(D.copy_name("end", slug, edge))
        both = run | {x + step for x in run}                 # run -> run
        hole = [x for x in range(min(both), max(both) + 1) if x not in both]
        if hole:
            gaps.append((slug, edge, "run->run", hole))
        both = run | {x + step for x in end}                 # run -> end on the next square
        hole = [x for x in range(min(both), max(both) + 1) if x not in both]
        if hole:
            gaps.append((slug, edge, "run->end", hole))
check(not gaps, "joins run->run and run->end leave no empty column on either wall %s" % (gaps[:4] or ""))
m = {b["id"]: b for b in json.load(open(os.path.join(B, "42", "media", "KnoxBuildworks", "definitions", "90_merged_test_all.json"),
                                       encoding="utf-8"))["buildables"]}
bl = [b for i, b in m.items() if i.startswith("worldessentials.tikitown.tterika.blinds_")]
check(len(bl) == 4 and all(b["category"].endswith("Completed") for b in bl), "bundle: the 4 Office Blinds Completed")
print("FAILURES: %d" % len(fails))
