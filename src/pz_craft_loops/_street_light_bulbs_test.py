"""Mock test (lupa, `next` removed): street light bulb Lua (tikitown_lighting.py).
Mocks only: proves the logic, not that the game functions behave this way."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lupa import LuaRuntime
import tikitown_lighting as tl

src = tl.render_bulb_lua()
L = LuaRuntime(unpack_returned_tuples=True)
L.execute("next = nil")
assert L.eval("next") is None
L.execute(r'''
log = {}
function print(s) log[#log + 1] = tostring(s) end
handlers = {}
Events = { OnPreFillWorldObjectContextMenu = { Add = function(fn) handlers[#handlers + 1] = fn end } }
serverFlag = false
function isServer() return serverFlag end
function instanceof(o, cls) return type(o) == "table" and o.cls == cls end
function require(n) end
cells = {}
function getCell() return { getGridSquare = function(_, x, y, z) return cells[x .. "," .. y .. "," .. z] end } end
function newList(t) return { size = function() return #t end, get = function(_, i) return t[i + 1] end } end
function newSquare(x, y, z)
  local sq = { x = x, y = y, z = z, objs = {} }
  function sq:getX() return self.x end
  function sq:getY() return self.y end
  function sq:getZ() return self.z end
  function sq:getObjects() return newList(self.objs) end
  cells[x .. "," .. y .. "," .. z] = sq
  return sq
end
syncs = 0
function newSwitch(sq, spriteName)
  local o = { cls = "IsoLightSwitch", sq = sq, sprite = spriteName, bulb = "Base.LightBulb", r = 1, g = 1, b = 0.8 }
  function o:getSprite() local n = self.sprite; return { getName = function() return n end } end
  function o:getSquare() return self.sq end
  function o:hasLightBulb() return self.bulb ~= nil end
  function o:getBulbItem() return self.bulb end
  function o:setBulbItemRaw(v) self.bulb = v end
  function o:getCanBeModified() return true end
  function o:getPrimaryR() return self.r end
  function o:getPrimaryG() return self.g end
  function o:getPrimaryB() return self.b end
  function o:setPrimaryR(v) self.r = v end
  function o:setPrimaryG(v) self.g = v end
  function o:setPrimaryB(v) self.b = v end
  function o:syncCustomizedSettings(c) syncs = syncs + 1 end
  function o:addLightBulb(ch, item)
    if self.bulb == nil and item then self.bulb = item.full; self.r = item.r; ch.consumed = (ch.consumed or 0) + 1 end
  end
  function o:removeLightBulb(ch)
    if self.bulb then ch.given = (ch.given or 0) + 1; self.bulb = nil end
  end
  sq.objs[#sq.objs + 1] = o
  return o
end
-- vanilla stand-in
ISLightActions = {}
function ISLightActions:isValidAddLightBulb() return self.item and false end
function ISLightActions:completeAddLightBulb() vanillaAdd = true end
function ISLightActions:isValidRemoveLightBulb() return false end
function ISLightActions:completeRemoveLightBulb() vanillaRemove = true end
ISWorldObjectContextMenu = { fetchVars = {} }
''')
L.execute(src)
L.execute(r'''
assert(#handlers == 1, "pre-fill handler registered once")
local poleSq = newSquare(10, 10, 0)
local headSq = newSquare(10, 10, 1)
pole = newSwitch(poleSq, "KBWTikiTownLights_48")
head = newSwitch(headSq, "KBWTikiTownLights_8")
lamp = newSwitch(newSquare(20, 20, 0), "KBWTikiTownLights_0")
other = newSwitch(newSquare(30, 30, 0), "SomeoneElse_8")

local h, p = KBWStreetLightBulbs.pair(pole); assert(h == head and p == pole)
h, p = KBWStreetLightBulbs.pair(head); assert(h == head and p == pole)
assert(KBWStreetLightBulbs.pair(lamp) == nil)
assert(KBWStreetLightBulbs.pair(other) == nil)

local fetch = ISWorldObjectContextMenu.fetchVars
-- click on the head: the menu is moved to the pole
fetch.lightSwitch = head; handlers[1](0, nil, {}, false); assert(fetch.lightSwitch == pole)
-- click on the pole: stays
fetch.lightSwitch = pole; handlers[1](0, nil, {}, false); assert(fetch.lightSwitch == pole)
-- unrelated lamp untouched
fetch.lightSwitch = lamp; handlers[1](0, nil, {}, false); assert(fetch.lightSwitch == lamp)

-- remove from the ground (action targets the pole)
local ch = {}
local act = setmetatable({ lightswitch = pole, character = ch }, { __index = ISLightActions })
assert(act:isValidRemoveLightBulb() == true)
act:completeRemoveLightBulb()
assert(head.bulb == nil and pole.bulb == nil and ch.given == 1, "one bulb back, both emptied")
assert(syncs == 1)
-- add a yellow bulb
act = setmetatable({ lightswitch = pole, character = ch, item = { full = "Base.LightBulbYellow", r = 1 } }, { __index = ISLightActions })
assert(act:isValidAddLightBulb() == true)
act:completeAddLightBulb()
assert(head.bulb == "Base.LightBulbYellow" and pole.bulb == "Base.LightBulbYellow" and ch.consumed == 1)
assert(act:isValidAddLightBulb() == false, "full: nothing to add")
-- head burnt out alone: menu shows "no bulb" on the pole, add refills head and pole
head.bulb = nil
fetch.lightSwitch = head; handlers[1](0, nil, {}, false)
assert(pole.bulb == nil, "display follows the head")
act = setmetatable({ lightswitch = pole, character = ch, item = { full = "Base.LightBulb", r = 1 } }, { __index = ISLightActions })
act:completeAddLightBulb()
assert(head.bulb == "Base.LightBulb" and pole.bulb == "Base.LightBulb" and ch.consumed == 2)
-- pole burnt out alone: add repairs the pole without using a bulb
pole.bulb = nil
act:completeAddLightBulb()
assert(pole.bulb == "Base.LightBulb" and ch.consumed == 2)
-- an unrelated lamp goes through vanilla
act = setmetatable({ lightswitch = lamp, character = ch, item = { full = "x" } }, { __index = ISLightActions })
act:completeAddLightBulb(); act:completeRemoveLightBulb()
assert(vanillaAdd and vanillaRemove)
assert(act:isValidAddLightBulb() == false and act:isValidRemoveLightBulb() == false)
''')
# server: no client hook
L2 = LuaRuntime(unpack_returned_tuples=True)
L2.execute("next = nil")
print("OK: street light bulb mock test passed")
