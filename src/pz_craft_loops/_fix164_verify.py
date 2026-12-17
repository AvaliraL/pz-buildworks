# Note 164: vanilla neon. Community deliverable 88 (end caps + signs) in the Community work copy and the test bundle; the neon validator lists the sign
# sprites; WE hand-off (Knox Expansion work/): patch file, manifest line, IG_UI names / card keys. Read-only.
import json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kbw_tilepatch as k
import neon_placement as npl
import vanilla_neon as V

WC = r"c:\Users\josep\Kiro\zomboid\WE_submods\work\World Essentials - Community Buildworks"
B = r"C:\Users\josep\Zomboid\Workshop\TikiTownCommunityTest\Contents\mods\TikiTownCommunityTest"
fails = []


def check(ok, msg):
    print(("ok   " if ok else "FAIL ") + msg)
    if not ok:
        fails.append(msg)


_v, vt, _o = k._parse(open(k._VANILLA_TILES, "rb").read())


def tile_ok(s):
    sh, _, i = s.rpartition("_")
    t = vt.get(sh.encode())
    return t is not None and int(i) < len(t[6]) and bool(t[6][int(i)])


for label, path in (("community work", os.path.join(WC, "42", "media", "KnoxBuildworks", "definitions", "88_community_vanilla_neon.json")),
                    ("bundle", os.path.join(B, "42", "media", "KnoxBuildworks", "definitions", "90_merged_test_all.json"))):
    doc = json.load(open(path, encoding="utf-8-sig"))
    bs = [b for b in doc["buildables"] if b["id"].startswith(V.NS)]
    caps = [b for b in bs if ".neon_cap_" in b["id"]]
    sg = [b for b in bs if ".neon_sign_" in b["id"]]
    check(len(caps) == 12 and len(sg) == 5, "%s: 12 end caps + 5 signs (%d / %d)" % (label, len(caps), len(sg)))
    bad = []
    for b in caps:
        st = b["stages"][0]
        f = st["geometry"]["faces"]
        names = [c for v in f.values() for L in v["layers"] for r in L["rows"] for c in r]
        if sorted(f) != ["E", "N", "S", "W"] or len(set(names)) != 4 or not all(tile_ok(n) for n in names) \
                or st.get("nativeObject", {}).get("type") != "lightSwitch" or b["placement"].get("needToBeAgainstWall"):
            bad.append(b["id"])
    check(not bad, "%s: every cap has 4 distinct vanilla corner tiles, a light switch, no against-wall rule %s" % (label, bad))
    bad = []
    for b in sg:
        st = b["stages"][0]
        cb = (st.get("callbacks") or {}).get("onIsValid")
        names = [c for v in st["geometry"]["faces"].values() for L in v["layers"] for r in L["rows"] for c in r]
        if cb != npl.CALLBACK or "needToBeAgainstWall" in b["placement"] or not all(tile_ok(n) for n in names):
            bad.append((b["id"], cb))
    check(not bad, "%s: the signs use %s (counters / upper cabinets ignored) %s" % (label, npl.CALLBACK, bad))
    pp = [b for b in sg if b["id"].endswith("pole_position")]
    if pp:
        lay = pp[0]["stages"][0]["geometry"]["faces"]["N"]["layers"]
        check([L["z"] for L in lay] == [0, 1] and [len(L["rows"][0]) for L in lay] == [8, 8],
              "%s: Pole Position = 8 squares x 2 storeys on the north wall" % label)
    if label == "bundle":
        check(all(b["category"].endswith("In Progress") for b in bs), "bundle: the 17 pieces are In Progress")
for p in (os.path.join(WC, "42", "media", "lua", "shared", npl.LUA_NAME), os.path.join(B, "42", "media", "lua", "shared", npl.LUA_NAME)):
    t = open(p, encoding="utf-8").read() if os.path.isfile(p) else ""
    need = ["%s_%d" % (V.SIGNS, i) for i in range(32)]
    check(all('["%s"] = true' % n in t for n in need), "%s lists the 32 sign tiles" % os.path.relpath(p, os.path.dirname(os.path.dirname(p))))
# WE hand-off
WE = V.WORK_EXP
pp = os.path.join(WE, "42", "media", "KnoxBuildworks", "definitions", V.PATCH_NAME)
patch = json.load(open(pp, encoding="utf-8"))["patches"] if os.path.isfile(pp) else {}
names = V.we_names()
check(len(names) == 31 and set(patch) == set(names) and all(patch[i]["displayName"] == names[i][0] for i in names),
      "WE work: patch renames + cards all 24 strips and the 7 LED bar floors")
fl = sorted(i for i in names if "recreational_01_" in i)
check(len(fl) == 7 and len({names[i][1]["id"] for i in fl}) == 1 and sorted(names[i][2] for i in fl) == list(range(1, 8)),
      "WE work: the 7 LED bar floors share one card, levels 1-7")
man = json.load(open(os.path.join(WE, "42", "media", "KnoxBuildworks", "manifest.json"), encoding="utf-8-sig"))["definitions"]
pos = {d.rsplit("/", 1)[1]: j for j, d in enumerate(man)}
check(V.PATCH_NAME in pos and pos[V.PATCH_NAME] == pos["99_catalogue_finish.json"] + 1 and "raven_10_simonmd_elevators.json" in pos,
      "WE work manifest: the patch right after 99_catalogue_finish, WE's other entries kept (%d)" % len(man))
ig = json.load(open(os.path.join(WE, V.IG_UI_REL), encoding="utf-8-sig"))
furn = V._we_defs()
check(all(ig.get(furn[i]["translationKey"]) == names[i][0] for i in names), "WE work IG_UI: the 24 names")
check(all(ig.get(names[i][1]["translationKey"]) == names[i][1]["name"] for i in names), "WE work IG_UI: the 6 card names")
steam = open(os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(V.WE_EXP))), V.IG_UI_REL), "rb").read().decode("utf-8")
work = open(os.path.join(WE, V.IG_UI_REL), "rb").read().decode("utf-8")
diff = [l for l in work.splitlines() if l not in set(steam.splitlines())]
other = [l for l in diff if not re.search(r"theatre_01_|neon_strips_|IGUI_WEKBW_veg|countertop|escalator|elevator|neon_strip|IGUI_WESimon_"
                                          r"|recreational_01_(8[89]|9[0-4])\"|led_bar_floors_group",
                                          l)]   # IGUI_WESimon_: the Raven Creek keys earlier hand-offs add
check(not other, "WE work IG_UI: no line changed outside ours %s" % other[:3])
print("FAILURES: %d" % len(fails))
