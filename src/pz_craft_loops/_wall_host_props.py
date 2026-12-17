# Vanilla Pick Up of wall art (ISMoveableCursor:getObjectList) looks into a wall's child sprites only when the wall tile is NOT
# IsMoveAble and has WallN / WallW / WallNW. Prints those flags for the debug test walls (KBWTestDebug 0-31) and the Newburbs walls
# they copy, plus a vanilla wooden wall for reference. Read-only.
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kbw_tilepatch as k
import debug_test_walls as dw

KEYS = (b"IsMoveAble", b"WallN", b"WallW", b"WallNW", b"WallNTrans", b"WallWTrans", b"MoveType", b"WallOverlay")
tl, src = dw.tiles()
for j, _im, p in tl[:12]:
    d = dict(p)
    print("KBWTestDebug_%d (%s): %s" % (j, src.get("%s_%d" % (dw.TILESET, j), "?"), [x.decode() for x in KEYS if x in d]))
_v, vts, _o = k._parse(open(k._VANILLA_TILES, "rb").read())
for sh, i in (("walls_exterior_wooden_01", 0), ("walls_exterior_wooden_01", 1), ("walls_interior_house_01", 0)):
    t = vts.get(sh.encode())
    if t:
        d = dict(t[6][i])
        print("%s_%d: %s" % (sh, i, [x.decode() for x in KEYS if x in d]))
