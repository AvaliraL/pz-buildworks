# Note 154 checks: statuses (Dylan, TikiTown floors / furniture / couches / windows, bins + Reinforced), BLOCKTRASHER sign raised,
# toilet roll holder on the neon validator, fish tank seated on the table with the glass behind the table top. Read-only.
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image
import kbw_tilepatch as k
import neon_placement as npl
import tt_polish_copies as P

B = r"C:\Users\josep\Zomboid\Workshop\TikiTownCommunityTest\Contents\mods\TikiTownCommunityTest"
WT = r"c:\Users\josep\Kiro\zomboid\WE_submods\work\World Essentials - TikiTown Buildworks"
fails = []


def check(ok, msg):
    print(("ok   " if ok else "FAIL ") + msg)
    if not ok:
        fails.append(msg)


m = json.load(open(os.path.join(B, "42", "media", "KnoxBuildworks", "definitions", "90_merged_test_all.json"), encoding="utf-8"))
by = {b["id"]: b for b in m["buildables"]}
st = lambda b: "Completed" if b["category"].endswith("Completed") else "In Progress"
dy = [b for i, b in by.items() if i.startswith("community.dylan.")]
check(dy and all(st(b) == "Completed" for b in dy), "bundle: all %d Dylan pieces Completed" % len(dy))
tt = [b for i, b in by.items() if i.startswith("worldessentials.tikitown.")]
for sub in ("Floors", "Furniture", "Couches", "Windows"):
    ip = [b["id"] for b in tt if b.get("subcategory") == sub and st(b) == "In Progress"]
    check(not ip, "bundle: no TikiTown %s In Progress %s" % (sub, ip or ""))
bins = [b for i, b in by.items() if i.startswith("worldessentials.tikitown.tt_bins_")]
check(len(bins) == 32 and all(st(b) == "Completed" for b in bins),
      "bundle: 16 TikiTown bins + 16 Reinforced, all Completed (user, 2026-12-14: the Trash Cans category is complete)")
trh = by.get("worldessentials.tikitown.props05_toilet_roll_holder")
check(trh is not None and st(trh) == "Completed", "bundle: Toilet Roll Holder Completed")
check(sum(b["id"].endswith(".reinforced") for b in bins) == 16, "bundle: 16 Reinforced bins")

# toilet roll holder
for label, doc in (("bundle", m), ("TikiTown work", json.load(open(os.path.join(
        WT, "42", "media", "KnoxBuildworks", "definitions", "57_tikitown_decor_batch.json"), encoding="utf-8-sig")))):
    tr = [b for b in doc["buildables"] if b["id"] == "worldessentials.tikitown.props05_toilet_roll_holder"]
    check(len(tr) == 1 and "needToBeAgainstWall" not in tr[0]["placement"]
          and all((s.get("callbacks") or {}).get("onIsValid") == npl.CALLBACK for s in tr[0]["stages"]),
          "%s: toilet roll holder uses %s, no needToBeAgainstWall" % (label, npl.CALLBACK))
for p in (os.path.join(B, "42", "media", "lua", "shared", npl.LUA_NAME), os.path.join(WT, "42", "media", "lua", "shared", npl.LUA_NAME)):
    t = open(p, encoding="utf-8").read() if os.path.isfile(p) else ""
    check('["KBWTikiTownExtras_32"] = true' in t and '["KBWTikiTownExtras_33"] = true' in t, "%s lists the toilet roll copies" % p)
_v, ts, _o = k._parse(open(os.path.join(B, "42", "media", "kbwtikitown_walloverlays.tiles"), "rb").read())
ex = ts[b"KBWTikiTownExtras"][6]
check(any(a == b"attachedW" for a, _b in ex[32]) and any(a == b"attachedN" for a, _b in ex[33]),
      "toilet roll copies 32 / 33 flagged attachedW / attachedN")

# fish tank
t = {n: (im, c) for n, im, _p, c in P.tiles()}
for s, surf in (("tikitown-props-05_8", 18), ("tikitown-props-05_9", 20)):
    im, cell = t[P.copy_name(s)]
    a = np.asarray(im)[:, :, 3]
    ys, xs = np.nonzero(a > 40)
    w = xs.max() + 1 - xs.min()
    # footprint centre row on a Surface-34 table; k._dylan_recentre seats vanilla-style at 156 - 2
    seat = ys.max() + 1 - 2 * (34 - surf) - w / 4.0
    cx = (xs.min() + xs.max() + 1) / 2.0
    check(abs(seat - 154) <= 1 and abs(cx - 64) <= 1, "%s: seated on the table plane (centre row %.1f, x %.1f)" % (s, seat, cx))
    d = np.asarray(cell).astype(int)
    tcap = np.asarray(k._dylan_table_cap(Image.new("RGBA", (128, 256), (255,) * 4), surf)).astype(int)[:, 0, 0]
    glass = (a >= 41) & (a < 200)
    solid = a >= 200
    rows = np.nonzero(glass)[0]
    check(glass.any() and all(d[y, x, 0] > tcap[y] for y, x in zip(*np.nonzero(glass))),
          "%s: %d glass px behind the table top" % (s, int(glass.sum())))
    check(all(d[y, x, 0] <= tcap[y] for y, x in zip(*np.nonzero(solid))), "%s: opaque px in front of the table top" % s)
    check(bool((d[:, :, 3] > 0)[a > 0].all()) and not ((d[:, :, 0] == 0) & (a > 0)).any(), "%s: every art px has depth" % s)
for root in (B, WT):
    dep = os.path.join(root, "common", "media", "depthmaps", "DEPTH_KBWTikiTownPolish.png")
    ok = os.path.isfile(dep)
    if ok:
        D = np.asarray(Image.open(dep).convert("RGBA"))
        for j, (n, _im, _p, c) in enumerate(P.tiles()):
            ok = ok and np.array_equal(D[(j // 8) * 256:(j // 8) * 256 + 256, (j % 8) * 128:(j % 8) * 128 + 128], np.asarray(c))
    check(ok, "%s: DEPTH_KBWTikiTownPolish.png matches the new cells" % root)
print("FAILURES: %d" % len(fails))
