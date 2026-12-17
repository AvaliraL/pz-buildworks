# Every TikiTown / Community definition piece with placement kind "wall" whose tiles are ALL overlay art (WallOverlay or attached*,
# and no Wall / Window / Door / doorFr / solid flag): Knox replaces the wall on that edge with them. Read-only.
import glob, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kbw_tilepatch as k
from collections import Counter

_v, ts, _o = k._parse(open(k._TIKITOWN_TILES, "rb").read())
STRUCT = (b"WallN", b"WallW", b"WallNW", b"WallNTrans", b"WallWTrans", b"WindowN", b"WindowW", b"windowN", b"windowW",
          b"DoorWallN", b"DoorWallW", b"doorN", b"doorW", b"doorFrN", b"doorFrW", b"solid", b"solidtrans", b"collideN",
          b"collideW", b"HoppableN", b"HoppableW")


def props(s):
    sh, _, i = s.rpartition("_")
    t = ts.get(sh.encode())
    if not t or not i.isdigit() or int(i) >= len(t[6]):
        return None
    return {a for a, _b in t[6][int(i)]}


def sprites(node, out):
    if isinstance(node, str):
        out.append(node)
    elif isinstance(node, list):
        for x in node:
            sprites(x, out)
    elif isinstance(node, dict):
        for v in node.values():
            sprites(v, out)


hits = Counter()
ex = {}
for p in sorted(glob.glob(r"c:\Users\josep\Kiro\zomboid\tikitown\*.json")):
    try:
        doc = json.load(open(p, encoding="utf-8-sig"))
    except Exception:          # noqa: BLE001
        continue
    for b in doc.get("buildables", []) if isinstance(doc, dict) else []:
        if (b.get("placement") or {}).get("kind") != "wall":
            continue
        ss = []
        for st in b.get("stages", []):
            sprites((st.get("geometry") or {}).get("faces"), ss)
        pp = [props(s) for s in ss if "_" in s]
        if not pp or any(q is None for q in pp):
            continue
        if all(not (q & set(STRUCT)) and (b"WallOverlay" in q or any(a.startswith(b"attached") for a in q)) for q in pp):
            f = os.path.basename(p)
            hits[f] += 1
            ex.setdefault(f, b["id"])
for f, n in sorted(hits.items()):
    print("%-44s %4d  e.g. %s" % (f, n, ex[f]))
print("total", sum(hits.values()))
