# Detail of the remaining "wall kind, non-solid tiles" pieces, and the overlay-art wall pieces of files 40 / 42 / 55 (are they pass-through,
# i.e. NOT subject to Knox's findReplaceableWall?). Read-only, test bundle.
import json
B = (r"C:\Users\josep\Zomboid\Workshop\TikiTownCommunityTest\Contents\mods\TikiTownCommunityTest\42\media\KnoxBuildworks"
     r"\definitions\90_merged_test_all.json")
m = {b["id"]: b for b in json.load(open(B, encoding="utf-8"))["buildables"]}
want = ["tikitown.newburbs_trim.tt_newburbs_trim_add_01_orange_door_casing_01",
        "worldessentials.tikitown.railing_woodwhite_stair_top", "worldessentials.tikitown.railing_darkwood_stair_top",
        "worldessentials.tikitown.lowerwall.tikitown_walls_siding_04_pillar_12",
        "worldessentials.tikitown.garagetrim.tikitown_walls_siding_04_center",
        "worldessentials.tikitown.railing_ts02_blue_newel_post"]
for i in want:
    b = m.get(i)
    if not b:
        print("MISSING", i)
        continue
    st = b["stages"][0]
    print("%s | %s | %s\n    placement %s | object %s | tags %s" % (i, b.get("displayName"), b.get("category"), b["placement"],
                                                                st.get("object"), b.get("tags")))
from collections import Counter
c = Counter()
for b in m.values():
    if b["id"].startswith(("worldessentials.tikitown.lowerwall.", "worldessentials.tikitown.garagetrim.")):
        o = b["stages"][0].get("object") or {}
        c[(b["id"].split(".")[2], b["placement"].get("kind"), o.get("canPassThrough"))] += 1
print(dict(c))
