# Round 166 facts (read-only): fish tank tile light props; WE's bar floor definitions (object block, dismantable); Knox VE's Wood Floor definition
# (how a dismantable floor is defined); our Simon MD strip names (to tell vanilla and ours apart).
import glob, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kbw_tilepatch as k

_v, tt, _o = k._parse(open(k._TIKITOWN_TILES, "rb").read())
for i in (8, 9):
    print("fish tank props-05_%d:" % i, sorted(a.decode() + ("=" + b.decode() if b else "") for a, b in tt[b"tikitown-props-05"][6][i]))
WE = r"C:\Program Files (x86)\Steam\steamapps\workshop\content\108600\3733324672\mods\World Essentials - Knox Buildworks Expansion\42\media\KnoxBuildworks\definitions"
for b in json.load(open(os.path.join(WE, "05_floors.json"), encoding="utf-8-sig"))["buildables"]:
    if b["id"].endswith("recreational_01_91"):
        st = b["stages"][0]
        print("WE bar floor:", b["placement"], "| object", st.get("object"), "| keys", sorted(st), "| tags", b.get("tags"))
        print("   requirements", json.dumps(st.get("requirements"))[:400])
KVE = r"C:\Program Files (x86)\Steam\steamapps\workshop\content\108600\3772269882\mods"
n = 0
for p in glob.glob(os.path.join(KVE, "*", "42", "media", "KnoxBuildworks", "definitions", "*.json")):
    try:
        doc = json.load(open(p, encoding="utf-8-sig"))
    except Exception:      # noqa: BLE001
        continue
    for b in (doc.get("buildables") or []) if isinstance(doc, dict) else []:
        nm = (b.get("displayName") or "") + " " + b["id"]
        if (b.get("placement") or {}).get("kind") == "floor" and ("wood" in nm.lower() and "floor" in nm.lower()) and n < 3:
            n += 1
            st = b["stages"][0]
            print("KVE floor:", os.path.basename(p), b["id"], b.get("displayName"), b["placement"], "| object", st.get("object"),
                  "| entity", (st.get("entity") or st.get("nativeEntity")), "| keys", sorted(st))
SM = r"c:\Users\josep\Kiro\zomboid\simonmd\07_simonmd_decor.json"
names = sorted({b["displayName"] for b in json.load(open(SM, encoding="utf-8"))["buildables"] if "Neon Strip" in b.get("displayName", "")})
print("our Simon MD strip names (%d), e.g.:" % len(names), names[:6])
