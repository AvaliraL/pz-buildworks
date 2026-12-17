# Knox Vanilla Expanded's own neon pieces: the theatre strips (public.json), Neon Open (outdoor.json), Diner Neon (food.json): id, name (IG_UI),
# faces, placement, object, callbacks. Read-only.
import glob, json, os, re

KVE = r"C:\Program Files (x86)\Steam\steamapps\workshop\content\108600\3772269882\mods\KnoxBuildworks_Vanilla_Expanded"
pat = re.compile(r"location_entertainment_theatre_01_\d+|lighting_outdoor_01_4[2-7]\b|location_restaurant_diner_01_(?:4[89]|5[0-5])\b")
tr = {}
for p in glob.glob(os.path.join(KVE, "**", "IG_UI.json"), recursive=True):
    try:
        tr.update(json.load(open(p, encoding="utf-8-sig")))
    except Exception:      # noqa: BLE001
        pass
for name in ("public.json", "outdoor.json", "food.json"):
    for p in glob.glob(os.path.join(KVE, "**", name), recursive=True):
        doc = json.load(open(p, encoding="utf-8-sig"))
        bl = doc.get("buildables") if isinstance(doc, dict) else doc
        for b in bl or []:
            s = json.dumps(b)
            if not pat.search(s):
                continue
            st = (b.get("stages") or [{}])[0]
            faces = st.get("geometry", {}).get("faces", {})
            fs = {f: [c for L in fd["layers"] for r in L["rows"] for c in r] for f, fd in faces.items()}
            fs = {f: [c.rsplit("_", 1)[1] for c in v] for f, v in fs.items()}
            print("%s | %-60s | %-36s | %s | %s | obj %s | cb %s | native %s" % (
                os.path.basename(p), b["id"], tr.get(b.get("translationKey"), b.get("displayName")), b.get("placement"), fs,
                st.get("object"), st.get("callbacks"), st.get("nativeObject")))
