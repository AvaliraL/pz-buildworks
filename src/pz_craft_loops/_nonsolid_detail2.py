# Why do the file 27 / 28 garage frames (earlier overlay-only hit) not show as replacers, and do the stair top railing tiles / the Orange Door
# Trim tiles get flags from our shipped TikiTown patch? Read-only.
import glob, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kbw_tilepatch as k

B = (r"C:\Users\josep\Zomboid\Workshop\TikiTownCommunityTest\Contents\mods\TikiTownCommunityTest\42")
m = {b["id"]: b for b in json.load(open(os.path.join(B, "media", "KnoxBuildworks", "definitions", "90_merged_test_all.json"),
                                       encoding="utf-8"))["buildables"]}
for i in ("tikitown.newburbs.tt_newburbs_interiors_01_c1_garage_l", "tikitown.newburbs_walls.tt_newburbs_walls_01_white_garage_l"):
    b = m.get(i)
    if b:
        print(i, "|", b["placement"], "|", b["stages"][0].get("object"))
patch = [p for p in glob.glob(os.path.join(B, "media", "*.patch.tiles"))]
for p in patch:
    _v, ts, _o = k._parse(open(p, "rb").read())
    for sh, idx in (("fixtures_railings_tterika_01", (53, 64, 77, 88)), ("tt_newburbs_trim_add_01_orange", (6, 7))):
        t = ts.get(sh.encode())
        if t:
            for i in idx:
                print(os.path.basename(p), sh, i, [(a.decode(), b.decode()) for a, b in t[6][i]])
_v, tt, _o = k._parse(open(k._TIKITOWN_TILES, "rb").read())
for sh, idx in (("fixtures_railings_tterika_01", (52, 53, 64, 76, 77)), ("tt_newburbs_trim_add_01_orange", (0, 6, 7, 8)),
                ("tt_newburbs_trim_01_white", (6, 7))):
    t = tt.get(sh.encode())
    print("pack", sh, "tiles", len(t[6]) if t else None)
    for i in idx:
        if t and i < len(t[6]):
            print("   ", i, [a.decode() for a, _b in t[6][i]])
