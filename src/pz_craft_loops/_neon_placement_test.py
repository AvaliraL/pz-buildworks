"""Mock test (lupa, `next` removed): neon placement Lua (neon_placement.py).
Tested against mocks only: proves the logic, not that the game functions exist or behave this way."""
import os, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lupa import LuaRuntime
import neon_placement as np

d = tempfile.mkdtemp()
path = np.write_lua(d)
src = open(path, encoding="utf-8").read()
SPR = np.source_sprites()
print("sprites:", len(SPR))
fails = []


def check(name, cond):
    print(("OK   " if cond else "FAIL ") + name)
    if not cond:
        fails.append(name)


L = LuaRuntime(unpack_returned_tuples=True)
L.execute("next = nil")
assert L.eval("next") is None
L.execute(r'''
local function props(t)
  local p = { t = t }
  function p:has(k) return self.t[k] ~= nil end
  function p:get(k) return self.t[k] end
  return p
end
function mkprops(t) return props(t) end
spriteDefs = {}
function getSprite(name)
  local s = spriteDefs[name]
  if not s then return nil end
  return { getName = function() return name end, getProperties = function() return s end }
end
function newList(t) return { size = function() return #t end, get = function(_, i) return t[i + 1] end } end
local function newSquare(x, y, z)
  local sq = { x = x, y = y, z = z, objs = {}, flags = {} }
  function sq:getX() return self.x end
  function sq:getY() return self.y end
  function sq:getZ() return self.z end
  function sq:has(k) return self.flags[k] == true end
  function sq:getObjects() return newList(self.objs) end
  function sq:getFloor() return self.floor end
  function sq:isVehicleIntersecting() return false end
  return sq
end
squares = {}
function sq(x, y)
  local k = x .. "," .. y
  if not squares[k] then squares[k] = newSquare(x, y, 0); squares[k].floor = {} end
  return squares[k]
end
function resetWorld() squares = {} end
function getCell() return { getGridSquare = function(_, x, y, z) return squares[x .. "," .. y] end } end
function addObj(s, spriteName, flagsOrProps)
  local pr = flagsOrProps and mkprops(flagsOrProps) or nil
  local obj = { getSprite = function() return spriteName and getSprite(spriteName) end,
                getProperties = function() return pr end }
  s.objs[#s.objs + 1] = obj
  return obj
end
-- ISMoveableSpriteProps mock so install() wraps
ISMoveableSpriteProps = {}
function ISMoveableSpriteProps.canPlaceMoveableInternal(self, ch, sq, item, f) return false end
''')
# the real Lua; `require` of the vanilla file is pcall-guarded
L.execute("function require() error('no such module') end")
L.execute(src)
G = L.globals()
N = G.KBWNeonPlacement
check("global table + OnIsValid defined", N is not None and N.OnIsValid is not None)
check("sprite list loaded", N.SPRITES[SPR[0]] is True)

# sprites: W strip (attachedW), N strip (attachedN), E / S via attached, Facing-only, none
L.execute(r'''
spriteDefs["neonW"] = mkprops({ attachedW = "1", IsHigh = "1", MoveType = "WallObject", IsMoveAble = "1" })
spriteDefs["neonN"] = mkprops({ attachedN = "1", IsHigh = "1" })
spriteDefs["neonE"] = mkprops({ attachedE = "1", IsHigh = "1" })
spriteDefs["neonS"] = mkprops({ attachedS = "1", IsHigh = "1" })
spriteDefs["neonF"] = mkprops({ Facing = "S", IsHigh = "1" })       -- Facing S -> wall on the north
spriteDefs["neonNone"] = mkprops({ IsHigh = "1" })
spriteDefs["upperCab"] = mkprops({ attachedW = "1", IsHigh = "1", MoveType = "WallObject", Facing = "E" })
spriteDefs["counter"] = mkprops({ BlocksPlacement = "1" })
spriteDefs["wallW"] = mkprops({ WallW = "1" })
spriteDefs["wallN"] = mkprops({ WallN = "1" })
spriteDefs["wallNW"] = mkprops({ WallNW = "1" })
spriteDefs["doorW"] = mkprops({ DoorWallW = "1" })
spriteDefs["winN"] = mkprops({ WindowN = "1" })
''')
for n in ("neonW", "neonN", "neonE", "neonS", "neonF"):
    L.execute('KBWNeonPlacement.SPRITES["%s"] = true' % n)


def fresh():
    L.execute("resetWorld(); sq(5,5); sq(6,5); sq(5,6)")


def valid(sprite, facing=None, north=None, at=(5, 5)):
    fa = 'nil' if facing is None else '"%s"' % facing
    no = 'nil' if north is None else str(north).lower()
    return L.eval('KBWNeonPlacement.OnIsValid({ square = sq(%d,%d), spriteName = "%s", facing = %s, north = %s })'
                  % (at[0], at[1], sprite, fa, no))


# W face: needs this square's west wall
fresh()
check("W: no wall -> refused", valid("neonW", "w") is False)
L.execute('addObj(sq(5,5), "wallW", { WallW = "1" })')
check("W: west wall present -> ok", valid("neonW", "w") is True)
fresh(); L.execute('addObj(sq(5,5), "wallN", { WallN = "1" })')
check("W: only a NORTH wall -> refused", valid("neonW", "w") is False)
fresh(); L.execute('addObj(sq(5,5), "wallNW", { WallNW = "1" })')
check("W: corner post WallNW -> ok", valid("neonW", "w") is True)
# N face
fresh(); check("N: no wall -> refused", valid("neonN", "n") is False)
L.execute('addObj(sq(5,5), "wallN", { WallN = "1" })')
check("N: north wall present -> ok", valid("neonN", "n") is True)
fresh(); L.execute('addObj(sq(5,5), "wallW", { WallW = "1" })')
check("N: only a west wall -> refused", valid("neonN", "n") is False)
# E face: the neighbour's west wall (x+1)
fresh(); L.execute('addObj(sq(5,5), "wallW", { WallW = "1" })')
check("E: own west wall is the WRONG edge -> refused", valid("neonE", "e") is False)
L.execute('addObj(sq(6,5), "wallW", { WallW = "1" })')
check("E: neighbour (x+1) west wall -> ok", valid("neonE", "e") is True)
check("E: no neighbour square at all -> refused, no error", valid("neonE", "e", at=(9, 9)) is False)
# S face: the neighbour's north wall (y+1)
fresh(); L.execute('addObj(sq(5,5), "wallN", { WallN = "1" })')
check("S: own north wall is the WRONG edge -> refused", valid("neonS", "s") is False)
L.execute('addObj(sq(5,6), "wallN", { WallN = "1" })')
check("S: neighbour (y+1) north wall -> ok", valid("neonS", "s") is True)
# Facing-only sprite (Facing S -> attachedN)
fresh(); L.execute('addObj(sq(5,5), "wallN", { WallN = "1" })')
check("Facing S sprite -> north wall -> ok", valid("neonF") is True)
# no property at all: build facing, then the edge
fresh(); L.execute('addObj(sq(5,5), "wallN", { WallN = "1" })')
check("no props, facing n -> ok", valid("neonNone", "n") is True)
check("no props, facing w -> refused", valid("neonNone", "w") is False)
check("no props, north=true, no facing -> ok", valid("neonNone", None, True) is True)
check("no props, nothing known -> refused", valid("neonNone") is False)
# door / window frames count
fresh(); L.execute('addObj(sq(5,5), "doorW", { DoorWallW = "1" })')
check("W: door frame -> ok", valid("neonW", "w") is True)
fresh(); L.execute('addObj(sq(5,5), "winN", { WindowN = "1" })')
check("N: window frame -> ok", valid("neonN", "n") is True)
fresh(); L.execute('sq(5,5).flags.WallW = true')
check("W: wall flag on the square itself -> ok", valid("neonW", "w") is True)
# the cases the user asked for: upper cabinet, counter on the square
fresh(); L.execute('addObj(sq(5,5), "wallW", { WallW = "1" }); addObj(sq(5,5), "upperCab", { attachedW = "1" })')
check("W wall + an upper cabinet on the square -> ok (the fix)", valid("neonW", "w") is True)
fresh(); L.execute('addObj(sq(5,5), "wallW", { WallW = "1" }); addObj(sq(5,5), "counter", { BlocksPlacement = "1" })')
check("W wall + a counter on the square -> ok (the fix)", valid("neonW", "w") is True)
fresh(); L.execute('addObj(sq(5,5), "wallW", { WallW = "1" }); addObj(sq(5,5), "counter", { BlocksPlacement = "1" }); addObj(sq(5,5), "upperCab", { attachedW = "1" })')
check("counter AND upper cabinet -> ok", valid("neonW", "w") is True)
fresh(); L.execute('addObj(sq(5,5), "upperCab", { attachedW = "1" })')
check("upper cabinet but no wall -> refused", valid("neonW", "w") is False)
# another neon on the same edge
fresh(); L.execute('addObj(sq(5,5), "wallW", { WallW = "1" }); addObj(sq(5,5), "neonW", nil)')
check("same neon sprite already there -> refused", valid("neonW", "w") is False)
fresh(); L.execute('KBWNeonPlacement.SPRITES["neonW2"] = true; spriteDefs["neonW2"] = mkprops({ attachedW = "1", IsHigh = "1" }); addObj(sq(5,5), "wallW", { WallW = "1" }); addObj(sq(5,5), "neonW2", nil)')
check("another neon on the same edge -> refused", valid("neonW", "w") is False)
fresh(); L.execute('addObj(sq(5,5), "wallW", { WallW = "1" }); addObj(sq(5,5), "wallN", { WallN = "1" }); addObj(sq(5,5), "neonN", nil)')
check("neon on the OTHER edge of the square -> ok", valid("neonW", "w") is True)
# robustness
check("no params -> False", L.eval("KBWNeonPlacement.OnIsValid(nil)") is False)
check("no square -> False", L.eval("KBWNeonPlacement.OnIsValid({})") is False)
check("unknown sprite, no facing -> False, no error", L.eval('KBWNeonPlacement.OnIsValid({ square = sq(5,5), spriteName = "nope" })') is False)
check("error inside is swallowed (pcall)", L.eval('KBWNeonPlacement.OnIsValid({ square = {}, spriteName = "neonW", facing = "w" })') is False)
check("tile.sprite used when spriteName is absent",
      L.eval('(function() resetWorld(); sq(5,5); addObj(sq(5,5), "wallW", { WallW = "1" }); return KBWNeonPlacement.OnIsValid({ square = sq(5,5), tile = { sprite = "neonW" }, facing = "w" }) end)()') is True)

# moveable Place wrapper
L.execute('function mk(name, isMoveable) return { isMoveable = isMoveable, spriteName = name } end')
fresh(); L.execute('addObj(sq(5,5), "wallW", { WallW = "1" }); addObj(sq(5,5), "counter", { BlocksPlacement = "1" }); addObj(sq(5,5), "upperCab", { attachedW = "1" })')
check("Place: wrapper installed", L.eval("ISMoveableSpriteProps.__kbwNeonPlace") is True)
check("Place: neon next to counter + upper cabinet -> allowed (vanilla said no)",
      L.eval('ISMoveableSpriteProps.canPlaceMoveableInternal(mk("neonW", true), nil, sq(5,5), nil, nil)') is True)
check("Place: not one of our sprites -> vanilla's no stays",
      L.eval('ISMoveableSpriteProps.canPlaceMoveableInternal(mk("upperCab", true), nil, sq(5,5), nil, nil)') is False)
fresh()
check("Place: no wall -> no", L.eval('ISMoveableSpriteProps.canPlaceMoveableInternal(mk("neonW", true), nil, sq(5,5), nil, nil)') is False)
fresh(); L.execute('addObj(sq(5,5), "wallW", { WallW = "1" }); addObj(sq(5,5), "neonW", nil)')
check("Place: neon already on that edge -> no", L.eval('ISMoveableSpriteProps.canPlaceMoveableInternal(mk("neonW", true), nil, sq(5,5), nil, nil)') is False)
fresh(); L.execute('addObj(sq(5,5), "wallW", { WallW = "1" }); sq(5,5).floor = nil')
check("Place: no floor -> no", L.eval('ISMoveableSpriteProps.canPlaceMoveableInternal(mk("neonW", true), nil, sq(5,5), nil, nil)') is False)
# vanilla's yes is kept
L.execute('ISMoveableSpriteProps.__kbwNeonPlace = nil; function ISMoveableSpriteProps.canPlaceMoveableInternal() return true end')
L.execute(src)
fresh()
check("Place: vanilla's yes is kept", L.eval('ISMoveableSpriteProps.canPlaceMoveableInternal(mk("neonW", true), nil, sq(5,5), nil, nil)') is True)
# loading twice does not double-wrap
check("Place: a second load does not re-wrap", L.eval("ISMoveableSpriteProps.__kbwNeonPlace") is True)

print("\n%d failed" % len(fails))
sys.exit(1 if fails else 0)
