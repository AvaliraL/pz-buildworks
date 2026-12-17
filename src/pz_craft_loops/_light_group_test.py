# Mock test of KBWCommunity_LightGroup.lua (lupa; next / goto-era globals removed so Kahlua-missing calls fail). Cases: the 16-tile Pole Position
# over 2 storeys switches as one; a second build with another groupId on the same squares is untouched; a single-part light is untouched; a build id
# that is not ours is untouched; switching off works too; the wrapped ISToggleLightAction.complete still runs the original. Tested against mocks only.
import sys
import lupa
import light_group

L = lupa.LuaRuntime(unpack_returned_tuples=True)
L.execute("next = nil")
L.execute(r'''
local squares = {}
local function key(x, y, z) return x .. "," .. y .. "," .. z end
local function newObj(sq, kbw, on)
  local o = { _sq = sq, _md = { KBW = kbw }, _on = on, _cls = "IsoLightSwitch", toggles = 0 }
  function o:getModData() return self._md end
  function o:getSquare() return self._sq end
  function o:getSprite() local n = self._spr; return n and { getName = function() return n end } or nil end
  function o:isActivated() return self._on end
  o._mod = true
  function o:getCanBeModified() return self._mod end
  function o:setCanBeModified(v) self._mod = v end
  -- as the engine's setActive: outside a map room a light that cannot be modified does not switch
  function o:toggle()
    if self._sq._room == nil and not self._mod then return self._on end
    self._on = not self._on; self.toggles = self.toggles + 1
  end
  return o
end
function makeSq(x, y, z)
  local s = { _x = x, _y = y, _z = z, _objs = {} }
  function s:getX() return self._x end
  function s:getY() return self._y end
  function s:getZ() return self._z end
  function s:getRoom() return self._room end
  function s:getObjects()
    local list = self._objs
    return { size = function() return #list end, get = function(_, i) return list[i + 1] end }
  end
  squares[key(x, y, z)] = s
  return s
end
function getCell() return { getGridSquare = function(_, x, y, z) return squares[key(x, y, z)] end } end
function instanceof(o, cls) return type(o) == "table" and o._cls == cls end
function add(x, y, z, kbw, on)
  local s = squares[key(x, y, z)] or makeSq(x, y, z)
  local o = newObj(s, kbw, on)
  s._objs[#s._objs + 1] = o
  return o
end
ISToggleLightAction = { complete = function(self) self.object._origRan = true; self.object:toggle(); return true end }
package = package or {}; package.loaded = package.loaded or {}
package.loaded["TimedActions/ISToggleLightAction"] = ISToggleLightAction
pole, other, single, foreign = {}, {}, nil, {}
for i = 0, 7 do
  pole[#pole + 1] = add(100 + i, 50, 0, { buildableId = "community.vanilla.neon_sign_pole_position", groupId = "pp:1", partCount = 16 }, false)
  pole[#pole + 1] = add(100 + i, 50, 1, { buildableId = "community.vanilla.neon_sign_pole_position", groupId = "pp:1", partCount = 16 }, false)
end
for i = 0, 1 do
  other[#other + 1] = add(100 + i, 50, 0, { buildableId = "community.vanilla.neon_sign_show_girls_pink", groupId = "sg:2", partCount = 2 }, false)
end
single = add(103, 51, 0, { buildableId = "community.vanilla.neon_cap_red_low", groupId = "cap:3", partCount = 1 }, false)
for i = 0, 1 do
  foreign[#foreign + 1] = add(103 + i, 52, 0, { buildableId = "kbw.vanillaexpanded.tiles.x", groupId = "f:4", partCount = 2 }, false)
end
''')
L.execute(light_group.lua())
res = L.execute(r'''
local out = {}
local function all(list, v) for i = 1, #list do if list[i]._on ~= v then return false end end return true end
local function toggles(list) local n = 0 for i = 1, #list do n = n + list[i].toggles end return n end
-- switch one tile of the upper storey on via the action (the original complete toggles it)
local a = pole[6]
local r = ISToggleLightAction.complete({ object = a })
out[#out + 1] = (r == true and a._origRan == true) and "ok original action ran" or "FAIL original action"
out[#out + 1] = all(pole, true) and "ok all 16 Pole Position tiles on (both storeys)" or "FAIL pole not all on"
out[#out + 1] = (toggles(pole) == 16) and "ok the switched tile + 15 others toggled once each" or ("FAIL toggles " .. toggles(pole))
out[#out + 1] = (all(other, false) and single._on == false and all(foreign, false)) and "ok other builds untouched" or "FAIL touched others"
-- switch off from a lower tile
local b = pole[1]
ISToggleLightAction.complete({ object = b })
out[#out + 1] = all(pole, false) and "ok all off again" or "FAIL off"
-- the 2-tile show sign
ISToggleLightAction.complete({ object = other[1] })
out[#out + 1] = (all(other, true) and all(pole, false)) and "ok 2-tile sign switches as one, pole untouched" or "FAIL show sign"
-- single part / foreign id
ISToggleLightAction.complete({ object = single })
ISToggleLightAction.complete({ object = foreign[1] })
out[#out + 1] = (single._on == true and foreign[1]._on == true and foreign[2]._on == false) and "ok single on, not-ours build not linked" or "FAIL single / foreign"
out[#out + 1] = (ISToggleLightAction.__kbwCommunityLightGroup == true) and "ok wrapped once" or "FAIL guard"
return table.concat(out, "\n")
''')
print(res)
sys.exit(1 if "FAIL" in res else 0)
