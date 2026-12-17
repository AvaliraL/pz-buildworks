# Where WE's Knox Expansion uses lighting_outdoor_01_42-47 (Neon Open) and location_restaurant_diner_01_48-55 (Diner Neon): buildable id, name, every
# sprite of its faces. Read-only.
import glob, json, os, re

D = (r"C:\Program Files (x86)\Steam\steamapps\workshop\content\108600\3733324672\mods\World Essentials - Knox Buildworks Expansion"
     r"\42\media\KnoxBuildworks\definitions")
pat = re.compile(r"lighting_outdoor_01_4[2-7]\b|location_restaurant_diner_01_(?:4[89]|5[0-5])\b")
for p in sorted(glob.glob(os.path.join(D, "*.json"))):
    doc = json.load(open(p, encoding="utf-8-sig"))
    for b in doc.get("buildables", []):
        s = json.dumps(b)
        if pat.search(s):
            faces = (b.get("stages") or [{}])[0].get("geometry", {}).get("faces", {})
            fs = {f: [c for L in fd["layers"] for r in L["rows"] for c in r] for f, fd in faces.items()}
            print(os.path.basename(p), b["id"], "|", b.get("displayName"), "|", b.get("placement"), "|", fs)
    for kk, v in (doc.get("patches") or {}).items():
        if pat.search(json.dumps(v)):
            print(os.path.basename(p), "PATCH", kk, json.dumps(v)[:300])
