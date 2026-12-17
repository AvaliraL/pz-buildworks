# Verify note 151 in the TikiTown work copy and the test bundle: the poster MoveType patch is withdrawn (no file-57 poster tile
# gets MoveType from our tile patch), LED wall lights use the neon validator (no needToBeAgainstWall) and are in its sprite list, every LED copy has an
# attach flag, escalator rails Completed.
import json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kbw_tilepatch as k
import tikitown_decor_batch as tdb
import neon_placement as npl

WORK = r"c:\Users\josep\Kiro\zomboid\WE_submods\work\World Essentials - TikiTown Buildworks"
B = r"C:\Users\josep\Zomboid\Workshop\TikiTownCommunityTest\Contents\mods\TikiTownCommunityTest"
bad = []


def check(c, m):
    print(("ok   " if c else "FAIL ") + m)
    if not c:
        bad.append(m)


want = {(s, i) for s, _f, _n, nr, wr in tdb.POSTERS for i in sum(nr, []) + sum(wr, [])}
for label, root, patch in (("work", WORK, k.TT_TILEPATCH_NAME + ".tiles"), ("bundle", B, None)):
    if patch is None:
        cands = [f for f in os.listdir(os.path.join(root, "42", "media")) if f.endswith(".tiles") and "patch" in f]
        patch = cands[0] if cands else ""
    p = os.path.join(root, "42", "media", patch)
    _v, ts, _o = k._parse(open(p, "rb").read())
    have = {(s.decode(), i) for s, t in ts.items() for i, props in enumerate(t[6])
            if any(a == b"MoveType" and v == b"WallObject" for a, v in props)}
    _v, pts, _o = k._parse(open(k._TIKITOWN_TILES, "rb").read())
    own = {(s, i) for s, i in want if any(a == b"MoveType" for a, _b in pts[s.encode()][6][i])}
    # the wall art pick-up patch was withdrawn (2026-12-14, user: keep them as plain overlays): no poster tile may get a MoveType
    # the pack does not give it
    added = (want & have) - own
    check(not added, "%s (%s): no poster tile gets MoveType from our patch (%d from the pack, %d added)"
          % (label, patch, len(own), len(added)))
    _v, ex, _o = k._parse(open(os.path.join(root, "42", "media", "kbwtikitown_walloverlays.tiles"), "rb").read())
    leds = ex[b"KBWTikiTownExtras"][6][tdb.LED_BASE:tdb.LED_BASE + 2 * (len(tdb.LEDS) + len(tdb.LED_EXTRA))]
    check(all(any(a.startswith(b"attached") for a, _b in pp) for pp in leds), "%s: every LED copy has an attach flag" % label)
    lua = open(os.path.join(root, "42", "media", "lua", "shared", npl.LUA_NAME), encoding="utf-8").read()
    n_in = sum(1 for j in range(len(leds)) if '"KBWTikiTownExtras_%d"' % (tdb.LED_BASE + j) in lua)
    check(n_in == len(leds), "%s: %d / %d LED sprites in the neon validator list" % (label, n_in, len(leds)))
d57 = json.load(open(os.path.join(WORK, "42", "media", "KnoxBuildworks", "definitions", "57_tikitown_decor_batch.json"),
                     encoding="utf-8-sig"))
ld = [b for b in d57["buildables"] if ".light_led_" in b["id"]]
check(len(ld) == 10 and all("needToBeAgainstWall" not in b["placement"] and
                            all((s.get("callbacks") or {}).get("onIsValid") == npl.CALLBACK for s in b["stages"]) for b in ld),
      "LED pieces: neon validator, no needToBeAgainstWall")
m = json.load(open(os.path.join(B, "42", "media", "KnoxBuildworks", "definitions", "90_merged_test_all.json"), encoding="utf-8"))
st = [b["category"] for b in m["buildables"] if "escalator_rail" in b["id"]]
check(st and all(c.endswith("Completed") for c in st), "bundle: escalator rails Completed %s" % st)
print("FAILURES:", len(bad))
