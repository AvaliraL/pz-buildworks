# Summary of _vanilla_neon_scan.py's output: per sheet, tile count, how many are already built (by any definition found), the GroupName /
# CustomName groups with their tile ranges, and whether the tiles are movable WallObjects / WallOverlays / grids. Reads the saved scan output.
import re, sys
from collections import defaultdict, OrderedDict

src = sys.argv[1]
sheets = OrderedDict()
cur = None
for line in open(src, encoding="utf-8", errors="replace"):
    m = re.match(r"== (\S+) \((\d+) tiles\)\s+lit sheet (\w+)", line)
    if m:
        cur = m.group(1)
        sheets[cur] = {"n": int(m.group(2)), "lit": m.group(3), "rows": []}
        continue
    m = re.match(r"\s+(\d+) (\{.*?\}) (\[.*?\])\s+built by: (.*)$", line)
    if m and cur:
        d = eval(m.group(2))
        flags = eval(m.group(3))
        sheets[cur]["rows"].append((int(m.group(1)), d, flags, m.group(4).strip()))
for sh, s in sheets.items():
    built = [r for r in s["rows"] if r[3] != "-"]
    print("== %-40s %3d tiles  lit sheet %-5s  built %d" % (sh, s["n"], s["lit"], len(built)))
    groups = OrderedDict()
    for i, d, flags, by in s["rows"]:
        key = (d.get("GroupName", ""), d.get("CustomName", ""))
        groups.setdefault(key, []).append((i, d, flags, by))
    for (g, c), rows in groups.items():
        idx = [r[0] for r in rows]
        fl = set().union(*[set(r[2]) for r in rows])
        kind = []
        if "WallOverlay" in fl:
            kind.append("WallOverlay")
        if "MoveType" in fl:
            kind.append("movable")
        if "SpriteGridPos" in fl:
            kind.append("grid")
        att = sorted(f for f in fl if f.startswith("attached"))
        col = rows[0][1]
        by = sorted({r[3] for r in rows if r[3] != "-"})
        print("     %-28s %-14s tiles %-24s rgb %s/%s/%s r%s %s %s%s" % (
            g[:28], c[:14], ",".join(map(str, idx))[:24], col.get("lightR"), col.get("lightG"), col.get("lightB"),
            col.get("LightRadius"), "+".join(kind), att, ("  BUILT: " + by[0][:60]) if by else ""))
