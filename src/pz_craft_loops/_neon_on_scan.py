# Note 166 (read-only): why built theatre neon strips have no on state. WE's strip definition (stage keys, nativeObject), the tile props of a strip
# and of a working Simon MD strip, and where vanilla fills fetchVars.lightSwitch.
import glob, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import container_capacity_audit as cca

P = cca.tile_props()
WE = r"C:\Program Files (x86)\Steam\steamapps\workshop\content\108600\3733324672\mods\World Essentials - Knox Buildworks Expansion\42\media\KnoxBuildworks\definitions"
for b in json.load(open(os.path.join(WE, "06_furniture.json"), encoding="utf-8-sig"))["buildables"]:
    if b["id"].endswith("theatre_01_136"):
        st = b["stages"][0]
        print("WE strip:", b["placement"], {k: st[k] for k in st if k not in ("geometry", "requirements", "construction")})
for s in ("location_entertainment_theatre_01_136", "location_entertainment_theatre_01_152", "location_entertainment_theatre_01_144"):
    print(s, P.get(s))
SM = json.load(open(r"c:\Users\josep\Kiro\zomboid\simonmd\07_simonmd_decor.json", encoding="utf-8"))["buildables"]
b = [b for b in SM if "Neon Strip" in b.get("displayName", "")][0]
st = b["stages"][0]
spr = [c for f in st["geometry"]["faces"].values() for L in f["layers"] for r in L["rows"] for c in r if c][0]
print("Simon strip:", b["id"], b["placement"], {k: st[k] for k in st if k not in ("geometry", "requirements", "construction")})
print("  tile", spr, P.get(spr))
LUA = r"C:\Program Files (x86)\Steam\steamapps\common\ProjectZomboid\media\lua"
for p in glob.glob(os.path.join(LUA, "**", "*.lua"), recursive=True):
    for i, line in enumerate(open(p, encoding="utf-8", errors="replace"), 1):
        if re.search(r"lightSwitch\s*=|\"IsoLightSwitch\"", line) and "fetch" in open(p, encoding="utf-8", errors="replace").read(200000):
            print(os.path.relpath(p, LUA), i, line.strip()[:160])
