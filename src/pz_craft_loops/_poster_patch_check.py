# Does the shipped TikiTown tile patch (test bundle + TikiTown work copy) give the file-57 wall art tiles MoveType WallObject, and
# is its tiledef registered in mod.info? Read-only.
import glob, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kbw_tilepatch as k

ROOTS = [r"C:\Users\josep\Zomboid\Workshop\TikiTownCommunityTest\Contents\mods\TikiTownCommunityTest",
         r"c:\Users\josep\Kiro\zomboid\WE_submods\work\World Essentials - TikiTown Buildworks"]
for root in ROOTS:
    print("==", root)
    for mi in glob.glob(os.path.join(root, "**", "mod.info"), recursive=True):
        for line in open(mi, encoding="utf-8", errors="replace"):
            if "tiledef" in line.lower() or "pack" in line.lower():
                print("   %s: %s" % (os.path.relpath(mi, root), line.strip()))
    for p in glob.glob(os.path.join(root, "**", "*.patch.tiles"), recursive=True):
        raw = open(p, "rb").read()
        try:
            _v, ts, _o = k._parse(raw)
        except Exception as e:      # noqa: BLE001
            print("   %s: cannot parse (%s), %d bytes, has wall_decoration_05: %s" % (
                os.path.relpath(p, root), e, len(raw), b"tikitown_wall_decoration_05" in raw))
            continue
        t = ts.get(b"tikitown_wall_decoration_05")
        if t is None:
            print("   %s: no tikitown_wall_decoration_05 tileset (%d tilesets)" % (os.path.relpath(p, root), len(ts)))
            continue
        for i in (11, 12):
            print("   %s: 05_%d props %s" % (os.path.relpath(p, root), i, [(a.decode(), b.decode()) for a, b in t[6][i]]))
