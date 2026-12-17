# Why can't the trim ends be placed? Per piece: faces (and the face key), the pack props of each tile, the shipped placement; for the TikiTown
# trim01 run / corner / end and the Newburbs base trim run / corner / end. Read-only.
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kbw_tilepatch as k

B = r"C:\Users\josep\Zomboid\Workshop\TikiTownCommunityTest\Contents\mods\TikiTownCommunityTest\42"
m = {b["id"]: b for b in json.load(open(os.path.join(B, "media", "KnoxBuildworks", "definitions", "90_merged_test_all.json"),
                                       encoding="utf-8"))["buildables"]}
_v, tt, _o = k._parse(open(k._TIKITOWN_TILES, "rb").read())


def props(s):
    sh, _, i = s.rpartition("_")
    t = tt.get(sh.encode())
    return sorted(a.decode() for a, _b in t[6][int(i)]) if t else None


ids = [i for i in m if i.startswith("worldessentials.tikitown.trim01_") and ("white" in i or "black" in i)]
ids += ["tikitown.newburbs_trim.tt_newburbs_trim_08_black_base_run", "tikitown.newburbs_trim.tt_newburbs_trim_08_black_base_corner",
        "tikitown.newburbs_trim.tt_newburbs_trim_08_black_base_end"]
for i in ids:
    b = m.get(i)
    if not b:
        print("MISSING", i)
        continue
    st = b["stages"][0]
    print("%s | %s | %s | %s" % (i.split(".")[-1], b["displayName"], b["placement"], st.get("object")))
    for f, face in st["geometry"]["faces"].items():
        for row in face["layers"][0]["rows"]:
            for s in row:
                print("     face %s %s %s" % (f, s, props(s)))
