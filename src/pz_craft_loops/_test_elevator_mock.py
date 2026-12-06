"""Mock test of the generated elevator Lua (simonmd_elevators.py). TESTED AGAINST MOCKS ONLY, not in game.
Loads the generated files from the Raven Creek work submod into lupa with `next` removed (Kahlua has none),
runs pair / stop / power / landing / link / ride / menu scenarios against Lua mocks of the PZ API."""
import os
import re
import sys
from lupa import LuaRuntime

BASE = (r"c:\Users\josep\Kiro\zomboid\WE_submods\work\World Essentials - Raven Creek Buildworks\42\media\lua")
FILES = ["shared/KBWRavenCreek_Elevator.lua", "shared/KBWRavenCreek_ElevatorLink.lua",
         "shared/TimedActions/KBWRavenCreekElevatorAction.lua", "client/KBWRavenCreek_ElevatorMenu.lua",
         "client/KBWRavenCreek_ElevatorClient.lua"]

# 1. banned Kahlua constructs (code only: comments and strings stripped)
bad = []
for rel in FILES:
    src = open(os.path.join(BASE, *rel.split("/")), encoding="utf-8").read()
    code = re.sub(r"--[^\n]*", "", src)
    code = re.sub(r'"[^"\n]*"', '""', code)
    for pat, label in ((r"\bnext\s*\(", "next("), (r"\bgoto\b", "goto"), (r"::\w+::", "label"),
                       (r"(?<![/\-])//(?!/)", "//"), (r"<<|>>", "shift"), (r"(?<![&])&(?![&])", "&"),
                       (r"(?<![|])\|(?![|])", "|"), (r"~(?!=)", "~"), (r"\bload\s*\(", "load("),
                       (r"\bdebug\.", "debug.")):
        if re.search(pat, code):
            bad.append((rel, label))
print("banned constructs:", bad or "none")
assert not bad

MOCK = r'''
next = nil
local squares = {}
local handlers = {}
local sent = {}
local function key(x, y, z) return x .. "," .. y .. "," .. z end

local function newList(self) return { size = function(l) return #l.items end, get = function(l, i) return l.items[i + 1] end, items = self } end

function newSquare(x, y, z, o)
    o = o or {}
    local s = { x = x, y = y, z = z, objs = {}, power = o.power, outside = o.outside, solid = o.solid, floor = o.floor ~= false, free = o.free ~= false }
    function s:getX() return self.x end
    function s:getY() return self.y end
    function s:getZ() return self.z end
    function s:getObjects() return newList(self.objs) end
    function s:haveElectricity() return self.power == true end
    function s:isOutside() return self.outside == true end
    function s:isSolid() return self.solid == true end
    function s:isSolidTrans() return false end
    function s:TreatAsSolidFloor() return self.floor end
    function s:isFree(c) return self.free end
    function s:RemoveTileObject(o2)
        for i, v in ipairs(self.objs) do if v == o2 then table.remove(self.objs, i); o2.removed = true; return end end
    end
    function s:transmitRemoveItemFromSquare(o2)
        if handlers.removed then handlers.removed(o2) end
        self:RemoveTileObject(o2)
    end
    squares[key(x, y, z)] = s
    return s
end

getCell = function() return { getGridSquare = function(c, x, y, z) return squares[key(x, y, z)] end } end
getSprite = function(name) return { name = name, getName = function(self) return self.name end } end
instanceof = function(o, cls) return type(o) == "table" and o.class == cls end
IsoDirections = { N = "N", S = "S", W = "W", E = "E" }
getWorld = function() return { isHydroPowerOn = function(w) return false end } end
getTextOrNull = function() return nil end
Events = setmetatable({}, { __index = function(t, name)
    local ev = { Add = function(f) handlers[name] = f end }
    rawset(t, name, ev); return ev end })
require = function() end
function sendServerCommand(p, m, c, a) sent[#sent + 1] = { p = p, m = m, c = c, a = a } end
isClient = function() return false end
isServer = function() return false end
ISBaseTimedAction = {
    derive = function(self, n) local t = {}; t.__index = t; setmetatable(t, { __index = self }); return t end,
    new = function(self, ch) return setmetatable({ character = ch }, { __index = self }) end,
    stop = function() end, perform = function() end,
}

function addDoor(x, y, z, idx)
    local sq = squares[key(x, y, z)] or newSquare(x, y, z)
    local d = { class = "IsoThumpable", sq = sq, idx = idx, sprite = getSprite("KBWRavenCreekElevator_" .. idx) }
    function d:getSprite() return self.sprite end
    function d:getSquare() return self.sq end
    function d:getObjectIndex() if self.removed then return -1 end return 0 end
    function d:setOpenSprite(s) self.openSprite = s end
    sq.objs[#sq.objs + 1] = d
    return d
end
function newPlayer(x, y, z)
    local p = { x = x, y = y, z = z, dead = false }
    function p:getX() return self.x end
    function p:getY() return self.y end
    function p:getZ() return self.z end
    function p:isDead() return self.dead end
    function p:getVehicle() return nil end
    function p:teleportTo(x2, y2, z2) self.tx, self.ty, self.tz = x2, y2, z2 end
    function p:setX(v) self.x = v end
    function p:setY(v) self.y = v end
    function p:setZ(v) self.z = v end
    function p:setLastX(v) self.lx = v end
    function p:setLastY(v) self.ly = v end
    function p:setLastZ(v) self.lz = v end
    function p:ensureOnTile() self.ensured = true end
    function p:faceDirection(d) self.dir = d end
    function p:faceThisObject() end
    function p:isTimedActionInstant() return false end
    return p
end
function reset() squares = {}; handlers = {}; sent = {} end
function getHandler(n) return handlers[n] end
function getSent() return sent end
function squareAt(x, y, z) return squares[key(x, y, z)] end
'''

lua = LuaRuntime(unpack_returned_tuples=True)
lua.execute(MOCK)
for rel in FILES:
    lua.execute(open(os.path.join(BASE, *rel.split("/")), encoding="utf-8").read())

TESTS = r'''
local E = KBWRavenCreekElevator
local fails = 0
local function check(cond, msg) if not cond then fails = fails + 1; print("FAIL: " .. msg) else print("ok:   " .. msg) end end

-- N-wall elevator: west half idx1 at (10,10), east half idx5 at (11,10); levels 0, 1 and -1
reset()
local function buildN(z, power)
    local a = addDoor(10, 10, z, 1); local b = addDoor(11, 10, z, 5)
    squareAt(10, 10, z).power = power; squareAt(11, 10, z).power = power
    return a, b
end
local a0, b0 = buildN(0, true); local a1, b1 = buildN(1, true); local am, bm = buildN(-1, true)
newSquare(10, 9, 0); newSquare(10, 9, 1); newSquare(10, 9, -1)   -- north side landing squares
check(E.partner(a0) == b0 and E.partner(b0) == a0, "N pair: halves find each other")
local st = E.stops(a0)
check(#st == 2 and st[1].z == 1 and st[2].z == -1, "stops from ground: 1 then -1 (highest first)")
local st1 = E.stops(b1)
check(#st1 == 2, "stops work from the east half too")
local p = newPlayer(10.5, 11.5, 0)     -- south side of the N door
check(E.sideOf(a0, p) == "S", "player south of a north-wall door is on the S side")
check(E.refusal(p, a0, 1) == nil, "ride 0 -> 1 allowed with power at both ends")
squareAt(10, 10, 1).power = false; squareAt(11, 10, 1).power = false
check(E.refusal(p, a0, 1) == "nopower_there", "no power at the destination is refused")
squareAt(10, 10, 0).power = false; squareAt(11, 10, 0).power = false
check(E.refusal(p, a0, -1) == "nopower_here", "no power here is refused")
squareAt(11, 10, 0).power = true
check(E.refusal(p, a0, -1) == nil, "power on either half of the pair counts")
check(E.refusal(p, a0, 5) == "nostop", "no elevator at level 5")
squareAt(10, 10, -1).free = false     -- landing = the door's own square on the S side
check(E.refusal(p, a0, -1) == "blocked", "occupied landing square is refused")
squareAt(10, 10, -1).free = true
p.z = 1.0
check(E.refusal(p, a0, -1) == "player", "player on another level is refused")
p.z = 0

-- open sprite per half (OnCreate)
reset()
local c1 = addDoor(5, 5, 0, 1); local c5 = addDoor(6, 5, 0, 5)
E.OnCreate({ thumpable = c1 }); E.OnCreate({ thumpable = c5 })
check(c1.openSprite and c1.openSprite.name == "KBWRavenCreekElevator_3", "west half N (49 -> 51): open sprite idx 3")
check(c5.openSprite and c5.openSprite.name == "KBWRavenCreekElevator_7", "east half N (57 -> 59): open sprite idx 7")
local w0 = addDoor(7, 7, 0, 0); local w4 = addDoor(7, 6, 0, 4)
E.OnCreate({ thumpable = w0 }); E.OnCreate({ thumpable = w4 })
check(w0.openSprite.name == "KBWRavenCreekElevator_2", "south half W (48 -> 50): open sprite idx 2")
check(w4.openSprite.name == "KBWRavenCreekElevator_6", "north half W (56 -> 58): open sprite idx 6")
check(E.partner(w0) == w4 and E.partner(w4) == w0, "W pair: halves find each other (south idx0 / north idx4)")
local open = addDoor(9, 9, 0, 3)     -- an open N half still counts as an elevator door
check(E.info(open) ~= nil and E.info(open).open == true, "open sprite recognised as an elevator door")
check(E.info({ class = "IsoThumpable", getSprite = function() return getSprite("other_1") end }) == nil, "other sprite is not ours")
print(fails == 0 and "ALL MOCK CHECKS PASSED" or ("FAILURES: " .. fails))
return fails
'''
fails = lua.execute(TESTS)

LINK = r'''
local E = KBWRavenCreekElevator
local fails = 0
local function check(cond, msg) if not cond then fails = fails + 1; print("FAIL: " .. msg) else print("ok:   " .. msg) end end
-- the engine fires OnObjectAboutToBeRemoved inside RemoveTileObject; emulate that for the mock squares
local handler = getHandler("OnObjectAboutToBeRemoved")
check(handler ~= nil, "link hook registered (second pass)")
local a = addDoor(20, 20, 0, 1); local b = addDoor(21, 20, 0, 5)
local sqa, sqb = a.sq, b.sq
local origRemove = sqa.RemoveTileObject
local function engineRemove(sq, o) handler(o); origRemove(sq, o) end
sqa.RemoveTileObject = engineRemove; sqb.RemoveTileObject = engineRemove
sqa.transmitRemoveItemFromSquare = function(sq, o) end; sqb.transmitRemoveItemFromSquare = function(sq, o) end
sqa:RemoveTileObject(a)
check(a.removed == true and b.removed == true, "removing the west half also removes the east half")
check(#sqa.objs == 0 and #sqb.objs == 0, "both squares are empty afterwards")
-- partner on an unloaded square: nothing happens, no error
local c = addDoor(30, 30, 0, 1)
c.sq.RemoveTileObject = engineRemove; c.sq.transmitRemoveItemFromSquare = function() end
local ok = pcall(function() c.sq:RemoveTileObject(c) end)
check(ok and c.removed == true, "lone half with no partner removes cleanly")
-- the ride in single player: complete() moves the player
local d0a = addDoor(40, 40, 0, 1); local d0b = addDoor(41, 40, 0, 5)
local d2a = addDoor(40, 40, 2, 1); local d2b = addDoor(41, 40, 2, 5)
for _, d in ipairs({ d0a, d0b, d2a, d2b }) do d.sq.power = true end
newSquare(40, 39, 2)
local pl = newPlayer(40.5, 41.5, 0)
local act = KBWRavenCreekElevatorAction:new(pl, d0a, 2)
check(act:isValid() == true, "action valid with power and a stop on level 2")
check(act:complete() == true, "complete() succeeds in single player")
check(pl.z == 2 and pl.lz == 2 and pl.x == 40.5 and pl.y == 40.5 and pl.dir == "S", "player lands on the door's own square (same x/y) on level 2, facing S")
check(act:complete() == false, "complete() is one-shot")
-- server path sends the arrive command instead
isServer = function() return true end
local pl2 = newPlayer(40.5, 41.5, 0)
local act2 = KBWRavenCreekElevatorAction:new(pl2, d0a, 2)
check(act2:complete() == true and #getSent() == 1 and getSent()[1].c == "arrive" and getSent()[1].a.z == 2, "server sends an arrive command")
check(pl2.z == 0, "server does not move the player itself")
isServer = function() return false end
-- power cut between menu and arrival: complete() refuses
local pl3 = newPlayer(40.5, 41.5, 0)
local act3 = KBWRavenCreekElevatorAction:new(pl3, d0a, 2)
d0a.sq.power = false; d0b.sq.power = false
check(act3:complete() == false and pl3.z == 0, "power cut before arrival: no move")
print(fails == 0 and "LINK/RIDE CHECKS PASSED" or ("FAILURES: " .. fails))
return fails
'''
# second pass needs the link handler: reload the link file after the first pass reset the handler table
lua.execute(open(os.path.join(BASE, "shared", "KBWRavenCreek_ElevatorLink.lua"), encoding="utf-8").read())
fails2 = lua.execute(LINK)
sys.exit(1 if (fails or fails2) else 0)
