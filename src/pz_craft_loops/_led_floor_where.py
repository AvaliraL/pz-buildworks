# Where WE files the vanilla light-up bar floor tiles (recreational_01 88-94): id, name (IG_UI), category / subcategory / group after the catalogue
# patch, placement and whether the stage turns the light on (lightswitch / native object). Read-only.
import json, os, re

EXP = r"C:\Program Files (x86)\Steam\steamapps\workshop\content\108600\3733324672\mods\World Essentials - Knox Buildworks Expansion\42\media"
D = os.path.join(EXP, "KnoxBuildworks", "definitions")
ig = json.load(open(os.path.join(EXP, "lua", "shared", "Translate", "EN", "IG_UI.json"), encoding="utf-8-sig"))
cat = json.load(open(os.path.join(D, "99_catalogue_finish.json"), encoding="utf-8-sig")).get("patches", {})
pat = re.compile(r"recreational_01_(8[89]|9[0-4])\b")
for b in json.load(open(os.path.join(D, "05_floors.json"), encoding="utf-8-sig"))["buildables"]:
    s = json.dumps(b)
    if not pat.search(s):
        continue
    st = b["stages"][0]
    sprites = sorted(set(pat.findall(s)))
    c = cat.get(b["id"], {})
    g = c.get("group") or b.get("group") or {}
    print("%-48s %-26s %s / %s | card %s (lvl %s) | sprites %s | %s | native %s | cb %s" % (
        b["id"], ig.get(b.get("translationKey"), b.get("displayName")), c.get("category", b.get("category")),
        c.get("subcategory", b.get("subcategory")), g.get("name"), g.get("level"), sprites, b.get("placement"),
        st.get("nativeObject"), st.get("callbacks")))
