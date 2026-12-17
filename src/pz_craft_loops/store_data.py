# -*- coding: utf-8 -*-
"""Piece catalogue for the Dylan store sheets (user, 2026-12, note 92): DylansBar01 0 / 1 (neon beer mug sign),
DarthGunStore 36-39 (2-wide shop shelf + fill overlays) and Bookies_Store (whole sheet), all from the Community
pack's `dylanstiles` (DTilesPack).

Data only (no imports from kbw_tilepatch; kbw_tilepatch reads tabletop_names()). store_assets.py builds the art /
tiledef / depth / overlay Lua, store_sheets.py the definitions (files 81, 82).

Why copies: Fort Waterfront B42 registers a DIFFERENT `dylanstiles` (same tiledef number as the Community pack),
and its DylansBar01 / Bookies_Store / DarthGunStore tilesets differ from the Community ones (DylansBar01 is 8 x 8 there,
8 x 6 here; fewer tiles carry properties). Raw names would therefore draw the wrong tiles on a server with both.
Our own tileset KBWCommunityStore (tiledef 8170) is immune.

Orientation: a tile's Facing is where its front points; KBW face = opposite (Facing S -> face N, E -> W).
Keys are (sheet, source index); source index + 1000 = left-right mirror of the tile.

Copy numbering is by first use, in the order of PIECES, then the overlays. APPEND NEW PIECES AT THE END ONLY, so no
existing copy index moves (pieces built in a world keep their sprites).
"""
TILESET = "KBWCommunityStore"
ON_TILESET = TILESET + "_on"        # lit art of the neon sign, same index (HasLightOnSprite)
PACK = "KBWCommunityStore"
TILEDEF_NAME = "kbwcommunity_store"
TILEDEF_ID = 8170                   # free: 8170-8172 unused by every installed mod.info and every builder; 8173 = elevator
MODINFO_LINES = ["pack=%s" % PACK, "tiledef=%s %d" % (TILEDEF_NAME, TILEDEF_ID)]
LUA_NAME = "KBWCommunity_StoreOverlays.lua"

MIRROR = 1000
OPP = {"N": "S", "S": "N", "E": "W", "W": "E"}
BAR, GUN, BOOK = "DylansBar01", "DarthGunStore", "Bookies_Store"

# Neon beer sign light: mean of the bright saturated pixels of tiles 0 / 1 is (180, 79, 79) = a muted red; scaled so the
# strongest channel is 255 -> (255, 112, 112). The pack's own value (255, 200, 200) is nearly white.
NEON_RGB = (255, 0, 0)              # note 125: lantern rule, art hue 0 kept (was 255 / 112 / 112)
NEON_RADIUS = 6
NEON_DIM = 0.45                     # unlit art = the pack art x this (Simon MD's Tsargate lamp / disco ball use the same)

NEON_DEPTH_BIAS = 12                # note 99: wall-plane depth, this much nearer than the bare wall (= GUNRACK_DEPTH_BIAS)
# note 99 (user): the BOOKIES sign sat on the LOW part of the wall; the art is moved UP by this many rows so the gap between
# the sign's top and the wall top equals the old gap between its bottom and the wall bottom (measured on a vanilla wall,
# composite store/_bookies_sign_raised.png: tightest gaps top 119 / bottom 5 rows -> shift 114; no art row leaves the tile)
SIGN_SHIFT_UP = 114
SHIFTED = {(BOOK, i): SIGN_SHIFT_UP for i in range(6)}      # Bookies_Store 0-5 = the 3-wide sign
# BLOCKTRASHER Wall Letters (Block_Trasher 32-34 W, 35-37 N; user, in game 2026-12-14: "should be at the top of the wall"):
# raised as far as the tile allows (the art of 34 / 35 then starts at row 0; gaps to the wall top were 146 W / 144 N, now ~26,
# measured _bt_sign_scan.py). The same shift for the three tiles of a face keeps the letters in line.
SHIFTED.update({("Block_Trasher", i): 120 for i in (32, 33, 34)})
SHIFTED.update({("Block_Trasher", i): 117 for i in (35, 36, 37)})
# BLOCKTRASHER Wall Sign (3 Wide) (Block_Trasher 16-18 W, 19-21 N; user, 2026-12-14: "can we raise the 3 wide blocktrasher wall
# sign"): gaps to the wall top were 64 W / 52 N rows (_bt_sign_scan.py); raised to a ~5 row gap. The tiles' own top rows allow
# 60 W / 57 N (_bt_sign_raise.py), so no art row is lost.
SHIFTED.update({("Block_Trasher", i): 59 for i in (16, 17, 18)})
SHIFTED.update({("Block_Trasher", i): 47 for i in (19, 20, 21)})
# note 102 (user): the last letter of the BOOKIES sign stuck out past the end of its wall (W face: the "S" 28 px past the north
# square's wall line; N face: the "B" 23 px past the west end). The art is 216 / 218 px long along the wall, the 3 wall squares
# are 193 px: it cannot be shifted in, so the whole sign is compressed ALONG THE WALL PLANE (a scale of the 3-tile composite
# along the wall direction, x and the wall slope together) to fit the wall: [lo, hi] = the wall's x range on the 3 squares
# (absolute x, tile k at 64 k) with a 2 px margin. group -> (tile keys by k, wall slope s = screen dy per dx, per-tile dy, lo, hi)
WALL_FIT = {
    "W": ([(BOOK, 0), (BOOK, 1), (BOOK, 2)], -0.5, -32, 2, 191),     # vanilla W wall x 0..65 per tile; k = 0 is the SOUTH square
    "N": ([(BOOK, 3), (BOOK, 4), (BOOK, 5)], 0.5, 32, 62, 251),      # vanilla N wall x 60..125 per tile; k = 0 is the WEST square
    # Ivy Garden Art Frame (file 84, note 102): the art is 77 / 81 px wide, the wall square 65 / 66: 11 / 13 px of the frame (and of
    # its pack depth) lay over the neighbouring square. One tile each (G2 38 = face W, G2 39 = face N).
    "IVY_W": ([("DylansGardenStuff02", 38)], -0.5, -32, 1, 64),
    "IVY_N": ([("DylansGardenStuff02", 39)], 0.5, 32, 61, 124),
}
# pieces whose depth is the wall plane of their own edge, WALL_PLANE_BIAS nearer (note 99 neon sign, note 102 ivy frame);
# the pack's own depth cell is not used for them
WALL_PLANE_SLUGS = {"garden.ivy_frame"}
FIT_OF = {key: (g, k) for g, (keys, *_r) in WALL_FIT.items() for k, key in enumerate(keys)}

PIECES = []
# note 103: garden pieces that were floor art and became table-top pieces. Their art is raised like a table-top piece (vanilla draws a
# Surface-34 piece 68 px higher than the same piece on the floor): TT_RECENTRE = kbw_tilepatch._dylan_recentre (centred pieces),
# TT_RAISE = moved up 2 x 34 px only (the stacked pots stand in a corner of the square, centring would make A and B identical).
TT_RECENTRE = {"garden.potted_shrub_olive", "garden.potted_shrub_pink", "garden.potted_shrub_large", "garden.potted_shrub_silver",
               "garden.potted_shrub_golden", "garden.empty_pot"}
TT_RAISE = {"garden.stacked_pots_a", "garden.stacked_pots_b"}
# note 99 (user): walk-through although the pack tile has solidtrans (pieces whose pack solidtrans is dropped on purpose)
WALK_SLUGS = {"garden.wheelbarrow", "garden.step_ladder", "garden.bicycle_orange", "garden.bicycle_red", "garden.bicycle_green"}


def piece(file, slug, name, cat, sub, faces, kind, cost, cont=None, high=False, tags=(), surface=None,
          group=None, src=False, solid=False):
    """faces: {KBW face: key | [[key, ...], ...]} (rows north -> south on a W / E face, west -> east on N / S).
    group / src / solid are for the garden pieces (note 95): group = (id, name) card, src = tile properties copied from the
    pack tile (store_assets.tile_props), solid = blocks the square (the pack's solidtrans)."""
    norm = {}
    for f, t in faces.items():
        norm[f] = [[t]] if isinstance(t, tuple) else [list(r) for r in t]
    PIECES.append(dict(file=file, slug=slug, name=name, cat=cat, sub=sub, faces=norm, kind=kind, cost=cost,
                       cont=cont, high=high, tags=list(tags), surface=surface, group=group, src=src, solid=solid))


def m(key):
    """The left-right mirror of a tile key."""
    return (key[0], key[1] + MIRROR)


FA = "Furniture and Appliances"
DEC = "Decorations and Landscaping"
CONT = "Containers"
SHELF = ("shelves", 40)             # pack: container "shelves", ContainerCapacity 40 on every store shelf tile

# ---------------------------------------------------------------------------------------------
# File 81: DylansBar01 neon sign + DarthGunStore shelf
# DylansBar01 0 (Facing S, attachedN) and 1 (Facing E, attachedW) are one neon beer mug sign seen on the two wall
# directions (not off / on). There is no lit art, so: unlit = the pack art dimmed (x NEON_DIM), lit = the pack art
# (KBWCommunityStore_on_<i>), as Simon MD's Tsargate lamp and disco ball.
piece("81", "neon_beer_sign", "Neon Beer Mug Sign", DEC, "Neon Signs", {"N": (BAR, 0), "W": (BAR, 1)}, "neon", "neon")
# DarthGunStore 38 / 39: one 2-wide shelf, Facing S (38 west with the left end panel, 39 east with the right one).
# The other orientation is the whole-picture mirror (the pack's own E pair of the same shelf in Bookies_Store, 15 over
# 14, is the mirror of 12 / 13 the same way): north square = mirror(38), south square = mirror(39).
piece("81", "gun_store_shelf", "Gun Store Shelf (2 Wide)", CONT, "Shelves",
      {"N": [[(GUN, 38), (GUN, 39)]], "W": [[m((GUN, 38))], [m((GUN, 39))]]}, "cont", "wood_cont", cont=SHELF,
      tags=("reinforce",))

# ---------------------------------------------------------------------------------------------
# File 82: Bookies_Store (the whole sheet is a bookstore: shelves, display pieces, signs, plus their fill overlays)
B = lambda i: (BOOK, i)
# 0-2 W wall / 3-5 N wall: one 3-tile "BOOKIES" sign, read left to right on screen (B + half the book, the book + K,
# IES). Along a W wall the screen's right is NORTH, so tile 2 is the north square; along a N wall right is EAST.
piece("82", "bookies_sign", "BOOKIES Wall Sign (3 Wide)", DEC, "Signs",
      {"W": [[B(2)], [B(1)], [B(0)]], "N": [[B(3), B(4), B(5)]]}, "wall", "decor", high=True)   # note 99: art at the top of the wall
piece("82", "quiet_sign", "Quiet Please Wall Sign", DEC, "Signs", {"N": B(32), "W": B(33)}, "wall", "decor")
piece("82", "notice_poster", "Store Notice Poster", DEC, "Posters", {"N": B(34), "W": B(35)}, "wall", "decor", high=True)
piece("82", "sale_sign", "Big Sale Sign", DEC, "Signs", {"N": B(62), "W": B(63)}, "wall", "decor", high=True)
# 6 / 7: stacks of storage boxes drawn at counter height. The pack gives them ContainerCapacity 15 but NO container type,
# so they are not containers in the pack either: table-top decoration.
piece("82", "storage_boxes", "Stacked Storage Boxes", DEC, "Boxes", {"N": B(6), "W": B(7)}, "tt", "decor", surface=34)
# 22 / 23: dark wood bookcase (S / E). Overlays 20 / 21.
piece("82", "dark_bookcase", "Dark Wood Bookcase", CONT, "Shelves", {"N": B(22), "W": B(23)}, "cont", "wood_cont",
      cont=SHELF, tags=("reinforce",))
# 26 / 27: stepped book display stand (S / E). Overlays 24 / 25.
piece("82", "display_stand", "Book Display Stand", CONT, "Shelves", {"N": B(26), "W": B(27)}, "cont", "wood_cont",
      cont=SHELF, tags=("reinforce",))
# 30 / 31 open cardboard bin, 38 / 39 blue bin (S / E; both with the loose-books overlays 28 / 29)
piece("82", "cardboard_bin", "Cardboard Book Bin", CONT, "Crates", {"N": B(30), "W": B(31)}, "cont", "crate_cont",
      cont=SHELF, tags=("reinforce",))
piece("82", "blue_bin", "Blue Book Bin", CONT, "Crates", {"N": B(38), "W": B(39)}, "cont", "crate_cont",
      cont=SHELF, tags=("reinforce",))
# 42 / 43: book display table with a drawer-less shelf under it (S / E). Overlays 40 / 41.
piece("82", "display_table", "Book Display Table", CONT, "Shelves", {"N": B(42), "W": B(43)}, "cont", "wood_cont",
      cont=SHELF, tags=("reinforce", "table"))
# 60 / 61: grey metal shelf end unit with a cream top (S / E). Overlays 56-59.
piece("82", "metal_shelf_end", "Grey Metal Store Shelf End", CONT, "Shelves", {"N": B(60), "W": B(61)}, "cont",
      "metal_cont", cont=SHELF, tags=("reinforce",))
# 36: "Books for Charity" drop box. The pack has ONE orientation (S; 37 is an empty cell). Its lettering is on the
# art, so a mirror would print it backwards: single facing only.
piece("82", "charity_box", "Books for Charity Drop Box", CONT, "Shelves", {"N": B(36)}, "cont", "metal_cont",
      cont=SHELF, tags=("reinforce",))

# ---------------------------------------------------------------------------------------------
# Files 83 / 84 (note 95): DylansGardenStuff01 / 02, the garden sheets that were left out in note 72 (Fort Waterfront
# clash). APPENDED AFTER ALL EARLIER PIECES, so the copy indexes of files 81 / 82 do not move. Built by garden_sheets.py.
# Tile properties are copied from the pack tile (src=True, store_assets.tile_props); solid = the pack's solidtrans.
# Already built from WE's WECommunity_* copies (files 41 / 44), NOT rebuilt: GardenStuff01 8-11, 18 (crates),
# GardenStuff02 8-13 (trellis walls). Not built: GardenStuff01 14 / 15 / 47 and 02 ... have no art in the pack.
G1, G2 = "DylansGardenStuff01", "DylansGardenStuff02"
VEG, FEN = "Vegetation", "Fencing"
DECO = "Decorations and Landscaping"


def g1(i):
    return (G1, i)


def g2(i):
    return (G2, i)


def gp(file, slug, name, cat, sub, faces, kind, cost, group=None, solid=False, high=False):
    piece(file, "garden." + slug, name, cat, sub, faces, kind, cost, high=high, group=group, src=True, solid=solid,
          surface=34 if kind == "tt" else None)


# --- file 83: planters and plants (Vegetation) ---
# Wooden plant crates (G1 19-31; the addon's PlantCrateRecipe). 19 / 21 are two crates high.
# note 103 (user): one card for every plant crate (the stacked ones and the table-top Small Plant Crate too)
_pcr = ("plant_crates", "Plant Crates")
_stk = _pcr
gp("83", "stacked_crate_soil", "Stacked Soil Crates", VEG, "Plant Crates", {"N": g1(19)}, "gfloor", "plant_crate", _stk, True)
gp("83", "stacked_crate_marigold", "Stacked Marigold Crates", VEG, "Plant Crates", {"N": g1(21)}, "gfloor", "plant_crate", _stk, True)
for _i, _s, _n in ((20, "soil", "Soil"), (22, "round_shrub", "Round Shrub"), (23, "tall_shrub", "Tall Shrub"),
                   (24, "herbs", "Herbs"), (25, "berry_bush", "Berry Bush"), (26, "leafy_herbs", "Leafy Herbs"),
                   (27, "foxglove", "Foxglove"), (28, "cabbage", "Cabbage"), (29, "sprouts", "Sprouts"),
                   (30, "pink_flowers", "Pink Flowers"), (31, "blue_flowers", "Blue Flowers")):
    gp("83", "plant_crate_" + _s, "Plant Crate (%s)" % _n, VEG, "Plant Crates", {"N": g1(_i)}, "gfloor", "plant_crate", _pcr, True)
# Shrub planters: brick box (G2 2), box with a sign (14 W / 15 N, the addon's pair), stone ring (3)
_shr = ("shrub_planters", "Shrub Planters")
gp("83", "box_shrub", "Brick Box Shrub Planter", VEG, "Garden Planters", {"N": g2(2)}, "gfloor", "plant_crate", _shr, True)
gp("83", "box_shrub_sign", "Brick Box Shrub Planter with Sign", VEG, "Garden Planters", {"W": g2(14), "N": g2(15)}, "gfloor",
   "plant_crate", _shr, True)
gp("83", "stone_shrub", "Stone Shrub Planter", VEG, "Garden Planters", {"N": g2(3)}, "gfloor", "stone_bed", _shr, True)
# Stone flower planters (G2 4-7; the addon's FlowerBedRecipe)
_stn = ("stone_planters", "Stone Flower Planters")
for _i, _s, _n in ((4, "pink", "Pink Flower"), (5, "blue", "Blue Flower"), (6, "rose", "Rose"), (7, "green", "Green Plant")):
    gp("83", "stone_planter_" + _s, "Stone Planter (%s)" % _n, VEG, "Garden Planters", {"N": g2(_i)}, "gfloor", "stone_bed", _stn, True)
# Raised garden beds (G2 16-31): 16 + k and 31 - k are the two views of one bed (k = 0..7), N = the first, W = the mirror view
_bed = ("raised_beds", "Raised Garden Beds")
for _k, _s, _n in ((0, "empty", "Empty"), (1, "seedlings", "Seedlings"), (2, "white_flowers", "White Flowers"),
                   (3, "young_plants", "Young Plants"), (4, "lavender", "Lavender"), (5, "sunflowers", "Sunflowers"),
                   (6, "pink_flowers", "Pink Flowers"), (7, "blue_flowers", "Blue Flowers")):
    gp("83", "raised_bed_" + _s, "Raised Garden Bed (%s)" % _n, VEG, "Raised Garden Beds",
       {"N": g2(16 + _k), "W": g2(31 - _k)}, "gfloor", "plant_crate", _bed)
# Tiered plant stands (G2 32 / 33 planted, 34 / 35 empty; the addon's pairs: sprite = W, northSprite = N)
_tier = ("tiered_stands", "Tiered Plant Stands")
gp("83", "tiered_stand_planted", "Tiered Plant Stand (Planted)", VEG, "Garden Planters", {"W": g2(32), "N": g2(33)},
   "gfloor", "plant_crate", _tier, True)
gp("83", "tiered_stand_empty", "Tiered Plant Stand (Empty)", VEG, "Garden Planters", {"W": g2(34), "N": g2(35)},
   "gfloor", "plant_crate", _tier, True)
# Flower barrels (G1 38-42)
_bar = ("flower_barrels", "Flower Barrels")
for _i, _s, _n in ((38, "empty", "Empty"), (39, "green", "Green Plant"), (40, "pink", "Pink Flowers"),
                   (41, "shrub", "Shrub"), (42, "soil", "Soil")):
    gp("83", "flower_barrel_" + _s, "Flower Barrel (%s)" % _n, VEG, "Barrel Planters", {"N": g1(_i)}, "gfloor", "barrel", _bar, True)
# Potted plants (G2 42-47: single tiles Facing S) and pots
_pot = ("potted_plants", "Potted Plants")      # note 103 (user): one card for every potted piece
for _i, _s, _n in ((42, "olive", "Olive"), (43, "pink", "Pink"), (45, "large", "Large Green"), (46, "silver", "Silver"),
                   (47, "golden", "Golden")):
    gp("83", "potted_shrub_" + _s, "Potted Shrub (%s)" % _n, VEG, "Potted Plants", {"N": g2(_i)}, "tt", "pot", _pot)
# note 103 (user: the pots were placed BELOW tables): pots, shrubs, stacked pots and the gnomes are table-top pieces now
gp("83", "empty_pot", "Empty Plant Pot", VEG, "Potted Plants", {"N": g2(44)}, "tt", "pot", _pot)
gp("83", "stacked_pots_a", "Stacked Empty Pots (A)", VEG, "Potted Plants", {"N": g2(49), "W": g2(50)}, "tt", "pot", _pot)
gp("83", "stacked_pots_b", "Stacked Empty Pots (B)", VEG, "Potted Plants", {"N": g2(51), "W": g2(52)}, "tt", "pot", _pot)
# Flower stand (G1 0 Facing W, 1 Facing E: two views of one stand), sunflowers (G2 0 / 1)
gp("83", "flower_stand", "Iron Flower Stand", VEG, "Potted Plants", {"E": g1(0), "W": g1(1)}, "gfloor", "pot", _pot)
gp("83", "sunflowers", "Sunflowers", VEG, "Garden Plants", {"N": g2(0), "W": g2(1)}, "gfloor", "pot")
# Table-top: small plant crate (G1 4 / 5), sapling tray (G2 40 Facing S, 41 Facing E)
gp("83", "table_plant_crate", "Small Plant Crate", VEG, "Garden Plants", {"N": g1(4), "W": g1(5)}, "tt", "pot", _pcr)
gp("83", "sapling_tray", "Sapling Tray", VEG, "Garden Plants", {"N": g2(40), "W": g2(41)}, "tt", "pot")
# Plant displays on cardboard boxes (G2 48, 53-61, all solid)
_dsp = ("plant_displays", "Plant Displays")
for _i, _s, _n in ((48, "pots_boxes_shrub", "Shrub with Pots and Boxes"), (53, "fern_box", "Fern on Box"),
                   (54, "shrub_box", "Shrub on Box"), (55, "silver_shrub_box", "Silver Shrub on Box"),
                   (56, "topiary_box", "Topiary Trio on Box"), (57, "empty_box", "Empty Box Stand"),
                   (58, "crate_green_box", "Green Crate on Box"), (59, "crate_blue_box", "Blue Flower Crate on Box"),
                   (60, "crate_shrub_box", "Shrub Crate on Box"), (61, "pots_boxes", "Pots and Boxes")):
    gp("83", "display_" + _s, "Plant Display (%s)" % _n, VEG, "Plant Displays", {"N": g2(_i)}, "gfloor", "pot", _dsp, True)

# --- file 84: garden tools, decor, bicycles, wall pieces, low fences ---
GT, GD = "Garden Tools", "Garden Decor"
# wheelbarrow, 4 views: Facing S / E / N / W = G1 2 / 3 / 6 / 7 (KBW face = opposite)
gp("84", "wheelbarrow", "Wheelbarrow", DECO, GT, {"N": g1(2), "W": g1(3), "S": g1(6), "E": g1(7)}, "gfloor", "metal")
_lm = ("lawnmowers", "Lawnmowers")
gp("84", "lawnmower_red", "Lawnmower (Red)", DECO, GT, {"W": g1(32), "N": g1(33)}, "gfloor", "metal", _lm)
gp("84", "lawnmower_yellow", "Lawnmower (Yellow)", DECO, GT, {"W": g1(60), "N": g1(61), "S": g1(62), "E": g1(63)},
   "gfloor", "metal", _lm)
gp("84", "step_ladder", "Step Ladder", DECO, GT, {"N": g1(43), "W": g1(44)}, "gfloor", "metal_s")
gp("84", "garden_spade", "Garden Spade", DECO, GT, {"N": g1(36), "W": g1(37)}, "gfloor", "metal_s")
# gnomes: floor pieces, confirmed in game as built (user 2026-11-30); note 103 had made them table-top, reverted (master session)
gp("84", "garden_gnome", "Garden Gnome", DECO, GD, {"N": g1(34), "W": g1(35)}, "gfloor", "decor")
gp("84", "pink_gnome", "Pink Hat Garden Gnome", DECO, GD, {"W": g1(45), "N": g1(46)}, "gfloor", "decor")
gp("84", "bee_house", "Wooden Bee House", DECO, GD, {"W": g2(62), "N": g2(63)}, "gfloor", "wood_deco", None, True)
# bicycles: 2 tiles each. Facing S (face N): SpriteGridPos (0,0) over (0,1); Facing E (face W): (0,0) beside (1,0)
_bike = ("bicycles", "Bicycles")
for _s, _n, _a in (("orange", "Orange", 48), ("red", "Red", 52), ("green", "Green", 56)):
    gp("84", "bicycle_" + _s, "Bicycle (%s)" % _n, DECO, "Bicycles",
       {"N": [[g1(_a + 1)], [g1(_a)]], "W": [[g1(_a + 2), g1(_a + 3)]]}, "gfloor", "metal_bike", _bike)
# wall pieces (G2 36 / 37 shelves, 38 / 39 ivy frames; Facing E = face W, Facing S = face N)
gp("84", "wall_plant_shelf", "Green Wall Plant Shelf", DECO, "Wall Decor", {"W": g2(36), "N": g2(37)}, "wall", "decor", None,
   False, True)
gp("84", "ivy_frame", "Ivy Garden Art Frame", DECO, "Wall Decor", {"W": g2(38), "N": g2(39)}, "wall", "decor", None, False, True)
# planter-box EDGING (note 99, user: not fences): 12 (N) / 13 (W) picket; 16 (N) / 17 (W) short wooden divider. Plain walk-through decorations
gp("84", "picket_fence", "Garden Picket Fence", DECO, "Garden Edging", {"N": g1(12), "W": g1(13)}, "edging", "picket")
# note 102 (user): the Short Wooden Divider is a FENCE again (hoppable, blocks its edge). Built as the TikiTown railings of file 54 are
# (placement kind "object", object hoppable + blockAllSquare false, tile HoppableN / HoppableW and NO wall flags), so Knox's
# findReplaceableWall (kind "wall" only) never touches the wall on its edge.
gp("84", "wooden_divider", "Short Wooden Divider", FEN, "Low", {"N": g1(16), "W": g1(17)}, "fence", "divider")

# --- note 99: the two Dylan Electronics lamps (file 78), moved here so they can have lit art. The game shows
# <tileset>_on_<i> for a lit HasLightOnSprite tile, so the unlit tile needs a twin of the SAME index in a "_on" tileset; the
# IceShell tilesets have none and may not grow (indexes never move), this tileset has KBWCommunityStore_on. APPENDED here.
# The IceShell copies (DylansElectronics01 7 / 16 / 1016) stay where they are, unused. File "78" is written by
# dylan_more_sheets.py (not by store_sheets / garden_sheets, which only write 81-84).
EL = "DylansElectronics01"
LAMP_RGB, LAMP_RADIUS = (240, 240, 200), 6        # vanilla Lamp (lighting_indoor_01_8)
SPOT_RGB, SPOT_RADIUS = (255, 250, 240), 8          # white floor light at vanilla's Floor Lamp radius (_56)
piece("78", "elec.tripod_lamp", "Tripod Table Lamp", FA, "Table Lamps", {"W": (EL, 7)}, "lamp", "elec_s", surface=34)
piece("78", "elec.spotlight", "Studio Spotlight", FA, "Floor Lamps", {"N": (EL, 16), "W": (EL, 16 + MIRROR)}, "spot", "elec_s")

# --- note 101 (Dylan session, files 77-80): the White / Red Lantern Stand (DylansRandomFurniture01 14 / 15, file 80) as working
# floor lamps with lit art (the paper panels brightened, store_assets.lit_lantern). APPENDED AT THE VERY END of PIECES so no copy
# index above moves; written to file 80 by dylan_more_sheets.py. Same ids (community.dylan.rf.lantern_white / _red).
R1 = "DylansRandomFurniture01"
LANTERN_RADIUS = 5
LANTERN_RGB = {"white": (255, 245, 215), "red": (255, 70, 60)}     # light colour = the lit panel colour (store_assets.lit_lantern)
piece("80", "rf.lantern_white", "White Lantern", FA, "Floor Lamps", {"W": (R1, 14)}, "lantern", "fabric")
piece("80", "rf.lantern_red", "Red Lantern", FA, "Floor Lamps", {"W": (R1, 15)}, "lantern", "fabric")

# --- note 106 (user: "create all of the colours for these lamps, using the white one as the base"): the neon strips' colour set
# (simonmd_doors_furniture.NEON_COLORS + NEON_CYAN / NEON_PINK: cyan, pink, red, orange, yellow, green, blue, purple, magenta, white).
# Red and white already exist (the Red / White Lantern keep their ids and art), so 8 new colours, each its own card "<Colour> Lantern"
# (the neon strips are one card per colour too; a lantern has one piece, so no group). Light colour = the neon colour (lightR non-zero).
# The art is the White Lantern's (R1 14) with its paper panels recoloured (store_assets.recolour_lantern): a variant key is
# (R1 + "#<colour>", 14); the sheet name before "#" is the pack sheet (base_sheet). APPENDED after the Red Lantern: no copy index moves.
LANTERN_VARIANTS = [   # (slug, name, light rgb)
    ("cyan", "Cyan", (20, 220, 255)), ("pink", "Pink", (255, 60, 200)), ("orange", "Orange", (255, 128, 20)),
    ("yellow", "Yellow", (255, 255, 20)), ("green", "Green", (20, 255, 20)), ("blue", "Blue", (20, 20, 255)),
    ("purple", "Purple", (128, 20, 255)), ("magenta", "Magenta", (255, 20, 255)),
]
# note 117 (user: orange / yellow and pink / magenta / purple lights look alike in game): the EMITTED light of the five colours is
# separated by hue; the ART keeps LANTERN_RGB (the neon colours above). The engine multiplies the texture by (ambient + light), each
# channel clamped at 1, so only the ratio of the channels survives: keep the brightest channel at 255 and push the weak channels
# down (G / B of 0 is fine, vanilla's traffic light has lightB 0). Hues: orange 21, yellow 54, pink 333, magenta 300, purple 264.
LANTERN_LIGHT = {"orange": (255, 90, 0), "yellow": (255, 230, 0),
                 # pink (user, 2026-12-06): 255/105/180 read too white in game. G 105 -> 40 lifts saturation (0.59 -> 0.84) at the
                 # same rose hue (332, vs magenta 300), so it stays a softer pink, not magenta
                 "pink": (255, 40, 140), "magenta": (255, 0, 255),
                 "purple": (110, 0, 255),
                 # note 125: the same rule for the rest, so the neon strips (simonmd_doors_furniture.NEON_COLORS) and the lanterns match
                 "red": (255, 0, 0), "green": (0, 255, 0), "blue": (0, 0, 255), "cyan": (0, 220, 255)}
for _s, _n, _rgb in LANTERN_VARIANTS:
    LANTERN_RGB[_s] = _rgb
    piece("80", "rf.lantern_" + _s, _n + " Lantern", FA, "Floor Lamps", {"W": (R1 + "#" + _s, 14)}, "lantern", "fabric")


def base_sheet(sheet):
    """The pack sheet of a (possibly colour-variant) sheet name: 'DylansRandomFurniture01#cyan' -> 'DylansRandomFurniture01'."""
    return sheet.split("#")[0]


def lantern_colour(key):
    """'white' / 'red' / a variant colour slug for a lantern copy key."""
    if "#" in key[0]:
        return key[0].split("#")[1]
    return "red" if key[1] == 15 else "white"

# ---------------------------------------------------------------------------------------------
# File 87 (note 142, user 2026-12-14): the rest of Dylan's Block_Trasher (a Blockbuster spoof). Already built, NOT rebuilt:
# 0-7 large shelf (file 54), 48-55 counters and 60-63 shelf (file 41), on WE's WECommunity_* copies. APPENDED LAST.
# Joins and facings from composites (_tiki_batch/bt_comp.png); single tiles by the slant of their art.
BT = "Block_Trasher"


def bt(i):
    return (BT, i)


piece("87", "bt.sign_large", "BLOCKTRASHER Wall Sign (3 Wide)", DEC, "Signs",
      {"W": [[bt(18)], [bt(17)], [bt(16)]], "N": [[bt(19), bt(20), bt(21)]]}, "wall", "decor")
piece("87", "bt.sign_letters", "BLOCKTRASHER Wall Letters (3 Wide)", DEC, "Signs",
      {"W": [[bt(34)], [bt(33)], [bt(32)]], "N": [[bt(35), bt(36), bt(37)]]}, "wall", "decor")
piece("87", "bt.sign_small", "BLOCKTRASHER Wall Sign (Small)", DEC, "Signs", {"W": bt(22), "N": bt(23)}, "wall", "decor",
      high=True)
piece("87", "bt.sign_all_you_can_watch", "\"All You Can Watch\" Wall Sign (2 Wide)", DEC, "Signs",
      {"W": [[bt(29)], [bt(28)]], "N": [[bt(26), bt(27)]]}, "wall", "decor", high=True)
piece("87", "bt.sign_newest_releases", "\"Newest Releases\" Wall Sign", DEC, "Signs", {"W": bt(31), "N": bt(30)}, "wall",
      "decor", high=True)
# 38 (Facing E) / 39 (Facing S): one standing sale sign, its two sides; walk-through (pack: BlocksPlacement, IsLow, not solid)
piece("87", "bt.sign_standing", "\"Buy Ten\" Standing Sign", DEC, "Signs", {"W": bt(38), "N": bt(39)}, "gfloor", "decor",
      src=True)
# 24 (E) / 25 (S) display rack, 40-43 (S) / 44-47 (E) 4-wide blue rack; fill overlays = the pack's vanilla food tiles
piece("87", "bt.display_rack", "Block Trasher Display Rack", CONT, "Shelves", {"W": bt(24), "N": bt(25)}, "cont", "wood_cont",
      cont=("shelves", 20), tags=("reinforce",))
piece("87", "bt.store_rack", "Blue Store Rack (4 Wide)", CONT, "Shelves",
      {"W": [[bt(47)], [bt(46)], [bt(45)], [bt(44)]], "N": [[bt(40), bt(41), bt(42), bt(43)]]}, "cont", "wood_cont",
      cont=("shelves", 20), tags=("reinforce",))
# the large shelf (file 54) is on WE's copies too; its N / W tiles 4-7 have no overlays in the pack (none drawn)
BT_FOOD_OVERLAYS = {24: ["food_01_0", "food_01_2"], 25: ["food_01_1", "food_01_3"],
                    40: ["food_02_8", "food_02_16"], 41: ["food_02_9", "food_02_17"], 42: ["food_02_9", "food_02_17"],
                    43: ["food_02_10", "food_02_18"], 44: ["food_02_11", "food_02_19"], 45: ["food_02_12", "food_02_20"],
                    46: ["food_02_12", "food_02_20"], 47: ["food_02_13", "food_02_21"]}

# Bookies 12-15 (Oakwood shelf, 2 wide, both orientations) and 44-47 (grey metal shelf, 2 wide, both orientations) are
# ALREADY built (file 41, community.dylan.containers.Bookies_Store_13 / _45, on WE's WECommunity_* copies, confirmed in game),
# so they are not rebuilt here; only their fill overlays are added, registered on WE's sprite names.
EXISTING_SHELVES = {(BOOK, i): "WECommunity_%s_%d" % (BOOK, i) for i in (12, 13, 14, 15, 44, 45, 46, 47)}

# Fill overlays, as the pack registers them (Bookies_Store: WorldFiller_dylan.lua; DarthGunStore: the same file).
# {shelf tile: [overlay tiles]}; the game picks one of the listed tiles at random, so a repeated tile means "always this".
OVERLAYS = {
    (GUN, 38): [(GUN, 36)], (GUN, 39): [(GUN, 37), (GUN, 37)],
    (BOOK, 12): [B(8), B(10)], (BOOK, 13): [B(9), B(11)], (BOOK, 14): [B(18), B(16)], (BOOK, 15): [B(19), B(17)],
    (BOOK, 22): [B(20), B(20)], (BOOK, 23): [B(21), B(21)],
    (BOOK, 26): [B(24), B(24)], (BOOK, 27): [B(25), B(25)],
    (BOOK, 30): [B(28), B(28)], (BOOK, 31): [B(29), B(29)],
    (BOOK, 38): [B(28), B(28)], (BOOK, 39): [B(29), B(29)],
    (BOOK, 42): [B(40), B(40)], (BOOK, 43): [B(41), B(41)],
    (BOOK, 44): [B(48), B(52)], (BOOK, 45): [B(49), B(53)], (BOOK, 46): [B(50), B(54)], (BOOK, 47): [B(51), B(55)],
    (BOOK, 60): [B(56), B(58)], (BOOK, 61): [B(57), B(59)],
}
# The generated mirror of the gun shelf: its overlays are the mirrors of 36 / 37 (the same relation the pack shows for
# Bookies 12 -> 15: overlay 19 = mirror of 8, 17 = mirror of 10, ...).
OVERLAYS[m((GUN, 38))] = [m((GUN, 36))]
OVERLAYS[m((GUN, 39))] = [m((GUN, 37)), m((GUN, 37))]
# Block_Trasher racks (file 87): vanilla food overlays, registered by sprite name (strings are not copied)
for _i, _ovs in BT_FOOD_OVERLAYS.items():
    OVERLAYS[bt(_i)] = list(_ovs)

# Movie fill overlays of the Block_Trasher shelves WE already builds (user, in game 2026-12-14: "the movie overlays dont
# seem to be applying"): large shelf 0-3 (file 54; overlays 8-15) and shelf 60-63 (file 41; overlays 56-59), as the pack
# registers them (WorldFiller_dylan.lua). The shelves are WE's WECommunity_* copies, so the pack's own registration (on
# Block_Trasher_*) never matched them. Registered on WE's names; overlay art copied into KBWCommunityStore, numbered
# AFTER every piece (append-only).
LATE_SHELVES = {bt(i): "WECommunity_%s_%d" % (BT, i) for i in (0, 1, 2, 3, 60, 61, 62, 63)}
for _i in range(4):
    OVERLAYS[bt(_i)] = [bt(8 + _i), bt(12 + _i)]
    OVERLAYS[bt(60 + _i)] = [bt(56 + _i), bt(56 + _i)]


def _tiles_of(p):
    return [k for rows in p["faces"].values() for row in rows for k in row]


def _build():
    order = []

    def use(key):
        if key not in order:
            order.append(key)
    for key in sorted(EXISTING_SHELVES):   # fixed first block: overlays of the shelves built in file 41
        for ov in OVERLAYS[key]:
            use(ov)
    for p in PIECES:                       # each piece's tiles, then their fill overlays: append-only numbering
        for key in _tiles_of(p):
            use(key)
        for key in _tiles_of(p):
            for ov in OVERLAYS.get(key, ()):
                if not isinstance(ov, str):     # a plain sprite name (vanilla overlay) is not copied
                    use(ov)
    for key in sorted(LATE_SHELVES):       # after every piece: overlays of the WE-built Block_Trasher shelves
        for ov in OVERLAYS[key]:
            use(ov)
    shelf_keys = ({k for p in PIECES if p["kind"] == "cont" for k in _tiles_of(p)} | set(EXISTING_SHELVES)
                  | set(LATE_SHELVES))
    unused = [k for k in OVERLAYS if k not in shelf_keys]
    assert not unused, unused
    return order

COPY_KEYS = _build()
COPY_INDEX = {k: j for j, k in enumerate(COPY_KEYS)}
OVERLAY_KEYS = {ov for ovs in OVERLAYS.values() for ov in ovs if not isinstance(ov, str)}


def copy_name(key):
    return "%s_%d" % (TILESET, COPY_INDEX[key])


def lit_name(key):
    return "%s_%d" % (ON_TILESET, COPY_INDEX[key])


def overlay_map():
    """{our shelf copy: [our overlay copies]}"""
    return {EXISTING_SHELVES.get(k) or LATE_SHELVES.get(k) or copy_name(k): [o if isinstance(o, str) else copy_name(o) for o in ovs]
            for k, ovs in OVERLAYS.items()}


def tabletop_names():
    return [copy_name(k) for p in PIECES if p["kind"] in ("tt", "lamp") for k in _tiles_of(p)]


def _meta():
    """{copy key: dict(kind, face, name, high, cont, surface, grid)} read off PIECES."""
    meta = {}
    for p in PIECES:
        for face, rows in p["faces"].items():
            for r, row in enumerate(rows):
                for c, key in enumerate(row):
                    meta[key] = dict(kind=p["kind"], face=face, name=p["name"], high=p["high"], cont=p["cont"],
                                     surface=p["surface"], grid=(c, r) if (len(rows) > 1 or len(row) > 1) else None,
                                     src=p["src"], solid=p["solid"], slug=p["slug"], key=key)
    return meta


META = _meta()


