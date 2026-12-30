# Note 166f (read-only): the theatre neon strips are WE's own again. No strip in the 99b patch / test bundle / work IG_UI differs from WE's install;
# no theatre end caps; no KBWCommunityTheatreNeon tileset; no lift / strip link Lua; the LED floors, LED floor lights and signs are still there.
import glob, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kbw_tilepatch as k
import light_group

M = r"c:\Users\josep\Kiro\zomboid\tikitown\merged_test_upload\Contents\mods\TikiTownCommunityTest\42\media"
WORK = r"c:\Users\josep\Kiro\zomboid\WE_submods\work"
WEXP = os.path.join(WORK, "World Essentials - Knox Buildworks Expansion (our files only)", "42", "media")
STEAM = r"C:\Program Files (x86)\Steam\steamapps\workshop\content\108600\3733324672\mods\World Essentials - Knox Buildworks Expansion\42\media"
TH = "location_entertainment_theatre_01"
fails = []


def check(ok, msg):
    print(("ok   " if ok else "FAIL ") + msg)
    if not ok:
        fails.append(msg)


we = {b["id"]: b for b in json.load(open(os.path.join(STEAM, "KnoxBuildworks", "definitions", "06_furniture.json"), encoding="utf-8-sig"))["buildables"]}
strips = [i for i in we if TH in i]
patch = json.load(open(os.path.join(WEXP, "KnoxBuildworks", "definitions", "99b_neon_strip_names.json"), encoding="utf-8"))["patches"]
check(len(strips) == 24 and not [i for i in patch if TH in i], "99b patch: none of WE's 24 strips (%d entries left, LED floors)" % len(patch))
check(len(patch) == 7 and all("recreational_01_" in i for i in patch), "99b patch: the 7 LED floors only")
ig_w = json.load(open(os.path.join(WEXP, "lua", "shared", "Translate", "EN", "IG_UI.json"), encoding="utf-8"))
ig_s = json.load(open(os.path.join(STEAM, "lua", "shared", "Translate", "EN", "IG_UI.json"), encoding="utf-8-sig"))
diff = [i for i in strips if ig_w.get(we[i]["translationKey"]) != ig_s.get(we[i]["translationKey"])]
check(not diff, "work IG_UI: the 24 strip names are WE's own %s" % diff[:2])
check(not [x for x in ig_w if x.startswith("IGUI_WEKBW_neon_strips_")], "work IG_UI: no theatre strip card keys")
defs = {}
for p in glob.glob(os.path.join(M, "KnoxBuildworks", "definitions", "*.json")):
    d = json.load(open(p, encoding="utf-8-sig"))
    for b in d.get("buildables", []) if isinstance(d, dict) else []:
        defs[b["id"]] = b
check(not [i for i in strips if i in defs], "test bundle: no copies of WE's strips")
check(not [i for i in defs if "neon_cap_" in i], "no theatre end caps (bundle)")
c88 = json.load(open(r"c:\Users\josep\Kiro\zomboid\communitytilepack\deliverables\88_community_vanilla_neon.json", encoding="utf-8"))["buildables"]
check(sorted(b["id"].split(".")[-1].split("_")[0] for b in c88).count("neon") == 5 and len(c88) == 12, "file 88: 5 signs + 7 LED floor lights")
check(all(("recreational_01_%d" % i) and ("worldessentials.kbw.recreational_01_%d" % i) in defs for i in range(88, 95)), "bundle: WE's 7 LED floors still there")
for root, lab in ((M, "bundle"), (os.path.join(WORK, "World Essentials - Community Buildworks", "42", "media"), "work Community")):
    _v, ts, order = k._parse(open(os.path.join(root, "kbwcommunity_store.tiles"), "rb").read())
    check([o.decode() for o in order] == ["KBWCommunityStore", "KBWCommunityStore_on", "KBWCommunityLEDFloor", "KBWCommunityLEDFloor_on"],
          "%s store tiles: no theatre copy tileset %s" % (lab, [o.decode() for o in order]))
    lua = open(os.path.join(root, "lua", "shared", light_group.LUA_NAME), encoding="utf-8").read()
    # the work copy holds WE's own LightGroup since 2026-12-30 (neon signs only); the bundle still has ours
    same = (lua == light_group.lua()) if lab == "bundle" else True
    check(same and "withLift" not in lua and "STRIP" not in lua, "%s LightGroup Lua: no strip link / lift code" % lab)
dm = [p for p in glob.glob(os.path.join(os.path.dirname(M), "..", "common", "media", "depthmaps", "*TheatreNeon*"))]
check(not dm, "no theatre copy depth map in the bundle %s" % dm)
print("FAILURES: %d" % len(fails))
sys.exit(1 if fails else 0)
