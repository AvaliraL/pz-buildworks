# The real exploit set: our buildables that are placement.kind "wall" and NOT pass-through (so Knox's findReplaceableWall replaces the
# wall on that edge) BUT whose tiles carry NO structural flag (no Wall* / Window* / Door* / collide / solid / Hoppable). Those are
# decorative TRIM on overlay art, not a real wall: replacing a wall with one leaves a non-solid piece = the exploit. A piece whose
# tiles ARE a wall / door / window is a like-for-like swap (user: fine). Read-only. Scans the test bundle.
import json, os
from collections import defaultdict
import kbw_tilepatch as k

B = (r"C:\Users\josep\Zomboid\Workshop\TikiTownCommunityTest\Contents\mods\TikiTownCommunityTest\42\media\KnoxBuildworks"
     r"\definitions\90_merged_test_all.json")
_v, tt, _o = k._parse(open(k._TIKITOWN_TILES, "rb").read())
VT = {}
for pth in (k._VANILLA_TILES, k._COMMUNITY_TILES, k._FEARS_TILES):
    try:
        _v2, vts, _o2 = k._parse(open(pth, "rb").read())
        VT.update(vts)
    except Exception:       # noqa: BLE001
        pass

STRUCT = {b"WallN", b"WallW", b"WallNW", b"WallNTrans", b"WallWTrans", b"WallNWTrans", b"WallSE", b"wall",
          b"CornerNorthWall", b"CornerWestWall", b"WindowN", b"WindowW", b"windowN", b"windowW",
          b"DoorWallN", b"DoorWallW", b"doorN", b"doorW", b"doorFrN", b"doorFrW", b"HoppableN", b"HoppableW",
          b"collideN", b"collideW", b"solid", b"solidtrans"}


def flags(s):
    sh, _, i = s.rpartition("_")
    if not i.isdigit():
        return None
    t = tt.get(sh.encode()) or VT.get(sh.encode())
    if not t or int(i) >= len(t[6]):
        return None
    return {a for a, _b in t[6][int(i)]}


def tile_names(node, out):
    if isinstance(node, str):
        out.append(node)
    elif isinstance(node, list):
        for x in node:
            tile_names(x, out)
    elif isinstance(node, dict):
        for v in node.values():
            tile_names(v, out)


m = json.load(open(B, encoding="utf-8"))["buildables"]
groups = defaultdict(list)
unknown = defaultdict(list)
for b in m:
    pl = b.get("placement") or {}
    obj = (b.get("stages") or [{}])[0].get("object") or {}
    if pl.get("kind") != "wall" or obj.get("canPassThrough") is True:
        continue
    ss = []
    tile_names((b.get("stages") or [{}])[0].get("geometry"), ss)
    ss = [s for s in ss if "_" in s]
    fl = [flags(s) for s in ss]
    sub = "%s / %s" % (b.get("category", "?").split(" - ")[0], b.get("subcategory", "?"))
    if any(f is None for f in fl):
        unknown[sub].append(b["id"])
        continue
    if all(not (f & STRUCT) for f in fl):          # no structural flag on ANY tile -> decorative trim
        groups[sub].append(b["id"])

print("NON-SOLID wall-kind pieces (replace a wall but are not a wall) = the exploit set")
total = 0
for sub, ids in sorted(groups.items(), key=lambda kv: -len(kv[1])):
    total += len(ids)
    print("  %4d  %-52s e.g. %s" % (len(ids), sub, sorted(ids)[0]))
print("TOTAL", total)
# per id prefix + flags of one example each, so a piece can be picked for an in-game check
import re
by = defaultdict(list)
for sub, ids in groups.items():
    for i in ids:
        by[re.sub(r"_\d+(_corner)?$", "", i)[:70] if i.count(".") < 3 else ".".join(i.split(".")[:3])].append(i)
for pre, ids in sorted(by.items(), key=lambda kv: -len(kv[1]))[:25]:
    ex = sorted(ids)[0]
    b = [x for x in m if x["id"] == ex][0]
    ss = []
    tile_names((b["stages"][0] or {}).get("geometry"), ss)
    print("  %3d %-60s %s | %s | %s" % (len(ids), pre, b.get("displayName"), b["placement"],
                                         [(s, sorted(a.decode() for a in (flags(s) or []))) for s in ss[:2]]))
if unknown:
    print("tiles not found (ignored):", {k2: len(v) for k2, v in unknown.items()})
