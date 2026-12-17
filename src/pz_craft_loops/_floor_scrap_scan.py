# Round 166 (read-only): which floor pieces can be disassembled like vanilla's Wood Floor?
# Vanilla Disassemble (ISDisassembleMenu / ISMoveableSpriteProps.canScrapObject) needs the SPRITE props CanScrap + a Material with a scrap
# definition. Lists the Wood Floor tile's props, the bar floor tiles', and for every buildable whose sprites are floors (solidfloor or
# kind floor) in our work copy + WE's Expansion + the test bundle: kind and whether the sprite can be scrapped.
import collections, glob, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import container_capacity_audit as cca

P = cca.tile_props()
for s in ["carpentry_02_58", "carpentry_02_56", "carpentry_02_57", "recreational_01_88", "recreational_01_91", "floors_interior_tilesandwood_01_0"]:
    print(s, P.get(s))
WE = r"C:\Program Files (x86)\Steam\steamapps\workshop\content\108600\3733324672\mods"
files = (glob.glob(os.path.join(cca.WORK, "*", "42", "media", "KnoxBuildworks", "definitions", "*.json"))
         + glob.glob(os.path.join(WE, "*", "42", "media", "KnoxBuildworks", "definitions", "*.json")))
seen = set()
stat = collections.Counter()
examples = collections.defaultdict(list)
mats = collections.Counter()
for f in sorted(files):
    try:
        d = json.load(open(f, encoding="utf-8-sig"))
    except Exception:          # noqa: BLE001
        continue
    src = ("work/" if f.startswith(cca.WORK) else "WE/") + os.path.basename(f)
    for b in d.get("buildables", []) if isinstance(d, dict) else []:
        if b["id"] in seen:
            continue
        seen.add(b["id"])
        kind = (b.get("placement") or {}).get("kind")
        st = (b.get("stages") or [{}])[0]
        sprites = [s for face in ((st.get("geometry") or {}).get("faces") or {}).values()
                   for L in face.get("layers", []) for r in L.get("rows", []) for s in r if s]
        if not sprites:
            continue
        pr = [P.get(s, {}) for s in sprites]
        floorish = kind == "floor" or all("solidfloor" in p for p in pr)
        if not floorish:
            continue
        scrap = all("CanScrap" in p and p.get("Material", "Undefined") != "Undefined" for p in pr)
        for p in pr:
            if "CanScrap" in p:
                mats[p.get("Material")] += 1
        key = (src.split("/")[0], kind, "solidfloor" if all("solidfloor" in p for p in pr) else "not solidfloor",
               "scrap" if scrap else "NO scrap")
        stat[key] += 1
        if len(examples[key]) < 4:
            examples[key].append("%s %s %s" % (os.path.basename(f), b.get("displayName"), sprites[0]))
for key, n in sorted(stat.items(), key=str):
    print(n, key)
    for e in examples[key]:
        print("     ", e)
print("materials on scrappable floors:", mats.most_common(12))
