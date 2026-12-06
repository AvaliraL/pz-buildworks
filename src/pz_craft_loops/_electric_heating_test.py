"""Mock test (lupa, `next` removed): electric heating Lua (electric_heating.py).
Tested against mocks only: proves the logic, not that the game functions exist or behave this way."""
import os, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lupa import LuaRuntime
import electric_heating as eh
import tikitown_industry as ti

d = tempfile.mkdtemp()
import dirkies_radiators as dr
path = eh.write_all(d)          # the file both submods and the test bundle ship (vents + radiators)
src = open(path, encoding="utf-8").read()
RAD = dr.HEAT_PIECE_IDS[0]
RAD_SPRITE = dr.HEAT_SPRITES[0]
VENT = ti.HEAT_PIECE_IDS[0]
SPRITE = ti.HEAT_SPRITES[0]

L = LuaRuntime(unpack_returned_tuples=True)
L.execute("next = nil")
assert L.eval("next") is None
L.execute(r'''
log = {}
function print(s) log[#log + 1] = tostring(s) end
handlers = {}
local function ev(name)
  handlers[name] = {}
  return { Add = function(fn) handlers[name][#handlers[name] + 1] = fn end }
end
Events = {}
for _, n in ipairs({"LoadGridsquare","ReuseGridsquare","OnObjectAboutToBeRemoved","EveryTenMinutes","EveryOneMinute",
                    "OnClientCommand","OnServerCommand","OnFillWorldObjectContextMenu"}) do Events[n] = ev(n) end

-- world mock
IsoHeatSource = {}
function IsoHeatSource.new(x, y, z, r, t) return {x = x, y = y, z = z, r = r, t = t} end
function newCell()
  local cell = { squares = {}, sources = {}, adds = 0, removes = 0 }
  function cell:getGridSquare(x, y, z) return self.squares[x .. "," .. y .. "," .. z] end
  function cell:addHeatSource(s) self.sources[#self.sources + 1] = s; self.adds = self.adds + 1 end
  function cell:removeHeatSource(s)
    for i = 1, #self.sources do if self.sources[i] == s then table.remove(self.sources, i); self.removes = self.removes + 1; return end end
  end
  function cell:count() return #self.sources end
  return cell
end
cell = newCell()
function getCell() return cell end
hydro = false
function getWorld() return { isHydroPowerOn = function() return hydro end } end
function newList(t) return { size = function() return #t end, get = function(_, i) return t[i + 1] end, raw = t } end
function newSquare(x, y, z, power, outside)
  local sq = { x = x, y = y, z = z, power = power, outside = outside, objs = {} }
  function sq:getX() return self.x end
  function sq:getY() return self.y end
  function sq:getZ() return self.z end
  function sq:haveElectricity() return self.power end
  function sq:isOutside() return self.outside end
  function sq:getObjects() return newList(self.objs) end
  cell.squares[x .. "," .. y .. "," .. z] = sq
  return sq
end
function newObj(sq, sprite, buildableId)
  local o = { sq = sq, md = {}, sprite = sprite, transmitted = 0 }
  if buildableId then o.md.KBW = { buildableId = buildableId } end
  function o:getSquare() return self.sq end
  function o:hasModData() return next_md_ok ~= false end
  function o:getModData() return self.md end
  function o:getSprite() local s = self.sprite; return { getName = function() return s end } end
  function o:transmitModData() self.transmitted = self.transmitted + 1 end
  sq.objs[#sq.objs + 1] = o
  return o
end
-- networking mock
isClientFlag, isServerFlag = false, false
function isClient() return isClientFlag end
function isServer() return isServerFlag end
sentClient, sentServer = {}, {}
function sendClientCommand(p, m, c, a) sentClient[#sentClient + 1] = { m = m, c = c, a = a } end
function sendServerCommand(m, c, a) sentServer[#sentServer + 1] = { m = m, c = c, a = a } end
function getTextOrNull(k) return nil end
ISWorldObjectContextMenu = { addToolTip = function() return {} end }
''')
L.execute(src)
L.execute(r'''
H = KBWElectricHeat
function fire(name, ...) for _, fn in ipairs(handlers[name]) do fn(...) end end
VENT = "%s"
SPRITE = "%s"
''' % (VENT, SPRITE))

fails = 0
def check(name, cond):
    global fails
    print(("ok   " if cond else "FAIL ") + name)
    if not cond:
        fails += 1

def lua(code):
    return L.execute(code)

# 1. a powered vent heats when its square loads: radius 6, temperature 35
lua('sq1 = newSquare(10, 10, 0, true, false); v1 = newObj(sq1, SPRITE, VENT); fire("LoadGridsquare", sq1)')
check("powered vent adds one source", lua("return cell:count()") == 1)
check("radius 6 temp 35 at the vent", lua("local s = cell.sources[1]; return s.x == 10 and s.y == 10 and s.z == 0 and s.r == 6 and s.t == 35"))
lua('fire("LoadGridsquare", sq1)')
check("second load does not add a duplicate", lua("return cell:count()") == 1)

# 2. power off then on, found by the 10-minute check
lua("sq1.power = false; fire('EveryTenMinutes')")
check("power lost -> source removed", lua("return cell:count()") == 0)
lua("sq1.power = true; fire('EveryTenMinutes')")
check("power back -> source added", lua("return cell:count()") == 1)
lua("sq1.power = false; hydro = true; sq1.outside = true; fire('EveryTenMinutes')")
check("grid power does not count outside", lua("return cell:count()") == 0)
lua("sq1.outside = false; fire('EveryTenMinutes')")
check("grid power counts indoors", lua("return cell:count()") == 1)
lua("hydro = false; sq1.power = true")

# 3. the switch (single player)
lua("function getSpecificPlayer(n) return nil end")
lua("onFillOpts = {}; local ctx = { addOption = function(_, label, a, fn, b) onFillOpts[#onFillOpts + 1] = { label = label, fn = fn, a = a, b = b }; return {} end }; "
    "fire('OnFillWorldObjectContextMenu', 0, ctx, { v1 }, false)")
check("no menu without a player (getSpecificPlayer missing)", lua("return #onFillOpts") == 0)
lua("function getSpecificPlayer(n) return { getX = function() return 10 end, getY = function() return 10 end } end")
lua("onFillOpts = {}; local ctx = { addOption = function(_, label, a, fn, b) onFillOpts[#onFillOpts + 1] = { label = label, fn = fn, a = a, b = b }; return {} end }; "
    "fire('OnFillWorldObjectContextMenu', 0, ctx, { v1 }, false)")
check("menu shows Turn Heater Off while on", lua("return #onFillOpts == 1 and onFillOpts[1].label") == "Turn Heater Off")
lua("onFillOpts[1].fn(onFillOpts[1].a, onFillOpts[1].b)")
check("switch off removes the source", lua("return cell:count()") == 0)
check("switch state saved on the object", lua("return v1.md.KBWHeatOn") is False)
lua("fire('EveryTenMinutes')")
check("stays off at the next check", lua("return cell:count()") == 0)
lua("onFillOpts = {}; local ctx = { addOption = function(_, label, a, fn, b) onFillOpts[#onFillOpts + 1] = { label = label, fn = fn, a = a, b = b }; return {} end }; "
    "fire('OnFillWorldObjectContextMenu', 0, ctx, { v1 }, false)")
check("menu shows Turn Heater On while off", lua("return onFillOpts[1].label") == "Turn Heater On")
lua("onFillOpts[1].fn(onFillOpts[1].a, onFillOpts[1].b)")
check("switch on adds the source", lua("return cell:count()") == 1)

# 4. a map tile with the vent sprite (no Knox modData) never heats
lua('sq2 = newSquare(11, 10, 0, true, false); newObj(sq2, SPRITE, nil); fire("LoadGridsquare", sq2)')
check("map-placed tile is ignored", lua("return cell:count()") == 1)
lua('sq3 = newSquare(12, 10, 0, true, false); newObj(sq3, SPRITE, "some.other.piece"); fire("LoadGridsquare", sq3)')
check("other Knox piece with that sprite is ignored", lua("return cell:count()") == 1)

# 5. unload and removal
lua("fire('ReuseGridsquare', sq1)")
check("square unload removes the source", lua("return cell:count()") == 0)
lua("fire('LoadGridsquare', sq1)")
check("reload adds it again", lua("return cell:count()") == 1)
lua("fire('OnObjectAboutToBeRemoved', v1)")
check("removal event removes the source", lua("return cell:count()") == 0)
lua("fire('LoadGridsquare', sq1)")
lua("sq1.objs = {}; fire('EveryTenMinutes')")
check("piece gone without an event: the 10-minute check removes it", lua("return cell:count()") == 0)
check("no stray bookkeeping", lua("local n = 0; for _ in pairs(H.tracked) do n = n + 1 end; return n") == 0)

# 6. a new build: onCreate when the object is not in the square yet, then the minute tick
lua("sq4 = newSquare(20, 20, 1, true, false); isServerFlag = true; sentServer = {}")
lua("H.OnCreate({ square = sq4 })")
check("onCreate with no object yet adds nothing", lua("return cell:count()") == 0)
check("server tells the clients about the new piece", lua("return #sentServer == 1 and sentServer[1].c == 'added' and sentServer[1].a.z == 1"))
lua("v4 = newObj(sq4, SPRITE, VENT); fire('EveryOneMinute')")
check("minute tick picks the new piece up", lua("return cell:count()") == 1)
check("pending queue emptied", lua("return H.pendingCount") == 0 and lua("local n = 0; for _ in pairs(H.pending) do n = n + 1 end; return n") == 0)
lua("isServerFlag = false")
lua("sq5 = newSquare(30, 30, 0, true, false); H.OnCreate({ square = sq5 })")
for _ in range(6):
    lua("fire('EveryOneMinute')")
check("a square that never gets a piece stops being retried", lua("return H.pendingCount") == 0)
lua("H.OnCreate({ thumpable = v4 })")
check("onCreate accepts just the object", lua("return H.pendingCount") == 1 or lua("return H.tracked['20,20,1'] ~= nil"))
lua("fire('EveryOneMinute'); fire('EveryOneMinute')")

# 7. multiplayer: client asks, server applies and shares, clients follow
lua("while cell:count() > 0 do cell:removeHeatSource(cell.sources[1]) end; H.tracked = {}")
lua("fire('LoadGridsquare', sq1); sq1.objs = { v1 }; fire('LoadGridsquare', sq1)")
lua("isClientFlag = true; sentClient = {}")
lua("onFillOpts = {}; local ctx = { addOption = function(_, label, a, fn, b) onFillOpts[#onFillOpts + 1] = { fn = fn, a = a, b = b }; return {} end }; "
    "fire('OnFillWorldObjectContextMenu', 0, ctx, { v1 }, false); onFillOpts[1].fn(onFillOpts[1].a, onFillOpts[1].b)")
check("client sends a toggle command instead of changing anything", lua("return #sentClient == 1 and sentClient[1].c == 'toggle' and sentClient[1].a.on == false"))
check("client did not change the object yet", lua("return v1.md.KBWHeatOn") is True)
lua("isClientFlag = false; isServerFlag = true; sentServer = {}")
lua("pl = { getX = function() return 12 end, getY = function() return 11 end }")
lua("fire('OnClientCommand', 'KBWElectricHeat', 'toggle', pl, { x = 10, y = 10, z = 0, on = false })")
check("server sets the switch", lua("return v1.md.KBWHeatOn") is False)
check("server transmits the object's modData", lua("return v1.transmitted") >= 1)
check("server shares the new state", lua("return #sentServer == 1 and sentServer[1].c == 'state' and sentServer[1].a.on == false"))
lua("sentServer = {}; far = { getX = function() return 500 end, getY = function() return 500 end }")
lua("fire('OnClientCommand', 'KBWElectricHeat', 'toggle', far, { x = 10, y = 10, z = 0, on = true })")
check("a player too far away is refused", lua("return v1.md.KBWHeatOn") is False and lua("return #sentServer") == 0)
lua("fire('OnClientCommand', 'KBWElectricHeat', 'toggle', pl, { x = 'a', y = 10, z = 0, on = true })")
lua("fire('OnClientCommand', 'KBWElectricHeat', 'toggle', pl, { x = 99, y = 99, z = 0, on = true })")
lua("fire('OnClientCommand', 'OtherMod', 'toggle', pl, { x = 10, y = 10, z = 0, on = true })")
check("bad or foreign commands change nothing", lua("return v1.md.KBWHeatOn") is False)
lua("isServerFlag = false; isClientFlag = true; v1.md.KBWHeatOn = nil; fire('LoadGridsquare', sq1)")
check("another client is heating before the state arrives", lua("return cell:count()") == 1)
lua("fire('OnServerCommand', 'KBWElectricHeat', 'state', { x = 10, y = 10, z = 0, on = false })")
check("clients follow the server's state", lua("return cell:count()") == 0 and lua("return v1.md.KBWHeatOn") is False)
lua("fire('OnServerCommand', 'KBWElectricHeat', 'state', { x = 10, y = 10, z = 0, on = true })")
check("and turn it back on", lua("return cell:count()") == 1)
lua("isClientFlag = false")

# 8. a new world (new cell): old entries are dropped without touching the new cell
lua("oldcell = cell; cell = newCell(); local s = newSquare(10, 10, 0, true, false); v9 = newObj(s, SPRITE, VENT); sqNew = s")
lua("fire('EveryTenMinutes')")
check("stale entry from an old world is dropped", lua("return cell.removes") == 0)
lua("fire('LoadGridsquare', sqNew)")
check("new world gets its own source", lua("return cell:count()") == 1 and lua("return cell.adds") == 1)

# 9. a failing call does not break the handler
lua("function IsoHeatSource.new() error('boom') end; sqB = newSquare(40, 40, 0, true, false); newObj(sqB, SPRITE, VENT); fire('LoadGridsquare', sqB); fire('EveryTenMinutes')")
check("errors are caught and logged", lua("local n = 0; for i = 1, #log do if string.find(log[i], 'boom', 1, true) then n = n + 1 end end; return n") >= 1)

# 10. radiators (Community submod): same Lua, same behaviour
lua("cell = newCell(); H.tracked = {}; H.known = {}; H.pending = {}; H.pendingCount = 0; hydro = false")
lua("function IsoHeatSource.new(x, y, z, r, t) return {x = x, y = y, z = z, r = r, t = t} end")
lua('RAD = "%s"; RSPR = "%s"' % (RAD, RAD_SPRITE))
lua('sqR = newSquare(50, 50, 0, true, false); vR = newObj(sqR, RSPR, RAD); fire("LoadGridsquare", sqR)')
check("built radiator heats with power (radius 6, temp 35)", lua("return cell:count() == 1 and cell.sources[1].r == 6 and cell.sources[1].t == 35"))
lua("sqR.power = false; fire('EveryTenMinutes')")
check("radiator: power cut stops the heat", lua("return cell:count()") == 0)
lua("sqR.power = true; fire('EveryTenMinutes')")
check("radiator: power back, heat back", lua("return cell:count()") == 1)
lua("function getSpecificPlayer(n) return { getX = function() return 50 end, getY = function() return 50 end } end")
lua("onFillOpts = {}; local ctx = { addOption = function(_, label, a, fn, b) onFillOpts[#onFillOpts + 1] = { label = label, fn = fn, a = a, b = b }; return {} end }; "
    "fire('OnFillWorldObjectContextMenu', 0, ctx, { vR }, false)")
check("radiator: menu offers Turn Heater Off", lua("return #onFillOpts == 1 and onFillOpts[1].label") == "Turn Heater Off")
lua("onFillOpts[1].fn(onFillOpts[1].a, onFillOpts[1].b)")
check("radiator: switch off stops the heat", lua("return cell:count()") == 0 and lua("return vR.md.KBWHeatOn") is False)
lua("onFillOpts[1].fn(onFillOpts[1].a, onFillOpts[1].b)")
check("radiator: switch on heats again", lua("return cell:count()") == 1)
lua('sqM = newSquare(51, 50, 0, true, false); newObj(sqM, RSPR, nil); fire("LoadGridsquare", sqM)')
check("radiator: map-placed tile (no Knox data) does not heat", lua("return cell:count()") == 1)
lua("fire('OnObjectAboutToBeRemoved', vR)")
check("radiator: removal stops the heat", lua("return cell:count()") == 0)
# every radiator id and sprite, and every vent, is registered (both submods' lists in the one file)
lua("cell = newCell(); H.tracked = {}; H.known = {}; local k = 0")
ok_all = True
for n, (pid, spr) in enumerate([(i, s) for i in dr.HEAT_PIECE_IDS for s in dr.HEAT_SPRITES] +
                               [(i, s) for i in ti.HEAT_PIECE_IDS for s in ti.HEAT_SPRITES]):
    r = lua('local s = newSquare(%d, 70, 0, true, false); newObj(s, "%s", "%s"); fire("LoadGridsquare", s); return cell:count()' % (n, spr, pid))
    ok_all = ok_all and r == n + 1
check("every radiator and vent sprite + id loads and heats", ok_all)
check("48 sprite/id combos run (8 radiator sprites x 2 ids + 8 vent sprites x 4 ids)", n + 1 == 48)
# the file is identical whichever submod writes it
d2 = tempfile.mkdtemp()
check("TikiTown, Community and test bundle write byte-identical Lua", open(eh.write_all(d2), "rb").read() == open(path, "rb").read())
check("radiator ids in the Lua text", all(i in src for i in dr.HEAT_PIECE_IDS) and all(i in src for i in ti.HEAT_PIECE_IDS))
import json
doc = json.load(open(dr.OUT, encoding="utf-8"))
check("definitions carry the onCreate that resolves in the Lua",
      all(b["stages"][0]["callbacks"]["onCreate"] == eh.CALLBACK_ON_CREATE for b in doc["buildables"])
      and lua("return type(KBWElectricHeat.OnCreate)") == "function")
check("definition ids match the Lua lists", [b["id"] for b in doc["buildables"]] == dr.HEAT_PIECE_IDS)

# source rules
import re
code = "\n".join(l.split("--", 1)[0] for l in src.splitlines())
check("no next( in the Lua", "next(" not in code)
check("no goto / // / bitwise in the Lua", not re.search(r"\bgoto\b|//| & | \| |<<|>>", code.replace("~=", "")))
check("no electricity-unrelated fuel calls (power only)", "getFuel" not in code and "setFuel" not in code)
print("\n%d failure(s)" % fails)
sys.exit(1 if fails else 0)
