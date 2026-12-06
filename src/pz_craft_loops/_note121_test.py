"""Mock tests for note 121 (lupa; `next` removed): two-storey street / traffic lights.
Real sprite indexes (19 = Double Street Light N head, 22 = Traffic Light 2 W head) and the sprite-grid case.
Mocks only: proves the logic and the generated data, not that the game behaves this way."""
import json
import os
import sys
import lupa

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import container_caps as cc
import tikitown_lighting as tl
import kbw_tilepatch as k

PFX = tl.LIGHT_TILESET + "_"
num = lambda s: int(s[len(PFX):])

# ---- 1. the definitions: every face = pole copy (z) + head copy (z+1), partners as POLE_HEADS says ----
pieces = {b["id"]: b for b in tl.build() if b["id"].split("light_")[1] in
          ("street_single", "street_double", "traffic_1", "traffic_2")}
assert len(pieces) == 4
pairs = {}                      # head index -> pole index (as built)
for bid, b in pieces.items():
    st = b["stages"][0]
    assert st["nativeObject"] == {"type": "lightSwitch"}, "no poleSprite: the pole is a switch with its own grid sprite"
    for face, g in st["geometry"]["faces"].items():
        assert len(g["layers"]) == 2
        pole = g["layers"][0]["rows"][0][0]
        head = g["layers"][1]["rows"][0][0]
        assert tl.POLE_BASE <= num(pole) <= tl.POLE_BASE + len(tl.POLE_HEADS) - 1, (bid, face, pole)
        assert pole == tl.pole_sprite(num(head)), (bid, face, pole, head)
        pairs[num(head)] = num(pole)
assert pairs[19] == 53 and pairs[22] == 58, pairs     # the two sprites in the user's console
assert len(pairs) == 14 and len(set(pairs.values())) == 14
print("OK definitions: head -> pole", sorted(pairs.items()))

# the file the builders read is not stale (this is what failed in game: poles 16 / 17 + poleSprite)
disk = json.load(open(tl.OUT, encoding="utf-8"))
assert disk["buildables"] == json.loads(json.dumps(tl.build())), "52_tikitown_lighting.json is stale: run tikitown_lighting.py"
assert "poleSprite" not in json.dumps(disk)
print("OK 52_tikitown_lighting.json matches the generator")

# ---- 2. tile props: head + pole form ONE 2-level sprite grid ----------------------------------------
_v, ts, _o = k._parse(open(k._TIKITOWN_TILES, "rb").read())
tiles = {c: {a.decode(): b.decode() for a, b in p} for _s, c, p, _o2, _oc in tl.copy_tiles(ts, lambda s: True)}
groups = {}
for head, pole in pairs.items():
    hp, pp = tiles["%s%d" % (PFX, head)], tiles["%s%d" % (PFX, pole)]
    for p in (hp, pp):
        assert p["SpriteGridPos"] == "0,0" and "lightswitch" in p and "IsMoveAble" in p
    assert hp["SpriteGridLevel"] == "1" and pp["SpriteGridLevel"] == "0"
    key = (hp["GroupName"], hp["CustomName"])
    assert key == (pp["GroupName"], pp["CustomName"]), (head, pole)
    assert key not in groups, "group key must be unique per head / pole pair: %r" % (key,)
    groups[key] = (head, pole)
print("OK sprite grids: %d groups of 2 sprites (levels 0 / 1)" % len(groups))


# ---- 3. vanilla's multi-tile removal, emulated (IsoObjectUtils.getSpriteGridMultiTileObjects) ----
def grid_remove(world, square, sprite):
    """world: {(x,y,z): [sprites]}; sprite grid = tiles of the same group. True if every part is found
    at the square its grid position says (z-aware, exact sprite), as the bytecode does."""
    g = [(h, p) for (h, p) in groups.values() if sprite in (num(PFX + str(h)), num(PFX + str(p)))]
    if not g:
        return False
    h, p = g[0]
    x, y, z = square
    level = 1 if sprite == h else 0
    for lv, spr in ((0, p), (1, h)):
        if PFX + str(spr) not in world.get((x, y, z + lv - level), []):
            return False            # "Failed to find all parts of a multi-tile object!"
    return True


for head, pole in pairs.items():
    world = {(5, 5, 0): [PFX + str(pole)], (5, 5, 1): [PFX + str(head)]}
    assert grid_remove(world, (5, 5, 1), head) and grid_remove(world, (5, 5, 0), pole), (head, pole)
# the stale build: shared pole copy 16 under every head (what the old file 52 built)
for head in (19, 22):
    world = {(5, 5, 0): [PFX + "16"], (5, 5, 1): [PFX + str(head)]}
    assert not grid_remove(world, (5, 5, 1), head), "stale pole 16: the engine cannot find the grid partner"
print("OK vanilla grid check: current builds complete, the stale pole 16 build fails (the console warning)")

# ---- 4. the bulb Lua on the real indexes (and on the stale build) ---------------------------------
L = lupa.LuaRuntime(unpack_returned_tuples=True)
L.execute("next = nil")
L.execute(r'''
log = {}
function print(s) log[#log + 1] = tostring(s) end
handlers = {}
Events = { OnPreFillWorldObjectContextMenu = { Add = function(fn) handlers[#handlers + 1] = fn end } }
function isServer() return false end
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
function newObj(sq, spriteName, switch)
  local o = { cls = switch and "IsoLightSwitch" or "IsoObject", sq = sq, sprite = spriteName, bulb = "Base.LightBulb", r = 1, g = 1, b = 1 }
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
  function o:syncCustomizedSettings(c) end
  function o:removeLightBulb(ch) if self.bulb then ch.given = (ch.given or 0) + 1; self.bulb = nil end end
  function o:addLightBulb(ch, item) if self.bulb == nil then self.bulb = item.full end end
  sq.objs[#sq.objs + 1] = o
  return o
end
ISLightActions = {}
function ISLightActions:isValidAddLightBulb() return false end
function ISLightActions:completeAddLightBulb() end
function ISLightActions:isValidRemoveLightBulb() return false end
function ISLightActions:completeRemoveLightBulb() vanillaRemove = true end
ISWorldObjectContextMenu = { fetchVars = {} }
''')
L.execute(tl.render_bulb_lua())
for head, pole in sorted(pairs.items()):
    L.execute(r'''
    cells = {}
    local hs = newSquare(7, 7, 1); local ps = newSquare(7, 7, 0)
    local head = newObj(hs, "%(P)s%(h)d", true)
    local pole = newObj(ps, "%(P)s%(p)d", true)
    local h, p = KBWStreetLightBulbs.pair(head); assert(h == head and p == pole, "head %(h)d")
    h, p = KBWStreetLightBulbs.pair(pole); assert(h == head and p == pole, "pole %(p)d")
    -- lit art names also resolve
    head.sprite = "%(P)s" .. "on_%(h)d"
    h, p = KBWStreetLightBulbs.pair(pole); assert(h == head and p == pole, "lit head %(h)d")
    head.sprite = "%(P)s%(h)d"
    -- right-click on the head: menu moves to the pole; Remove takes the bulb out of both
    local fetch = ISWorldObjectContextMenu.fetchVars
    fetch.lightSwitch = head; handlers[#handlers](0, nil, {}, false); assert(fetch.lightSwitch == pole)
    local ch = {}
    local act = setmetatable({ lightswitch = fetch.lightSwitch, character = ch }, { __index = ISLightActions })
    assert(act:isValidRemoveLightBulb() == true)
    act:completeRemoveLightBulb()
    assert(head.bulb == nil and pole.bulb == nil and ch.given == 1)
    ''' % {"P": PFX, "h": head, "p": pole})
print("OK bulb pair lookup on all 14 real head / pole indexes (incl. 19 -> 53 and 22 -> 58)")

# the stale build: head 22 over the old plain pole 16 -> no pair, and the log now says what is below
L.execute("log = {}")
L.execute(r'''
cells = {}
local hs = newSquare(9, 9, 1); local ps = newSquare(9, 9, 0)
local head = newObj(hs, "KBWTikiTownLights_22", true)
newObj(ps, "KBWTikiTownLights_16", false)
assert(KBWStreetLightBulbs.pair(head) == nil)
ISWorldObjectContextMenu.fetchVars.lightSwitch = head
handlers[#handlers](0, nil, {}, false)
assert(#log == 1 and string.find(log[1], "no head / pole pair found for KBWTikiTownLights_22", 1, true))
assert(string.find(log[1], "KBWTikiTownLights_16", 1, true), log[1])
''')
print("OK stale build reports the sprite below the head")

# ---- 5. sledgehammer: whole light, also when the engine refuses the clicked tile ---------------------
lua = lupa.LuaRuntime(unpack_returned_tuples=True)
lua.execute("next = nil")
lua.execute(r'''
Events = { OnGameStart = { Add = function() end } }
function copyTable(t) return t end
CLIENT = false
function isClient() return CLIENT end
function sledgeDestroy(o) sledged = (sledged or 0) + 1 end
local squares = {}
function newObj(id, idx, count, refused)
    local o = { md = { KBW = { groupId = id, partIndex = idx, partCount = count } }, removed = false, refused = refused }
    function o:hasModData() return true end
    function o:getModData() return self.md end
    function o:getSquare() return self.sq end
    function o:getObjectIndex() return self.removed and -1 or 0 end
    function o:dumpContentsInSquare() end
    return o
end
function newSq(x, y, z, obj)
    local s = { x = x, y = y, z = z, objs = { obj } }
    function s:getX() return self.x end
    function s:getY() return self.y end
    function s:getZ() return self.z end
    function s:getObjects() local l = self.objs; return { size = function() return #l end, get = function(_, i) return l[i + 1] end } end
    -- vanilla IsoObjectUtils.safelyRemoveTileObjectFromSquare: a tile whose sprite grid is incomplete is NOT removed
    function s:transmitRemoveItemFromSquare(o) if not o.refused then o.removed = true end end
    function s:RemoveTileObject(o) o.removed = true; direct = (direct or 0) + 1 end
    obj.sq = s
    squares[x .. "," .. y .. "," .. z] = s
    return s
end
function getCell() return { getGridSquare = function(_, x, y, z) return squares[x .. "," .. y .. "," .. z] end } end
ISDestroyStuffAction = {}
function ISDestroyStuffAction.complete(self) self.item.sq:transmitRemoveItemFromSquare(self.item); return true end
ISMoveableSpriteProps = { canPickUpMoveable = function() end, pickUpMoveable = function() end,
  pickUpMoveableInternal = function() end, placeMoveable = function() end, findInInventory = function() end }
''')
lua.execute(cc._MULTIPART_LUA)
lua.execute(r'''
local gid = "worldessentials.tikitown.light_traffic_2:5:5:0:1"
-- (a) complete build: the engine removes the clicked tile, MultiPart the other one (no direct removal)
pole = newObj(gid, 1, 2, false); head = newObj(gid, 2, 2, false)
newSq(5, 5, 0, pole); newSq(5, 5, 1, head)
ISDestroyStuffAction.complete({ item = head })
assert(head.removed and pole.removed and direct == nil)
-- (b) the legacy build: the engine refuses the HEAD (grid partner missing). Both tiles must go anyway
gid = "worldessentials.tikitown.light_traffic_2:6:6:0:2"
pole = newObj(gid, 1, 2, false); head = newObj(gid, 2, 2, true)
newSq(6, 6, 0, pole); newSq(6, 6, 1, head)
ISDestroyStuffAction.complete({ item = head })
assert(pole.removed, "the pole goes (the in-game 'bottom half')")
assert(head.removed, "and now the head too")
-- (c) clicking the pole of the legacy build: head refused by the engine, removed directly
gid = "worldessentials.tikitown.light_traffic_2:7:7:0:3"
pole = newObj(gid, 1, 2, false); head = newObj(gid, 2, 2, true)
newSq(7, 7, 0, pole); newSq(7, 7, 1, head)
ISDestroyStuffAction.complete({ item = pole })
assert(pole.removed and head.removed)
-- (d) client: no direct removal of the clicked tile (the server runs this again); the rest via sledgeDestroy
CLIENT = true; direct = nil; sledged = nil
gid = "worldessentials.tikitown.light_traffic_2:8:8:0:4"
pole = newObj(gid, 1, 2, false); head = newObj(gid, 2, 2, false)
newSq(8, 8, 0, pole); newSq(8, 8, 1, head)
ISDestroyStuffAction.complete({ item = pole })
assert(sledged == 1 and direct == nil)
''')
print("OK sledgehammer takes the whole light, also when the engine refuses the clicked tile")
