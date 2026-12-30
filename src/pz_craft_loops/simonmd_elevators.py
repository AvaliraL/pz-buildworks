# -*- coding: utf-8 -*-
"""Elevator doors for "World Essentials - Raven Creek Buildworks" (user, 2026-11-30; build_simonmd_mod.py).

A 2-wide steel elevator door: Simon MD's fixtures_doors_Simon_MD 48-51 + 56-59 (Raven Creek, texture page
SimonMDsTiles59), copied into our own tileset KBWRavenCreekElevator so nothing depends on the pack at runtime.
User confirmed permission to reuse the tiles (2026-11-30).

Copy index -> source sprite -> role (A / B = the two mirrored halves, user-confirmed art; pairing checked on
the iso grid, zomboid/elevators/_pairing_*.png):
  0 = 48  A closed W (south square)     4 = 56  B closed W (north square)
  1 = 49  A closed N (west square)      5 = 57  B closed N (east square)
  2 = 50  A open   W                    6 = 58  B open   W
  3 = 51  A open   N                    7 = 59  B open   N
An elevator door slides into its own wall, so each open tile keeps its closed tile's wall (user, 2026-11-30, in
game: the first mapping swapped W / N on opening, like a hinged door; zomboid/elevators/_candidates_48-59.png).

Built as ONE buildable (placement object + dontNeedFrame, like the shipping-container garage doors) that
places both halves; each half is a normal KBW IsoThumpable door, so the doors open and close like any door.
The open sprite differs per half, which KBW's per-face `sprites` cannot say, so onCreate sets it per half.

Behaviour (all Lua is generated here; Kahlua rules: no next / goto / bitwise / integer division):
  shared/KBWRavenCreek_Elevator.lua      pair + stop logic, power, landing, refusal reasons, move
  shared/KBWRavenCreek_ElevatorLink.lua  removing one half (any route: sledgehammer, dismantle, damage)
                                         removes the other (Events.OnObjectAboutToBeRemoved, server / SP only)
  shared/TimedActions/KBWRavenCreekElevatorAction.lua   the ride: re-checked in complete() on the server
  client/KBWRavenCreek_ElevatorMenu.lua  right-click either half -> Elevator -> floor list
  client/KBWRavenCreek_ElevatorClient.lua applies the server's "arrive" command on the rider's client
NOT yet tested in game (built and syntax-checked only).
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kbw_tilepatch as k   # noqa: E402
import simonmd_doors_furniture as sdf   # noqa: E402

OUT = r"c:\Users\josep\Kiro\zomboid\simonmd\10_simonmd_elevators.json"
TILESET = "KBWRavenCreekElevator"
PACK = "KBWRavenCreekElevator"
TILEDEF_NAME = "kbwravencreekelevator"
TILEDEF_ID = 8173          # free: 8174-8189 are taken (8175-8177 by test-only experiments), 8190 is the ceiling;
#                            8170-8173 are not used by any builder or installed mod.info (checked 2026-11-30)
SRC = [48, 49, 50, 51, 56, 57, 58, 59]      # copy index i = SRC[i] of fixtures_doors_Simon_MD
BUILDABLE_ID = sdf.PREFIX + "elevator_doors"
LUA_GLOBAL = "KBWRavenCreekElevator"
RC_PACK = sdf.RC_PACK


def name(i):
    return "%s_%d" % (TILESET, i)


def modinfo_lines():
    return ["pack=%s" % PACK, "tiledef=%s %d" % (TILEDEF_NAME, TILEDEF_ID)]


def write_assets(media_dir, common_media_dir=None):
    """texturepacks/KBWRavenCreekElevator.pack + kbwravencreekelevator.tiles in media_dir. No depth map for the doors:
    the pack's door tiles have none either. The same file also holds a second tileset, the glass escalator rail copies
    (escalator_railings.RAIL_TILESET, 2026-12-14), so the Expansion needs no new mod.info line; their depth map goes to
    <common_media_dir>/depthmaps when given. Returns the tile count."""
    import struct
    from PIL import Image
    cache = os.path.join(os.path.dirname(os.path.abspath(__file__)), "_cache_simonmd")
    srcs = [sdf._s(sdf.DOOR_SHEET, n) for n in SRC]
    k._extract_from_pack(RC_PACK, srcs, cache)
    _v, ts, _o = k._parse(open(sdf.RC_TILES, "rb").read())
    sheet_props = ts[sdf.DOOR_SHEET.encode()][6]
    tiles, props = [], []
    for i, n in enumerate(SRC):
        tiles.append((name(i), Image.open(os.path.join(cache, srcs[i] + ".png")).convert("RGBA")))
        p = list(sheet_props[n])
        keys = {a.decode() for a, _b in p}
        assert ("doorW" in keys) or ("doorN" in keys), n      # plain door tiles, as found
        props.append(p)
    import escalator_railings as _er
    rails = _er.rail_tiles()
    tiles += [(nm, im) for nm, im, _p in rails]
    n_written = k._write_pack(os.path.join(media_dir, "texturepacks", PACK + ".pack"), PACK + "0", tiles)
    cols, rows = 8, 1
    t = [TILESET.encode(), (TILESET + ".png").encode(), cols, rows, 1, cols * rows, props]
    rrows = (len(rails) + cols - 1) // cols
    rprops = [p for _nm, _im, p in rails] + [[] for _ in range(rrows * cols - len(rails))]
    t2 = [_er.RAIL_TILESET.encode(), (_er.RAIL_TILESET + ".png").encode(), cols, rrows, 2, rrows * cols, rprops]
    blob = b"tdef" + struct.pack("<ii", 1, 2) + k._ser_tileset(t) + k._ser_tileset(t2)
    k._parse(blob)
    open(os.path.join(media_dir, TILEDEF_NAME + ".tiles"), "wb").write(blob)
    if common_media_dir:
        _er.write_rail_depth(common_media_dir)
    return n_written


def buildable():
    inputs = (sdf._recipe([sdf.MASK, sdf.SCREWDRIVER], [
        sdf._mat("sheet_metal", ["Base.SheetMetal"], 8), sdf._mat("metal_bars", sdf.BARS, 4),
        sdf._mat("screws", ["Base.Screws"], 20), sdf._mat("door_hinges", ["Base.Hinge"], 4),
        sdf._mat("electronics_scrap", ["Base.ElectronicsScrap"], 6),
        sdf._mat("electric_wire", ["Base.ElectricWire"], 4)], 10, {"MetalWelding": 6, "Electricity": 5}))
    construction = {"time": 200, "timedAction": "BuildWallMetal", "completionSound": "BuildMetalStructureMedium",
                    "xp": {"MetalWelding": 21, "Electricity": 20}, "category": "Welding"}
    # W wall: the two squares run north -> south: B (56) north, A (48) south; N wall: A (49) west, B (57) east
    w_rows = [[name(4)], [name(0)]]
    n_row = [name(1), name(5)]
    return {
        "id": BUILDABLE_ID, "allowSpriteReuse": True,
        "translationKey": "IGUI_WESimon_elevator_doors", "displayName": "Elevator Doors (2 Wide)",
        "category": "Doors", "subcategory": "Elevator Doors", "material": "Metal", "materialTags": ["Metal"],
        "iconSprite": name(1), "placement": {"kind": "object", "dontNeedFrame": True},
        "tags": ["simonmd", "ravencreek", "world-essentials", "elevator"],
        "stages": [{"id": "built",
                    "geometry": {"faces": {"W": {"layers": [{"y": -1, "rows": w_rows}]},
                                           "N": {"layers": [{"rows": [n_row]}]}}},
                    "requirements": inputs, "construction": construction,
                    "object": {"isThumpable": True, "dismantable": True},
                    # the open sprites differ per half; onCreate sets each half's own
                    "sprites": {"W_open": name(2), "N_open": name(3)},
                    "callbacks": {"onCreate": LUA_GLOBAL + ".OnCreate"}}],
    }


def write_json():
    doc = {"schemaVersion": 1, "category": "Doors",
           "source": ("Raven Creek / Simon MD fixtures_doors_Simon_MD 48-51 + 56-59 (page SimonMDsTiles59): "
                      "2-wide elevator doors on our own copies (KBWRavenCreekElevator_0..7). Generated by "
                      "pz_craft_loops/simonmd_elevators.py."),
           "buildables": [buildable()]}
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    json.dump(doc, open(OUT, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    return 1


# ---- translations ---------------------------------------------------------------------------------
CONTEXT_MENU = {
    "ContextMenu_KBWRC_Elevator": "Elevator",
    "ContextMenu_KBWRC_ElevatorGround": "Ground Floor",
    "ContextMenu_KBWRC_ElevatorFloor": "Floor %1",
    "ContextMenu_KBWRC_ElevatorBasement": "Basement %1",
    "ContextMenu_KBWRC_ElevatorNone": "No other floors",
    "ContextMenu_KBWRC_ElevatorWhy_gone": "This elevator is no longer there.",
    "ContextMenu_KBWRC_ElevatorWhy_incomplete": "This elevator is missing one of its two doors.",
    "ContextMenu_KBWRC_ElevatorWhy_nopower_here": "No power at this floor.",
    "ContextMenu_KBWRC_ElevatorWhy_nopower_there": "No power at that floor.",
    "ContextMenu_KBWRC_ElevatorWhy_nostop": "There is no complete elevator at that floor.",
    "ContextMenu_KBWRC_ElevatorWhy_blocked": "The doorway at that floor is blocked.",
    "ContextMenu_KBWRC_ElevatorWhy_safehouse": "You are not allowed in that safehouse.",
    "ContextMenu_KBWRC_ElevatorWhy_player": "You cannot use the elevator right now.",
}


def write_translations(tr_dir):
    json.dump(CONTEXT_MENU, open(os.path.join(tr_dir, "ContextMenu.json"), "w", encoding="utf-8"), indent=1,
              ensure_ascii=False)


# ---- Lua --------------------------------------------------------------------------------------------
_HEADER = ("-- AUTO-GENERATED by pz_craft_loops/simonmd_elevators.py -- do not edit by hand.\n"
           "-- Kahlua-safe: no next, goto, integer division or bitwise operators.\n")

_SHARED = r'''-- Raven Creek Buildworks elevator doors: pair / stop logic. A "half" is one KBW door (IsoThumpable) built
-- from our tileset KBWRavenCreekElevator; two halves side by side make the elevator. A stop is a complete
-- pair of the same halves on the same squares at another level.
KBWRavenCreekElevator = KBWRavenCreekElevator or {}
local E = KBWRavenCreekElevator
E.MODULE = "KBWRavenCreekElevator"
E.TILESET = "KBWRavenCreekElevator"
E.MIN_Z = -32
E.MAX_Z = 31
E.REACH = 2

-- copy index -> where the OTHER half is (odx, ody), wall side, and the open / closed twin index
local HALVES = {
    [0] = { north = false, odx = 0, ody = -1, twin = 2, open = false },
    [2] = { north = false, odx = 0, ody = -1, twin = 0, open = true },
    [4] = { north = false, odx = 0, ody = 1, twin = 6, open = false },
    [6] = { north = false, odx = 0, ody = 1, twin = 4, open = true },
    [1] = { north = true, odx = 1, ody = 0, twin = 3, open = false },
    [3] = { north = true, odx = 1, ody = 0, twin = 1, open = true },
    [5] = { north = true, odx = -1, ody = 0, twin = 7, open = false },
    [7] = { north = true, odx = -1, ody = 0, twin = 5, open = true },
}

function E.name(index)
    return E.TILESET .. "_" .. tostring(index)
end

local function spriteIndex(sprite)
    if not sprite then return nil end
    local spriteName = sprite:getName()
    if not spriteName then return nil end
    local n = string.match(spriteName, "^KBWRavenCreekElevator_(%d+)$")
    if n then return tonumber(n) end
    return nil
end

-- the half info for an object, or nil when it is not one of our elevator doors
function E.info(obj)
    if not obj or not instanceof(obj, "IsoThumpable") then return nil end
    local index = spriteIndex(obj:getSprite())
    if index == nil then return nil end
    return HALVES[index]
end

local function squareAt(x, y, z)
    local cell = getCell()
    if not cell then return nil end
    return cell:getGridSquare(x, y, z)
end

function E.doorAt(square, north)
    if not square then return nil end
    local objects = square:getObjects()
    for i = 0, objects:size() - 1 do
        local o = objects:get(i)
        local info = E.info(o)
        if info and info.north == north then return o end
    end
    return nil
end

-- the other half of this door, or nil (missing, or its chunk is not loaded)
function E.partner(obj)
    local info = E.info(obj)
    local square = obj and obj:getSquare()
    if not info or not square then return nil end
    local p = E.doorAt(squareAt(square:getX() + info.odx, square:getY() + info.ody, square:getZ()), info.north)
    local pinfo = p and E.info(p)
    if not pinfo or pinfo.odx ~= -info.odx or pinfo.ody ~= -info.ody then return nil end
    return p
end

-- the same half and its partner at level z on the same squares (a complete stop), or nil
function E.stopAt(obj, z)
    local info = E.info(obj)
    local square = obj and obj:getSquare()
    if not info or not square then return nil end
    local d = E.doorAt(squareAt(square:getX(), square:getY(), z), info.north)
    local dinfo = d and E.info(d)
    if not dinfo or dinfo.odx ~= info.odx or dinfo.ody ~= info.ody then return nil end
    local p = E.partner(d)
    if not p then return nil end
    return d, p
end

-- every other level with a complete stop, highest first: { {z = n}, ... }
function E.stops(obj)
    local out = {}
    local square = obj and obj:getSquare()
    if not square then return out end
    local here = square:getZ()
    for z = E.MAX_Z, E.MIN_Z, -1 do
        if z ~= here and E.stopAt(obj, z) then out[#out + 1] = { z = z } end
    end
    return out
end

-- same rule as the ice machines: generator or grid power on the square, or hydro power on indoors
function E.squarePowered(square)
    if not square then return false end
    if square.haveElectricity and square:haveElectricity() then return true end
    local world = getWorld and getWorld()
    return world ~= nil and world.isHydroPowerOn ~= nil and world:isHydroPowerOn()
        and not square:isOutside()
end

-- either door of the pair is on a powered square
function E.stopPowered(a, b)
    return E.squarePowered(a and a:getSquare()) or E.squarePowered(b and b:getSquare())
end

-- which side of the door the player is on: "N" / "S" for a north-wall door, "W" / "E" for a west-wall door
function E.sideOf(obj, player)
    local info = E.info(obj)
    local square = obj and obj:getSquare()
    if not info or not square or not player then return "S" end
    if info.north then
        if player:getY() < square:getY() then return "N" end
        return "S"
    end
    if player:getX() < square:getX() then return "W" end
    return "E"
end

function E.canStandOn(square)
    if not square then return false end
    if square:isSolid() or square:isSolidTrans() then return false end
    if square.TreatAsSolidFloor and not square:TreatAsSolidFloor() then return false end
    if square.isFree and not square:isFree(true) then return false end
    return true
end

-- the square a rider lands on at level z: the same side of the door they stood on
function E.landing(door, z, side)
    local square = door:getSquare()
    local x, y = square:getX(), square:getY()
    if side == "N" then y = y - 1 elseif side == "W" then x = x - 1 end
    return squareAt(x, y, z), x, y
end

-- where a ride from `door` to level z ends: { x, y, z, side } plus the target door pair, or nil and a reason
function E.destination(door, z, side)
    local a, b = E.stopAt(door, z)
    if not a then return nil, "nostop" end
    local square, x, y = E.landing(a, z, side)
    if not E.canStandOn(square) then return nil, "blocked" end
    return { x = x, y = y, z = z, side = side }, nil, a, b
end

-- why this player cannot ride from `door` to level z, or nil when they can
function E.refusal(player, door, z)
    if not door or door:getObjectIndex() < 0 or not E.info(door) then return "gone" end
    local square = door:getSquare()
    if not square then return "gone" end
    local partner = E.partner(door)
    if not partner then return "incomplete" end
    if player then
        if player:isDead() or player:getVehicle() or math.floor(player:getZ()) ~= square:getZ()
            or math.abs(player:getX() - square:getX()) > E.REACH + 1
            or math.abs(player:getY() - square:getY()) > E.REACH + 1 then
            return "player"
        end
    end
    if not E.stopPowered(door, partner) then return "nopower_here" end
    local side = E.sideOf(door, player)
    local dest, why, a, b = E.destination(door, z, side)
    if not dest then return why end
    if not E.stopPowered(a, b) then return "nopower_there" end
    if player and SafeHouse and SafeHouse.isSafehouseAllowInteract then
        local lsquare = squareAt(dest.x, dest.y, dest.z)
        if lsquare and not SafeHouse.isSafehouseAllowInteract(lsquare, player) then
            local guests = WorldEssentialsSafehouseGuests
            if not (guests and guests.canInteract and guests.canInteract(lsquare, player)) then
                return "safehouse"
            end
        end
    end
    return nil
end

-- moves the rider (runs on the rider's own client, or in single player). The client is authoritative for its
-- own position; the server's speed check ignores z, and x / y do not change.
function E.applyMove(player, x, y, z, side)
    if not player then return end
    local px, py = x + 0.5, y + 0.5
    pcall(function() player:teleportTo(x, y, z) end)
    player:setX(px)
    player:setY(py)
    player:setZ(z)
    player:setLastX(px)
    player:setLastY(py)
    player:setLastZ(z)
    if player.ensureOnTile then player:ensureOnTile() end
    -- face away from the door
    local dirs = { N = IsoDirections.N, S = IsoDirections.S, W = IsoDirections.W, E = IsoDirections.E }
    if dirs[side] then pcall(function() player:faceDirection(dirs[side]) end) end
end

-- KBW onCreate callback: each half gets the open sprite of its own half (KBW's per-face `sprites` has one)
function E.OnCreate(params)
    local part = params and params.thumpable or nil
    if not part then return nil end
    local info = E.info(part)
    if not info or info.open then return nil end
    local open = getSprite(E.name(info.twin))
    if open and part.setOpenSprite then part:setOpenSprite(open) end
    return nil
end
'''

_LINK = r'''-- Raven Creek Buildworks elevator doors: the two halves are one piece. Removing either half (sledgehammer,
-- dismantle, damage, anything that goes through RemoveTileObject) removes the other, like a vanilla multi-tile
-- bed. Runs where the world is authoritative (server, single player). Never forces a chunk to load: a partner
-- on an unloaded square stays, and the elevator then shows as incomplete until it is dealt with.
if isClient() then return end
require "KBWRavenCreek_Elevator"
local E = KBWRavenCreekElevator
local removing = {}

local function onAboutToRemove(obj)
    if removing[obj] or not E.info(obj) then return end
    local partner = E.partner(obj)
    if not partner or removing[partner] or partner:getObjectIndex() < 0 then return end
    local square = partner:getSquare()
    if not square then return end
    removing[obj] = true
    removing[partner] = true
    pcall(function()
        if square.transmitRemoveItemFromSquare then square:transmitRemoveItemFromSquare(partner) end
        if partner:getObjectIndex() >= 0 then square:RemoveTileObject(partner) end
    end)
    removing[partner] = nil
    removing[obj] = nil
end

Events.OnObjectAboutToBeRemoved.Add(onAboutToRemove)
'''

_ACTION = r'''-- Raven Creek Buildworks elevator doors: the ride. The server (or single player) re-checks everything in
-- complete(), then moves the rider: in multiplayer by an "arrive" server command that the rider's own client
-- applies (a client moves its own character; the server's speed check ignores z), in single player directly.
require "TimedActions/ISBaseTimedAction"
require "KBWRavenCreek_Elevator"

KBWRavenCreekElevatorAction = ISBaseTimedAction:derive("KBWRavenCreekElevatorAction")
local A = KBWRavenCreekElevatorAction

function A:isValid()
    local E = KBWRavenCreekElevator
    return E ~= nil and E.refusal(self.character, self.door, self.targetZ) == nil
end

function A:waitToStart()
    self.character:faceThisObject(self.door)
    return self.character:shouldBeTurning()
end

function A:update()
    self.character:faceThisObject(self.door)
end

function A:start()
end

function A:stop()
    ISBaseTimedAction.stop(self)
end

function A:perform()
    ISBaseTimedAction.perform(self)
end

-- runs on the server in multiplayer (and in single player)
function A:complete()
    local E = KBWRavenCreekElevator
    if self.weCompleted or isClient() or not E then return false end
    if E.refusal(self.character, self.door, self.targetZ) ~= nil then return false end
    local dest = E.destination(self.door, self.targetZ, E.sideOf(self.door, self.character))
    if not dest then return false end
    self.weCompleted = true
    if isServer() then
        sendServerCommand(self.character, E.MODULE, "arrive", { x = dest.x, y = dest.y, z = dest.z, side = dest.side })
    else
        E.applyMove(self.character, dest.x, dest.y, dest.z, dest.side)
    end
    return true
end

function A:getDuration()
    if self.character:isTimedActionInstant() then return 1 end
    return 60
end

function A:new(character, door, targetZ)
    local o = ISBaseTimedAction.new(self, character)
    o.door = door
    o.targetZ = targetZ
    o.maxTime = o:getDuration()
    return o
end
'''

_MENU = r'''-- Raven Creek Buildworks elevator doors: right-click either half -> Elevator -> floor list.
require "TimedActions/ISTimedActionQueue"
require "TimedActions/KBWRavenCreekElevatorAction"
require "KBWRavenCreek_Elevator"

local function text(key, fallback, arg)
    local t = nil
    if arg ~= nil then t = getTextOrNull(key, arg) else t = getTextOrNull(key) end
    return t or fallback
end

local function floorLabel(z)
    if z == 0 then return text("ContextMenu_KBWRC_ElevatorGround", "Ground Floor") end
    if z > 0 then return text("ContextMenu_KBWRC_ElevatorFloor", "Floor " .. tostring(z), tostring(z)) end
    return text("ContextMenu_KBWRC_ElevatorBasement", "Basement " .. tostring(-z), tostring(-z))
end

local WHY = {
    gone = "This elevator is no longer there.",
    incomplete = "This elevator is missing one of its two doors.",
    nopower_here = "No power at this floor.",
    nopower_there = "No power at that floor.",
    nostop = "There is no complete elevator at that floor.",
    blocked = "The doorway at that floor is blocked.",
    safehouse = "You are not allowed in that safehouse.",
    player = "You cannot use the elevator right now.",
}

local function onRide(playerObj, door, z)
    local square = door:getSquare()
    if not square then return end
    if luautils.walkAdj(playerObj, square, true) then
        ISTimedActionQueue.add(KBWRavenCreekElevatorAction:new(playerObj, door, z))
    end
end

local function addMenu(playerObj, context, door)
    local E = KBWRavenCreekElevator
    local option = context:addOption(text("ContextMenu_KBWRC_Elevator", "Elevator"), nil, nil)
    local sub = context:getNew(context)
    context:addSubMenu(option, sub)
    if not E.partner(door) then
        local only = sub:addOption(text("ContextMenu_KBWRC_ElevatorWhy_incomplete", WHY.incomplete), nil, nil)
        only.notAvailable = true
        return
    end
    local stops = E.stops(door)
    if #stops == 0 then
        local none = sub:addOption(text("ContextMenu_KBWRC_ElevatorNone", "No other floors"), nil, nil)
        none.notAvailable = true
        return
    end
    for i = 1, #stops do
        local z = stops[i].z
        local item = sub:addOption(floorLabel(z), playerObj, onRide, door, z)
        local why = E.refusal(playerObj, door, z)
        if why then
            item.notAvailable = true
            local tip = ISWorldObjectContextMenu.addToolTip()
            tip.description = text("ContextMenu_KBWRC_ElevatorWhy_" .. why, WHY[why] or why)
            item.toolTip = tip
        end
    end
end

local function onFill(playerNum, context, worldObjects, test)
    if test or not KBWRavenCreekElevator then return end
    local playerObj = getSpecificPlayer(playerNum)
    if not playerObj then return end
    local seen = {}
    for i = 1, #worldObjects do
        local square = worldObjects[i] and worldObjects[i]:getSquare()
        if square and not seen[square] then
            seen[square] = true
            local objects = square:getObjects()
            for j = 0, objects:size() - 1 do
                local obj = objects:get(j)
                if KBWRavenCreekElevator.info(obj) then
                    addMenu(playerObj, context, obj)
                    return
                end
            end
        end
    end
end

Events.OnFillWorldObjectContextMenu.Add(onFill)
'''

_CLIENT = r'''-- Raven Creek Buildworks elevator doors: the server approved a ride, move this client's character.
require "KBWRavenCreek_Elevator"

local function onServerCommand(module, command, args)
    if module ~= KBWRavenCreekElevator.MODULE or command ~= "arrive" or type(args) ~= "table" then return end
    local player = getPlayer()
    if not player or not args.x or not args.y or not args.z then return end
    KBWRavenCreekElevator.applyMove(player, args.x, args.y, args.z, args.side)
end

Events.OnServerCommand.Add(onServerCommand)
'''

LUA_FILES = {
    "shared/KBWRavenCreek_Elevator.lua": _SHARED,
    "shared/KBWRavenCreek_ElevatorLink.lua": _LINK,
    "shared/TimedActions/KBWRavenCreekElevatorAction.lua": _ACTION,
    "client/KBWRavenCreek_ElevatorMenu.lua": _MENU,
    "client/KBWRavenCreek_ElevatorClient.lua": _CLIENT,
}


def write_lua(lua_dir):
    for rel, body in LUA_FILES.items():
        path = os.path.join(lua_dir, *rel.split("/"))
        os.makedirs(os.path.dirname(path), exist_ok=True)
        open(path, "w", encoding="utf-8", newline="\n").write(_HEADER + body)


# ---- hand-off target: WE's Knox Buildworks Expansion (user, 2026-11-30) -----------------------------------
# WE ships Raven Creek inside "World Essentials - Knox Buildworks Expansion" (raven_02..09, gated by WE's
# WorldEssentialsKnoxSimon.lua on RavenCreek_B42 for every definitions/raven_* file), and our separate Raven Creek
# submod is held in export_repo.py. So the elevator goes into the Expansion work copy as raven_10. WE owns that
# folder's manifest.json and IG_UI.json: work/ holds WE's files, and we only insert our lines in WE's layout
# (2-space indent, LF) so the hand-off diff is just the added lines. mod.info is WE's too (not tracked): the two
# lines from modinfo_lines() go to the dev in the hand-off notes.
WORK_EXP = r"c:\Users\josep\Kiro\zomboid\WE_submods\work\World Essentials - Knox Buildworks Expansion (our files only)"
EXP_DEF_NAME = "raven_10_simonmd_elevators.json"     # appended after WE's raven_09 in the manifest


def _insert_json_lines(path, pairs):
    """Insert '"key": value' lines before the closing brace / bracket of a 2-space-indented JSON file, keeping
    its bytes otherwise. pairs = [(json_key_or_None, value)]; skips entries already present. Returns count."""
    raw = open(path, "rb").read().decode("utf-8")
    nl = "\r\n" if "\r\n" in raw else "\n"
    have = json.loads(raw)
    add = []
    for key, val in pairs:
        if key is None:
            if val in have["definitions"]:
                continue
            add.append("    " + json.dumps(val))
        else:
            if key in have:
                continue
            add.append("  %s: %s" % (json.dumps(key), json.dumps(val, ensure_ascii=False)))
    if not add:
        return 0
    body = raw.rstrip()
    close = body[-1]
    if pairs[0][0] is None:      # manifest: list closes with "  ]" then "}"
        cut = body.rstrip("}").rstrip().rstrip("]").rstrip()
        out = cut + "," + nl + ("," + nl).join(add) + nl + "  ]" + nl + "}"
    else:
        cut = body[:-1].rstrip()
        out = cut + "," + nl + ("," + nl).join(add) + nl + close
    out += nl if raw.endswith(("\n", "\r\n")) else ""
    json.loads(out)
    open(path, "wb").write(out.encode("utf-8"))
    return len(add)


def export_to_expansion(built_mod42, log):
    """Copy the built elevator (definitions file as raven_10, tiles, pack, Lua, ContextMenu.json) into the WE
    Expansion work copy and insert its manifest entry and its IG_UI name key. built_mod42 = the Raven Creek
    build's 42 folder (build_simonmd_mod.py)."""
    import shutil
    exp42 = os.path.join(WORK_EXP, "42")
    media_src, media_dst = os.path.join(built_mod42, "media"), os.path.join(exp42, "media")
    if not os.path.isdir(media_dst):
        raise RuntimeError("Expansion work copy missing: %s" % media_dst)
    copies = [(os.path.join("KnoxBuildworks", "definitions", os.path.basename(OUT)),
               os.path.join("KnoxBuildworks", "definitions", EXP_DEF_NAME)),
              (TILEDEF_NAME + ".tiles",) * 2,
              (os.path.join("texturepacks", PACK + ".pack"),) * 2,
              (os.path.join("lua", "shared", "Translate", "EN", "ContextMenu.json"),) * 2]
    # WE update 2026-12-30: WE added its guest-action / safehouse / ride-rate guards to these two (its own form from now on); the generator
    # still writes our older versions for the Raven Creek test build only
    we_owned = {"shared/KBWRavenCreek_Elevator.lua", "shared/TimedActions/KBWRavenCreekElevatorAction.lua"}
    copies += [(os.path.join("lua", *rel.split("/")),) * 2 for rel in LUA_FILES if rel not in we_owned]
    for src_rel, dst_rel in copies:
        dst = os.path.join(media_dst, dst_rel)
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        shutil.copy2(os.path.join(media_src, src_rel), dst)
    log.append("  Expansion work copy: %d elevator files copied (definitions as %s)" % (len(copies), EXP_DEF_NAME))
    n_man = _insert_json_lines(os.path.join(media_dst, "KnoxBuildworks", "manifest.json"),
                               [(None, "media/KnoxBuildworks/definitions/" + EXP_DEF_NAME)])
    b = buildable()
    n_key = _insert_json_lines(os.path.join(media_dst, "lua", "shared", "Translate", "EN", "IG_UI.json"),
                               [(b["translationKey"], b["displayName"])])
    log.append("  Expansion manifest entries added: %d, IG_UI keys added: %d; mod.info lines for the dev: %s"
               % (n_man, n_key, "; ".join(modinfo_lines())))


if __name__ == "__main__":
    write_json()
    print("wrote", OUT)
