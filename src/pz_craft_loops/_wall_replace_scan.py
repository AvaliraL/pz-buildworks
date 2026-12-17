# Which of our shipped buildables can make Knox remove an existing object when built (Placement.validate -> `previous`,
# KBWBuildingObject removePrevious)? Read-only. Paths (Knox 3772269882):
#   A  placement.kind == "wall" and object.canPassThrough ~= true  -> findReplaceableWall: a player-built IsoThumpable wall on that edge
#   B  a stage / sprite with previousStage                          -> the named previous stage (frame) on that edge
#   C  stage entity metadata naming a wood / metal door frame       -> optionalReplacementStageOf: an existing wall frame
# Scans the test bundle definition (every piece we ship) and the WE work copies.
import glob, json, os
from collections import Counter, defaultdict

B = (r"C:\Users\josep\Zomboid\Workshop\TikiTownCommunityTest\Contents\mods\TikiTownCommunityTest\42\media\KnoxBuildworks"
     r"\definitions\90_merged_test_all.json")
WORK = r"c:\Users\josep\Kiro\zomboid\WE_submods\work"


def walk(node, key, out):
    if isinstance(node, dict):
        for k, v in node.items():
            if k == key:
                out.append(v)
            walk(v, key, out)
    elif isinstance(node, list):
        for x in node:
            walk(x, key, out)


def scan(builds):
    a, b_, c = defaultdict(list), defaultdict(list), defaultdict(list)
    for b in builds:
        pl = b.get("placement") or {}
        st0 = (b.get("stages") or [{}])[0]
        obj = st0.get("object") or {}
        sub = "%s / %s" % (b.get("category", "?").split(" - ")[0], b.get("subcategory", "?"))
        if pl.get("kind") == "wall" and obj.get("canPassThrough") is not True:
            a[sub].append(b["id"])
        ps = []
        walk(b.get("stages"), "previousStage", ps)
        if ps:
            b_[sub].append((b["id"], ps[0]))
        ent = []
        walk(b.get("stages"), "entity", ent)
        if any(isinstance(e, str) and "doorframe" in e.lower().replace("_", "").replace(" ", "").replace("wooden", "wood")
               for e in ent):
            c[sub].append(b["id"])
    return a, b_, c


m = json.load(open(B, encoding="utf-8"))["buildables"]
a, b_, c = scan(m)
print("TEST BUNDLE (%d buildables)" % len(m))
print("A kind wall, not pass-through: %d" % sum(len(v) for v in a.values()))
for k, v in sorted(a.items(), key=lambda kv: -len(kv[1])):
    print("   %4d  %-60s e.g. %s" % (len(v), k, v[0]))
print("B previousStage: %d" % sum(len(v) for v in b_.values()))
for k, v in sorted(b_.items(), key=lambda kv: -len(kv[1])):
    print("   %4d  %-60s e.g. %s -> %s" % (len(v), k, v[0][0], v[0][1]))
print("C door-frame entity: %d" % sum(len(v) for v in c.values()))
for k, v in sorted(c.items(), key=lambda kv: -len(kv[1])):
    print("   %4d  %-60s e.g. %s" % (len(v), k, v[0]))
# work copies: per submod
for d in sorted(glob.glob(os.path.join(WORK, "*"))):
    builds = []
    for p in glob.glob(os.path.join(d, "**", "definitions", "*.json"), recursive=True):
        try:
            doc = json.load(open(p, encoding="utf-8-sig"))
        except Exception:     # noqa: BLE001
            continue
        if isinstance(doc, dict):
            builds += doc.get("buildables", [])
    if builds:
        a2, b2, c2 = scan(builds)
        print("WORK %-62s A %4d  B %3d  C %3d" % (os.path.basename(d), sum(map(len, a2.values())), sum(map(len, b2.values())),
                                                 sum(map(len, c2.values()))))
