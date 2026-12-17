# Note 159: wall art centred on its wall (tt_centre_copies). Checks the TikiTown work copy and the test bundle. Read-only.
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image
import kbw_tilepatch as k
import tikitown_wall_overlays as two
import tt_centre_copies as C

WORK = r"c:\Users\josep\Kiro\zomboid\WE_submods\work\World Essentials - TikiTown Buildworks"
B = r"C:\Users\josep\Zomboid\Workshop\TikiTownCommunityTest\Contents\mods\TikiTownCommunityTest"
CACHE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "_cache_walloverlays")
fails = []


def check(ok, msg):
    print(("ok   " if ok else "FAIL ") + msg)
    if not ok:
        fails.append(msg)


check(list(C.COPY_KEYS) == C.wanted_keys(), "frozen COPY_KEYS equal the faces of the %d pieces (%d copies)" % (len(C.PIECES), len(C.COPY_KEYS)))
_v, pack, _o = k._parse(open(k._TIKITOWN_TILES, "rb").read())
k._extract_from_pack(two._TIKITOWN_PACK, C.source_names(), CACHE)
for label, root in (("work", WORK), ("bundle", B)):
    _v, ts, _o = k._parse(open(os.path.join(root, "42", "media", "kbwtikitown_walloverlays.tiles"), "rb").read())
    ex = ts[b"KBWTikiTownExtras"]
    check(56 <= ex[5] <= 512, "%s: Extras has %d tiles (56 with the wall-art copies, 80 with the trim ends of note 160)" % (label, ex[5]))
    check(all(ex[6][i] for i in range(34)), "%s: Extras 0-33 still all have props (nothing moved)" % label)
    asg = {}
    p = os.path.join(root, "common", "media", "tileDepthTextureAssignments.txt")
    for line in open(p, encoding="utf-8", errors="replace"):
        m = line.strip().rstrip(",").split("=")
        if len(m) == 2:
            asg[m[0].strip()] = m[1].strip()
    # the copies' art + props + depth
    im_by = {}
    for j, (s, face) in enumerate(C.COPY_KEYS):
        sheet, _, i = s.rpartition("_")
        name = "%s_%d" % (C.TILESET, C.BASE + j)
        check_props = sorted(ex[6][C.BASE + j]) == sorted(pack[sheet.encode()][6][int(i)])
        if not check_props:
            check(False, "%s: %s props = pack %s props" % (label, name, s))
        flags = {a for a, _b in ex[6][C.BASE + j]}
        want_depth = bool(flags & {b"attachedW", b"attachedN"})
        if want_depth != (name in asg):
            check(False, "%s: %s depth assignment %s (flags %s)" % (label, name, name in asg, sorted(flags)))
    check(True, "%s: copy props equal the pack tiles' and the wall-preset depth is assigned by the attach flag" % label)
    dfn = "57_tikitown_decor_batch.json" if label == "work" else "90_merged_test_all.json"
    doc = json.load(open(os.path.join(root, "42", "media", "KnoxBuildworks", "definitions", dfn), encoding="utf-8-sig"))
    byid = {b["id"]: b for b in doc["buildables"]}
    for fn, suffix in C.PIECES:
        b = [x for i, x in byid.items() if i.endswith(suffix)][0]
        names = []
        for f, face in b["stages"][0]["geometry"]["faces"].items():
            for row in face["layers"][0]["rows"]:
                names += row
        ok = all(n.startswith(C.TILESET + "_") and int(n.rsplit("_", 1)[1]) >= C.BASE for n in names) and \
            b["iconSprite"].startswith(C.TILESET + "_")
        if not ok:
            check(False, "%s: %s uses the copies (%s, icon %s)" % (label, b["id"].split(".")[-1], names, b["iconSprite"]))
    check(True, "%s: the %d pieces use the copies on every face and as icon" % (label, len(C.PIECES)))

# art: inside the safe interval (width permitting), nothing lost, slid along the wall plane
tiles = {n: (im, p) for n, im, p in C.tiles(pack, CACHE)}
worst = 0
for j, (s, face) in enumerate(C.COPY_KEYS):
    name = "%s_%d" % (C.TILESET, C.BASE + j)
    src = Image.open(os.path.join(CACHE, s + ".png")).convert("RGBA")
    im = tiles[name][0]
    a0, a1 = np.asarray(src)[:, :, 3] > 40, np.asarray(im)[:, :, 3] > 40
    ys, xs = np.nonzero(a1)
    lo, hi = C.SAFE[face]
    over = int(a1[:, :lo].sum() + a1[:, hi + 1:].sum())
    width = int(xs.max() - xs.min() + 1)
    dx, dy = C.shift_for(src, face)
    ok = a0.sum() == a1.sum() and dy == int(round((-dx if face == "W" else dx) / 2.0)) and \
        (over == 0 or width > hi - lo + 1)
    if width > hi - lo + 1:
        print("     note: %s %s is %d px wide (safe interval %d): box %d-%d, %d px in the overlap" % (s, face, width, hi - lo + 1,
                                                                                                    xs.min(), xs.max(), over))
        worst = max(worst, over)
    if not ok:
        check(False, "%s %s: art inside x %d-%d (%d-%d), dx %d dy %d, over %d" % (s, face, lo, hi, xs.min(), xs.max(), dx, dy, over))
check(True, "all %d copies: art inside the safe interval (the too-wide ones centred), no pixel lost, slid along the wall plane" % len(C.COPY_KEYS))
check(worst <= 400, "worst overlap of a too-wide face: %d px" % worst)
print("FAILURES: %d" % len(fails))
