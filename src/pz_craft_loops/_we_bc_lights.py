# Sprites, names and placement of WE's 17 "Neon Light" BuildingCraft pieces (worldessentials.kbw.buildingcraft_light_*), and any WE / Knox VE
# definition that uses the vanilla neon sign sheets (signs_one-off_lights_01, location_restaurant_diner_01 48-55, lighting_outdoor_01 42-47). Read-only.
import glob, json, os, re

WE = r"C:\Program Files (x86)\Steam\steamapps\workshop\content\108600\3733324672\mods"
W108 = r"C:\Program Files (x86)\Steam\steamapps\workshop\content\108600"
pat = re.compile(r"(signs_one-off_lights_01_\d+|location_restaurant_diner_01_(?:4[89]|5[0-5])|lighting_outdoor_01_4[2-7])")
for p in sorted(glob.glob(os.path.join(WE, "World Essentials - Knox Buildworks Expansion", "42", "media", "KnoxBuildworks", "definitions", "*.json"))):
    doc = json.load(open(p, encoding="utf-8-sig"))
    for b in doc.get("buildables", []):
        if "buildingcraft_light_" in b["id"]:
            faces = (b.get("stages") or [{}])[0].get("geometry", {}).get("faces", {})
            fs = {f: [c for L in fd["layers"] for r in L["rows"] for c in r] for f, fd in faces.items()}
            print("%-44s %-24s %s %s" % (b["id"].split(".")[-1], b.get("displayName"), b.get("placement"), fs))
hits = set()
for p in glob.glob(os.path.join(W108, "*", "mods", "*", "42", "media", "KnoxBuildworks", "definitions", "*.json")):
    try:
        txt = open(p, encoding="utf-8-sig", errors="replace").read()
    except OSError:
        continue
    for m in pat.findall(txt):
        hits.add((m, os.path.relpath(p, W108)[:90]))
print("definitions using the vanilla sign sheets:", len(hits))
for h in sorted(hits)[:40]:
    print("  ", h)
