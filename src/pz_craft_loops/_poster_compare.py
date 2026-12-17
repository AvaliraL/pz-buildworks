# Compare the tile props of WE's TikiTown posters (pick up in game) with our file-57 wall art (does not). Read-only.
import json, os, sys, glob
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kbw_tilepatch as k

_v, ts, _o = k._parse(open(k._TIKITOWN_TILES, "rb").read())


def props(s):
    sh, i = s.rsplit("_", 1)
    t = ts.get(sh.encode())
    return sorted(a.decode() + ("=" + b.decode() if b else "") for a, b in t[6][int(i)]) if t else None


UP = r"c:\Users\josep\Kiro\zomboid\WE_submods\upstream\World Essentials - TikiTown Buildworks\42\media\KnoxBuildworks\definitions"
seen = 0
for p in sorted(glob.glob(os.path.join(UP, "*.json"))):
    doc = json.load(open(p, encoding="utf-8-sig"))
    for b in doc.get("buildables", []):
        if b.get("subcategory") != "Posters" or seen >= 6:
            continue
        seen += 1
        faces = b["stages"][0]["geometry"]["faces"]
        print("WE %s %s placement %s object %s" % (os.path.basename(p)[:2], b["id"].split(".")[-1], b["placement"],
                                                   b["stages"][0].get("object")))
        for f, face in faces.items():
            s = face["layers"][0]["rows"][0][0]
            print("    %s %s %s" % (f, s, props(s)))
ours = json.load(open(r"c:\Users\josep\Kiro\zomboid\tikitown\57_tikitown_decor_batch.json", encoding="utf-8"))
for b in ours["buildables"]:
    if b["id"].endswith(("wall_decoration_05_11", "walls_decoration_09_6")):
        print("OURS %s placement %s object %s" % (b["id"].split(".")[-1], b["placement"], b["stages"][0].get("object")))
        for f, face in b["stages"][0]["geometry"]["faces"].items():
            s = face["layers"][0]["rows"][0][0]
            print("    %s %s %s" % (f, s, props(s)))
