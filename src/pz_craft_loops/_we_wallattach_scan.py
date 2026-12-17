# How does World Essentials' Knox Buildworks Expansion define door-trim style pieces (OnCreateWallAttachment)? Print one full stage of a
# piece whose tiles are typed doorFrW / doorFrN (or carry DoorWall), the placement / object / callbacks / worldEssentialsNative keys, and
# the count by placement kind. Also our soundproof door frame panel. Read-only.
import glob, json, os, sys
from collections import Counter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kbw_tilepatch as k

EXP = (r"C:\Program Files (x86)\Steam\steamapps\workshop\content\108600\3733324672\mods\World Essentials - Knox Buildworks Expansion"
       r"\42\media\KnoxBuildworks\definitions")
_v, tt, _o = k._parse(open(k._TIKITOWN_TILES, "rb").read())
_v, vt, _o = k._parse(open(k._VANILLA_TILES, "rb").read())


def flags(s):
    sh, _, i = s.rpartition("_")
    t = tt.get(sh.encode()) or vt.get(sh.encode())
    if not t or not i.isdigit() or int(i) >= len(t[6]):
        return set()
    return {a.decode() for a, _b in t[6][int(i)]}


def tiles(node, out):
    if isinstance(node, str):
        out.append(node)
    elif isinstance(node, list):
        for x in node:
            tiles(x, out)
    elif isinstance(node, dict):
        for v in node.values():
            tiles(v, out)


c = Counter()
shown = 0
for p in sorted(glob.glob(os.path.join(EXP, "*.json"))):
    doc = json.load(open(p, encoding="utf-8-sig"))
    for b in doc.get("buildables", []):
        st = (b.get("stages") or [{}])[0]
        cb = (st.get("callbacks") or {})
        if cb.get("onCreate") != "WorldEssentialsKnoxNative.OnCreateWallAttachment":
            continue
        ss = []
        tiles((st.get("geometry") or {}), ss)
        fl = set().union(*[flags(s) for s in ss if "_" in s]) if ss else set()
        door = bool(fl & {"doorFrW", "doorFrN"})
        c[(b["placement"].get("kind"), "doorFr" if door else "other")] += 1
        if door and shown < 1:
            shown += 1
            print(os.path.basename(p), b["id"], b.get("displayName"))
            print("  placement", b["placement"])
            print("  object", st.get("object"), "| health", st.get("health"), "| native", st.get("worldEssentialsNative"))
            print("  callbacks", cb, "| pieceClass", b.get("pieceClass"), "| tooltip", b.get("tooltipKey"))
            print("  tiles", [(s, sorted(flags(s))) for s in ss[:4]])
print(dict(c))
ours = r"c:\Users\josep\Kiro\zomboid\tikitown\37_tikitown_soundproof.json"
for b in json.load(open(ours, encoding="utf-8-sig"))["buildables"]:
    if "door" in b["id"]:
        st = b["stages"][0]
        print("OURS", b["id"], b["placement"], st.get("object"), st.get("callbacks"), st.get("worldEssentialsNative"))
