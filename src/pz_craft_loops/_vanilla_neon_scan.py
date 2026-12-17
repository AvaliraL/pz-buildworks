# Vanilla neon lights (user, 2026-12-14: location_entertainment_theatre_01_140 "Neon Light", 136-143 and more with higher numbers). Lists every vanilla
# tile named / grouped like a neon light, or any light tile on location_entertainment_theatre_01, with its props, the lit twin on <sheet>_on_<i>, and
# whether any of our / WE's / Knox VE's definitions already build it. Read-only.
import glob, json, os, re, sys
from collections import defaultdict
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kbw_tilepatch as k

_v, vt, _o = k._parse(open(k._VANILLA_TILES, "rb").read())
extra = getattr(k, "_VANILLA_TILES2X", None)
hits = defaultdict(list)
for name, t in vt.items():
    sh = name.decode()
    for i, props in enumerate(t[6]):
        d = {a.decode(): b.decode() for a, b in props}
        txt = (d.get("CustomName", "") + " " + d.get("GroupName", "")).lower()
        if "neon" in txt or (sh.startswith("location_entertainment_theatre_01") and ("lightR" in d or "LightRadius" in d)):
            hits[sh].append((i, d))
on = {n.decode() for n in vt}
# who builds them already
used = defaultdict(set)
roots = [r"c:\Users\josep\Zomboid\Workshop\TikiTownCommunityTest\Contents\mods\TikiTownCommunityTest\42\media\KnoxBuildworks\definitions",
         r"C:\Program Files (x86)\Steam\steamapps\workshop\content\108600\3733324672\mods",
         r"C:\Program Files (x86)\Steam\steamapps\workshop\content\108600"]
pat = re.compile(r'"((?:%s)_\d+)"' % "|".join(re.escape(s) for s in hits) if hits else r"$^")
seen_files = 0
for r in roots[:2] + [os.path.join(roots[2], d) for d in os.listdir(roots[2])] if os.path.isdir(roots[2]) else roots[:2]:
    for p in glob.glob(os.path.join(r, "**", "KnoxBuildworks", "definitions", "*.json"), recursive=True) + \
            (glob.glob(os.path.join(r, "*.json")) if r == roots[0] else []):
        try:
            txt = open(p, encoding="utf-8-sig", errors="replace").read()
        except Exception:     # noqa: BLE001
            continue
        seen_files += 1
        for m in pat.findall(txt):
            used[m].add(os.path.basename(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(p))))) + "/" + os.path.basename(p))
print("definition files scanned:", seen_files)
for sh in sorted(hits):
    print("== %s (%d tiles)  lit sheet %s" % (sh, len(hits[sh]), (sh + "_on") in on))
    for i, d in hits[sh]:
        keys = {kk: d[kk] for kk in ("CustomName", "GroupName", "lightR", "lightG", "lightB", "LightRadius", "Facing") if kk in d}
        flags = sorted(kk for kk in d if kk not in keys)
        u = sorted(used.get("%s_%d" % (sh, i), []))
        print("   %3d %s %s  built by: %s" % (i, keys, flags, u or "-"))
