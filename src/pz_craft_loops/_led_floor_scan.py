# Vanilla LED / light-up floor tiles (user, 2026-12-14: recreational_01_91, "Bar", solidfloor + light + HasLightOnSprite, MoveType FloorTile).
# Every vanilla tile that is a floor (solidfloor or MoveType FloorTile) AND carries a light (lightR/G/B or LightRadius), grouped by sheet with colour,
# plus who builds each one (any Knox definition in the workshop folder or our test bundle). Read-only.
import glob, os, re, sys
from collections import defaultdict
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kbw_tilepatch as k

_v, vt, _o = k._parse(open(k._VANILLA_TILES, "rb").read())
hits = defaultdict(list)
for name, t in vt.items():
    sh = name.decode()
    for i, props in enumerate(t[6]):
        d = {a.decode(): b.decode() for a, b in props}
        floor = "solidfloor" in d or d.get("MoveType") == "FloorTile"
        light = any(x in d for x in ("lightR", "lightG", "lightB", "LightRadius"))
        if floor and light:
            hits[sh].append((i, d))
names = {"%s_%d" % (sh, i) for sh, v in hits.items() for i, _d in v}
pat = re.compile(r'"((?:%s)_\d+)"' % "|".join(re.escape(s) for s in hits)) if hits else None
used = defaultdict(set)
files = glob.glob(r"C:\Program Files (x86)\Steam\steamapps\workshop\content\108600\*\mods\*\42\media\KnoxBuildworks\definitions\*.json")
files += [r"C:\Users\josep\Zomboid\Workshop\TikiTownCommunityTest\Contents\mods\TikiTownCommunityTest\42\media\KnoxBuildworks\definitions\90_merged_test_all.json"]
for p in files:
    try:
        txt = open(p, encoding="utf-8-sig", errors="replace").read()
    except OSError:
        continue
    for m in pat.findall(txt):
        if m in names:
            parts = p.split(os.sep)
            mod = parts[parts.index("mods") + 1] if "mods" in parts else "?"
            used[m].add("%s/%s" % (mod[:40], os.path.basename(p)))
for sh in sorted(hits):
    print("== %s (%d floor light tiles)" % (sh, len(hits[sh])))
    for i, d in hits[sh]:
        keep = {kk: d[kk] for kk in ("CustomName", "GroupName", "lightR", "lightG", "lightB", "LightRadius", "MoveType") if kk in d}
        print("   %3d %s  built by: %s" % (i, keep, sorted(used.get("%s_%d" % (sh, i), [])) or "-"))
