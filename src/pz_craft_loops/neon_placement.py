# -*- coding: utf-8 -*-
"""Neon lights next to counters and upper cabinets (user, 2026-12: "our neon lights should be buildable even
when an upper counter is in the way. lower too.").

Cause (Knox Buildworks Validation/Placement.lua, Placement.validate): a piece with placement.needToBeAgainstWall
(our wall neon signs and strips) goes through the "against wall" branch (line ~527):
  * a sprite with MoveType WallObject (Simon MD strips, OPEN sign, Dylan beer sign) is tested by
    hasAttachedWallSupport (line ~147), which refuses when the square already holds another WallObject on the same
    attachment that is IsHigh while ours is IsHigh (every upper cabinet), or has neither IsHigh nor IsLow;
  * a sprite without MoveType (TikiTown neon signs, file 47) is tested by the generic loop (line ~549), which
    answers "square already occupied" when ANY non-floor IsoThumpable is on the square (every Knox-built counter or
    cabinet).
The later checks do not matter (the solid check ignores high wall objects, line ~712) and the stage's onIsValid
runs per tile AFTER the branch, so it cannot override it.

Fix: our neon pieces that had needToBeAgainstWall lose it (requiresFloor stays as it was) and get the stage
callback KBWNeonPlacement.OnIsValid, which does the wall test itself: the wall the tile's attachedN / W / E / S
property names (an east / south edge is the neighbour's west / north wall), a door or window frame counts as Knox
does, and no other of our neon pieces on the same edge. Counters, cabinets and upper cabinets are ignored.
Corner / cap pieces never had needToBeAgainstWall, so they are unchanged.

The same file also wraps vanilla's moveable Place (ISMoveableSpriteProps:canPlaceMoveableInternal) for our neon
sprites, the pattern of wallscreen_placement.py: vanilla's yes is kept, a no is re-checked with the same wall rule.
(Vanilla refuses to place an IsHigh object where an upper cabinet / counter is: line ~1766 "IsHigh" and the
WallObject loop at ~1800.)

ONE shared file, identical in every submod that ships a neon piece (TikiTown, Community, Raven Creek / the
Expansion copy, test bundle), like KBWElectricHeat.lua: the same path in two mods means only one loads, and a
stage onIsValid must resolve at build time (Knox: "script OnIsValid is unavailable"). The sprite list is the
union of every pack's neon pieces, read from the source sheets.

Kahlua-safe: no next, goto, integer division, bitwise operators, load or debug.
"""
import json
import os

LUA_NAME = "KBWNeonPlacement.lua"
CALLBACK = "KBWNeonPlacement.OnIsValid"

ZOMBOID = r"c:\Users\josep\Kiro\zomboid"
# source sheets holding neon pieces that need a wall (file 47 / 52 TikiTown, 07 Simon MD / Raven Creek,
# 81 Dylan store)
SOURCE_SHEETS = [
    os.path.join(ZOMBOID, "tikitown", "47_tikitown_entertainment.json"),
    os.path.join(ZOMBOID, "tikitown", "52_tikitown_lighting.json"),
    os.path.join(ZOMBOID, "simonmd", "07_simonmd_decor.json"),
    os.path.join(ZOMBOID, "communitytilepack", "deliverables", "81_community_dylan_store_bar_gun.json"),
]

WE_EXPANSION_RAVEN_07 = (r"C:\Program Files (x86)\Steam\steamapps\workshop\content\108600\3733324672\mods"
                         r"\World Essentials - Knox Buildworks Expansion\42\media\KnoxBuildworks\definitions"
                         r"\raven_07_simonmd_decor.json")
WORK_EXP = (r"c:\Users\josep\Kiro\zomboid\WE_submods\work\World Essentials - Knox Buildworks Expansion "
            r"(our files only)")
EXP_DEF_REL = os.path.join("42", "media", "KnoxBuildworks", "definitions", "raven_07_simonmd_decor.json")
EXP_LUA_REL = os.path.join("42", "media", "lua", "shared", LUA_NAME)


def is_target(b):
    """A neon piece whose placement still demands needToBeAgainstWall (the pieces Knox's wall branch blocks)."""
    text = (str(b.get("id", "")) + " " + str(b.get("displayName", ""))).lower()
    return "neon" in text and (b.get("placement") or {}).get("needToBeAgainstWall") is True


def patch_buildables(builds):
    """Drop needToBeAgainstWall and hang the validator on every stage. Returns the number of pieces changed.
    Idempotent; a stage that already has a different onIsValid is left alone (and reported by raising)."""
    n = 0
    for b in builds:
        if not is_target(b):
            continue
        for st in b.get("stages", []):
            cb = st.setdefault("callbacks", {})
            if cb.get("onIsValid") not in (None, CALLBACK):
                raise RuntimeError("%s already has onIsValid %s" % (b.get("id"), cb.get("onIsValid")))
            cb["onIsValid"] = CALLBACK
        del b["placement"]["needToBeAgainstWall"]
        n += 1
    return n


TILES_REL = os.path.join("42", "media", "kbwravencreek.tiles")
LIGHT_PROPS = (b"lightR", b"lightG", b"lightB")


def export_tiles_to_expansion(built_media, log):
    """Neon light colours (notes 125 / 127) into WE's own kbwravencreek.tiles (WE's copy of our KBWRavenCreek
    tileset, tracked since the 2026-12-06b baseline addendum). Starts from WE's installed file and changes ONLY the
    lightR / lightG / lightB values of tiles whose property list is otherwise identical to ours; everything else stays
    byte for byte WE's. Tiles that differ in any other way are reported, not touched. built_media = our build's
    42/media folder. Returns (tiles changed, tiles differing in other ways)."""
    import struct
    import kbw_tilepatch as k
    import we_sync
    src = we_sync.track_expansion_file(TILES_REL, log)
    raw = open(src, "rb").read()

    def ser(ver, ts, order):
        return b"tdef" + struct.pack("<ii", ver, len(order)) + b"".join(k._ser_tileset(ts[n]) for n in order)
    ver, wts, order = k._parse(raw)
    assert ser(ver, wts, order) == raw, "kbw_tilepatch does not round-trip WE's kbwravencreek.tiles"
    _v, ots, _o = k._parse(open(os.path.join(built_media, "kbwravencreek.tiles"), "rb").read())
    changed, other = 0, []
    for n in order:
        wt, ot = wts[n], ots.get(n)
        if ot is None or wt[2:6] != ot[2:6]:
            other.append((n.decode(), "tileset layout differs"))
            continue
        for i in range(wt[5]):
            if wt[6][i] == ot[6][i]:
                continue
            if [a for a, _b in wt[6][i]] != [a for a, _b in ot[6][i]]:
                other.append((n.decode(), i, "property list differs"))
                continue
            new, hit = [], False
            for (a, wv), (_a, ov) in zip(wt[6][i], ot[6][i]):
                if wv != ov and a in LIGHT_PROPS:
                    new.append((a, ov))
                    hit = True
                else:
                    new.append((a, wv))
                    if wv != ov:
                        other.append((n.decode(), i, a.decode()))
            if hit:
                wt[6][i] = new
                changed += 1
    out = ser(ver, wts, order)
    k._parse(out)
    dst = os.path.join(WORK_EXP, TILES_REL)
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    open(dst, "wb").write(out)
    log.append("  Expansion work copy: kbwravencreek.tiles (WE's file + light colours of %d tiles; %d size delta; "
               "tiles differing from ours in other ways, untouched: %s)" % (changed, len(out) - len(raw), other or "none"))
    return changed, other


def _tiles(node, out):
    if isinstance(node, str):
        out.add(node)
    elif isinstance(node, list):
        for x in node:
            _tiles(x, out)
    elif isinstance(node, dict):
        for k, v in node.items():
            if k == "rows":
                _tiles(v, out)
            else:
                _tiles(v, out)


def source_sprites():
    """Every tile name of every piece patch_buildables changes, over all packs (sorted)."""
    names = set()
    for p in SOURCE_SHEETS:
        doc = json.load(open(p, encoding="utf-8"))
        for b in doc.get("buildables", []):
            if is_target(b):
                for st in b.get("stages", []):
                    _tiles((st.get("geometry") or {}), names)
    return sorted(n for n in names if "_" in n)


_LUA = r'''-- AUTO-GENERATED by pz_craft_loops/neon_placement.py -- do not edit by hand.
-- Neon lights can be built (Knox Buildworks stage onIsValid) and placed (moveable Place) on a wall square that
-- already holds a counter, an upper cabinet or another fixture: only the wall behind the light and another neon
-- on the same edge matter. One identical copy ships in every submod with a neon piece (same path in two mods:
-- only one loads). Kahlua-safe: no next, goto, integer division, bitwise operators, load or debug.
pcall(require, "Moveables/ISMoveableSpriteProps")

KBWNeonPlacement = KBWNeonPlacement or {}
local N = KBWNeonPlacement
N.SPRITES = {
@@SPRITES@@
}

local ATTACH = { "attachedN", "attachedW", "attachedE", "attachedS" }
-- vanilla / Knox: the Facing property names the side the object looks to, so the wall is the opposite one
local FACING_ATTACH = { E = "attachedW", S = "attachedN", W = "attachedE", N = "attachedS" }
local FACE_ATTACH = { w = "attachedW", n = "attachedN", e = "attachedE", s = "attachedS" }

-- the wall a tile hangs on: its attached* property, else its Facing, else the build facing / edge
function N.attachmentOf(props, face, north)
    if props then
        for index = 1, #ATTACH do
            if props:has(ATTACH[index]) then return ATTACH[index] end
        end
        if props:has("Facing") then
            local viaFacing = FACING_ATTACH[props:get("Facing")]
            if viaFacing then return viaFacing end
        end
    end
    if face and FACE_ATTACH[string.lower(tostring(face))] then return FACE_ATTACH[string.lower(tostring(face))] end
    if north == true then return "attachedN" end
    if north == false then return "attachedW" end
    return nil
end

-- the square holding the wall, and whether that wall runs north (a square owns only its north and west walls)
function N.wallSquare(square, attachment)
    local north = attachment == "attachedN" or attachment == "attachedS"
    if attachment == "attachedE" then
        return getCell():getGridSquare(square:getX() + 1, square:getY(), square:getZ()), north
    elseif attachment == "attachedS" then
        return getCell():getGridSquare(square:getX(), square:getY() + 1, square:getZ()), north
    end
    return square, north
end

-- Knox's hasWallProperty with door and window frames allowed
function N.hasWallProperty(square, north)
    if not square then return false end
    local wallName = north and "WallN" or "WallW"
    local doorName = north and "DoorWallN" or "DoorWallW"
    local windowName = north and "WindowN" or "WindowW"
    if square:has(wallName) or square:has("WallNW") or square:has(doorName) or square:has(windowName) then
        return true
    end
    local objects = square:getObjects()
    for index = 0, objects:size() - 1 do
        local object = objects:get(index)
        local props = object and object:getProperties()
        if props and (props:has(wallName) or props:has("WallNW") or props:has(doorName) or props:has(windowName)) then
            return true
        end
    end
    return false
end

function N.hasWall(square, attachment)
    local wallSquare, north = N.wallSquare(square, attachment)
    return N.hasWallProperty(wallSquare, north)
end

-- another of our neon pieces (or the very same sprite) already on that edge of the square
function N.edgeTaken(square, attachment, spriteName)
    local objects = square:getObjects()
    for index = 0, objects:size() - 1 do
        local object = objects:get(index)
        local sprite = object and object:getSprite()
        local name = sprite and sprite:getName()
        if name then
            if name == spriteName then return true end
            if N.SPRITES[name] == true and N.attachmentOf(sprite:getProperties(), nil, nil) == attachment then
                return true
            end
        end
    end
    return false
end

-- Knox Buildworks stage callback (runs for every tile of the piece, after Knox's own checks)
function N.OnIsValid(params)
    local square = params and params.square
    if not square then return false end
    local ok, valid = pcall(function()
        local name = params.spriteName or (params.tile and params.tile.sprite) or nil
        local sprite = name and getSprite(name)
        local attachment = N.attachmentOf(sprite and sprite:getProperties() or nil, params.facing, params.north)
        if not attachment then return false end
        if not N.hasWall(square, attachment) then return false end
        return not N.edgeTaken(square, attachment, name)
    end)
    return ok and valid == true
end

-- moveable Place: vanilla's "no" re-checked for our neon sprites with the same rule
function N.relaxed(self, square)
    if not square or not self.isMoveable then return false end
    local name = self.spriteName
    if not (name and N.SPRITES[name] == true) then return false end
    if square.isVehicleIntersecting and square:isVehicleIntersecting() then return false end
    if not square:getFloor() then return false end
    local sprite = getSprite(name)
    local attachment = N.attachmentOf(sprite and sprite:getProperties() or nil, nil, nil)
    if not attachment and self.facing then attachment = FACING_ATTACH[self.facing] end
    if not attachment then return false end
    if not N.hasWall(square, attachment) then return false end
    return not N.edgeTaken(square, attachment, name)
end

local function install()
    if not ISMoveableSpriteProps or ISMoveableSpriteProps.__kbwNeonPlace then return end
    local orig = ISMoveableSpriteProps.canPlaceMoveableInternal
    if type(orig) ~= "function" then return end
    ISMoveableSpriteProps.canPlaceMoveableInternal = function(self, character, square, item, forceTypeObject)
        local ok = orig(self, character, square, item, forceTypeObject)
        if ok then return ok end
        local good, res = pcall(N.relaxed, self, square)
        if good and res == true then return true end
        return ok
    end
    ISMoveableSpriteProps.__kbwNeonPlace = true
end

install()
'''


def _check(text):
    code = "\n".join(l.split("--", 1)[0] for l in text.splitlines())
    for bad in ("next(", "goto ", "//", "debug.", " & ", " | ", "<<", ">>", "load(", "loadstring"):
        if bad in code.replace("~=", ""):
            raise RuntimeError("Kahlua-unsafe construct in %s: %r" % (LUA_NAME, bad))


def lua(sprites=None):
    sprites = source_sprites() if sprites is None else sorted(sprites)
    t = _LUA.replace("@@SPRITES@@", "\n".join('    ["%s"] = true,' % s for s in sprites))
    _check(t)
    return t


def write_lua(media_dir):
    """Write the Lua under media_dir (.../42/media). Returns the path."""
    p = os.path.join(media_dir, "lua", "shared", LUA_NAME)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, "w", encoding="utf-8", newline="\n").write(lua())
    return p


def export_to_expansion(log):
    """Hand-off copy into the Expansion work copy, on top of WE's own raven_07_simonmd_decor.json (read from WE's
    installed file, so the diff against it is only our change: needToBeAgainstWall removed and the onIsValid line
    on each neon strip / sign) plus the shared Lua."""
    raw = open(WE_EXPANSION_RAVEN_07, "rb").read().decode("utf-8")
    doc = json.loads(raw)
    # WE's file is CRLF; indent 1 and no trailing newline until 2026-11-24, indent 2 and a trailing CRLF since
    # 2026-12-05. Find the format that round-trips before touching it.
    tail = None
    for indent, t in ((2, "\r\n"), (1, ""), (2, ""), (1, "\r\n")):
        if json.dumps(doc, indent=indent, ensure_ascii=False).replace("\n", "\r\n") + t == raw:
            fmt, tail = dict(indent=indent, ensure_ascii=False), t
            break
    assert tail is not None, "WE raven_07 formatting changed; adjust export"
    n = patch_buildables(doc["buildables"])
    out = json.dumps(doc, **fmt).replace("\n", "\r\n") + tail
    dst = os.path.join(WORK_EXP, EXP_DEF_REL)
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    open(dst, "w", encoding="utf-8", newline="").write(out)
    ldst = os.path.join(WORK_EXP, EXP_LUA_REL)
    os.makedirs(os.path.dirname(ldst), exist_ok=True)
    open(ldst, "w", encoding="utf-8", newline="").write(lua())
    log.append("  Expansion work copy: raven_07_simonmd_decor.json (%d neon pieces patched on top of WE's file) + %s"
               % (n, LUA_NAME))
    return n
