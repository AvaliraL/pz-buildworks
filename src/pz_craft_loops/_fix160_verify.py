# Note 160: trim End pieces on both wall edges (tt_trim_ends) + the window frame trims Completed. Checks the TikiTown work copy and the test
# bundle. Read-only.
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image, ImageOps
import kbw_tilepatch as k
import tikitown_wall_overlays as two
import tt_trim_ends as T

WORK = r"c:\Users\josep\Kiro\zomboid\WE_submods\work\World Essentials - TikiTown Buildworks"
B = r"C:\Users\josep\Zomboid\Workshop\TikiTownCommunityTest\Contents\mods\TikiTownCommunityTest"
CACHE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "_cache_walloverlays")
fails = []


def check(ok, msg):
    print(("ok   " if ok else "FAIL ") + msg)
    if not ok:
        fails.append(msg)


_v, pack, _o = k._parse(open(k._TIKITOWN_TILES, "rb").read())
k._extract_from_pack(two._TIKITOWN_PACK, T.source_names(), CACHE)
check(len(T.COPY_KEYS) == 25, "25 end copies (5 TikiTown + 20 Newburbs)")
for label, root in (("work", WORK), ("bundle", B)):
    _v, ts, _o = k._parse(open(os.path.join(root, "42", "media", "kbwtikitown_walloverlays.tiles"), "rb").read())
    ex = ts[b"KBWTikiTownExtras"]
    check(ex[5] == 80 and ex[5] <= 512, "%s: Extras has %d tiles (<= 512)" % (label, ex[5]))
    check(all(ex[6][i] for i in range(54)), "%s: Extras 0-53 still all have props (nothing moved)" % label)
    asg = {}
    for line in open(os.path.join(root, "common", "media", "tileDepthTextureAssignments.txt"), encoding="utf-8", errors="replace"):
        m = line.strip().rstrip(",").split("=")
        if len(m) == 2:
            asg[m[0].strip()] = m[1].strip()
    bad = []
    for j, (s, edge, _m) in enumerate(T.COPY_KEYS):
        name = "%s_%d" % (T.TILESET, T.BASE + j)
        flags = {a for a, _b in ex[6][T.BASE + j]}
        want = {b"WallOverlay", ("attached" + edge).encode()}
        if flags != want or name not in asg:
            bad.append((name, sorted(flags), name in asg))
    check(not bad, "%s: each copy = WallOverlay + its edge's attach flag, with a wall-preset depth %s" % (label, bad[:3] or ""))

    def tile_flags(name):
        sh, _, i = name.rpartition("_")
        t = ex if sh == T.TILESET else ts.get(sh.encode()) or pack.get(sh.encode())
        return {a.decode() for a, _b in t[6][int(i)]} if t else set()
    dfn = "35_tikitown_newburbs_trim.json" if False else None
    if label == "work":
        docs = [json.load(open(os.path.join(root, "42", "media", "KnoxBuildworks", "definitions", f), encoding="utf-8-sig"))
                for f in ("35_tikitown_newburbs_trim.json", "57_tikitown_decor_batch.json")]
        builds = [b for d in docs for b in d["buildables"]]
    else:
        builds = json.load(open(os.path.join(root, "42", "media", "KnoxBuildworks", "definitions", "90_merged_test_all.json"),
                                encoding="utf-8-sig"))["buildables"]
    ends = [b for b in builds if b["id"].endswith("_base_end") and b["id"].startswith("tikitown.newburbs_trim.")
            or b["id"].rpartition(".")[2] in T.TRIM01_END_TILE]
    check(len(ends) == 14, "%s: 14 end pieces (4 TikiTown + 10 Newburbs), found %d" % (label, len(ends)))
    problems = []
    for b in ends:
        faces = b["stages"][0]["geometry"]["faces"]
        if sorted(faces) != ["N", "W"]:
            problems.append((b["id"], "faces " + str(sorted(faces))))
            continue
        for f in ("W", "N"):
            s = faces[f]["layers"][0]["rows"][0][0]
            fl = tile_flags(s)
            if ("attached" + f) not in fl or "attachedE" in fl or "attachedS" in fl:
                problems.append((b["id"], f, s, sorted(fl)))
        if b["placement"] != {"kind": "overlay", "needToBeAgainstWall": True}:
            problems.append((b["id"], "placement", b["placement"]))
    check(not problems, "%s: every end has a W face flagged attachedW and an N face flagged attachedN %s" % (label, problems[:2] or ""))

# art: the N end is the mirror of the W end, inside the N wall's footprint on the same rows
for j, (s, edge, mdx) in enumerate(T.COPY_KEYS):
    name = "%s_%d" % (T.TILESET, T.BASE + j)
tiles = {n: im for n, im, _p in T.tiles(pack, CACHE)}
ok = True
for j, (s, edge, mdx) in enumerate(T.COPY_KEYS):
    im = tiles["%s_%d" % (T.TILESET, T.BASE + j)]
    src = Image.open(os.path.join(CACHE, s + ".png")).convert("RGBA")
    a0, a1 = np.asarray(src)[:, :, 3] > 40, np.asarray(im)[:, :, 3] > 40
    ys0, xs0 = np.nonzero(a0)
    ys1, xs1 = np.nonzero(a1)
    if a0.sum() != a1.sum() or ys0.min() != ys1.min() or ys0.max() != ys1.max():
        ok = False
        print("   art mismatch", s, edge)
    lo = 48 if s == "tikitown_trim_01_6" else 58          # the crown moulding's own N run tile starts at x 50 (it overhangs the corner by design)
    if edge == "N" and not (lo <= xs1.min() and xs1.max() <= 126):
        ok = False
        print("   N end outside the N wall", s, xs1.min(), xs1.max())
check(ok, "all 25 end copies keep their pixels and rows; the N ends sit inside the N wall footprint")

# statuses
m = json.load(open(os.path.join(B, "42", "media", "KnoxBuildworks", "definitions", "90_merged_test_all.json"), encoding="utf-8"))["buildables"]
by = {b["id"]: b for b in m}
fr = [b for i, b in by.items() if i.startswith("worldessentials.tikitown.tterika.window_frame_")]
check(len(fr) == 6 and all(b["category"].endswith("Completed") for b in fr), "bundle: the 6 TikiTown window frame trims Completed")
wt = [b["id"] for b in m if b.get("subcategory") == "Wall Trim" and b["category"].startswith("TikiTown")
      and b["category"].endswith("In Progress")]
check(not wt, "bundle: no TikiTown Wall Trim In Progress %s" % (wt or ""))
print("FAILURES: %d" % len(fails))
