# -*- coding: utf-8 -*-
"""TEST BUNDLE ONLY, never shipped (user, 2026-12-14): right-click "Spawn Test Structure" places a 38 x 38, three-level
building made of the debug walls / floor (debug_test_walls.py, tileset KBWTestDebug).

Layout (user): each side, from a corner inwards: corner, wall x3, door frame, wall, garage frame (3 wide), wall, tall
window frame, wide tall window frame (3 wide), wall, wide window frame (3 wide), window frame; then the same set coming
in from the other corner, so the middle of each side is two window frames side by side. 1 + 18 + 18 + 1 = 38 squares.
  * level 0 (the clicked level): those walls on all four sides + a 38 x 38 floor inside;
  * level 1: floor + solid walls all around;
  * level 2: floor + solid walls only on the middle 6 squares of each side (16-21).
The clicked square is the north-west inside corner; the building spreads east (+x) and south (+y). PZ draws walls on the
north / west edge of a square, so the south and east sides stand on the squares just outside the floor (row y0 + 38,
column x0 + 38); the NW corner is the corner tile (both walls), the SE corner gets a pillar, the NE / SW corners close
on their own (as vanilla walls). The "corner" entry of the other three corners is a solid wall.
3-wide pieces: along +x (north / south sides) and along +y (west / east sides) the order is the definitions' R, C, L
(checked by render, _struct_join_check.png), whichever corner the set comes from.

Objects are created the way Knox / vanilla create walls (IsoThumpable + the piece's flags, as file 27 sets them) and
floors (square:addFloor), with Knox modData (buildableId), so they behave like hand-built debug pieces. Squares above
the ground are created when missing (as Knox's ensureSquareExists). Nothing is placed unless every ground square is
loaded. Single player: runs locally; on a server the client asks the server (admin / build-cheat roles only).
No removal option (user): regenerate the test world.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import debug_test_walls as D

SIZE = 38
LUA_SHARED = "KBWTest_StructureSpawner.lua"
LUA_CLIENT = "KBWTest_StructureSpawnerMenu.lua"
LUA_SERVER = "KBWTest_StructureSpawnerServer.lua"

# piece key -> definition suffix (debug_test_walls ids: kbwtest.debug.wall_<suffix>)
HALF = (["corner", "wall", "wall", "wall", "doorframe", "wall", "garage3", "garage3", "garage3", "wall", "tall_window",
         "wide_tall3", "wide_tall3", "wide_tall3", "wall", "wide_window3", "wide_window3", "wide_window3", "window"])
TRIPLE = {"garage3": ("garage_r", "garage_c", "garage_l"), "wide_tall3": ("wide_tall_r", "wide_tall_c", "wide_tall_l"),
          "wide_window3": ("wide_window_r", "wide_window_c", "wide_window_l")}
MID6 = range(16, 22)
# flood lights (user, 2026-12-14): "half way to each corner on every floor", i.e. the midpoint between the centre (19, 19)
# and each inside corner (0 / 37): squares 9 and 28. Vanilla lighting_outdoor_01_48 E / 49 S / 50 W / 51 N; each lamp
# faces round the centre (NW -> S, NE -> W, SE -> N, SW -> E). Radius 24 covers the floor.
FLOOD = "lighting_outdoor_01_%d"
LIGHTS = [(9, 9, FLOOD % 49), (28, 9, FLOOD % 50), (28, 28, FLOOD % 51), (9, 28, FLOOD % 48)]
# yellow generators (user, in game 2026-12-14: one central generator doesn't reach): one on the ground floor next to
# each light, one square towards the centre along x; each covers its quarter of the building (all squares within ~14)
GENS = [(10, 9), (27, 9), (27, 28), (10, 28)]


def side_layout():
    """[piece suffix] for squares 0..37 along +x / +y of one side (level 0)."""
    raw = HALF + HALF[::-1]
    assert len(raw) == SIZE
    out, k = [], 0
    while k < SIZE:
        p = raw[k]
        if p in TRIPLE:
            assert raw[k:k + 3] == [p] * 3
            out += list(TRIPLE[p])
            k += 3
        else:
            out.append(p)
            k += 1
    return out


def pieces():
    """{suffix: (W sprite, N sprite, object flags, buildable id, name)} from the debug definitions."""
    out = {}
    for b in D.buildables():
        if not b["id"].startswith(D.ID_PREFIX + "wall_"):
            continue
        suffix = b["id"][len(D.ID_PREFIX + "wall_"):]
        faces = b["stages"][0]["geometry"]["faces"]
        sp = lambda f: faces[f]["layers"][0]["rows"][0][0]
        out[suffix] = (sp("W"), sp("N"), b["stages"][0].get("object") or {}, b["id"], b["displayName"])
    return out


def _lua_str(s):
    return '"%s"' % s.replace("\\", "\\\\").replace('"', '\\"')


def lua_shared():
    P = pieces()
    lay = side_layout()
    used = set(lay) | {"wall", "corner", "pillar"}
    rows = []
    for suf in sorted(used):
        w, n, obj, bid, name = P[suf]
        rows.append('    [%s] = { W = %s, N = %s, id = %s, name = %s, pass = %s, doorFrame = %s, thump = %s, corner = %s },' % (
            _lua_str(suf), _lua_str(w), _lua_str(n), _lua_str(bid), _lua_str(name),
            "true" if obj.get("canPassThrough") else "false", "true" if obj.get("isDoorFrame") else "false",
            "false" if obj.get("isThumpable") is False or suf == "pillar" else "true",
            "true" if obj.get("isCorner") else "false"))
    floor = D.sprite(D.FLOOR_INDEX)
    lua = r'''-- AUTO-GENERATED by pz_craft_loops/debug_test_structure.py -- TEST BUNDLE ONLY, never shipped.
-- "Spawn Test Structure": a 38 x 38, three-level building of the debug walls / floor (KBWTestDebug).
-- Kahlua-safe: no next, goto, integer division or bitwise operators.
KBWTestStructure = KBWTestStructure or {}
local S = KBWTestStructure
S.SIZE = %(size)d
S.FLOOR = %(floor)s
S.PIECES = {
%(pieces)s
}
-- level 0, squares 0..SIZE-1 of every side (along +x for north / south, +y for west / east)
S.SIDE = { %(side)s }
S.MID_FIRST, S.MID_LAST = %(mid0)d, %(mid1)d
-- flood lights (offset from the NW inside square): half way from the centre to each corner, on every level
S.LIGHTS = {
%(lights)s
}
-- yellow generators on the ground floor, one next to each light
S.GENS = {
%(gens)s
}

local function squareAt(x, y, z)
    local cell = getCell()
    local sq = cell:getGridSquare(x, y, z)
    if sq or z == 0 then return sq end
    if not getWorld():isValidSquare(x, y, z) or not cell:getGridSquare(x, y, 0) then return nil end
    sq = IsoGridSquare.new(cell, nil, x, y, z)
    cell:ConnectNewSquare(sq, false)
    sq:EnsureSurroundNotNull()
    return sq
end

local function addWall(sq, key, north)
    local p = S.PIECES[key]
    local sprite = north and p.N or p.W
    local o = IsoThumpable.new(getCell(), sq, sprite, north, nil)
    o:setName(p.name)
    o:setCanPassThrough(p.pass)
    o:setIsDoorFrame(p.doorFrame)
    o:setIsThumpable(p.thump)
    o:setIsDismantable(true)
    o:setCanBarricade(false)
    o:setBlockAllTheSquare(false)
    if p.corner then o:setCorner(true) end
    o:setMaxHealth(450)
    o:setHealth(450)
    o:setBreakSound("BreakObject")
    o:getModData().KBW = { buildableId = p.id, stageId = "built" }
    sq:AddSpecialObject(o)
    if isServer() then o:transmitCompleteItemToClients() end
end

local function addFloor(sq)
    local f = sq:addFloor(S.FLOOR)
    local objects = sq:getObjects()
    for i = objects:size() - 1, 0, -1 do
        local o = objects:get(i)
        local props = o and o ~= f and o:getProperties() or nil
        if props and props:has(IsoFlagType.canBeRemoved) then
            sq:transmitRemoveItemFromSquare(o)
        end
    end
    sq:disableErosion()
    if isServer() then
        f:transmitCompleteItemToClients()
        sendServerCommand("erosion", "disableForSquare", { x = sq:getX(), y = sq:getY(), z = sq:getZ() })
    end
end

-- vanilla flood light (lighting_outdoor_01_48-51: lightswitch, radius 24, IsMoveAble, needs power), the way
-- vanilla places a light-switch moveable (ISMoveableSpriteProps) and Knox builds one (NativeObjectFactory)
local function addLight(sq, spriteName)
    local o = IsoLightSwitch.new(getCell(), sq, getSprite(spriteName), sq:getRoomID())
    o:addLightSourceFromSprite()
    o:setActivated(true)
    sq:AddSpecialObject(o)
    if isServer() then o:transmitCompleteItemToClients() end
    sq:RecalcAllWithNeighbours(true)
end

-- yellow generator (Base.Generator_Yellow, appliances_misc_01_8), full of fuel, connected and running, as vanilla's
-- Bunker challenge spawns one (IsoGenerator.new adds itself to the square)
local function addGenerator(sq)
    local g = IsoGenerator.new(instanceItem("Base.Generator_Yellow"), getCell(), sq)
    local fuel = 100
    if g.getMaxFuel then
        local ok, m = pcall(g.getMaxFuel, g)
        if ok and tonumber(m) then fuel = tonumber(m) end
    end
    g:setFuel(fuel)
    g:setCondition(100)
    g:setConnected(true)
    g:setActivated(true)
    g:transmitCompleteItemToClients()
end

-- the piece on square i of a side at level lz (nil = nothing)
local function sideKey(i, lz)
    if lz == 0 then return S.SIDE[i + 1] end
    if lz == 1 then
        if i == 0 then return "corner" end
        return "wall"
    end
    if i >= S.MID_FIRST and i <= S.MID_LAST then return "wall" end
    return nil
end

-- Returns ok, message. x0, y0 = the north-west inside square, z0 = its level.
function S.spawn(x0, y0, z0)
    local n = S.SIZE
    for x = x0, x0 + n do
        for y = y0, y0 + n do
            if not getCell():getGridSquare(x, y, z0) then
                return false, "Test structure: area not loaded (stand nearer its middle)"
            end
        end
    end
    local touched, list, walls, floors = {}, {}, 0, 0
    local function mark(sq)
        if not touched[sq] then touched[sq] = true; list[#list + 1] = sq end
    end
    for lz = 0, 2 do
        local z = z0 + lz
        for x = x0, x0 + n - 1 do
            for y = y0, y0 + n - 1 do
                local sq = squareAt(x, y, z)
                if sq then addFloor(sq); mark(sq); floors = floors + 1 end
            end
        end
        for i = 0, n - 1 do
            local key = sideKey(i, lz)
            if key then
                local north, west = squareAt(x0 + i, y0, z), squareAt(x0, y0 + i, z)
                local south, east = squareAt(x0 + i, y0 + n, z), squareAt(x0 + n, y0 + i, z)
                if i == 0 and key == "corner" then
                    if north then addWall(north, "corner", false); mark(north); walls = walls + 1 end
                else
                    local k2 = key
                    if k2 == "corner" then k2 = "wall" end
                    if north then addWall(north, k2, true); mark(north); walls = walls + 1 end
                    if west then addWall(west, k2, false); mark(west); walls = walls + 1 end
                end
                local k3 = key
                if k3 == "corner" then k3 = "wall" end
                if south then addWall(south, k3, true); mark(south); walls = walls + 1 end
                if east then addWall(east, k3, false); mark(east); walls = walls + 1 end
            end
        end
        if lz < 2 then
            local se = squareAt(x0 + n, y0 + n, z)
            if se then addWall(se, "pillar", false); mark(se); walls = walls + 1 end
        end
    end
    for i = 1, #list do list[i]:RecalcAllWithNeighbours(true) end
    -- flood lights half way from the centre to each corner, on every level; then the generator in the centre
    local lights = {}
    for lz = 0, 2 do
        for i = 1, #S.LIGHTS do
            local L = S.LIGHTS[i]
            local sq = squareAt(x0 + L.dx, y0 + L.dy, z0 + lz)
            if sq then
                local ok, err = pcall(addLight, sq, L.sprite)
                if ok then lights[#lights + 1] = sq else print("[KBWTestStructure] light failed: " .. tostring(err)) end
            end
        end
    end
    local gens = 0
    for i = 1, #S.GENS do
        local G = S.GENS[i]
        local genOk, genErr = pcall(addGenerator, squareAt(x0 + G.dx, y0 + G.dy, z0))
        if genOk then gens = gens + 1 else print("[KBWTestStructure] generator failed: " .. tostring(genErr)) end
    end
    for i = 1, #lights do
        if IsoGenerator and IsoGenerator.updateGenerator then pcall(IsoGenerator.updateGenerator, lights[i]) end
    end
    return true, string.format("Test structure: %%d floors, %%d wall pieces, %%d flood lights, %%d of %%d generators at %%d,%%d,%%d",
        floors, walls, #lights, gens, #S.GENS, x0, y0, z0)
end

function S.say(player, text)
    print("[KBWTestStructure] " .. tostring(text))
    if player and HaloTextHelper and HaloTextHelper.addText then
        pcall(HaloTextHelper.addText, player, text)
    end
end
''' % {"size": SIZE, "floor": _lua_str(floor), "pieces": "\n".join(rows),
       "side": ", ".join(_lua_str(k) for k in lay), "mid0": MID6[0], "mid1": MID6[-1],
       "lights": "\n".join("    { dx = %d, dy = %d, sprite = %s }," % (dx, dy, _lua_str(s)) for dx, dy, s in LIGHTS),
       "gens": "\n".join("    { dx = %d, dy = %d }," % g for g in GENS)}
    return lua


LUA_CLIENT_SRC = r'''-- AUTO-GENERATED by pz_craft_loops/debug_test_structure.py -- TEST BUNDLE ONLY, never shipped.
-- Right-click a floor square: "Spawn Test Structure (38 x 38)". The clicked square is the north-west inside corner.
local function onSpawn(playerNum, x, y, z)
    local player = getSpecificPlayer(playerNum)
    if isClient() then
        sendClientCommand(player, "KBWTestStructure", "spawn", { x = x, y = y, z = z })
        return
    end
    local ok, ok2, msg = pcall(KBWTestStructure.spawn, x, y, z)
    if not ok then msg = "Test structure failed: " .. tostring(ok2) end
    KBWTestStructure.say(player, msg)
end

local function onFill(playerNum, context, worldobjects, test)
    if test or not KBWTestStructure or not worldobjects or not worldobjects[1] then return end
    local sq = worldobjects[1]:getSquare()
    if not sq then return end
    context:addOption("Spawn Test Structure (38 x 38)", playerNum, onSpawn, sq:getX(), sq:getY(), sq:getZ())
end

Events.OnFillWorldObjectContextMenu.Add(onFill)
'''

LUA_SERVER_SRC = r'''-- AUTO-GENERATED by pz_craft_loops/debug_test_structure.py -- TEST BUNDLE ONLY, never shipped.
-- Server side of "Spawn Test Structure": admin / build-cheat roles only.
local function onCommand(module, command, player, args)
    if module ~= "KBWTestStructure" or command ~= "spawn" or type(args) ~= "table" then return end
    local role = player and player.getRole and player:getRole() or nil
    if not (role and role:hasCapability(Capability.UseBuildCheat)) then
        print("[KBWTestStructure] refused for " .. tostring(player and player:getUsername()))
        return
    end
    local x, y, z = tonumber(args.x), tonumber(args.y), tonumber(args.z)
    if not x or not y or not z then return end
    local ok, ok2, msg = pcall(KBWTestStructure.spawn, x, y, z)
    if not ok then msg = "Test structure failed: " .. tostring(ok2) end
    print("[KBWTestStructure] " .. tostring(msg))
end

Events.OnClientCommand.Add(onCommand)
'''


def write_lua(media_dir):
    lua_dir = os.path.join(media_dir, "lua")
    out = []
    for sub, name, src in (("shared", LUA_SHARED, lua_shared()), ("client", LUA_CLIENT, LUA_CLIENT_SRC),
                           ("server", LUA_SERVER, LUA_SERVER_SRC)):
        body = src.replace("~=", "")
        import re
        for bad in (r"\bnext\(", r"\bgoto\s", "//", "<<", ">>", " & ", " \\| ", r"(?<![\w.])debug\."):
            if re.search(bad, body):
                raise RuntimeError("Kahlua-unsafe construct in %s: %r" % (name, bad))
        p = os.path.join(lua_dir, sub, name)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        open(p, "w", encoding="utf-8", newline="\n").write(src)
        out.append(p)
    return out


def preview(path):
    """Ground-level render of the wall layout (the north and west sides, the NW corner) on the iso grid."""
    from PIL import Image
    tl, _s = D.tiles()
    art = {D.sprite(j): im for j, im, _p in tl}
    P = pieces()
    lay = side_layout()
    n = 20                                  # first 20 squares of the north and west sides
    W, H = (2 * n + 2) * 64, (2 * n + 6) * 32 + 256
    im = Image.new("RGBA", (W, H), (40, 40, 40, 255))
    ox, oy = (n + 1) * 64, 0
    draw = []
    for x in range(n):
        for y in range(n):
            draw.append((x + y, 0, x, y, art[D.sprite(D.FLOOR_INDEX)]))
    for i in range(n):
        key = lay[i]
        if i == 0:
            draw.append((0, 1, 0, 0, art[P["corner"][0]]))
            continue
        draw.append((i, 1, i, 0, art[P[key][1]]))     # north side (N walls)
        draw.append((i, 1, 0, i, art[P[key][0]]))     # west side (W walls)
    for _d, _l, x, y, a in sorted(draw, key=lambda t: (t[1], t[0])):
        im.alpha_composite(a, (ox + (x - y) * 64 - 64, oy + (x + y) * 32))
    im.save(path)
    return path


if __name__ == "__main__":
    print(side_layout())
    print(preview(os.path.join(os.path.dirname(os.path.abspath(__file__)), "_struct_preview.png")))
