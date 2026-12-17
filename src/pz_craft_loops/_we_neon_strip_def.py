# One full WE definition of a theatre neon strip (06_furniture.json), its catalogue patch (99_catalogue_finish.json) and its translation key, plus
# the WE Expansion Lua that mentions these ids or "Neon". Read-only.
import glob, json, os

EXP = (r"C:\Program Files (x86)\Steam\steamapps\workshop\content\108600\3733324672\mods\World Essentials - Knox Buildworks Expansion"
       r"\42\media")
doc = json.load(open(os.path.join(EXP, "KnoxBuildworks", "definitions", "06_furniture.json"), encoding="utf-8-sig"))
b = [x for x in doc["buildables"] if x["id"] == "worldessentials.kbw.location_entertainment_theatre_01_136"][0]
print(json.dumps(b, indent=1)[:6000])
cat = json.load(open(os.path.join(EXP, "KnoxBuildworks", "definitions", "99_catalogue_finish.json"), encoding="utf-8-sig"))
print("catalogue patch:", json.dumps(cat.get("patches", {}).get(b["id"]), indent=1))
man = open(os.path.join(EXP, "..", "manifest.json") if os.path.isfile(os.path.join(EXP, "..", "manifest.json"))
           else os.path.join(EXP, "KnoxBuildworks", "manifest.json"), encoding="utf-8-sig").read() if False else ""
for p in glob.glob(os.path.join(EXP, "..", "**", "manifest.json"), recursive=True)[:3]:
    print("manifest:", p)
tr = glob.glob(os.path.join(EXP, "lua", "shared", "Translate", "EN", "*.json"))
for p in tr:
    d = json.load(open(p, encoding="utf-8-sig"))
    for kk in ("IGUI_WEKBW_location_entertainment_theatre_01_136", "IGUI_WEKBW_location_entertainment_theatre_01_137"):
        if kk in d:
            print(os.path.basename(p), kk, "=", d[kk])
