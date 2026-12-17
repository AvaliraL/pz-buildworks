# Which WE Expansion buildables (06_furniture.json) use the vanilla theatre neon strips (location_entertainment_theatre_01 136-279), with their
# names, faces and tile indexes, so the unbuilt corner tiles (144-151, 168-175, ...) and the other vanilla neon signs can be placed next to them.
# Read-only.
import json, re
from collections import defaultdict

P = (r"C:\Program Files (x86)\Steam\steamapps\workshop\content\108600\3733324672\mods\World Essentials - Knox Buildworks Expansion"
     r"\42\media\KnoxBuildworks\definitions\06_furniture.json")
doc = json.load(open(P, encoding="utf-8-sig"))
pat = re.compile(r"location_entertainment_theatre_01_(\d+)")
used = defaultdict(list)
for b in doc["buildables"]:
    s = json.dumps(b)
    idx = sorted({int(x) for x in pat.findall(s) if 136 <= int(x) <= 279})
    if idx:
        faces = {f: [c for r in fd["layers"][0]["rows"] for c in r]
                 for f, fd in ((b.get("stages") or [{}])[0].get("geometry", {}).get("faces") or {}).items()}
        print("%-60s %-34s %s | %s | faces %s" % (b["id"], b.get("displayName"), b.get("subcategory"), b.get("placement"),
                                                   {f: [c.rsplit("_", 1)[1] for c in v] for f, v in faces.items()}))
        for i in idx:
            used[i].append(b["id"])
print("tiles used:", len(used), "of 144")
