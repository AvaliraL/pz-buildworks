"""Pieces built as plain objects whose tile is MoveType=WallObject (hung on a wall edge in vanilla) but whose
object flags don't let you walk past them (no canPassThrough). Same bug as file 24's in-wall bookshelf
(2026-11-26). Reads the WE work copy definitions; tile properties from Drazion's pack, the Community
tilesets and our own tiledefs."""
import glob, json, os, collections
import kbw_tilepatch as k

props = {}
def add(path):
    try:
        parsed = k._parse(open(path, "rb").read())
    except Exception:
        return
    for name, t in parsed[1].items():
        for i, p in enumerate(t[6]):
            props["%s_%d" % (name.decode(), i)] = {a.decode(): b.decode() for a, b in p}
add(k._TIKITOWN_TILES)
add(k._VANILLA_TILES)
_v, cts = k._load_community_tilesets()
for name, t in cts.items():
    for i, p in enumerate(t[6]):
        props["%s_%d" % (name.decode(), i)] = {a.decode(): b.decode() for a, b in p}
for p in glob.glob(r"c:\Users\josep\Kiro\zomboid\WE_submods\work\*\42\media\*.tiles"):
    add(p)

hits = collections.defaultdict(list)
for p in sorted(glob.glob(r"c:\Users\josep\Kiro\zomboid\WE_submods\work\*\42\media\KnoxBuildworks\definitions\*.json")):
    try:
        d = json.load(open(p, encoding="utf-8-sig"))
    except Exception:
        continue
    for b in d.get("buildables", []) if isinstance(d, dict) else []:
        if b.get("placement", {}).get("kind") != "object" or b["id"].endswith(".reinforced"):
            continue
        for st in b.get("stages", []):
            obj = st.get("object") or {}
            if obj.get("canPassThrough") or obj.get("isProp"):
                continue
            sprites = set()
            for fd in ((st.get("geometry") or {}).get("faces") or {}).values():
                for layer in fd.get("layers", []):
                    for row in layer.get("rows", []):
                        sprites |= {c for c in row if isinstance(c, str)}
            wall = sorted(s for s in sprites if props.get(s, {}).get("MoveType") == "WallObject")
            if wall:
                hits[os.path.basename(p)].append((b.get("displayName"), wall[:2], obj))
total = sum(len(v) for v in hits.values())
print("pieces with a WallObject tile built solid:", total)
for f, rows in sorted(hits.items()):
    print("==", f, len(rows))
    for n, s, o in rows[:12]:
        print("   %-44s %s %s" % (n, s, o))
