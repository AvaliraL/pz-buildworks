# -*- coding: utf-8 -*-
"""Marble counter tops (user, 2026-11-17) for "World Essentials - Raven Creek Buildworks" (gated on
RavenCreek_B42): zomboid/simonmd/05_simonmd_countertops.json + KBWRavenCreek_CounterTops.lua.

Art: Simon MD's overlays_Simon_MD 56-87 (Dark / White / Gold / Blue Marble Counter Top, 8 shapes each:
4 straight, 4 corner). The standalone Simon MD pack flags them TileOverlay; Raven Creek ships the art but
no tiledef for that sheet, so they are built on our copies (simonmd_doors_furniture.COPIES 28-59).

Draw order (user: above the counter, below anything on it, such as a sink). This is how vanilla draws
its own counter overlays (CounterOverlays.lua -> TileOverlays.updateTileOverlaySprite, read from
projectzomboid.jar): the overlay is an attached sprite of the counter object, inserted FIRST in its
attachedAnimSprite list, and its depth is the counter's (tileDepthTextureAssignments). An attached
sprite draws straight after its object, so it covers the counter and every later object on the square
(sink, appliance, clutter) draws over it. A separate object would draw in square-list order, so a top
built after the sink would cover it.

So the buildable is a placeholder: the player places the piece on a counter square (onIsValid needs a
counter there), and onCreate (server side, as vanilla's barricade OnCreate) attaches the top to the
counter, removes the placeholder before clients ever see it, and returns objectAlreadyTransmitted.
The shape is picked from the counter's own tile (Facing + "Corner" in GroupName, vanilla counters and
anything that copies their properties); the player's rotation is only the fallback. Building a second
top on the same counter replaces the first. The top is tracked in KBW's own modData.KBWAttachedSprites,
so KBW's context menu offers "Remove <name>" (no refund, as for KBW's wall details).
Costs are our first pass (masonry: 2 stone blocks + concrete, trowel). NOT yet tested in game.
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import simonmd_doors_furniture as sdf   # noqa: E402

OUT = r"c:\Users\josep\Kiro\zomboid\simonmd\05_simonmd_countertops.json"
PREFIX = "worldessentials.simonmd.countertop_"
LUA_NAME = "KBWRavenCreek_CounterTops.lua"
LUA_GLOBAL = "KBWRavenCreekCounterTop"

COST = {"inputs": [
    {"id": "tool_masons_trowel", "role": "tool", "mode": "keep", "resourceType": "Item",
     "tags": ["base:masonstrowel"], "amount": 1, "flags": ["Prop1", "MayDegradeLight"]},
    {"id": "mortar", "role": "consumable", "mode": "drain", "resourceType": "Item",
     "tags": ["base:concrete"], "amount": 1, "flags": ["DontRecordInput"]},
    {"id": "source_material_1", "role": "material", "mode": "consume", "resourceType": "Item",
     "items": ["Base.StoneBlock"], "amount": 2}],
    "skills": {"Masonry": 3}}
CONSTRUCTION = {"time": 150, "timedAction": "BuildWallNoTool", "completionSound": "BuildWoodenStructureMedium",
                "xp": {"Masonry": 10}, "category": "Masonry"}
# KBW face -> straight shape offset (KBW faces are the opposite of the tile Facing: W = Facing E, ...)
FACE_SHAPE = {"W": sdf.CT_SHAPES["E"]["straight"], "N": sdf.CT_SHAPES["S"]["straight"],
              "E": sdf.CT_SHAPES["W"]["straight"], "S": sdf.CT_SHAPES["N"]["straight"]}


def _copy(colour_src, shape):
    return sdf.copy_name(sdf.CT_SHEET, colour_src + shape)


# ---- marble sets for counters whose art / depth differ from vanilla's (user, 2026-12: Dirkie Black Counter) ----
# Set A (the KBWRavenCreek copies 28-59) is drawn for vanilla's fixtures_counters_01 and uses that counter's own
# depth cell. A counter from another pack can differ in two ways (_countertop_scan.py measures both):
#   - its depth leads vanilla's by 1-2 steps (TikiTown tterika_01: 1-2, Dirkie / sofaking: 1): the counter then wins
#     the depth test over our top, which is drawn after it with the SAME depth cell, and hides it;
#   - its top is drawn 2-5 rows higher than vanilla's (Dirkie kitchen 48-111, sofaking): our top then sits
#     below the counter's own top.
# So three more sets, in their own tileset KBWRavenCreekTops (the 512-tile KBWRavenCreek is full; same pattern as
# the elevator): index = set * 32 + colour * 8 + shape (the shapes of set A).
#   B   art as set A, depth TOPS_DEPTH_BIAS steps nearer
#   C3  art 3 rows higher, depth as B     (counter top 2-3 rows above vanilla's)
#   C4  art 4 rows higher, depth as B     (counter top 4-5 rows above vanilla's)
# Which counter uses which set: simonmd_countertop_variants.json {set: {sheet: [tile index]}}, written by
# _countertop_scan.py --write (it scans every vanilla / Community / TikiTown counter tile) and baked into the Lua.
TOPS_TILESET = "KBWRavenCreekTops"
TOPS_PACK = "KBWRavenCreekTops"
TOPS_TILEDEF_NAME = "kbwravencreektops"
TOPS_TILEDEF_ID = 8172      # 8170 = store copies, 8173 = elevator; 8171 / 8172 unused by every builder and installed mod.info
TOPS_SETS = [("B", 0), ("C3", -3), ("C4", -4)]          # (set, rows the art moves up)
TOPS_DEPTH_BIAS = 2         # steps nearer than the counter shape's depth (FIG_DEPTH_BIAS is the same margin)
# Custom-texture top (note 115, simonmd_custom_tops.py): one colour, 4 sets x 8 shapes APPENDED to the tops tileset
# (marble sets above keep indexes 0-95): CUSTOM_FIRST + set * 8 + shape, set 0 = A (vanilla counters, no depth bias),
# 1 = B, 2 = C3, 3 = C4 (as the marble sets). The placeholder of the buildable is the set-A tile (it needs a sprite of
# its own: the Lua reads the colour from it).
CUSTOM_FIRST = 96
CUSTOM_SETS = [("A", 0, 0), ("B", 0, TOPS_DEPTH_BIAS), ("C3", -3, TOPS_DEPTH_BIAS), ("C4", -4, TOPS_DEPTH_BIAS)]
VARIANTS_JSON = os.path.join(os.path.dirname(os.path.abspath(__file__)), "simonmd_countertop_variants.json")


def tops_name(i):
    return "%s_%d" % (TOPS_TILESET, i)


def modinfo_lines():
    return ["pack=%s" % TOPS_PACK, "tiledef=%s %d" % (TOPS_TILEDEF_NAME, TOPS_TILEDEF_ID)]


def variants():
    """{set: {sheet: [tile index]}} (empty sets if the scan has not been run)."""
    if not os.path.isfile(VARIANTS_JSON):
        return {s: {} for s, _dy in TOPS_SETS}
    d = json.load(open(VARIANTS_JSON, encoding="utf-8"))
    return {s: d.get(s, {}) for s, _dy in TOPS_SETS}


def write_assets(media_dir, common_media_dir=None):
    """texturepacks/KBWRavenCreekTops.pack + kbwravencreektops.tiles in media_dir, and (common_media_dir)
    depthmaps/DEPTH_KBWRavenCreekTops.png. Returns the tile count."""
    import struct
    import numpy as np
    from PIL import Image
    import kbw_tilepatch as k
    cache = os.path.join(os.path.dirname(os.path.abspath(__file__)), "_cache_simonmd")
    srcs = [sdf._s(sdf.CT_SHEET, n) for n in range(56, 88)]
    k._extract_from_pack(sdf.RC_PACK, srcs, cache)
    dsheet = "fixtures_counters_01"
    dimg = Image.open(os.path.join(sdf._VANILLA_DEPTHMAPS, "DEPTH_%s.png" % dsheet)).convert("RGBA")
    dcols = dimg.size[0] // 128
    tiles, cells = [], {}
    for si, (_s, dy) in enumerate(TOPS_SETS):
        for j in range(32):                                     # colour * 8 + shape, as set A
            art = Image.open(os.path.join(cache, srcs[j] + ".png")).convert("RGBA")
            px = art.load()
            for y in range(sdf._CT_STRAY_ROWS):                 # set A's cleared stray pixel rows
                for x in range(art.size[0]):
                    px[x, y] = (0, 0, 0, 0)
            a = np.array(art)
            out = np.zeros_like(a)
            if dy:
                out[:dy] = a[-dy:]                              # dy < 0: up
            else:
                out = a
            art = Image.fromarray(out, "RGBA")
            ci = k._vanilla_depth_cell_index(dsheet, sdf.CT_SHAPE_COUNTER[j % 8])
            cell = dimg.crop(((ci % dcols) * 128, (ci // dcols) * 256, (ci % dcols) * 128 + 128, (ci // dcols) * 256 + 256))
            cell = sdf._floor_clamp(k._fill_depth_holes(cell, art))
            d = np.array(cell).astype(int)
            on = (np.array(art)[:, :, 3] > 0) & (d[:, :, 3] > 0)
            for ch in range(3):
                d[:, :, ch][on] = np.clip(d[:, :, ch][on] - TOPS_DEPTH_BIAS, 0, 255)
            i = si * 32 + j
            tiles.append((tops_name(i), art))
            cells[i] = Image.fromarray(d.astype(np.uint8), "RGBA")
    # custom-texture tops (note 115), APPENDED after the marble sets: index CUSTOM_FIRST + set * 8 + shape
    import simonmd_custom_tops as cust
    assert len(tiles) == CUSTOM_FIRST
    for ti in range(len(cust.TEXTURES)):                      # note 119: 32 tiles per texture, appended in list order
        assert len(tiles) == CUSTOM_FIRST + ti * 32
        ctiles = cust.make_tiles(ti)
        for si, (_s, dy, bias) in enumerate(CUSTOM_SETS):
            for j in range(8):
                a = np.array(ctiles[j])
                out = np.zeros_like(a)
                if dy:
                    out[:dy] = a[-dy:]
                else:
                    out = a
                art = Image.fromarray(out, "RGBA")
                ci = k._vanilla_depth_cell_index(dsheet, sdf.CT_SHAPE_COUNTER[j])
                cell = dimg.crop(((ci % dcols) * 128, (ci // dcols) * 256, (ci % dcols) * 128 + 128, (ci // dcols) * 256 + 256))
                cell = sdf._floor_clamp(k._fill_depth_holes(cell, art))
                d = np.array(cell).astype(int)
                on = (np.array(art)[:, :, 3] > 0) & (d[:, :, 3] > 0)
                for ch in range(3):
                    d[:, :, ch][on] = np.clip(d[:, :, ch][on] - bias, 0, 255)
                i = CUSTOM_FIRST + ti * 32 + si * 8 + j
                tiles.append((tops_name(i), art))
                cells[i] = Image.fromarray(d.astype(np.uint8), "RGBA")
    assert len(tiles) <= 512, len(tiles)
    n = k._write_pack(os.path.join(media_dir, "texturepacks", TOPS_PACK + ".pack"), TOPS_PACK + "0", tiles)
    cols, rows = 8, (len(tiles) + 7) // 8
    t = [TOPS_TILESET.encode(), (TOPS_TILESET + ".png").encode(), cols, rows, 1, cols * rows,
         [[] for _ in range(cols * rows)]]
    blob = b"tdef" + struct.pack("<ii", 1, 1) + k._ser_tileset(t)
    k._parse(blob)
    open(os.path.join(media_dir, TOPS_TILEDEF_NAME + ".tiles"), "wb").write(blob)
    if common_media_dir:
        depth = Image.new("RGBA", (cols * 128, rows * 256), (0, 0, 0, 0))
        for i, cell in cells.items():
            depth.paste(cell, ((i % cols) * 128, (i // cols) * 256))
        os.makedirs(os.path.join(common_media_dir, "depthmaps"), exist_ok=True)
        depth.save(os.path.join(common_media_dir, "depthmaps", "DEPTH_%s.png" % TOPS_TILESET))
        tg = os.path.join(common_media_dir, "tileGeometry.txt")      # the depth loader needs one; never replace one
        if not os.path.isfile(tg):
            open(tg, "w", encoding="utf-8").write("tileGeometry\n{\n    VERSION = 2,\n}\n")
    return n


def build():
    out = []
    import simonmd_custom_tops as cust
    colours = [(slug, name, (lambda s, src=src: _copy(src, s))) for slug, name, src in sdf.CT_COLOURS]
    for ti, (slug, name, _f) in enumerate(cust.TEXTURES):                                          # notes 115, 119
        if slug in cust.RETIRED:        # note 122: no buildable; the tile block (index 96 + 32 * ti) stays reserved, art as before
            continue
        colours.append((slug, name, lambda s, ti=ti: tops_name(CUSTOM_FIRST + ti * 32 + s)))
    for level, (slug, name, sprite) in enumerate(colours, 1):
        faces = {f: {"layers": [{"rows": [[sprite(s)]]}]} for f, s in FACE_SHAPE.items()}
        out.append({
            "id": PREFIX + slug, "allowSpriteReuse": True,
            "translationKey": "IGUI_WESimon_countertop_" + slug, "displayName": "%s Counter Top" % name,
            "category": "Containers", "subcategory": "Counter Tops", "material": "Stone", "materialTags": ["Stone"],
            "iconSprite": sprite(FACE_SHAPE["W"]),
            "placement": {"kind": "object", "requiresFloor": True},
            "tags": ["simonmd", "ravencreek", "world-essentials", "counter-top"],
            "stages": [{"id": "built", "geometry": {"faces": faces}, "requirements": COST,
                        "construction": CONSTRUCTION,
                        "object": {"isThumpable": False, "dismantable": False, "canPassThrough": True,
                                   "blockAllSquare": False},
                        "callbacks": {"onIsValid": LUA_GLOBAL + ".OnIsValid", "onCreate": LUA_GLOBAL + ".OnCreate"}}],
            "group": {"id": PREFIX + "marble", "name": "Marble Counter Tops",
                      "translationKey": "IGUI_WESimon_countertop_group", "level": level},
        })
    return out


_LUA = r'''-- AUTO-GENERATED by pz_craft_loops/simonmd_countertops.py -- do not edit by hand.
-- Marble counter tops (Raven Creek Buildworks). The built piece is a placeholder: OnCreate attaches the
-- top to the counter as its FIRST attached sprite (how vanilla draws counter overlays), so it draws over
-- the counter and under anything on it (a sink), then removes the placeholder. Tracked in KBW's
-- modData.KBWAttachedSprites, so KBW's "Remove ..." context option takes it off again.
-- Kahlua-safe: no next, goto, integer division or bitwise operators.
%(G)s = %(G)s or {}
local G = %(G)s

local PREFIX = "%(tileset)s_"
local FIRST, LAST = %(first)d, %(last)d
-- counters whose own art / depth differ from vanilla's get one of three other sets from our tileset
-- %(vtileset)s (index = set * 32 + colour * 8 + shape; set 0 = B, 1 = C3, 2 = C4; see simonmd_countertops.py).
-- VARIANTS[sheet][tile index] = set, from _countertop_scan.py. Counters not listed use the plain set.
local VPREFIX = "%(vtileset)s_"
-- custom-texture colours (note 115): CCOUNT colours in %(vtileset)s from index CFIRST, 32 tiles each (sets A, B, C3, C4)
local CFIRST, CCOUNT = %(cfirst)d, %(ccount)d
local VARIANTS = {
%(variants)s}
local SHAPES = {%(shapes)s}
local FACE_FACING = { w = "E", n = "S", e = "W", s = "N" }

-- copy index of one of our counter tops, else nil
local function topIndex(name)
    if type(name) ~= "string" then return nil end
    if string.sub(name, 1, string.len(PREFIX)) == PREFIX then
        local n = tonumber(string.sub(name, string.len(PREFIX) + 1))
        if n and n >= FIRST and n <= LAST then return n end
    elseif string.sub(name, 1, string.len(VPREFIX)) == VPREFIX then
        local m = tonumber(string.sub(name, string.len(VPREFIX) + 1))
        if m and m >= 0 and m < CFIRST then return FIRST + (m - math.floor(m / 32) * 32) end
        -- custom-texture colours (index CFIRST + colour * 32 + set * 8 + shape) count as colours after the marble ones
        if m and m >= CFIRST and m < CFIRST + 32 * CCOUNT then
            local r = m - CFIRST
            local c = math.floor(r / 32)
            return FIRST + 32 + c * 8 + (r - math.floor(r / 8) * 8)
        end
    end
    return nil
end
G.topIndex = topIndex

local function isCounter(object)
    local sprite = object and object:getSprite() or nil
    if not sprite or topIndex(sprite:getName()) then return false end
    local props = sprite:getProperties()
    return props ~= nil and props:has("container") and props:get("container") == "counter"
end

-- the counter on a square (the first one in the object list)
local function findCounter(square)
    if not square then return nil end
    local objects = square:getObjects()
    for i = 0, objects:size() - 1 do
        local object = objects:get(i)
        if isCounter(object) then return object end
    end
    return nil
end
G.findCounter = findCounter

-- shape offset (0-7) for a counter: its own Facing / corner group, else the player's rotation
local function shapeFor(counter, face)
    local props = counter:getSprite():getProperties()
    local facing = props:has("Facing") and props:get("Facing") or nil
    local shapes = facing and SHAPES[facing] or nil
    if shapes then
        local group = props:has("GroupName") and props:get("GroupName") or ""
        if string.find(group, "Corner", 1, true) then return shapes.corner end
        return shapes.straight
    end
    shapes = SHAPES[FACE_FACING[face or ""] or "E"]
    return shapes.straight
end
G.shapeFor = shapeFor

-- marble set a counter needs (0 B, 1 C3, 2 C4), nil = the plain set
local function variantSet(counter)
    local sprite = counter:getSprite()
    local name = sprite and sprite:getName() or nil
    if type(name) ~= "string" then return nil end
    local sheet, index = string.match(name, "^(.*)_(%%d+)$")
    local list = sheet and VARIANTS[sheet] or nil
    return list and list[tonumber(index)] or nil
end
G.variantSet = variantSet

function G.OnIsValid(params)
    return findCounter(params and params.square) ~= nil
end

function G.OnCreate(params)
    local part = params and params.thumpable or nil
    local square = part and part:getSquare() or nil
    local sprite = part and part:getSprite() or nil
    local n = sprite and topIndex(sprite:getName()) or nil
    local counter = findCounter(square)
    -- no counter any more: keep the placeholder (better than losing the materials)
    if not n or not counter then return nil end
    local colour = math.floor((n - FIRST) / 8) * 8
    local shape = shapeFor(counter, params.facing)
    local set = variantSet(counter)
    local name
    if colour >= 32 then
        -- custom-texture colour: set A (vanilla counters) is the plain one, B / C3 / C4 follow
        local base = CFIRST + math.floor((colour - 32) / 8) * 32
        name = VPREFIX .. tostring(base + shape)
        if set then
            local vname = VPREFIX .. tostring(base + (set + 1) * 8 + shape)
            local vtop = getSprite(vname)
            if vtop and vtop:getName() == vname then name = vname end
        end
    else
        name = PREFIX .. tostring(FIRST + colour + shape)
        if set then
            local vname = VPREFIX .. tostring(set * 32 + colour + shape)
            local vtop = getSprite(vname)
            if vtop and vtop:getName() == vname then name = vname end
        end
    end
    local top = getSprite(name)
    if not top then return nil end
    -- our top goes first; any other attached sprite (vanilla stains etc.) stays above it
    local list = ArrayList.new()
    list:add(top:newInstance())
    local old = counter:getAttachedAnimSprite()
    if old then
        for i = 0, old:size() - 1 do
            local instance = old:get(i)
            local parent = instance and instance:getParentSprite() or nil
            if not (parent and topIndex(parent:getName())) then list:add(instance) end
        end
    end
    counter:setAttachedAnimSprite(list)
    local data = counter:getModData()
    local tracked = {}
    for _, entry in ipairs(data.KBWAttachedSprites or {}) do
        if not topIndex(entry.sprite) then tracked[#tracked + 1] = entry end
    end
    tracked[#tracked + 1] = { sprite = name, buildableId = params.buildableId }
    data.KBWAttachedSprites = tracked
    -- the placeholder was only added on the server; clients never saw it
    square:RemoveTileObject(part)
    if isServer() then
        counter:transmitUpdatedSpriteToClients()
        counter:transmitModData()
    end
    return { objectAlreadyTransmitted = true }
end
'''


def write_lua(dest_path):
    import simonmd_custom_tops
    shapes = ", ".join('%s = { straight = %d, corner = %d }' % (f, v["straight"], v["corner"])
                       for f, v in sorted(sdf.CT_SHAPES.items()))
    first = sdf.CT_FIRST_COPY
    last = first + 8 * len(sdf.CT_COLOURS) - 1
    assert sdf.copy_name(sdf.CT_SHEET, sdf.CT_FIRST_SRC) == "%s_%d" % (sdf.COPY_TILESET, first)
    by_sheet = {}
    for si, (sname, _dy) in enumerate(TOPS_SETS):
        for sheet, idxs in variants()[sname].items():
            for i in idxs:
                by_sheet.setdefault(sheet, {})[i] = si
    vlua = ""
    for sh in sorted(by_sheet):
        entries = ", ".join("[%d] = %d" % (i, by_sheet[sh][i]) for i in sorted(by_sheet[sh]))
        vlua += '    ["' + sh + '"] = { ' + entries + ' },\n'
    lua = _LUA % {"G": LUA_GLOBAL, "tileset": sdf.COPY_TILESET, "first": first, "last": last, "shapes": " " + shapes + " ",
                  "vtileset": TOPS_TILESET, "variants": vlua, "cfirst": CUSTOM_FIRST, "ccount": len(simonmd_custom_tops.TEXTURES)}
    for bad in ("next(", "goto ", "//", "<<", ">>"):
        assert bad not in lua.replace("-- Kahlua-safe: no next, goto, integer division or bitwise operators.", ""), bad
    os.makedirs(os.path.dirname(dest_path), exist_ok=True)
    open(dest_path, "w", encoding="utf-8", newline="\n").write(lua)


WE_EXPANSION = (r"C:\Program Files (x86)\Steam\steamapps\workshop\content\108600\3733324672\mods"
                r"\World Essentials - Knox Buildworks Expansion")
WORK_EXP = r"c:\Users\josep\Kiro\zomboid\WE_submods\work\World Essentials - Knox Buildworks Expansion (our files only)"
# WE's own edit of the generated Lua (2026-11-24 update): RemoveTileObject(part) -> RemoveTileObject(part, false)
WE_EDITS = [("square:RemoveTileObject(part)", "square:RemoveTileObject(part, false)")]


def export_to_expansion(built_mod_root, log):
    """Hand-off copy into the Expansion work copy: our Lua change on top of WE's own KBWRavenCreek_CounterTops.lua
    (WE's file is copied in first; our generated file gets WE's edits re-applied and WE's CRLF line ends, so the diff
    against WE's file is only our change), plus the three new files of the tops tileset. built_mod_root = the Raven
    Creek build's mod folder (contains 42 and common)."""
    import shutil
    rel = os.path.join("42", "media", "lua", "shared", LUA_NAME)
    we_file = os.path.join(WE_EXPANSION, rel)
    dst = os.path.join(WORK_EXP, rel)
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    if not os.path.isfile(dst):
        shutil.copy2(we_file, dst)
    ours = open(os.path.join(built_mod_root, rel), encoding="utf-8", newline="").read()
    for old, new in WE_EDITS:
        assert old in ours, old
        ours = ours.replace(old, new)
    ours = ours.replace("\r\n", "\n").replace("\n", "\r\n")
    open(dst, "w", encoding="utf-8", newline="").write(ours)
    import difflib
    a = open(we_file, encoding="utf-8", newline="").read().splitlines()
    b = ours.splitlines()
    changed = sum(1 for ln in difflib.unified_diff(a, b, lineterm="", n=0) if ln[:1] in "+-" and ln[:3] not in ("+++", "---"))
    files = [os.path.join("42", "media", TOPS_TILEDEF_NAME + ".tiles"),
             os.path.join("42", "media", "texturepacks", TOPS_PACK + ".pack"),
             os.path.join("common", "media", "depthmaps", "DEPTH_%s.png" % TOPS_TILESET)]
    for f in files:
        d = os.path.join(WORK_EXP, f)
        os.makedirs(os.path.dirname(d), exist_ok=True)
        shutil.copy2(os.path.join(built_mod_root, f), d)
    log.append("  Expansion work copy: %s (%d changed lines vs WE's file) + %d tops-tileset files; mod.info lines for the dev: %s"
               % (LUA_NAME, changed, len(files), "; ".join(modinfo_lines())))
    export_defs_to_expansion(built_mod_root, log)


EXP_DEF_REL = os.path.join("42", "media", "KnoxBuildworks", "definitions", "raven_05_simonmd_countertops.json")
EXP_IG_UI_REL = os.path.join("42", "media", "lua", "shared", "Translate", "EN", "IG_UI.json")


def expansion_keys():
    """[(translation key, text)] of every counter-top buildable (the group key is WE's already)."""
    return [(b["translationKey"], b["displayName"]) for b in build()]


def insert_expansion_keys(log=None):
    """Insert our counter-top name keys into the Expansion work copy's IG_UI.json (WE's layout, only the missing
    keys). knox_vegetation.write_keys rewrites that file from WE's and calls this again."""
    import simonmd_elevators as sel
    n = sel._insert_json_lines(os.path.join(WORK_EXP, EXP_IG_UI_REL), expansion_keys())
    if log is not None:
        log.append("  Expansion IG_UI: %d counter-top keys added" % n)
    return n


def export_defs_to_expansion(built_mod_root, log):
    """WE's own raven_05_simonmd_countertops.json (tracked since the 2026-12-06b baseline addendum) + our buildables
    that WE does not have yet (the custom-texture tops, notes 115 / 119 / 122 / 127), plus their IG_UI name keys.
    WE keeps our ids (worldessentials.simonmd.countertop_<slug>), the group worldessentials.simonmd.countertop_marble
    and the key scheme IGUI_WESimon_countertop_<slug>, so ours are added as they are. WE's own 4 entries stay
    exactly as WE ships them (a difference to ours is reported, not applied); the file keeps WE's layout (CRLF,
    1-space indent, no trailing newline), checked by round-tripping WE's file unchanged."""
    import we_sync
    src = we_sync.track_expansion_file(EXP_DEF_REL, log)
    raw = open(src, "rb").read().decode("utf-8")
    doc = json.loads(raw)
    fmt = None
    for indent in (1, 2):
        for tail in ("", "\r\n"):
            for ea in (False, True):
                if json.dumps(doc, indent=indent, ensure_ascii=ea).replace("\n", "\r\n") + tail == raw:
                    fmt = (indent, ea, tail)
    assert fmt is not None, "WE raven_05 formatting changed; adjust export"
    ours = json.load(open(os.path.join(built_mod_root, "42", "media", "KnoxBuildworks", "definitions",
                                       os.path.basename(OUT)), encoding="utf-8"))["buildables"]
    we_by_id = {b["id"]: b for b in doc["buildables"]}
    merged, added, differ = [], 0, []
    for b in ours:
        if b["id"] in we_by_id:
            if we_by_id[b["id"]] != b:
                differ.append(b["id"])
            merged.append(we_by_id[b["id"]])
        else:
            merged.append(b)
            added += 1
    missing = [i for i in we_by_id if i not in {b["id"] for b in ours}]
    assert not missing, "WE has counter tops we no longer build: %s" % missing
    doc["buildables"] = merged
    out = json.dumps(doc, indent=fmt[0], ensure_ascii=fmt[1]).replace("\n", "\r\n") + fmt[2]
    dst = os.path.join(WORK_EXP, EXP_DEF_REL)
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    open(dst, "wb").write(out.encode("utf-8"))
    n_key = insert_expansion_keys()
    log.append("  Expansion work copy: raven_05_simonmd_countertops.json (WE's %d + %d of ours = %d; WE entries differing "
               "from ours, kept as WE's: %s), IG_UI keys added: %d"
               % (len(we_by_id), added, len(merged), differ or "none", n_key))


def main():
    out = build()
    ids = [b["id"] for b in out]
    assert len(ids) == len(set(ids))
    doc = {"schemaVersion": 1, "category": "Containers",
           "source": ("Simon MD marble counter tops (overlays_Simon_MD 56-87, art from Raven Creek's LCB42_SimonMDsTiles "
                      "pack, on our KBWRavenCreek copies): built onto an existing counter as an attached sprite "
                      "(KBWRavenCreek_CounterTops.lua). Costs first pass. Generated by "
                      "pz_craft_loops/simonmd_countertops.py."),
           "buildables": out}
    json.dump(doc, open(OUT, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    print("wrote %s (%d buildables)" % (OUT, len(ids)))


if __name__ == "__main__":
    main()
