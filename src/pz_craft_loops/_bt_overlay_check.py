# Check the Block_Trasher movie overlays were appended (no copy index moved) and are in the overlay map.
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import store_data as D

print("copies:", len(D.COPY_KEYS))
for j in range(220, len(D.COPY_KEYS)):
    print(j, D.COPY_KEYS[j])
om = D.overlay_map()
for i in (0, 1, 2, 3, 60, 61, 62, 63):
    print("WECommunity_Block_Trasher_%d" % i, om.get("WECommunity_Block_Trasher_%d" % i))
# the deliverable definitions must still point at the same copies
for fn in ("81_community_dylan_store.json", "82_community_dylan_bookies_store.json", "87_community_dylan_block_trasher.json"):
    p = os.path.join(r"c:\Users\josep\Kiro\zomboid\communitytilepack\deliverables", fn)
    if not os.path.isfile(p):
        print("missing", fn)
        continue
    used = set()
    for b in json.load(open(p, encoding="utf-8"))["buildables"]:
        s = json.dumps(b)
        import re
        used |= {int(x) for x in re.findall(r"KBWCommunityStore_(\d+)", s)}
    print(fn, "max copy index used", max(used) if used else None)
