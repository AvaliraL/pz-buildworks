# Mock test of KBWTest_StructureSpawner.lua (lupa, next removed): counts what S.spawn places per level and side.
# Tested against mocks only; not in game.
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lupa
import debug_test_structure as T

lua = lupa.LuaRuntime(unpack_returned_tuples=True)
lua.execute("next = nil")
lua.execute(r'''
placed = {}
squares = {}
local function newSquare(x, y, z)
    local sq = { x = x, y = y, z = z, objs = {} }
    function sq:getX() return self.x end
    function sq:getY() return self.y end
    function sq:getZ() return self.z end
    function sq:addFloor(s) local f = { sprite = s, kind = "floor", sq = self }
        function f:getProperties() return nil end
        placed[#placed + 1] = f; return f end
    function sq:getObjects() return { size = function() return 0 end, get = function() return nil end } end
    function sq:disableErosion() end
    function sq:AddSpecialObject(o) o.sq = self; placed[#placed + 1] = o end
    function sq:RecalcAllWithNeighbours() end
    function sq:EnsureSurroundNotNull() end
    function sq:getRoomID() return -1 end
    function sq:transmitRemoveItemFromSquare() end
    return sq
end
local cell = {}
function cell:getGridSquare(x, y, z)
    local k = x .. "," .. y .. "," .. z
    if squares[k] then return squares[k] end
    if z == 0 and x >= 100 and x <= 200 and y >= 100 and y <= 200 then squares[k] = newSquare(x, y, z); return squares[k] end
    return nil
end
function cell:ConnectNewSquare(sq) squares[sq.x .. "," .. sq.y .. "," .. sq.z] = sq end
function getCell() return cell end
function getWorld() return { isValidSquare = function() return true end } end
IsoGridSquare = { new = function(c, _n, x, y, z) return newSquare(x, y, z) end }
IsoFlagType = { canBeRemoved = "canBeRemoved" }
function isServer() return false end
IsoThumpable = { new = function(c, sq, sprite, north, _x)
    local o = { sprite = sprite, north = north, kind = "wall", md = {} }
    for _, m in ipairs({ "setName", "setCanPassThrough", "setIsDoorFrame", "setIsThumpable", "setIsDismantable",
        "setCanBarricade", "setBlockAllTheSquare", "setCorner", "setMaxHealth", "setHealth", "setBreakSound" }) do
        o[m] = function() end
    end
    function o:getModData() return self.md end
    return o
end }
''')
lua.execute(r'''
function getSprite(n) return { name = n } end
gens = {}
IsoLightSwitch = { new = function(c, sq, sprite, room)
    local o = { sprite = sprite.name, kind = "light", md = {} }
    function o:addLightSourceFromSprite() end
    function o:setActivated(v) self.on = v end
    return o
end }
function instanceItem(t) return { type = t } end
IsoGenerator = { updateGenerator = function(sq) end, new = function(item, c, sq)
    local g = { item = item.type, sq = sq }
    function g:getMaxFuel() return 10 end
    function g:setFuel(f) self.fuel = f end
    function g:setCondition() end
    function g:setConnected(v) self.connected = v end
    function g:setActivated(v) self.on = v end
    function g:transmitCompleteItemToClients() end
    gens[#gens + 1] = g
    return g
end }
''')
lua.execute(T.lua_shared())
ok, msg = lua.eval("KBWTestStructure.spawn")(100, 100, 0)
print(ok, msg)
placed = lua.eval("placed")
from collections import Counter
floors = Counter(); walls = Counter(); lights = []
for i in range(1, len(placed) + 1):
    o = placed[i]
    z = o.sq.z
    if o.kind == "floor":
        floors[z] += 1
    elif o.kind == "light":
        lights.append((o.sq.x - 100, o.sq.y - 100, z, o.sprite, o.on))
    else:
        walls[(z, o.sprite)] += 1
print("floors per level", dict(floors))
for z in range(3):
    print("level", z, "walls", sum(v for (zz, _s), v in walls.items() if zz == z),
          sorted((s, v) for (zz, s), v in walls.items() if zz == z))
assert ok and all(floors[z] == 38 * 38 for z in range(3))
# level 0: 4 sides x 38 squares, minus 1 (NW corner tile covers 2 edges) + 1 SE pillar = 152
assert sum(v for (z, _s), v in walls.items() if z == 0) == 152
assert sum(v for (z, _s), v in walls.items() if z == 1) == 152
assert sum(v for (z, _s), v in walls.items() if z == 2) == 24
print("lights", sorted(lights))
assert len(lights) == 12 and all(on for *_r, on in lights)
assert sorted({(x, y) for x, y, _z, _s, _o in lights}) == [(9, 9), (9, 28), (28, 9), (28, 28)]
assert sorted({z for _x, _y, z, _s, _o in lights}) == [0, 1, 2]
gens = lua.eval("gens")
gl = [gens[i] for i in range(1, len(gens) + 1)]
print("generators", [(g.item, g.sq.x - 100, g.sq.y - 100, g.sq.z, g.fuel, g.connected, g.on) for g in gl])
assert len(gl) == 4 and all(g.item == "Base.Generator_Yellow" and g.sq.z == 0 and g.fuel == 10 and g.connected and g.on
                            for g in gl)
assert sorted((g.sq.x - 100, g.sq.y - 100) for g in gl) == sorted(T.GENS)
# every light square is next to a generator, every floor square within 15 of one
assert all(min(abs(gx - x) + abs(gy - y) for gx, gy in T.GENS) == 1 for x, y in [(9, 9), (28, 9), (28, 28), (9, 28)])
assert max(min(((gx - x) ** 2 + (gy - y) ** 2) ** 0.5 for gx, gy in T.GENS) for x in range(38) for y in range(38)) < 15
# not loaded -> nothing placed
lua.execute("placed = {}")
ok2, msg2 = lua.eval("KBWTestStructure.spawn")(180, 180, 0)
print(ok2, msg2, "placed", len(lua.eval("placed")))
assert not ok2 and len(lua.eval("placed")) == 0
print("ALL PASS")
