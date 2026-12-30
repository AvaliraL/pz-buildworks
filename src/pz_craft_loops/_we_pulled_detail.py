# Read-only follow-up to _we_pulled_check.py: the details that need a closer look after WE's update.
#  1. WorldEssentialsCommunityGrid.lua allowlist: every sprite in OUR generated list also in WE's?
#  2. KBWCommunity_TableTop / TVScreens: sprite lists ours vs WE's.
#  3. kbwcommunity_tvpatch.patch.tiles: tilesets / tile property differences ours vs WE's.
#  4. Expansion manifest.json: every definition file we own is listed in WE's.
#  5. Tileset ids / mod.info lines of the installed WE vs what our hand-offs asked for.
import json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kbw_tilepatch as k

D = r"c:\Users\josep\Kiro\zomboid\WE_submods"
WE = r"C:\Program Files (x86)\Steam\steamapps\workshop\content\108600\3733324672\mods"
BASE_W, BASE_I = os.path.join(D, "work", "World Essentials (base, our files only)"), os.path.join(WE, "World Essentials")
rd = lambda p: open(p, encoding="utf-8", errors="replace").read()
names = lambda t: set(re.findall(r'"([A-Za-z0-9_\-]+_\d+)"', t))

g = r"42\media\lua\shared\WorldEssentialsCommunityGrid.lua"
ours, theirs = names(rd(os.path.join(BASE_W, g))), names(rd(os.path.join(BASE_I, g)))
print("1. Grid allowlist: ours %d sprites, WE's %d; ours missing in WE's: %d" % (len(ours), len(theirs), len(ours - theirs)))
for s in sorted(ours - theirs)[:40]:
    print("     ", s)
for rel in (r"42\media\lua\shared\KBWCommunity_TableTop.lua", r"42\media\lua\shared\KBWCommunity_TVScreens.lua"):
    a, b = names(rd(os.path.join(BASE_W, rel))), names(rd(os.path.join(BASE_I, rel)))
    print("2. %s: ours %d, WE's %d; ours not in WE's %d %s; WE's not in ours %d" % (os.path.basename(rel), len(a), len(b), len(a - b), sorted(a - b)[:6], len(b - a)))

cw = os.path.join(D, "work", "World Essentials - Community Buildworks", "42", "media", "kbwcommunity_tvpatch.patch.tiles")
ci = os.path.join(WE, "World Essentials - Community Buildworks", "42", "media", "kbwcommunity_tvpatch.patch.tiles")
_v, a, _o = k._parse(open(cw, "rb").read())
_v, b, _o = k._parse(open(ci, "rb").read())
print("3. tvpatch.patch.tiles: tilesets ours %d / WE's %d; only ours %s; only WE's %s" % (len(a), len(b), sorted(x.decode() for x in set(a) - set(b))[:6], sorted(x.decode() for x in set(b) - set(a))[:6]))
nd = 0
shown = 0
for ts in sorted(set(a) & set(b)):
    pa, pb = a[ts][6], b[ts][6]
    if len(pa) != len(pb):
        print("     %s: tile count %d vs %d" % (ts.decode(), len(pa), len(pb)))
    for i in range(min(len(pa), len(pb))):
        if sorted(pa[i]) != sorted(pb[i]):
            nd += 1
            if shown < 8:
                shown += 1
                ka, kb = dict(pa[i]), dict(pb[i])
                print("     %s_%d: ours-only %s | WE-only %s" % (ts.decode(), i, sorted(x.decode() for x in set(ka) - set(kb))[:5], sorted(x.decode() for x in set(kb) - set(ka))[:5]))
print("     tiles with different properties: %d" % nd)

mw = json.load(open(os.path.join(D, "work", "World Essentials - Knox Buildworks Expansion (our files only)", "42", "media", "KnoxBuildworks", "manifest.json"), encoding="utf-8"))["definitions"]
mi = json.load(open(os.path.join(WE, "World Essentials - Knox Buildworks Expansion", "42", "media", "KnoxBuildworks", "manifest.json"), encoding="utf-8"))["definitions"]
print("4. Expansion manifest: ours lists %d, WE's %d; ours not in WE's: %s; WE's not in ours: %s" % (len(mw), len(mi), [x.rsplit("/", 1)[1] for x in mw if x not in mi], [x.rsplit("/", 1)[1] for x in mi if x not in mw]))
for sm in ("World Essentials - Community Buildworks", "World Essentials - TikiTown Buildworks"):
    a = json.load(open(os.path.join(D, "work", sm, "42", "media", "KnoxBuildworks", "manifest.json"), encoding="utf-8"))["definitions"]
    b = json.load(open(os.path.join(WE, sm, "42", "media", "KnoxBuildworks", "manifest.json"), encoding="utf-8"))["definitions"]
    print("   %s manifest: ours not in WE's %s" % (sm.split(" - ")[1], [x.rsplit("/", 1)[1] for x in a if x not in b]))

print("5. mod.info lines of the installed WE (pack / tiledef):")
for sm in ("World Essentials - Community Buildworks", "World Essentials - TikiTown Buildworks", "World Essentials - Knox Buildworks Expansion"):
    t = rd(os.path.join(WE, sm, "42", "mod.info"))
    print("   %s: %s" % (sm.split(" - ")[1], [l.strip() for l in t.splitlines() if l.startswith(("pack=", "tiledef="))]))
