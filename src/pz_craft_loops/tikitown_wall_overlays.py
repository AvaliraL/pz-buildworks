# -*- coding: utf-8 -*-
"""TikiTown lower walls + wall overlays from tiles 72-91 of 60 TikiTown wall sheets, five heights
(3/4, 2/3, 1/2, 1/3, 1/4) x panel / corner / pillar. Two separate versions (user, 2026-08-28):

  40_tikitown_lower_walls.json   LOWER WALLS   "Walls and Wall Finishes" / "<Type> Lower Walls"
      The pack tiles as the pack defines them: real low walls (wall type, WallWTrans/WallNTrans,
      HoppableW/N, WallSE). Built like our confirmed walls: panel = kind wall + W/N faces +
      cornerSprite/pillarSprite (White Glass Fence model); corner = the wall Corner model; pillar =
      the wall Pillar model. Like any wall they take the wall edge (on an existing wall they replace it).

  39_tikitown_wall_overlays.json WALL OVERLAYS "Decorations and Landscaping" / "<Type> Wall Overlays"
      OUR OWN COPIES of the same tiles (tileset KBWTikiTownWallOverlays, tiledef
      kbwtikitown_walloverlays 8179), carrying only overlay properties like KBW Vanilla Expanded's
      working lower-wall panels (walls_commercial_03_60/61/63: WallOverlay + attachedW/N/E). Map tiles
      are never changed. (Rev 2 stripped the PACK tiles at load instead: refused, because a tile
      patch changes every map-placed copy of the sprite too.) Panel = overlay against a wall;
      corner = walk-through prop + KBWCommunityCornerTrim.OnIsValid (walls on both W and N sides);
      pillar = walk-through prop.

Layout (identical on every sheet, tile data checked 2026-08-28): group base 72 = 3/4, 76 = 2/3,
80 = 1/2, 84 = 1/3, 88 = 1/4 (user-confirmed order); base+0 W panel, +1 N panel, +2 corner, +3 pillar.
Cost: the sheet's own wall recipe (21_tikitown_walls_accurate.json, piece 0) with material amounts,
time and xp scaled by the height (rounded up, at least 1); pillars half of that. Tools and skills
unchanged. Skipped: siding_burnt_01 (not in pack), wall_burnt_01 (burnt variant), the 1/2-high
pillars some sheets have. Copied tiles need a full game restart to load (like all new tile art).
"""
import hashlib
import io
import json
import math
import os
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

WALLS = r"c:\Users\josep\Kiro\zomboid\tikitown\21_tikitown_walls_accurate.json"
OUT_OVERLAYS = r"c:\Users\josep\Kiro\zomboid\tikitown\39_tikitown_wall_overlays.json"
OUT_WALLS = r"c:\Users\josep\Kiro\zomboid\tikitown\40_tikitown_lower_walls.json"
CORNER_ISVALID = "KBWCommunityCornerTrim.OnIsValid"   # shared OverlayGuard Lua (kbw_tilepatch)

OVERLAY_TILESET = "KBWTikiTownWallOverlays"
OVERLAY_PACK = "KBWTikiTownWallOverlays"
OVERLAY_TILEDEF_NAME = "kbwtikitown_walloverlays"
OVERLAY_TILEDEF_ID = 8179   # free (8170-8199 scanned 2026-08-28; 8178, 8180-8189 taken)

SHEETS = (["tikitown_walls_wood_01"]
          + ["tikitown_vanilla_walls_add_%02d" % i for i in range(1, 13)]
          + ["tikitown_vanilla_walls_add_bathroom_01"]
          + ["tikitown_walls_bathroom_%02d" % i for i in range(1, 5)]
          + ["tikitown_walls_brick_%02d" % i for i in range(1, 13)]
          + ["tikitown_walls_brick_purewhite", "tikitown_walls_brick_standard",
             "tikitown_walls_bricks_dirtywhite", "tikitown_walls_cement_01"]
          + ["tikitown_walls_decorative_%02d" % i for i in range(1, 6)]
          + ["tikitown_walls_interior_01", "tikitown_walls_metal_01", "tikitown_walls_metal_02",
             "tikitown_walls_plaster_01", "tikitown_walls_plaster_02"]
          + ["tikitown_walls_siding_%02d" % i for i in range(1, 5)]
          + ["tikitown_walls_stone_01", "tikitown_walls_stone_02"]
          + ["tikitown_walls_wallpaper_%02d" % i for i in range(1, 11)]
          # added 2026-11-08 (full-sheet pass): same 72-91 lower-wall block. APPENDED, never
          # inserted: a sheet's position fixes its copied overlay tile numbers.
          + ["tikitown_commercial_walls_add_%02d" % i for i in range(1, 4)])

FIRST = 72      # tiles 72..91 per sheet are copied, in order
PER_SHEET = 20

# (group base tile, id slug, label, height fraction), tallest first
HEIGHTS = [(72, "34", "3/4", 3 / 4.0), (76, "23", "2/3", 2 / 3.0), (80, "12", "1/2", 1 / 2.0),
           (84, "13", "1/3", 1 / 3.0), (88, "14", "1/4", 1 / 4.0)]

# props of our copies, by position in the group of 4 (W panel, N panel, corner, pillar)
_COPY_PROPS = [[(b"WallOverlay", b""), (b"attachedW", b"")],
               [(b"WallOverlay", b""), (b"attachedN", b"")],
               [(b"WallOverlay", b""), (b"attachedNW", b"")],
               [(b"WallOverlay", b""), (b"attachedSE", b"")]]


# The game allows at most 512 tiles per TILESET ("invalid number of tiles 1208, must be from 0 to
# 512", world load refused, 2026-11-08). The copies are split over several tilesets in the one
# .tiles file: 24 sheets x 20 tiles = 480 per tileset -> KBWTikiTownWallOverlays1..3.
SHEETS_PER_TILESET = 24
MAX_TILES_PER_TILESET = 512


def overlay_tileset(sheet_index):
    return "%s%d" % (OVERLAY_TILESET, sheet_index // SHEETS_PER_TILESET + 1)


def overlay_sprite(sheet, tile):
    """Our copy of <sheet>_<tile> (tile 72..91)."""
    i = SHEETS.index(sheet)
    return "%s_%d" % (overlay_tileset(i), (i % SHEETS_PER_TILESET) * PER_SHEET + (tile - FIRST))


# ---------------------------------------------------------------------------------------------
# GENERATED overlay tiles (user, 2026-08-28: "lets create these from our existing overlay set, but i also
# want to add the newburb walls as overlays of the same type. including the new upper band").
#  * TOP (1/4) band for every SHEETS entry: the sheet's full wall (tiles 0-3) minus its own 3/4 overlay
#    (72-75), so the two meet with no gap and no overlap (the 3/4 piece's top edge is 0.20 of the wall
#    height down; the tterika Paint Top Bands stop at 0.12). Tileset KBWTikiTownWallTops, index =
#    sheet position x 4 + role.
#  * NEWBURBS: the 10 clapboard sheets (tt_newburbs_walls_*) and the 16 interior paint colours
#    (tt_newburbs_interiors_01-04, 4 colours per sheet at 0 / 32 / 64 / 96) have no lower-wall block, so
#    their 3/4 .. 1/4 panels / corners / pillars + the top band are cut from their full wall (block
#    base + 0..3) with the TikiTown shapes (MASK_SHEET's 72-91; every sheet and both Newburbs sets have
#    the identical full-wall outline, checked 2026-08-28). Tilesets KBWTikiTownNewburbsOverlays1..2,
#    NB_PER_TILESET colours each, NB_PER_COLOUR tiles per colour: 5 heights x 4 roles, then the top band.
# Roles 0 W panel, 1 N panel, 2 corner (attachedNW), 3 pillar (attachedSE), as the copied block.
# APPEND only (positions fix sprite names).
TOP_TILESET = "KBWTikiTownWallTops"
TOP = ("top14", "Top 1/4", 1 / 4.0)          # (id slug, label, cost fraction)
NB_TILESET = "KBWTikiTownNewburbsOverlays"
NB_PER_COLOUR = len(HEIGHTS) * 4 + 4       # 24
NB_PER_TILESET = 13                        # 13 x 24 = 312 tiles
MASK_SHEET = "tikitown_walls_plaster_01"
NB_WALLS = r"c:\Users\josep\Kiro\zomboid\tikitown\28_tikitown_newburbs_walls_accurate.json"
NB_INTERIORS = r"c:\Users\josep\Kiro\zomboid\tikitown\27_tikitown_newburbs_interiors_accurate.json"
# (sheet, block base): colour blocks in tile order
NEWBURBS = ([(s, 0) for s in ("tt_newburbs_walls_01_white", "tt_newburbs_walls_04_warmgray",
                              "tt_newburbs_walls_05_red", "tt_newburbs_walls_06_orange",
                              "tt_newburbs_walls_07_redbrown", "tt_newburbs_walls_11_yellow",
                              "tt_newburbs_walls_14_blue", "tt_newburbs_walls_16_pink",
                              "tt_newburbs_walls_17_coolgray", "tt_newburbs_walls_18_black")]
            + [("tt_newburbs_interiors_%02d" % n, b) for n in range(1, 5) for b in (0, 32, 64, 96)])


def top_sprite(sheet, role):
    return "%s_%d" % (TOP_TILESET, SHEETS.index(sheet) * 4 + role)


def nb_sprite(colour, slot, role):
    """slot 0..4 = HEIGHTS index, 5 = top band."""
    ci = NEWBURBS.index(colour)
    return "%s%d_%d" % (NB_TILESET, ci // NB_PER_TILESET + 1, (ci % NB_PER_TILESET) * NB_PER_COLOUR + slot * 4 + role)


def generated_tiles():
    """[(copy sprite, RGBA image, props)] for the top bands and the Newburbs overlays, in tileset order."""
    import numpy as np
    from PIL import Image
    import kbw_tilepatch as k
    cache = os.path.join(os.path.dirname(os.path.abspath(__file__)), "_cache_walloverlays")
    need = {"%s_%d" % (s, t) for s in SHEETS for t in (0, 1, 2, 3, 72, 73, 74, 75)}
    need |= {"%s_%d" % (MASK_SHEET, t) for t in list(range(4)) + list(range(FIRST, FIRST + PER_SHEET))}
    need |= {"%s_%d" % (s, b + r) for s, b in NEWBURBS for r in range(4)}
    k._extract_from_pack(_TIKITOWN_PACK, need, cache)
    arr = lambda n: np.array(Image.open(os.path.join(cache, n + ".png")).convert("RGBA"))

    def cut(full, keep):
        out = full.copy()
        out[:, :, 3] = np.where(keep, full[:, :, 3], 0)
        return Image.fromarray(out, "RGBA")

    out = []
    for sh in SHEETS:
        for r in range(4):
            lower = arr("%s_%d" % (sh, 72 + r))[:, :, 3] > 0
            out.append((top_sprite(sh, r), cut(arr("%s_%d" % (sh, r)), ~lower), list(_COPY_PROPS[r])))
    masks = {(hi, r): arr("%s_%d" % (MASK_SHEET, base + r))[:, :, 3] > 0
             for hi, (base, _s, _l, _f) in enumerate(HEIGHTS) for r in range(4)}
    for colour in NEWBURBS:
        sh, b = colour
        for slot in range(len(HEIGHTS) + 1):
            for r in range(4):
                full = arr("%s_%d" % (sh, b + r))
                keep = masks[(slot, r)] if slot < len(HEIGHTS) else ~masks[(0, r)]
                out.append((nb_sprite(colour, slot, r), cut(full, keep), list(_COPY_PROPS[r])))
    return out


# ---------------------------------------------------------------------------------------------
# costs
def _scale(n, f):
    return max(1, int(math.ceil(n * f - 1e-9)))


def _scaled_requirements(req, f):
    out = json.loads(json.dumps(req))
    for inp in out.get("inputs", []):
        if inp.get("role") == "tool" and inp.get("mode") == "keep":
            continue
        if isinstance(inp.get("amount"), (int, float)):
            inp["amount"] = _scale(inp["amount"], f)
        if isinstance(inp.get("uses"), (int, float)):
            inp["uses"] = _scale(inp["uses"], f)
    return out


def _scaled_construction(con, f):
    out = json.loads(json.dumps(con))
    if isinstance(out.get("time"), (int, float)):
        out["time"] = max(60, int(round(out["time"] * f)))
    for skill, xp in list((out.get("xp") or {}).items()):
        out["xp"][skill] = max(5, int(round(xp * f)))
    return out


def _wall_sources():
    """sheet -> its primary wall buildable (piece 0) from the confirmed walls file."""
    d = json.load(open(WALLS, encoding="utf-8"))
    src = {}
    for b in d["buildables"]:
        try:
            spr = b["stages"][0]["geometry"]["faces"]["W"]["layers"][0]["rows"][0][0]
        except (KeyError, IndexError, TypeError):
            continue
        sheet = spr.rpartition("_")[0]
        if b.get("pieceClass") == "wall" and sheet not in src:
            src[sheet] = b
    return src


def _faces(sprites):
    return {fc: {"layers": [{"rows": [[s]]}]} for fc, s in sprites.items()}


def _style(wall):
    return (wall.get("group") or {}).get("name") or wall["displayName"]


def _family_name(style, label):
    """Naming pass (2026-08-28): one menu entry per sheet + piece type, heights inside it.
    ('Brick Wall - Style 1', 'Lower Wall Corner') -> 'Brick Lower Wall Corner - Style 1';
    ('Wall - Style 2', 'Wall Overlay') -> 'Wall Overlay - Style 2'."""
    prefix, sep, suffix = style.partition(" - ")
    mat = prefix[:-len("Wall")].strip() if prefix.endswith("Wall") else prefix
    name = ("%s %s" % (mat, label)).strip()
    return "%s - %s" % (name, suffix) if sep else name


def _type_word(wall):
    """'Brick Walls' -> 'Brick', 'Walls' -> '' ."""
    wsub = (wall.get("subcategory") or "Walls").strip()
    return "" if wsub == "Walls" else wsub.replace(" Walls", "")


# ---------------------------------------------------------------------------------------------
# LOWER WALLS (pack tiles, real walls)
_LW_PIECES = [  # (key, label, plural, cost factor, pieceClass)
    ("wall", "Lower Wall", "Lower Walls", 1.0, "wall"),
    ("corner", "Lower Wall Corner", "Lower Wall Corners", 1.0, "corner"),
    ("pillar", "Lower Wall Pillar", "Lower Wall Pillars", 0.5, "pillar"),
]


# shared OverlayGuard Lua (kbw_tilepatch): refuse an edge that already has a wall
_FREE_EDGE = {"wall": "KBWCommunityFreeEdge.OnIsValid", "corner": "KBWCommunityFreeEdge.OnIsValidCorner"}


def build_lower_walls():
    src = _wall_sources()
    builds, missing = [], []
    for sheet in SHEETS:
        wall = src.get(sheet)
        if not wall:
            missing.append(sheet)
            continue
        style, tw = _style(wall), _type_word(wall)
        sub = ("%s Lower Walls" % tw).strip()
        st0 = wall["stages"][0]
        for key, label, plural, cost, pclass in _LW_PIECES:
            gid = "worldessentials.tikitown.lowerwall.%s_%s" % (sheet, key)
            for base, hslug, hlabel, frac in HEIGHTS:
                f = frac * cost
                s = lambda o: "%s_%d" % (sheet, base + o)
                if key == "wall":
                    sprites, obj = {"W": s(0), "N": s(1)}, {
                        "isThumpable": True, "dismantable": True,
                        "cornerSprite": s(2), "pillarSprite": s(3)}
                elif key == "corner":
                    sprites, obj = {"W": s(2), "N": s(2)}, {"isThumpable": True, "dismantable": True}
                else:
                    sprites, obj = {"W": s(3), "N": s(3)}, {
                        "dismantable": True, "blockAllSquare": False, "canPassThrough": True,
                        "canBarricade": False, "isCorner": True}
                stage = {"id": "built", "geometry": {"faces": _faces(sprites)},
                         "requirements": _scaled_requirements(st0.get("requirements") or {}, f),
                         "construction": _scaled_construction(st0.get("construction") or {}, f),
                         "object": obj}
                for hk in ("health", "skillBaseHealth"):
                    if isinstance(st0.get(hk), (int, float)):
                        stage[hk] = max(10, int(round(st0[hk] * frac)))
                cb = dict(st0["callbacks"]) if isinstance(st0.get("callbacks"), dict) else {}
                # e.g. brick canBePlastered.OnCreate is kept. The panel and corner must not replace
                # a player-built wall on their edge (KBW swaps those out): refuse occupied edges.
                # The pillar is walk-through, so KBW never replaces with it; it may stand by walls.
                if key in _FREE_EDGE:
                    assert "onIsValid" not in cb, (sheet, cb)
                    cb["onIsValid"] = _FREE_EDGE[key]
                if cb:
                    stage["callbacks"] = cb
                slug = "%s_%s_%s" % (sheet, key, hslug)
                builds.append({
                    "id": "worldessentials.tikitown.lowerwall.%s" % slug,
                    "allowSpriteReuse": True,
                    "translationKey": "IGUI_WETiki_lowerwall_%s" % slug,
                    "displayName": "%s (%s)" % (_family_name(style, label), hlabel),
                    "category": "Walls and Wall Finishes",
                    "subcategory": sub,
                    "material": wall.get("material", "Wood"),
                    "iconSprite": sprites["W"],
                    "placement": {"kind": "wall", "requiresFloor": False},
                    "tags": ["tikitown", "drazion", "world-essentials", "lower-wall"],
                    "pieceClass": pclass,
                    "group": {"id": gid, "name": _family_name(style, label),
                              "translationKey": "IGUI_WETiki_lowerwall_%s_%s_group" % (sheet, key),
                              "level": 1},
                    "stages": [stage],
                })
    return {"schemaVersion": 1, "category": "Walls and Wall Finishes",
            "source": ("TikiTown wall sheets, tiles 72-91 as REAL low walls (pack tiles unchanged): "
                       "3/4, 2/3, 1/2, 1/3, 1/4 height wall / corner / pillar, 60 sheets. Cost = the "
                       "sheet's wall recipe scaled by height."),
            "buildables": builds}, missing


# ---------------------------------------------------------------------------------------------
# WALL OVERLAYS (our copied tiles)
_PANEL_PLACE = {"kind": "overlay", "needToBeAgainstWall": True}
_PROP_PLACE = {"kind": "object", "requiresFloor": False}
_OVERLAY_OBJ = {"isThumpable": False, "canPassThrough": True, "blockAllSquare": False, "dismantable": True}
# Overlay CORNERS build as a dismantlable IsoThumpable, not a prop (user, 2026-11-08): inside a
# PhunInteriors room the sledgehammer is blocked and vanilla Dismantle (ISDestroyCursor /
# ISMoveableSpriteProps) only accepts an IsoThumpable with isDismantable. KBW places a stage as a prop
# only when canPassThrough is true (KBWBuildingObject: o.isProp = ... or canPassThrough), so false
# here gives a thumpable. Safe for a corner: its N/W edges already carry the two walls it needs
# (KBWCommunityCornerTrim.OnIsValid), and the copy has no collide/solid flags. isThumpable stays false
# (zombies do not attack it; vanilla Dismantle does not need it). End caps / pillars stay props: they
# can stand at an open wall end, where a thumpable's edge would block the gap.
_CORNER_OBJ = {"isThumpable": False, "canPassThrough": False, "blockAllSquare": False, "dismantable": True}
_OV_PIECES = [  # (key, label, plural, {face: offset}, placement, cost factor)
    ("panel", "Wall Overlay", "Wall Overlays", {"W": 0, "N": 1}, _PANEL_PLACE, 1.0),
    ("corner", "Wall Overlay Corner", "Wall Overlay Corners", {"W": 2}, _PROP_PLACE, 1.0),
    ("pillar", "Wall Overlay Pillar", "Wall Overlay Pillars", {"W": 3}, _PROP_PLACE, 0.5),
]


def _overlay_piece(key, label, placement, cost, frac, hslug, hlabel, sprites, wall, gkey, sub):
    """One overlay buildable (panel / corner / pillar) at one height. gkey: the sheet / colour slug."""
    st0 = wall["stages"][0]
    style = _style(wall)
    f = frac * cost
    stage = {"id": "built", "geometry": {"faces": _faces(sprites)},
             "requirements": _scaled_requirements(st0.get("requirements") or {}, f),
             "construction": _scaled_construction(st0.get("construction") or {}, f),
             "object": dict(_CORNER_OBJ if key == "corner" else _OVERLAY_OBJ)}
    if key != "panel":
        stage["health"] = 150
    if key == "corner":
        stage["callbacks"] = {"onIsValid": CORNER_ISVALID}
    slug = "%s_%s_%s" % (gkey, key, hslug)
    return {
        "id": "worldessentials.tikitown.walloverlay.%s" % slug,
        "allowSpriteReuse": True,
        "translationKey": "IGUI_WETiki_walloverlay_%s" % slug,
        "displayName": "%s (%s)" % (_family_name(style, label), hlabel),
        "tooltipKey": "Tooltip_KBW_DecorativeWallFixture",
        "category": "Decorations and Landscaping",
        "subcategory": sub,
        "material": wall.get("material", "Wood"),
        "iconSprite": next(iter(sprites.values())),
        "placement": dict(placement),
        "tags": ["tikitown", "drazion", "world-essentials", "wall-overlay"],
        "pieceClass": "decoration",
        "group": {"id": "worldessentials.tikitown.walloverlay.%s_%s" % (gkey, key), "name": _family_name(style, label),
                  "translationKey": "IGUI_WETiki_walloverlay_%s_%s_group" % (gkey, key),
                  "level": 1},
        "stages": [stage],
    }


def _newburbs_sources():
    """(sheet, base) -> the Newburbs wall buildable for that colour (W face = <sheet>_<base>)."""
    out = {}
    for path in (NB_WALLS, NB_INTERIORS):
        for b in json.load(open(path, encoding="utf-8"))["buildables"]:
            if b.get("pieceClass") != "wall":
                continue
            try:
                spr = b["stages"][0]["geometry"]["faces"]["W"]["layers"][0]["rows"][0][0]
            except (KeyError, IndexError, TypeError):
                continue
            sh, _u, i = spr.rpartition("_")
            if (sh, int(i)) in NEWBURBS and (sh, int(i)) not in out:
                out[(sh, int(i))] = b
    return out


def build_overlays():
    src = _wall_sources()
    builds, missing = [], []
    for sheet in SHEETS:
        wall = src.get(sheet)
        if not wall:
            missing.append(sheet)
            continue
        sub = ("%s Wall Overlays" % _type_word(wall)).strip()
        for key, label, plural, faces, placement, cost in _OV_PIECES:
            for base, hslug, hlabel, frac in HEIGHTS:
                sprites = {fc: overlay_sprite(sheet, base + off) for fc, off in faces.items()}
                builds.append(_overlay_piece(key, label, placement, cost, frac, hslug, hlabel, sprites,
                                             wall, sheet, sub))
            # the top band that completes the 3/4 piece (generated_tiles), in the same card
            sprites = {fc: top_sprite(sheet, off) for fc, off in faces.items()}
            builds.append(_overlay_piece(key, label, placement, cost, TOP[2], TOP[0], TOP[1], sprites,
                                         wall, sheet, sub))
    nb_src = _newburbs_sources()
    for colour in NEWBURBS:
        wall = nb_src.get(colour)
        if not wall:
            missing.append("%s_%d" % colour)
            continue
        sub = ("%s Wall Overlays" % _type_word(wall)).strip()
        gkey = "%s_c%d" % colour
        slots = [(hi, base_slug, lab, fr) for hi, (_b, base_slug, lab, fr) in enumerate(HEIGHTS)]
        slots.append((len(HEIGHTS),) + TOP)
        for key, label, plural, faces, placement, cost in _OV_PIECES:
            for slot, hslug, hlabel, frac in slots:
                sprites = {fc: nb_sprite(colour, slot, off) for fc, off in faces.items()}
                builds.append(_overlay_piece(key, label, placement, cost, frac, hslug, hlabel, sprites,
                                             wall, gkey, sub))
    return {"schemaVersion": 1, "category": "Decorations and Landscaping",
            "source": ("TikiTown wall sheets, tiles 72-91 as WALL OVERLAYS on our own copied tiles "
                       "(KBWTikiTownWallOverlays, overlay-only props; pack tiles unchanged): 3/4 .. 1/4 "
                       "height panel / corner / pillar + a Top 1/4 band completing the 3/4 piece, 63 sheets; "
                       "the 26 Newburbs wall colours (clapboard + interior paint) cut to the same shapes. "
                       "Needs pack=KBWTikiTownWallOverlays + tiledef=kbwtikitown_walloverlays 8179 in mod.info."),
            "buildables": builds}, missing


# ---------------------------------------------------------------------------------------------
# copied tile art + tiledef
_TIKITOWN_PACK = (r"C:\Program Files (x86)\Steam\steamapps\workshop\content\108600\3046728955\mods"
                  r"\Drazions Tile Pack\common\media\texturepacks\tikitown_tiles.pack")
_PAGE = 2048


def _write_pack_multi(dest_path, tiles):
    """PZPK v1 texture pack with as many 2048x2048 pages as needed. tiles: [(name, RGBA Image)]."""
    from PIL import Image
    crops = []
    for name, im in tiles:
        bbox = im.getbbox() or (0, 0, 1, 1)
        crops.append((name, im.crop(bbox), bbox, im.size))
    # 2 px of transparent padding between sprites, as vanilla Tiles2x.pack and Drazion's tikitown_tiles.pack
    # (measured 2026-08-28). It was 1 px: zoomed out, the game samples the half-size copy of the page, where a
    # 1 px gap is gone and each sprite's edge blends with its neighbour. That drew a dashed line in the
    # neighbour's colour at every square-to-square seam of the Newburbs 3/4 and Top 1/4 overlays, whose
    # neighbours on the page are the lighter N-face tiles (user, in game 2026-08-28).
    pad = 2
    pages, cur, x, y, rowh = [], [], 0, 0, 0
    for name, c, bbox, full in crops:
        if x + c.width > _PAGE:
            x, y, rowh = 0, y + rowh + pad, 0
        if y + c.height > _PAGE:
            pages.append(cur)
            cur, x, y, rowh = [], 0, 0, 0
        cur.append((name, c, x, y, bbox, full))
        x += c.width + pad
        rowh = max(rowh, c.height)
    if cur:
        pages.append(cur)

    def s(v):
        b = v.encode("utf-8")
        return struct.pack("<i", len(b)) + b
    out = bytearray(b"PZPK") + struct.pack("<ii", 1, len(pages))
    for pi, placed in enumerate(pages):
        h = 1
        while h < max(py + c.height for _n, c, _x, py, _b, _f in placed):
            h *= 2
        page = Image.new("RGBA", (_PAGE, h), (0, 0, 0, 0))
        for name, c, px, py, bbox, full in placed:
            page.paste(c, (px, py))
        buf = io.BytesIO()
        page.save(buf, "PNG", optimize=True)
        out += s("%s%d" % (OVERLAY_PACK, pi)) + struct.pack("<ii", len(placed), 1)
        for name, c, px, py, bbox, full in placed:
            out += s(name) + struct.pack("<8i", px, py, c.width, c.height, bbox[0], bbox[1], full[0], full[1])
        png = buf.getvalue()
        out += struct.pack("<i", len(png)) + png
    os.makedirs(os.path.dirname(dest_path), exist_ok=True)
    open(dest_path, "wb").write(bytes(out))
    return len(pages), len(crops), len(out)


def write_overlay_assets(media_dir, common_media_dir=None):
    """Copy tiles 72-91 of every sheet into KBWTikiTownWallOverlays: pack + tiledef in media_dir.
    common_media_dir: also write the copies' tileDepthTextureAssignments.txt there
    (see _write_depth_assignments)."""
    from PIL import Image
    import kbw_tilepatch as k
    cache = os.path.join(os.path.dirname(os.path.abspath(__file__)), "_cache_walloverlays")
    names = ["%s_%d" % (sh, t) for sh in SHEETS for t in list(range(FIRST, FIRST + PER_SHEET)) + [0, 1, 2, 3]]
    k._extract_from_pack(_TIKITOWN_PACK, set(names), cache)
    tiles = []
    tilesets = {}    # tileset name -> {index: props}, in creation order
    source_of = {}   # copy sprite -> pack sprite (for depth assignments; not for mirrored art)

    def add(sprite, im, props, src=None):
        tsname, _sep, idx = sprite.rpartition("_")
        tilesets.setdefault(tsname, {})[int(idx)] = props
        tiles.append((sprite, im))
        if src:
            source_of[sprite] = src

    for sh in SHEETS:
        for t in range(FIRST, FIRST + PER_SHEET):
            im = Image.open(os.path.join(cache, "%s_%d.png" % (sh, t))).convert("RGBA")
            add(overlay_sprite(sh, t), im, list(_COPY_PROPS[(t - FIRST) % 4]), "%s_%d" % (sh, t))
    # soundproofing copies (tikitown-props-14): their own small tileset in the same file
    import tikitown_soundproof as sp
    sp_names = {"%s_%d" % (sp.SHEET, i) for i in sp.SOUNDPROOF_SRC}
    k._extract_from_pack(_TIKITOWN_PACK, sp_names, cache)
    _v, tts, _o = k._parse(open(k._TIKITOWN_TILES, "rb").read())
    sp_src = tts[sp.SHEET.encode()][6]
    for i in sp.SOUNDPROOF_SRC:
        im = Image.open(os.path.join(cache, "%s_%d.png" % (sp.SHEET, i))).convert("RGBA")
        add(sp.copy_sprite(i), im, sp.copy_props(i, sp_src[i]), "%s_%d" % (sp.SHEET, i))
    # mirrored props-14 tiles (Electrical Cabinet Generator's second facing): own tileset, same file
    import tikitown_props14 as p14
    from PIL import ImageOps
    m_names = {"%s_%d" % (p14.SHEET, i) for i in p14.MIRRORS}
    k._extract_from_pack(_TIKITOWN_PACK, m_names, cache)
    p14_src = tts[p14.SHEET.encode()][6]
    for i in p14.MIRRORS:
        im = Image.open(os.path.join(cache, "%s_%d.png" % (p14.SHEET, i))).convert("RGBA")
        # whole-tile left-right flip: the object stays centred on its square, only the facing changes
        add(p14.mirror_sprite(i), ImageOps.mirror(im), list(p14_src[i]))
    # tterika wall detailing (paint / wallpaper / cladding, file 43): own tilesets KBWTikiTownDetail1..3,
    # facing flag added by position (tikitown_wall_detailing). APPENDED after the tilesets above.
    import tikitown_wall_detailing as wd
    det = wd.copy_tiles()
    k._extract_from_pack(_TIKITOWN_PACK, {s for s, _c, _p in det}, cache)
    for src_name, copy_name, props in det:
        im = Image.open(os.path.join(cache, src_name + ".png")).convert("RGBA")
        add(copy_name, im, props, src_name)
    # tterika sewer ladder (file 45): own tileset KBWTikiTownLadders, ladder flags instead of the
    # pack's sheet-rope flags (ladders.py). APPENDED last so the tilesets above keep their ordinals.
    import ladders as lad
    l_names = {"%s_%d" % (lad.SHEET, i) for i in lad.LADDER_SRC}
    k._extract_from_pack(_TIKITOWN_PACK, l_names, cache)
    l_src = tts[lad.SHEET.encode()][6]
    for i in lad.LADDER_SRC:
        im = Image.open(os.path.join(cache, "%s_%d.png" % (lad.SHEET, i))).convert("RGBA")
        add(lad.copy_sprite(i), im, lad.copy_props(i, l_src[i]))
    # entertainment neon signs (file 47): own tileset KBWTikiTownEntertainment, light-switch wall
    # objects instead of WallOverlay sprites; mirrors flipped here (tikitown_entertainment). APPENDED.
    import tikitown_entertainment as ent
    from PIL import ImageOps
    e_tiles = ent.copy_tiles(tts)
    k._extract_from_pack(_TIKITOWN_PACK, {s for s, _c, _p, _m in e_tiles}, cache)
    for src_name, copy_name, props, mirrored in e_tiles:
        im = Image.open(os.path.join(cache, src_name + ".png")).convert("RGBA")
        if mirrored:   # no Drazion depth reuse for a flipped tile: the wall preset from its attach flag
            add(copy_name, ImageOps.mirror(im), props)
        else:
            add(copy_name, im, props, src_name)
    # Emblem neon signs (note 123, withdrawn: tikitown_xc3_neon.ENABLED is False): generated art, indexes 11..14 APPENDED to the same tileset
    import tikitown_xc3_neon as xc3
    xc3_unlit, xc3_lit = xc3.tile_defs()
    for copy_name, im, props in xc3_unlit:
        add(copy_name, im, props)
    # tterika lights (file 52): own tilesets KBWTikiTownLights + KBWTikiTownLights_on (lit art at the
    # same index), no streetlight flag, BlocksPlacement outdoors (tikitown_lighting). APPENDED last.
    import tikitown_lighting as tl
    lsrc = {"%s_%d" % (sh, s) for sh, s, _j in tl.LIGHT_COPIES}
    lsrc |= {"%s_on_%d" % (sh, s) for sh, s, _j in tl.LIGHT_COPIES if (sh, s) in tl.LIT_SOURCES}
    k._extract_from_pack(_TIKITOWN_PACK, lsrc, cache)

    def _has_on(name):
        p = os.path.join(cache, name + ".png")
        return os.path.isfile(p) and Image.open(p).convert("RGBA").getbbox() is not None
    for src_name, copy_name, props, on_src, on_copy in tl.copy_tiles(tts, _has_on):
        im = Image.open(os.path.join(cache, src_name + ".png")).convert("RGBA")
        # Drazion's depth assignment for the outdoor tiles (poles / heads -> vanilla street lights);
        # the indoor exit sign / long lamp have none (no attach flag, no assignment): no depth
        add(copy_name, im, props, src_name)
        if on_copy:
            add(on_copy, Image.open(os.path.join(cache, on_src + ".png")).convert("RGBA"), [], src_name)
    # generated top bands + Newburbs overlays (generated_tiles): own tilesets KBWTikiTownWallTops,
    # KBWTikiTownNewburbsOverlays1..2. APPENDED last; depth = the wall preset of their attach flag.
    for copy_name, im, props in generated_tiles():
        add(copy_name, im, props)
    # lit twins of the emblem signs: new tileset KBWTikiTownEntertainment_on, APPENDED last
    for copy_name, im, props in xc3_lit:
        add(copy_name, im, props)
    # bar cladding low panel (note 126): fixed copies of tikitown_furniture_02 41 / 40, own depth. APPENDED last.
    import tikitown_bar_cladding as bcl
    k._extract_from_pack(_TIKITOWN_PACK, bcl.src_names(), cache)
    bcl_art = {}
    for i, n in bcl.SRC.items():
        bcl_art[i] = bcl.fix_art(i, Image.open(os.path.join(cache, "%s_%d.png" % (bcl.SHEET, n))).convert("RGBA"))
        add(bcl.copy_sprite(i), bcl_art[i], [])
    # Black Half Wall (Green Glow), file 57 (2026-12-14): copies of whatthefun 0 / 1 with a soft green light,
    # own tileset KBWTikiTownGlowWalls (tikitown_decor_batch). APPENDED last; depth = the pack tile's.
    import tikitown_decor_batch as tdb
    g_tiles = tdb.copy_tiles(tts)
    k._extract_from_pack(_TIKITOWN_PACK, {s for s, _c, _p, _m in g_tiles}, cache)
    for src_name, copy_name, props, mirrored in g_tiles:
        im = Image.open(os.path.join(cache, src_name + ".png")).convert("RGBA")
        j = int(copy_name.rsplit("_", 1)[1])
        if mirrored:   # whole-tile flip; depth from the copy's attach flag (wall preset)
            im = ImageOps.mirror(im)
        if j in tdb.TRELLIS_SHIFT:   # upper trellis moved onto the ladder's own square (note 153)
            dx, dy = tdb.TRELLIS_SHIFT[j]
            moved = Image.new("RGBA", im.size, (0, 0, 0, 0))
            moved.paste(im, (dx, dy), im)
            add(copy_name, moved, props)
        elif mirrored:
            add(copy_name, im, props)
        else:
            add(copy_name, im, props, src_name)
    # OneLife graffiti (generated art on the wall plane, KBWTikiTownExtras 8-11); depth = the wall preset of its attach flag
    for copy_name, im, props in tdb.graffiti_tiles():
        add(copy_name, im, props)
    # LED wall lights centred on their wall (KBWTikiTownExtras 12-19); depth as the pack tile's
    k._extract_from_pack(_TIKITOWN_PACK, {"%s_%d" % (tdb.WTF, i) for _s, _c, n, w in tdb.LEDS for i in (n, w)}, cache)
    for copy_name, im, props, src_name in tdb.led_tiles(tts, cache):
        add(copy_name, im, props, src_name)
    # toilet roll holder moved onto its own wall edge (KBWTikiTownExtras 40 / 41); depth = the wall preset of the attach flag
    k._extract_from_pack(_TIKITOWN_PACK, {"%s_%d" % (tdb.P5, v[0]) for v in tdb.TOILET_ROLL.values()}, cache)
    for copy_name, im, props in tdb.toilet_roll_tiles(tts, cache):
        add(copy_name, im, props)
    # wall art centred on its wall (note 159, tt_centre_copies): KBWTikiTownExtras 34+ (appended); depth = the wall preset of the attach flag
    import tt_centre_copies as tcc
    k._extract_from_pack(_TIKITOWN_PACK, tcc.source_names(), cache)
    for copy_name, im, props in tcc.tiles(tts, cache):
        add(copy_name, im, props)
    # trim END pieces on both wall edges (note 160, tt_trim_ends): KBWTikiTownExtras 54+ (appended); depth = the wall preset of the attach flag
    import tt_trim_ends as tte
    k._extract_from_pack(_TIKITOWN_PACK, tte.source_names(), cache)
    for copy_name, im, props in tte.tiles(tts, cache):
        add(copy_name, im, props)
    # cleaned-up copies (note 152, tt_polish_copies): own tileset KBWTikiTownPolish with its OWN depth map. APPENDED last.
    import tt_polish_copies as tpc
    for copy_name, im, props, _cell in tpc.tiles():
        add(copy_name, im, props)
    # trim01 trims with their own wall-plane depth (note 163, tt_trim_depth): own tileset KBWTikiTownTrim + DEPTH_KBWTikiTownTrim.png. APPENDED last.
    import tt_trim_depth as ttd
    k._extract_from_pack(_TIKITOWN_PACK, ttd.source_names(), cache)
    for copy_name, im, props, _cell in ttd.tiles(tts, cache):
        add(copy_name, im, props)
    assert len({n for n, _im in tiles}) == len(tiles), "duplicate copied sprite names"
    npages, ntiles, size = _write_pack_multi(
        os.path.join(media_dir, "texturepacks", OVERLAY_PACK + ".pack"), tiles)
    cols = 8
    body = b""
    for ordinal, (tsname, by_index) in enumerate(tilesets.items(), 1):
        n = max(by_index) + 1
        rows = (n + cols - 1) // cols
        props = [by_index.get(j, []) for j in range(cols * rows)]
        if len(props) > MAX_TILES_PER_TILESET:
            raise RuntimeError("%s has %d tiles; the game allows %d per tileset"
                               % (tsname, len(props), MAX_TILES_PER_TILESET))
        # firstId: a unique ordinal per tileset within this file (as in the pack's own .tiles)
        body += k._ser_tileset([tsname.encode(), (tsname + ".png").encode(), cols, rows, ordinal,
                                cols * rows, props])
    blob = b"tdef" + struct.pack("<ii", 1, len(tilesets)) + body
    _v2, parsed, _o2 = k._parse(blob)
    assert all(t[5] <= MAX_TILES_PER_TILESET for t in parsed.values())
    open(os.path.join(media_dir, OVERLAY_TILEDEF_NAME + ".tiles"), "wb").write(blob)
    ndepth = _write_depth_assignments(common_media_dir, tilesets, source_of, explicit=lad.DEPTH_OF)
    if common_media_dir:
        art = {}
        for sprite, im in tiles:
            tsn, _sep, idx = sprite.rpartition("_")
            art.setdefault(tsn, {})[int(idx)] = im
        for tsn in OWN_DEPTH_TILESETS:
            if tsn not in tilesets:          # KBWTikiTownEntertainment_on: only the (removed) emblem signs used it
                continue
            nfill = write_own_depth(common_media_dir, tsn, tilesets[tsn], art[tsn])
            print("own depth %s: %d tiles, %d overhanging art px filled" % (tsn, len(tilesets[tsn]), nfill))
    if common_media_dir:
        print("bar cladding depth: %d art px filled" % bcl.write_depth(common_media_dir, bcl_art))
        print("polish copies depth: %d tiles" % tpc.write_depth(common_media_dir))
        print("trim copies depth: %d tiles" % ttd.write_depth(common_media_dir, tts, cache))
    print("wall overlay tiles: %d tiles in %d tilesets (%s), %d pages, pack %.1f MB; depth assignments %d" % (
        ntiles, len(parsed), ", ".join("%s=%d" % (n.decode(), t[5]) for n, t in parsed.items()),
        npages, size / 1048576.0, ndepth))
    return ntiles


MODINFO_LINES = ["pack=%s" % OVERLAY_PACK, "tiledef=%s %d" % (OVERLAY_TILEDEF_NAME, OVERLAY_TILEDEF_ID)]

# ---------------------------------------------------------------------------------------------
# depth for our copied tiles (user, 2026-11-08: an overlay corner drew over a fridge built on the
# same square). B42 sorts a sprite with the depth texture assigned to it in a mod's
# common/media/tileDepthTextureAssignments.txt. Drazion's pack assigns its normal wall tiles (0 W,
# 2 corner, 3 pillar) and the detailing sheets, but NOT the lower-wall block 72-91 we copy for file
# 39, and our copies have new sprite names anyway, so every copy had no depth at all. Panels did not
# show it (they hang on the host wall and use its depth); the free-standing corners and end caps
# were sorted like a loose object and drew over whatever stood on the square.
# Fix: assign each copy vanilla's own wall preset for its role, exactly as vanilla does for
# walls_interior_detailing_01 (0 -> _4, 1 -> _5, 2 -> _6, 3 -> _7):
_DEPTH_PRESET = {b"attachedW": "preset_depthmaps_01_4", b"attachedN": "preset_depthmaps_01_5",
                 b"attachedNW": "preset_depthmaps_01_6", b"attachedSE": "preset_depthmaps_01_7"}
DEPTH_ASSIGNMENTS = "tileDepthTextureAssignments.txt"
_PRESET_PNG = r"C:\Program Files (x86)\Steam\steamapps\common\ProjectZomboid\media\depthmaps\DEPTH_preset_depthmaps_01.png"

# Neon signs (file 47, user 2026-08-28: a gap in "Cheeky" and "GIRLS" once built; the placement
# ghost, drawn without depth, was fine). Their art overhangs the wall slab of the vanilla wall preset
# (Cheeky x1 = tile 19 reaches 16 px into the x0 square, GIRLS 30 reaches past its edge), and pixels
# with no depth are hidden. So these copies get their OWN depth texture DEPTH_<tileset>.png: each
# cell = its wall preset, plus the preset's wall plane (least-squares fit, about 0.5 / 255 error)
# extended under every art pixel outside the slab. No preset assignment for them.
OWN_DEPTH_TILESETS = ("KBWTikiTownEntertainment", "KBWTikiTownEntertainment_on")
# tilesets whose DEPTH_<tileset>.png is written by their own module (no assignments, no write_own_depth): note 152
CUSTOM_DEPTH_TILESETS = ("KBWTikiTownPolish", "KBWTikiTownTrim")     # note 163: the trim01 trims


def _plane(cell):
    """Least-squares plane v = a x + b y + c over the opaque pixels of a depth cell."""
    import numpy as np
    a = np.asarray(cell, dtype=float)
    ys, xs = np.nonzero(a[:, :, 3] == 255)
    A = np.stack([xs, ys, np.ones_like(xs)], axis=1).astype(float)
    sol, *_ = np.linalg.lstsq(A, a[ys, xs, 0], rcond=None)
    return sol


def write_own_depth(common_media_dir, tsname, by_index, images, cols=8):
    """<common_media_dir>/depthmaps/DEPTH_<tsname>.png (see OWN_DEPTH_TILESETS). by_index: index ->
    props (the attach flag picks the preset); images: index -> art. Returns the art pixels filled."""
    import numpy as np
    from PIL import Image
    pre = Image.open(_PRESET_PNG).convert("RGBA")
    cw, ch = 128, 256
    pcols = pre.size[0] // cw
    n = max(by_index) + 1
    rows = (n + cols - 1) // cols
    depth = Image.new("RGBA", (cols * cw, rows * ch), (0, 0, 0, 0))
    filled = 0
    for j, props in sorted(by_index.items()):
        preset = None
        for key, _v in props:
            preset = preset or _DEPTH_PRESET.get(key)
        if not preset:
            raise RuntimeError("%s_%d has no wall attach flag for its depth" % (tsname, j))
        pi = int(preset.rsplit("_", 1)[1])
        cell = pre.crop(((pi % pcols) * cw, (pi // pcols) * ch, (pi % pcols) * cw + cw, (pi // pcols) * ch + ch))
        a = np.array(cell)
        art = np.array(images[j].convert("RGBA"))[:, :, 3] > 0
        hole = art & (a[:, :, 3] == 0)
        if hole.any():
            ca, cb, cc = _plane(cell)
            ys, xs = np.nonzero(hole)
            v = np.clip(np.rint(ca * xs + cb * ys + cc), 0, 255).astype(np.uint8)
            a[ys, xs, 0] = a[ys, xs, 1] = a[ys, xs, 2] = v
            a[ys, xs, 3] = 255
            filled += len(xs)
        depth.paste(Image.fromarray(a, "RGBA"), ((j % cols) * cw, (j // cols) * ch))
    d = os.path.join(common_media_dir, "depthmaps")
    os.makedirs(d, exist_ok=True)
    depth.save(os.path.join(d, "DEPTH_%s.png" % tsname))
    return filled


# Glass walls (file 26, user 2026-11-24: a glass window drew over a pallet and a work-light pole
# standing in front of it). They use Drazion's own tikitown_walls_commercial_01..05 sprites, and his
# pack assigns depth only to tiles 0-3 of each sheet. The other blocks of 8 repeat the same roles
# (+0 WindowW, +1 WindowN, +2 corner, +3 WallSE; 8 / 9 door walls; 24-26 see-through walls) with no
# depth, so they drew flat over everything in front. Each tile our file 26 uses gets the vanilla wall
# preset for its flags, the presets vanilla uses for walls_commercial_01 (doors: _2 / _3).
# The same gap (audit _glass_depth_audit.py): file 51's storefront glass walls (walls_commercial_tterika_*,
# 288 of 336 sprites with no depth anywhere) and file 34's Newburbs windows (18 of 26).
GLASS_SHEETS = (["tikitown_walls_commercial_0%d" % i for i in range(1, 6)]
                + ["walls_commercial_tterika_0%d" % i for i in (1, 2, 3, 4, 5, 7, 8)]
                + ["tikitown_newburbs_windows_01"])
GLASS_DEFINITIONS = ["26_tikitown_glass.json", "26_tikitown_glass_accurate.json",
                     "51_tikitown_commercial_glass_walls.json",
                     "34_tikitown_newburbs_windows.json", "34_tikitown_newburbs_windows_accurate.json"]
_GLASS_SPRITE_RE = r"(?:tikitown_walls_commercial_0[1-5]|walls_commercial_tterika_0[1-8]|tikitown_newburbs_windows_01)_\d+"
_GLASS_PRESET = [(b"DoorWallW", "preset_depthmaps_01_2"), (b"DoorWallN", "preset_depthmaps_01_3"),
                 (b"DoorWallWTrans", "preset_depthmaps_01_2"), (b"DoorWallNTrans", "preset_depthmaps_01_3"),
                 (b"CornerNorthWall", "preset_depthmaps_01_6"),
                 (b"WallNWTrans", "preset_depthmaps_01_6"), (b"WallNW", "preset_depthmaps_01_6"),
                 (b"WallSE", "preset_depthmaps_01_7"),
                 (b"WindowW", "preset_depthmaps_01_4"), (b"WallWTrans", "preset_depthmaps_01_4"),
                 (b"WallW", "preset_depthmaps_01_4"),
                 (b"WindowN", "preset_depthmaps_01_5"), (b"WallNTrans", "preset_depthmaps_01_5"),
                 (b"WallN", "preset_depthmaps_01_5")]


def glass_depth_assignments(definition_paths, drazion_assigned):
    """{sprite: preset} for the Drazion glass-wall / window sprites the GLASS_DEFINITIONS use that have
    a wall flag and no depth of Drazion's. Sprites with no wall flag (decor layers) are left alone."""
    import re
    import kbw_tilepatch as k
    import json
    pat = re.compile(_GLASS_SPRITE_RE)
    faces = {}                                   # sprite -> faces it is built on (W / N)
    for path in definition_paths:
        for b in json.load(open(path, encoding="utf-8-sig"))["buildables"]:
            for st in b.get("stages", []):
                for face, fd in ((st.get("geometry") or {}).get("faces") or {}).items():
                    for layer in fd.get("layers", []):
                        for row in layer.get("rows", []):
                            for cell in row:
                                if isinstance(cell, str) and pat.fullmatch(cell):
                                    faces.setdefault(cell, set()).add(face)
    _v, ts, _o = k._parse(open(k._TIKITOWN_TILES, "rb").read())
    out = {}
    for name in sorted(faces):                   # icon-only sprites are never placed: skipped
        if name in drazion_assigned:
            continue
        sheet, idx = name.rsplit("_", 1)
        props = {kk for kk, _vv in ts[sheet.encode()][6][int(idx)]}
        preset = None
        for flag, p in _GLASS_PRESET:
            if flag in props:
                preset = p
                break
        if not preset and len(faces[name]) == 1:
            # no direction flag (Tterika's N glass walls carry only WindowLocked; Newburbs window
            # objects; flagless frame pieces): the face it is built on decides. Window objects take
            # vanilla's window depth, like fixtures_windows_01; everything else the wall preset.
            face = list(faces[name])[0]
            if sheet == "tikitown_newburbs_windows_01" and b"WindowLocked" in props:
                preset = {"W": "fixtures_windows_01_0", "N": "fixtures_windows_01_1"}.get(face)
            else:
                preset = {"W": "preset_depthmaps_01_4", "N": "preset_depthmaps_01_5"}.get(face)
        if preset:
            out[name] = preset
    return out


def _write_depth_assignments(common_media_dir, tilesets, source_of=None, explicit=None):
    """<common_media_dir>/tileDepthTextureAssignments.txt for every copied tile with a wall role.
    source_of: copy sprite -> pack sprite, to reuse Drazion's own assignment where it has one.
    explicit: copy sprite -> depth sprite, wins over both (e.g. ladders -> vanilla sewer ladder)."""
    if not common_media_dir:
        return 0
    os.makedirs(common_media_dir, exist_ok=True)
    geo = os.path.join(common_media_dir, "tileGeometry.txt")
    if not os.path.isfile(geo):   # the test bundle already has one (Community depth fixes): keep it
        open(geo, "w", encoding="utf-8").write("tileGeometry\n{\n    VERSION = 2,\n}\n")
    dz = {}
    p = os.path.join(os.path.dirname(os.path.dirname(_TIKITOWN_PACK)), DEPTH_ASSIGNMENTS)
    if source_of and os.path.isfile(p):
        for line in open(p, encoding="utf-8", errors="replace"):
            m = line.strip().rstrip(",").split("=")
            if len(m) == 2:
                dz[m[0].strip()] = m[1].strip()
    lines = []
    for tsname, by_index in tilesets.items():
        if tsname in OWN_DEPTH_TILESETS or tsname in CUSTOM_DEPTH_TILESETS:   # depth from DEPTH_<tileset>.png instead
            continue
        for j in sorted(by_index):
            name = "%s_%d" % (tsname, j)
            preset = None
            for key, _v in by_index[j]:
                preset = preset or _DEPTH_PRESET.get(key)
            if source_of and name in source_of and source_of[name] in dz:
                preset = dz[source_of[name]]        # e.g. soundproof / props copies
            if explicit and name in explicit:
                preset = explicit[name]
            if preset:
                lines.append("    %s = %s," % (name, preset))
    # Drazion glass-wall / window sprites (see GLASS_SHEETS), from the project's TikiTown definitions
    glass_defs = [os.path.join(r"c:\Users\josep\Kiro\zomboid\tikitown", f) for f in GLASS_DEFINITIONS]
    glass_defs = [f for f in glass_defs if os.path.isfile(f)]
    if glass_defs:
        if not dz and os.path.isfile(p):
            for line in open(p, encoding="utf-8", errors="replace"):
                m = line.strip().rstrip(",").split("=")
                if len(m) == 2:
                    dz[m[0].strip()] = m[1].strip()
        for name, preset in sorted(glass_depth_assignments(glass_defs, dz).items()):
            lines.append("    %s = %s," % (name, preset))
    out = os.path.join(common_media_dir, DEPTH_ASSIGNMENTS)
    if os.path.isfile(out):
        # ours from an earlier build is fine to replace; anything else must be merged by hand
        names = [l.split("=")[0].strip() for l in open(out, encoding="utf-8") if "=" in l and "VERSION" not in l]
        foreign = [n for n in names if not n.startswith(tuple(tilesets) + tuple(GLASS_SHEETS))]
        if foreign:
            raise RuntimeError("%s holds other entries (%s); merge instead of overwriting" % (out, foreign[:3]))
    open(out, "w", encoding="utf-8").write(
        "tileDepthTextureAssignments\n{\n    VERSION = 1,\n%s\n}\n" % "\n".join(lines))
    return len(lines)


def main():
    for build, out in ((build_overlays, OUT_OVERLAYS), (build_lower_walls, OUT_WALLS)):
        doc, missing = build()
        ids = [b["id"] for b in doc["buildables"]]
        assert len(ids) == len(set(ids)), "duplicate ids"
        # Write the buildables in a fixed pseudo-random order (md5 of the id), NOT generation order.
        # KBW's Registry:list() sorts every buildable by id with Kahlua's table.sort: a recursive
        # first-element-pivot quicksort whose recursion depth explodes on ordered runs. Kahlua
        # tables keep insertion order (LinkedHashMap), so these 900-entry families went in as
        # long ordered runs and pushed the depth past Kahlua's 3000-slot stack: "Stack overflow"
        # in partition_comp, KBW never finished loading (2026-11-08). Simulated depth: 482 in
        # generation order, 82 in this order (same as KBW + VE alone). Menu order is unaffected:
        # KBW sorts group members by level, then id.
        doc["buildables"].sort(key=lambda b: hashlib.md5(b["id"].encode("utf-8")).hexdigest())
        json.dump(doc, open(out, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
        print("wrote %s (%d buildables)" % (out, len(ids)))
        if missing:
            print("MISSING wall source for: %s" % missing)


if __name__ == "__main__":
    main()
