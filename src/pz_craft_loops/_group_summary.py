"""Summarize sheets by (GroupName, CustomName): tiles, Facing, SpriteGridPos, key flags.  usage: _group_summary.py sheet ..."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kbw_tilepatch as k

KEYS = ("container", "ContainerCapacity", "IsTableTop", "Surface", "bed", "BedType", "solid", "solidtrans", "WallOverlay",
        "windowW", "windowN", "WindowW", "WindowN", "IsClosedState", "OpenTileOffset", "SmashedTileOffset", "GlassRemovedOffset",
        "MoveType", "IsHigh", "IsLow", "IsTable", "curtainW", "curtainN", "curtainS", "curtainE", "wall", "WallW", "WallN")
_v, ts, _o = k._parse(open(k._TIKITOWN_TILES, "rb").read())
for sh in sys.argv[1:]:
    t = ts[sh.encode()][6]
    groups = {}
    for i, raw in enumerate(t):
        d = {a.decode(): b.decode() for a, b in raw}
        if not d:
            continue
        key = (d.get("GroupName", ""), d.get("CustomName", ""))
        flags = [x + ("=" + d[x] if d[x] else "") for x in KEYS if x in d] + [x for x in d if x.startswith("attached")]
        groups.setdefault(key, []).append("%d:%s%s %s" % (i, d.get("Facing", "-"), "@" + d["SpriteGridPos"] if "SpriteGridPos" in d else "",
                                                          ",".join(flags)))
    print("## %s" % sh)
    for key, items in groups.items():
        print("  %s / %s (%d): %s" % (key[0], key[1], len(items), " | ".join(items)))
