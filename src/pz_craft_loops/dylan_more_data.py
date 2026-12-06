# -*- coding: utf-8 -*-
"""Piece catalogue for the rest of Dylan's Community sheets (user, 2026-12): DylansDiorama01,
DylansElectronics01, DylansFutureRoom01 (4-11) and DylansRandomFurniture01-04 (the user called
the last one "FandomFurniture"; dylanstiles.tiles has no such set, RandomFurniture is the match).

Data only (no imports from kbw_tilepatch). kbw_tilepatch builds our copies from COPIES at FIXED
indices BASE.. of the KBWCommunityIceShell tileset; dylan_more_sheets.py builds the definitions.
Why copies: Fort Waterfront registers a different `dylanstiles` under the same tiledef, so raw Dylan
names place the wrong tiles on servers with both, and WE's private WECommunity_* set covers only 139
sprites (none of these). Copies = our own tileset, immune to that.

Orientation: a tile's Facing is where its front points (S = lower-left on screen, E = lower-right).
KBW face = opposite of Facing (Facing S -> face N, E -> W, N -> S, W -> E). Pairs (a, b) are (S, E)
unless the pack's own Facing says otherwise (RandomFurniture sheets carry Facing). Diorama /
Electronics / FutureRoom tiles carry no properties at all, so their order is read from the art.
M(...) = left-right mirror of the source (index + 1000): a south-facing single becomes east-facing.
"""
import os

BASE = 320                     # first copy index (after the monitoring TV screens, last = 317)
ICESHELL = "KBWCommunityIceShell"
# The game refuses a tileset of more than 512 tiles ("invalid number of tiles 584, must be from 0 to 512", in game
# 2026-12-04: the WHOLE KBWCommunityIceShell tileset then loaded without any tile properties). Copy slots from SPLIT
# on live in a second tileset of the same .tiles file (and the same texture pack), named ICESHELL2_<slot - SPLIT>.
ICESHELL2 = "KBWCommunityIceShellB"
SPLIT = 512
MIRROR = 1000
OPP = {"N": "S", "S": "N", "E": "W", "W": "E"}      # Facing <-> KBW face
MIR_FACING = {"S": "E", "E": "S", "N": "W", "W": "N"}

EL, DI, FR = "DylansElectronics01", "DylansDiorama01", "DylansFutureRoom01"
R1, R2, R3, R4 = ("DylansRandomFurniture01", "DylansRandomFurniture02", "DylansRandomFurniture03",
                  "DylansRandomFurniture04")

FA = "Furniture and Appliances"
DEC = "Decorations and Landscaping"
FILES = {"diorama": "77_community_dylan_diorama.json", "electronics": "78_community_dylan_electronics.json",
         "future": "79_community_dylan_future_room_more.json",
         "furniture": "80_community_dylan_random_furniture.json"}

PIECES = []                    # filled below, in copy order
_SEEN = set()


def _rows(spec):
    """spec: int | (sheet-less tile) -> [[tile]]; list of lists passes through."""
    return spec


def piece(file, sheet, slug, name, cat, sub, faces, kind, cost, cont=None, group=None, level=None,
          surface=None, high=False, tags=(), retired=False):
    """faces: {KBW face: tile | [[tile, ...], ...]} where tile = source index (+1000 = mirrored).
    retired = no longer a buildable (the copies stay at their fixed indexes; dylan_more_sheets skips it). kind "overlay" =
    the tiles are fill overlays of a container (OVERLAYS below), no tile properties."""
    norm = {}
    for f, t in faces.items():
        norm[f] = [[t]] if isinstance(t, int) else [list(r) for r in t]
    for rows in norm.values():
        for r in rows:
            for t in r:
                key = (sheet, t)
                assert key not in _SEEN, "tile used twice: %s %s" % key
                _SEEN.add(key)
    PIECES.append(dict(file=file, sheet=sheet, slug=slug, name=name, cat=cat, sub=sub, faces=norm, kind=kind,
                       cost=cost, cont=cont, group=group, level=level, surface=surface, high=high,
                       tags=list(tags), retired=retired))


def pair(file, sheet, slug, name, cat, sub, a, b, kind, cost, fa="S", fb="E", **kw):
    piece(file, sheet, slug, name, cat, sub, {OPP[fa]: a, OPP[fb]: b}, kind, cost, **kw)


def single(file, sheet, slug, name, cat, sub, a, kind, cost, fa="S", mirror=True, **kw):
    """One tile; with mirror a second facing from the left-right flip (S -> E, E -> S, N -> W, W -> N)."""
    faces = {OPP[fa]: a}
    if mirror:
        faces[OPP[MIR_FACING[fa]]] = a + MIRROR
    piece(file, sheet, slug, name, cat, sub, faces, kind, cost, **kw)


# ---------------------------------------------------------------------------------------------
# DylansDiorama01 -> file 77. Raised art (bases at ~y 190, i.e. Surface 30): the models are table-top
# pieces that stand on the diorama blocks (blocks are tables, Surface 30) or sit on the floor.
# Skipped: 8 / 15 (satellite hung from a thread), 33 (two hung drones): they hang from above, no
# ceiling-hanging mechanism; 39, 56-63 are empty cells.
# note 101 (user): the top face of every diorama block lies on the Surface-21 plane (measured: the block art's top diamond
# coincides with the diamond 42 px above the floor diamond centre, composite _p101_onbase.png; 30 was a guess). The models'
# feet stand on that plane, so on the floor (offset -21) their feet land on the floor diamond centre, and on a block (offset 0)
# on its top face. With 30 the figures were lowered 18 px too far on the floor (below the tile, legs behind the floor).
DIO_SURFACE = 21
D, DM = "diorama", ("Decorations and Landscaping", "Diorama Models")
DB = (DEC, "Diorama Blocks")
SANDG = dict(id="community.dylan.diorama.sand_blocks", name="Moon Surface Blocks (Sand)")
GREYG = dict(id="community.dylan.diorama.grey_blocks", name="Moon Surface Blocks (Grey)")
GRASSG = dict(id="community.dylan.diorama.grass_blocks", name="Diorama Grass Blocks")
for i in range(4):
    piece(D, DI, "moon_sand_%d" % (i + 1), "Moon Surface Block (Sand %d)" % (i + 1), *DB, {"W": i}, "slab", "wood_s", group=SANDG, level=i + 1, surface=DIO_SURFACE)
for i in range(4):
    piece(D, DI, "moon_grey_%d" % (i + 1), "Moon Surface Block (Grey %d)" % (i + 1), *DB, {"W": 4 + i}, "slab", "wood_s", group=GREYG, level=i + 1, surface=DIO_SURFACE)
for lv, (i, nm) in enumerate([(40, "Pine Grove with Fallen Branch"), (41, "Grass with Fallen Log"),
                              (42, "Plain Grass"), (43, "Three Pines"), (44, "Two Pines"),
                              (45, "Birch Tree"), (46, "Two Birch Trees"), (47, "Birch and Pine")], 1):
    piece(D, DI, "grass_%d" % i, "%s Diorama Block" % nm, *DB, {"W": i}, "slab", "wood_s", group=GRASSG,
          level=lv, surface=DIO_SURFACE)
for slug, nm, a, b in [("astronaut", "Astronaut Figure", 14, 9),
                       ("astronaut_flag", "Astronaut Planting a Flag", 13, 10),
                       ("lunar_lander", "Lunar Lander Model", 11, 12),
                       ("dish_antennas", "Twin Dish Antenna Model", 16, 17),
                       ("solar_panels", "Solar Panel Array Model", 18, 19),
                       ("moon_rover", "Moon Rover Model", 21, 22),
                       ("habitat_dome", "Habitat Dome Model", 25, 28),
                       ("twin_domes", "Twin Habitat Domes Model", 26, 27),
                       ("landing_pods", "Landing Pod Habitat Model", 30, 31),
                       ("space_shuttle", "Small Spacecraft Model", 32, 34)]:
    pair(D, DI, slug, nm, *DM, a, b, "tt", "fabric", surface=DIO_SURFACE)
for slug, nm, a in [("two_rovers", "Two Moon Rovers Model", 20), ("three_rovers", "Three Moon Rovers Model", 23),
                    ("habitat_tower", "Habitat Tower Model", 24), ("biodome_towers", "Twin Biodome Towers Model", 29),
                    ("caveman", "Caveman Figure", 48), ("hide_hut", "Hide Hut Model", 49),
                    ("kneeling_caveman", "Kneeling Caveman Figure", 50), ("caveman_spear", "Caveman with Spear Figure", 51)]:
    single(D, DI, slug, nm, *DM, a, "tt", "fabric", surface=DIO_SURFACE)
for slug, nm, n, w in [("poster_planet", "Mars Surface Poster", 35, 38), ("poster_mars_mankind", "Mars and Mankind Poster", 36, 37),
                       ("board_apollo", "Apollo 11 Board", 52, 55), ("board_blue", "Blue Information Board", 53, 54)]:
    piece(D, DI, slug, nm, DEC, "Posters", {"N": n, "W": w}, "wall", "fabric")

# ---------------------------------------------------------------------------------------------
# DylansElectronics01 -> file 78. Raised items (art bottom <= ~185) are table-top pieces; items drawn on
# the floor are walk-through floor decoration; tall cabinets are solid. Nothing is made functional:
# the TVs / radios / lamps / computers have no screen quads, speaker or light mechanism in our tooling,
# so they are decoration (the fridge is the exception: vanilla fridge flags).
E, EC = "electronics", (FA, "Electronics Decor")
# note 101 (user: the two game consoles float above the ground): their art is drawn at the height of a TV stand, like Dylan's TVs
# and vanilla's Surface-15 TVs (art bottoms at rows 201-209, the TVs' 208-214), so they are table-top pieces of Surface 15: on the
# floor the table-top Lua lowers them by 15, on a table / counter it seats them on its top. The VCR (bottom 209) is the same height.
LOW_TT = {"orange_terminal", "game_console", "vcr"}
VAC = dict(id="community.dylan.electronics.vacuums", name="Vacuum Cleaners")
for slug, nm, a, b, kind, cost in [
        ("retro_computer", "Beige Retro Computer", 0, 1, "tt", "elec_s"),
        ("inkjet_printer", "Desktop Inkjet Printer", 4, 5, "tt", "elec_s"),
        ("orange_terminal", "Game Console (Orange Cartridge)", 8, 9, "tt", "elec_s"),
        ("game_console", "Black Game Console", 10, 11, "tt", "elec_s"),
        ("grey_crt_tv", "Grey CRT Television", 12, 13, "floor", "elec_s"),
        ("compact_computer", "Compact All-in-One Computer", 14, 15, "tt", "elec_s"),
        ("retro_tv", "Retro Portable TV", 18, 19, "floor", "elec_s"),
        ("desk_fan", "Desk Fan", 20, 21, "tt", "elec_s"),
        ("speaker_bar", "White Desktop Speaker Bar", 22, 23, "tt", "elec_s"),
        ("blender", "Red Blender", 25, 26, "tt", "elec_s"),
        ("orange_radio", "Orange Retro Radio", 27, 28, "tt", "elec_s"),
        ("black_media_player", "Black Alarm Clock Radio", 32, 33, "tt", "elec_s"),
        ("brown_media_player", "Brown Alarm Clock Radio", 34, 35, "tt", "elec_s"),
        ("fan_tower", "Fan Tower", 36, 37, "solid", "elec"),
        ("fax_machine", "Black Fax Machine", 44, 45, "tt", "elec_s"),
        ("keyboard", "Electronic Keyboard", 46, 47, "tt", "elec_s"),
        ("vcr", "Video Cassette Recorder", 48, 49, "tt", "elec_s"),
        ("camcorder", "Video Camcorder", 54, 55, "tt", "elec_s"),
        ("boombox", "Boombox", 56, 57, "tt", "elec_s"),
        ("mic_silver", "Silver Desk Microphone", 58, 59, "tt", "elec_s"),
        ("mic_black", "Black Desk Microphone", 60, 61, "tt", "elec_s"),
        ("server_rack", "Server Rack", 62, 63, "solid", "elec")]:
    pair(E, EL, slug, nm, *EC, a, b, kind, cost, surface=15 if slug in LOW_TT else 34)
for lv, (slug, a) in enumerate([("vacuum_yellow", 38), ("vacuum_green", 40), ("vacuum_grey", 42)], 1):
    pair(E, EL, slug, "%s Vacuum Cleaner" % ["Yellow", "Green", "Grey"][lv - 1], *EC, a, a + 1, "floor", "elec_s",
         group=VAC, level=lv)
for slug, nm, a, kind in [("reel_recorder", "Ham Radio Transceiver", 2, "tt"), ("scanner", "Flatbed Scanner", 3, "tt"),
                          ("desk_phone", "Desk Telephone", 6, "tt"), ("record_player", "Record Player", 31, "tt"),
                          ("spotlight", "Studio Spotlight", 16, "floor"),
                          ("film_camera", "Film Camera on Tripod", 17, "floor")]:
    single(E, EL, slug, nm, *EC, a, kind, "elec_s", surface=34)
piece(E, EL, "tripod_lamp", "Tripod Table Lamp", *EC, {"W": 7}, "tt", "elec_s", surface=34)
piece(E, EL, "car_battery", "Car Battery", *EC, {"W": 24}, "floor", "elec_s")
piece(E, EL, "wall_ac_unit", "Wall Air Conditioner Unit", *EC, {"W": 29, "N": 30}, "wall", "elec", high=True)
piece(E, EL, "security_camera", "Security Camera", *EC, {"W": 52, "N": 53}, "wall", "elec_s", high=True)
pair(E, EL, "retro_fridge", "Retro Teal Refrigerator", "Appliances", "Refrigeration", 50, 51, "fridge", "fridge")

# ---------------------------------------------------------------------------------------------
# DylansFutureRoom01 4-11 -> file 79 (files 50 / 67 build the rest). The user counted 2 missing pieces;
# the unused tiles hold 4 distinct ones.
F = "future"
FC = (FA, "Future Room")
pair(F, FR, "plant_pod", "Future Plant Pod", *FC, 4, 5, "solid", "metal")
pair(F, FR, "delivery_robot", "Flux Delivery Robot", *FC, 6, 7, "floor", "elec")
# Black Low Table (user, 2026-12, note 99): 8 + 9 are the two halves of ONE 2-tile table (joined by composite, 9 on the north
# square, 8 on the south: zomboid/communitytilepack/dylan/_black_low_table.png), not two single-tile facings. Face W (Facing E)
# = the pack's halves, rows north -> south [9], [8]. Face N = the whole picture mirrored left-right: the north half mirrored
# is the WEST square, so row west -> east = [mirror 9, mirror 8]. The mirrored copies are appended at the end (LATE).
piece(F, FR, "black_low_table", "Black Low Table (2 Wide)", FA, "Tables", {"W": [[9], [8]], "N": [[9 + MIRROR, 8 + MIRROR]]},
      "solid", "metal")
# Black Treatment Chair (user, note 101): 10 + 11 are the two halves of ONE 2-tile chair, not two single-tile facings.
# Composite zomboid/communitytilepack/dylan/_treatment_chair.png: 10 WEST of 11 joins into the chair (the other three ways to
# join them do not). So face N (rows west -> east) = [10, 11]; the other orientation is the whole picture mirrored, and as for the
# Black Low Table that is face W with rows north -> south [mirror 10], [mirror 11] (the mirrored copies are appended: LATE).
# The old pair gave 10 and 11 the faces N and W as two separate pieces: the copy order (10, 11) is unchanged.
piece(F, FR, "treatment_chair", "Black Treatment Chair", FA, "Medical Equipment",
      {"N": [[10, 11]], "W": [[10 + MIRROR], [11 + MIRROR]]}, "solid", "metal")

# ---------------------------------------------------------------------------------------------
# DylansRandomFurniture01-04 -> file 80 (tiles with pack Facing, read from the props dump)
U = "furniture"
MACH = (FA, "Machines")
LAB = (FA, "Lab Equipment")
pair(U, R1, "pet_bed_blue", "Blue Pet Bed", FA, "Pet Beds", 1, 0, "floor", "fabric",
     group=dict(id="community.dylan.rf01.pet_beds", name="Pet Beds"), level=1)
pair(U, R1, "pet_bed_green", "Green Pet Bed", FA, "Pet Beds", 3, 2, "floor", "fabric",
     group=dict(id="community.dylan.rf01.pet_beds", name="Pet Beds"), level=2)
pair(U, R1, "cradle_yellow", "Yellow Baby Cradle", FA, "Cradles", 5, 4, "solid", "wood",
     group=dict(id="community.dylan.rf01.cradles", name="Baby Cradles"), level=1)
pair(U, R1, "cradle_blue", "Blue Baby Cradle", FA, "Cradles", 7, 6, "solid", "wood",
     group=dict(id="community.dylan.rf01.cradles", name="Baby Cradles"), level=2)
pair(U, R1, "safe", "Heavy Safe", "Containers", "Safes", 9, 8, "cont", "metalcont",
     cont=("safe", 40))
# Lanterns (note 101): now working lights on KBWCommunityStore copies WITH lit art (store_data, appended at its end); these
# IceShell copies stay where they are, unused (retired).
piece(U, R1, "lantern_white", "White Lantern Stand", FA, "Decor", {"W": 14}, "floor", "fabric", retired=True)
piece(U, R1, "lantern_red", "Red Lantern Stand", FA, "Decor", {"W": 15}, "floor", "fabric", retired=True)
single(U, R1, "mill_machine", "Benchtop Milling Machine", *MACH, 16, "tt", "elec", fa="E", surface=34)
pair(U, R1, "press_machine", "Benchtop Press Machine", *MACH, 17, 18, "tt", "elec", fa="S", fb="N", surface=34)
single(U, R1, "heavy_machine", "Grey Benchtop Machine", *MACH, 19, "tt", "elec", fa="W", surface=34)
pair(U, R1, "robot_arm", "Small Robot Arm", *MACH, 20, 21, "tt", "elec", fa="N", fb="W", surface=34)
piece(U, R1, "metal_scrap", "Pile of Metal Ingots", FA, "Decor", {"W": 22}, "tt", "fabric", surface=34)
single(U, R1, "robot_arm_box", "Small Robot Arm with Box", *MACH, 23, "tt", "elec", fa="S", surface=34)
pair(U, R1, "molding_machine", "Benchtop Molding Machine", *MACH, 24, 25, "tt", "elec", fa="E", fb="S", surface=34)
# Random Furniture 02: casino table = 2 tiles (E: 1 over 0 as grid 0,0 / 0,1; S: 2 + 3 as grid 0,0 / 1,0)
piece(U, R2, "casino_table", "Casino Roulette Table", FA, "Tables", {"W": [[1], [0]], "N": [[2, 3]]}, "solid", "wood")
piece(U, R2, "poker_table", "Round Poker Table", FA, "Tables", {"W": 4}, "solid", "wood")
pair(U, R2, "photocopier_tall", "Tall Photocopier", *MACH, 8, 9, "solid", "metal")
pair(U, R2, "photocopier_box", "Boxy Photocopier", *MACH, 10, 11, "solid", "metal", fa="N", fb="W")
pair(U, R2, "white_terminal", "White Compact Computer", *EC, 17, 16, "tt", "elec_s", surface=34)
pair(U, R2, "beige_computer", "Beige Desktop Computer", *EC, 18, 19, "tt", "elec_s", fa="N", fb="W", surface=34)
pair(U, R2, "control_console", "Control Console", *EC, 21, 20, "solid", "elec")
pair(U, R2, "vending_cooler", "Snack and Drink Vending Cooler", "Containers", "Vending", 22, 23, "cont", "metalcont",
     fa="N", fb="W", cont=("vendingsnack", 25))
# Desk safes (note 107, user): table-top CONTAINERS like the Black Desk Shelf Rack ("ttcont", type "safe" as the Heavy Safe, smaller
# capacity 15; Reinforced version through the "reinforce" tag). Still sit on desks.
pair(U, R2, "safe_white", "White Desk Safe", *EC, 24, 25, "ttcont", "metal", surface=34, cont=("safe", 15), tags=("reinforce",))
pair(U, R2, "safe_black", "Black Desk Safe", *EC, 26, 27, "ttcont", "metal", fa="N", fb="W", surface=34, cont=("safe", 15),
     tags=("reinforce",))
pair(U, R2, "grey_computer", "Grey Computer Unit", *EC, 28, 29, "tt", "elec_s", surface=34)
# Note 113 (user: "the beige line printer is actually two rear orientations of a computer with no forward art"): renamed. The id
# stays (pieces already built keep their definition). No matching front exists in the Dylan sheets (see note 113).
pair(U, R2, "line_printer", "Beige Computer (Rear View)", *EC, 30, 31, "tt", "elec_s", fa="N", fb="W", surface=34)
pair(U, R2, "tape_tower", "Recording Tower", *EC, 33, 32, "solid", "elec")
# Cream Equipment Cabinet (note 107, user): a locker-type container, stackable. Stacking = IsStackable + IsTable + IsMoveAble + Surface.
# Note 111 (user: "can't be built on top of each other ... model too big to stack 3 high"): (1) it could not stack at all because the tiles
# had no IsMoveAble (vanilla's canPlaceMoveableInternal ignores a tile without it; added in kbw_tilepatch._dylan_more_props); (2) the art box is
# 73 px (36.5 units) tall (left edge rows 151-224), not 66, so Surface 32 sank each cabinet 4-5 units into the one below. Surface 36:
# vanilla allows another while stack height + Surface <= 96: 2nd 36 + 36 = 72 ok, 3rd 72 + 36 = 108 refused, i.e. exactly 2 high
# (composite dylan/_cabinet_stack2.png). A "cont" piece with a surface is stackable.
CABINET_SURFACE = 36
pair(U, R2, "cream_cabinet", "Cream Equipment Cabinet", *EC, 35, 34, "cont", "metalcont", cont=("locker", 30), surface=CABINET_SURFACE)
# Note 113 (user: "the beige office printer is just the two rear orientations of the beige PC with green screen"): 40 / 41 are the
# front views (Facing E / S, screen showing) and 42 / 43 the same computer seen from behind (Facing N / W, no screen; one object:
# same CustomName "Computer", Material Electric, Surface 34). One piece with 4 orientations; the id of the printer
# (community.dylan.rf.beige_printer) is dropped. The copy order (41, 40, 42, 43) is unchanged, so no copy index moves.
piece(U, R2, "green_screen_pc", "Beige PC with Green Screen", *EC, {"N": 41, "W": 40, "S": 42, "E": 43}, "tt", "elec_s", surface=34)
# Random Furniture 03 (lab / radio / electrical)
pair(U, R3, "microscope_white", "Old White Microscope", *LAB, 0, 1, "tt", "elec_s", surface=34)
single(U, R3, "test_tubes", "Teal Test Tube Rack", *LAB, 2, "tt", "fabric", fa="N", surface=34)
single(U, R3, "lab_unit", "Lab Test Unit", *LAB, 3, "tt", "elec_s", fa="W", surface=34)
# Note 113 (user: "the white binocular microscope is just the two rear orientations of the black one, no colour difference"): 4 / 5 are
# Facing S / E, 6 / 7 Facing N / W of the same "Microscope" (Material Pipes). One piece, 4 orientations; the id
# community.dylan.rf.microscope_white2 is dropped. Copy order (4, 5, 6, 7) unchanged.
piece(U, R3, "microscope_black", "Black Binocular Microscope", *LAB, {"N": 4, "W": 5, "S": 6, "E": 7}, "tt", "elec_s", surface=34)
# Telescope on Tripod (user, note 101): the Refractor Telescope (8 / 9) and Tripod Telescope (10 / 11) are ONE object with 4
# orientations. Pack Facing: 8 N, 9 W, 10 S, 11 E -> KBW faces S, E, N, W. Id of the tripod one kept; the refractor id is dropped.
# Walk-through (user). The faces are inserted in the old copy order (8, 9, 10, 11), so no copy index moves.
piece(U, R3, "telescope_tripod", "Telescope on Tripod", *LAB, {"S": 8, "E": 9, "N": 10, "W": 11}, "floor", "metal")
RADG = dict(id="community.dylan.rf03.field_radios", name="Field Radios")
# Note 113 (user: "field radios need a mirrored orientation, and should function as radios"): the pack ships ONE orientation per
# colour; the other is the left-right mirror (i + MIRROR, copies appended to LATE) and the pieces are working radios (FUNC below).
for lv, (i, col, f) in enumerate([(12, "Grey", "E"), (13, "Yellow", "S"), (14, "Blue", "N"), (15, "Orange", "W")], 1):
    piece(U, R3, "field_radio_%s" % col.lower(), "%s Field Radio" % col, *EC,
          {OPP[f]: i, OPP[MIR_FACING[f]]: i + MIRROR}, "tt", "elec_s", group=RADG, level=lv, surface=34)
pair(U, R3, "radio_cabinet_green", "Green Radio Cabinet", *EC, 17, 16, "solid", "elec")
pair(U, R3, "radio_cabinet_grey", "Grey Radio Cabinet", *EC, 18, 19, "solid", "elec", fa="N", fb="W")
# Reel Audio Recorder Cabinet (user, note 101): the Dark Grey Equipment Cabinet (22 / 23) is the rear view of the same cabinet.
# Pack Facing (all four tiles are "Audio Recorder"): 20 S, 21 E, 22 N, 23 W -> KBW faces N, W, S, E. One piece, 4 orientations,
# id of the recorder cabinet kept (the dark cabinet id is dropped); the copy order (20, 21, 22, 23) is unchanged.
piece(U, R3, "recorder_cabinet", "Reel Audio Recorder Cabinet", *EC, {"N": 20, "W": 21, "S": 22, "E": 23}, "solid", "elec")
piece(U, R3, "fuse_box", "Fuse Box", FA, "Electrical Boxes", {"W": 24, "N": 25}, "wall", "elec_s", high=True)
piece(U, R3, "electric_box", "Round Electric Box", FA, "Electrical Boxes", {"W": 26, "N": 27}, "wall", "elec_s", high=True)
# user (2026-12, note 117): one card "Electrical Cabinets", Blue / Yellow as levels (ids unchanged)
ELECG = dict(id="community.dylan.rf.electric_cabinets", name="Electrical Cabinets")
pair(U, R3, "electric_cabinet_blue", "Blue Electrical Cabinet", FA, "Electrical Boxes", 28, 29, "solid", "metal", group=ELECG, level=1)
pair(U, R3, "electric_cabinet_yellow", "Yellow Electrical Cabinet", FA, "Electrical Boxes", 30, 31, "solid", "metal",
     fa="N", fb="W", group=ELECG, level=2)
# 2 tiles wide (user, 2026-11-30): Facing E = 41 (north square) + 40 (south), Facing S = 42 (west) + 43 (east);
# joins checked by composite (zomboid/communitytilepack/dylan/_whiteboard_layouts.png). 41 / 43 were added later, so
# their copies go at the END of the copy list (LATE) and no earlier copy index moves.
piece(U, R3, "whiteboard", "Whiteboard on Stand (2 Wide)", FA, "Decor", {"W": [[41], [40]], "N": [[42, 43]]},
      "floor", "metal")        # note 101 (user): walk-through
# Laboratory Flasks (52 / 53) and Flask and Test Tube Rack (62 / 63) are the fill OVERLAYS of the Lab Shelving built in file 41
# (the pack's WorldFiller_dylan.lua: shelf 54 -> 52, 55 -> 53, 60 -> 62, 61 -> 63). No longer buildable (retired); their copies stay
# and are registered as overlays of WE's sprites of those shelves (WECommunity_DylansRandomFurniture03_54 / 55 / 60 / 61).
piece(U, R3, "flasks", "Laboratory Flasks", *LAB, {"N": 52, "W": 53}, "overlay", "fabric", retired=True)
piece(U, R3, "flask_rack", "Flask and Test Tube Rack", *LAB, {"N": 62, "W": 63}, "overlay", "fabric", retired=True)
# Random Furniture 04 (skipped: 12-19 metal racks + their fill overlays, duplicates of existing shelving; 22 / 23 /
# 28-31 empty cells)
SACKG = dict(id="community.dylan.rf04.sacks", name="Storage Sacks")
for lv, (a, col) in enumerate([(0, "Beige"), (2, "Blue"), (4, "Green"), (6, "Grey")], 1):
    pair(U, R4, "sack_%s" % col.lower(), "%s Storage Sack" % col, "Containers", "Sacks", a + 1, a, "cont", "crate",
         cont=("counter", 25), group=SACKG, level=lv)
for slug, col, i, f in [("yellow", "Yellow", 8, "E"), ("olive", "Olive", 9, "S"), ("red", "Red", 10, "E"),
                        ("purple", "Purple", 11, "S")]:
    single(U, R4, "rope_ladder_%s" % slug, "%s Rope Ladder (Decoration)" % col, DEC, "Wall Decor", i, "wall", "fabric",
           fa=f, high=True)
pair(U, R4, "plant_table", "Trellis Plant Table", "Vegetation", "Potted Plants", 21, 20, "floor", "planter")
# Desk Paper Stacks (24 / 27) are the fill overlays of the Black Desk Shelf Rack (pack: rack 25 -> overlay 24, rack 26 -> overlay 27).
# The rack is a table-top CONTAINER now (note 101, "ttcont", Reinforced version through the "reinforce" tag); the papers are retired.
piece(U, R4, "desk_papers", "Desk Paper Stacks", FA, "Decor", {"N": 24, "W": 27}, "overlay", "fabric", retired=True)
piece(U, R4, "desk_rack", "Black Desk Shelf Rack", "Containers", "Shelves", {"N": 25, "W": 26}, "ttcont", "fabric",
      cont=("shelves", 20), surface=34, tags=("reinforce",))

# Fill overlays (note 101): {container sprite: [overlay sprites]}, the game picks one of the listed overlays at random (the
# pack lists each twice = always this one). Our rack copies take our overlay copies; the Lab Shelving of file 41 is built from
# WE's WECommunity_* sprites, so its overlays are registered on those names (as note 92 did for the Bookies shelves).
OVERLAYS_WE = {"WECommunity_DylansRandomFurniture03_54": (R3, 52), "WECommunity_DylansRandomFurniture03_55": (R3, 53),
               "WECommunity_DylansRandomFurniture03_60": (R3, 62), "WECommunity_DylansRandomFurniture03_61": (R3, 63)}
OVERLAYS_OURS = {(R4, 25): (R4, 24), (R4, 26): (R4, 27)}


# Tiles added to a piece after its copies were numbered: copied after everything else, so the copy indices of all
# other tiles stay fixed (pieces already built in a world keep their sprites). Append new entries at the end only.
LATE = [(R3, 41), (R3, 43), (FR, 9 + MIRROR), (FR, 8 + MIRROR),   # the last two: note 99, Black Low Table 2nd orientation
        (FR, 10 + MIRROR), (FR, 11 + MIRROR),                     # note 101: Black Treatment Chair 2nd orientation
        (R3, 12 + MIRROR), (R3, 13 + MIRROR), (R3, 14 + MIRROR), (R3, 15 + MIRROR)]   # note 113: Field Radios 2nd orientation

# Art re-centred on the tile (note 101, user: the Alarm Clock Radios sat below the table top and hung off its edge). Slugs of the
# small table-top radios / speakers whose pack art sits well off the tile centre and ~6 px low (Orange Retro Radio cx +24 / -20,
# Alarm Clock Radios +18 / -14, Speaker Bar +22 / -20, bottoms 162-171). kbw_tilepatch._dylan_recentre moves each copy so its art
# is centred on the tile (x 64) and its footprint sits on the Surface-34 plane, like vanilla's radio (see the function).
RECENTRE = {"orange_radio", "black_media_player", "brown_media_player", "boombox", "speaker_bar",
            # note 113: the Field Radios sit 3-5 px below the Surface-34 seat (art bottoms 174-178 vs 170-173) and up to 2.5 px off x 64
            "field_radio_grey", "field_radio_yellow", "field_radio_blue", "field_radio_orange"}


# Functional DylansElectronics01 pieces (user, 2026-12, note 91). slug -> mechanism:
#   tv      working IsoTelevision on NEW tiles in KBWCommunityTVScreens (kbw_tilepatch.DYLAN_TVS); the IceShell
#           copies of these tiles stay at their fixed indexes, unused
#   radio   nativeObject radio (vanilla radio tile flags on the IceShell copy)
#   lamp / spot   nativeObject lightSwitch (light flags on the IceShell copy, no lit art)
# user, 2026-12-06: turned off, then back on the same day (Lifestyle: Hobbies is added for the yoga test, so the record
# player's jukebox hook can be tested too). False = record player is plain decoration and the Lua is not shipped.
OPTIONAL_ENABLED = False     # 2026-12-06 (user, after an in-game test with Lifestyle: no jukebox menu): static prop
#   record   decoration unless Lifestyle: Hobbies is active; then the Lua shim written by write_optional_lua sets the
#           tile properties that mod looks for (our tile data stays plain). (Removed and restored by the user, 2026-12-06;
#           OPTIONAL_ENABLED below switches the hook. The Sapph's Cooking blender hook was removed earlier.)
FUNC = {"grey_crt_tv": "tv", "retro_tv": "tv", "orange_radio": "radio", "boombox": "radio",
        "black_media_player": "radio", "brown_media_player": "radio", "tripod_lamp": "lamp", "spotlight": "spot",
        "record_player": "record" if OPTIONAL_ENABLED else None,
        # note 113: the Field Radios (file 80) are working radios the same way
        "field_radio_grey": "radio", "field_radio_yellow": "radio", "field_radio_blue": "radio", "field_radio_orange": "radio",
        # note 117: the Ham Radio Transceiver is a real two-way ham radio (vanilla Base.HamRadio1 device data)
        "reel_recorder": "ham"}
for _p in PIECES:
    _p["func"] = FUNC.get(_p["slug"]) if _p["file"] in ("electronics", "furniture") else None


def _build_copies():
    out, late = [], {}
    for p in PIECES:
        for face, rows in p["faces"].items():
            for r, row in enumerate(rows):
                for c, t in enumerate(row):
                    e = dict(sheet=p["sheet"], src=t, kind=p["kind"], face=face, name=p["name"],
                             group=(p["group"] or {}).get("name", ""), surface=p["surface"],
                             high=p["high"], cont=p["cont"], func=p["func"], slug=p["slug"], retired=p["retired"],
                             grid=(c, r) if (len(rows) > 1 or len(row) > 1) else None)
                    if (p["sheet"], t) in LATE:
                        late[(p["sheet"], t)] = e
                    else:
                        out.append(e)
    return out + [late[k] for k in LATE]


COPIES = _build_copies()
_POS = {(e["sheet"], e["src"]): j for j, e in enumerate(COPIES)}
assert len(_POS) == len(COPIES)


def slot_name(slot):
    """Sprite name of IceShell slot `slot` (0-based over both tilesets)."""
    return "%s_%d" % (ICESHELL, slot) if slot < SPLIT else "%s_%d" % (ICESHELL2, slot - SPLIT)


def copy_name(sheet, src):
    return slot_name(BASE + _POS[(sheet, src)])


def tabletop_names():
    return [copy_name(e["sheet"], e["src"]) for e in COPIES if e["kind"] in ("tt", "ttcont") and not e["retired"]]


def overlay_map():
    """{container sprite: [overlay sprites]} of the Dylan fill overlays (note 101): our rack copies and WE's lab shelving names."""
    out = {copy_name(*c): [copy_name(*o)] * 2 for c, o in OVERLAYS_OURS.items()}
    out.update({we: [copy_name(*o)] * 2 for we, o in OVERLAYS_WE.items()})
    return out


OVERLAY_LUA_NAME = "KBWCommunity_DylanOverlays.lua"


def write_overlay_lua(dest_path):
    """Fill overlays (note 101) for the Black Desk Shelf Rack (our copies) and the Lab Shelving of file 41 (WE's sprites): the same
    vanilla ContainerOverlays registration the pack uses (WorldFiller_dylan.lua), as store_assets.write_overlay_lua."""
    rows = "\n".join('overlayMap["%s"] = {{ name = "other", tiles = {%s} }}' % (
        shelf, ", ".join('"%s"' % o for o in ovs)) for shelf, ovs in sorted(overlay_map().items()))
    lua = ("-- AUTO-GENERATED by pz_craft_loops/dylan_more_data.py -- do not edit by hand.\n"
           "-- Fill overlays: Black Desk Shelf Rack (Dylan RandomFurniture04 25 / 26 copies) and the Lab Shelving built from\n"
           "-- WE's WECommunity_DylansRandomFurniture03_54 / 55 / 60 / 61 (flasks, flask and test tube rack).\n"
           "local overlayMap = {}\noverlayMap.VERSION = 1\n%s\n"
           "if not TILEZED and getContainerOverlays then\n"
           "    getContainerOverlays():addOverlays(overlayMap)\nend\n" % rows)
    for bad in ("next(", "goto ", "<<", ">>"):
        assert bad not in lua, bad
    os.makedirs(os.path.dirname(dest_path), exist_ok=True)
    open(dest_path, "w", encoding="utf-8", newline="\n").write(lua)
    return dest_path


# ---------------------------------------------------------------------------------------------
# Optional-mod shim (note 91): KBWCommunity_DylanOptional.lua
# (The Sapph's Cooking blender hook was removed by the user, 2026-12.)
# Lifestyle: Hobbies finds its jukeboxes purely by tile property: CustomName "Jukebox" (its ContextSelfNames,
# server command handlers, interaction scan), GroupName "Gramophone" = its table-top record player (LS_Inventions_2/3).
# When LifestyleHobbies is active our record player tiles get exactly those properties (+ IsMoveAble, like its tile).
# The properties are set at runtime only while the mod is active, so without the mod the tiles stay plain decoration.
def piece_sprites(slug):
    out = []
    for p in PIECES:
        if p["slug"] == slug and p["file"] == "electronics":
            for rows in p["faces"].values():
                for row in rows:
                    out += [copy_name(p["sheet"], t) for t in row]
    return out


OPTIONAL_LUA_NAME = "KBWCommunity_DylanOptional.lua"
LIFESTYLE_MOD = "LifestyleHobbies"

_OPTIONAL_LUA = r'''-- AUTO-GENERATED by pz_craft_loops/dylan_more_data.py -- do not edit by hand.
-- Optional-mod hook for the Dylan record player (file 78). Nothing here runs unless the named mod is active.
--  * Lifestyle: Hobbies (LifestyleHobbies): its jukebox code recognises a jukebox by the tile property
--    CustomName = "Jukebox" (GroupName "Gramophone" = its table-top record player). Our record player tiles get those.
local HOOKS = {
    {
        mod = "@LIFESTYLE_MOD@",
        sprites = { @RECORD@ },
        props = { CustomName = "Jukebox", GroupName = "Gramophone", IsMoveAble = "true" },
    },
}

local function modActive(id)
    if not getActivatedMods then return false end
    local mods = getActivatedMods()
    if not mods then return false end
    return mods:contains(id) == true
end

local function itemExists(full)
    if not full then return true end
    if not getScriptManager then return false end
    local sm = getScriptManager()
    return sm ~= nil and sm:FindItem(full) ~= nil
end

local applied = {}

local function apply(source)
    for h = 1, #HOOKS do
        local hook = HOOKS[h]
        if not applied[h] and modActive(hook.mod) and itemExists(hook.item) then
            local done = 0
            for s = 1, #hook.sprites do
                local sprite = getSprite and getSprite(hook.sprites[s]) or nil
                local props = sprite and sprite:getProperties() or nil
                if props then
                    local ok = pcall(function()
                        for key, value in pairs(hook.props) do
                            if not props:has(key) or props:get(key) ~= value then props:set(key, value) end
                        end
                    end)
                    if ok then done = done + 1 end
                end
            end
            if done == #hook.sprites then
                applied[h] = true
                print("[KBWCommunityDylanOptional] " .. hook.mod .. ": properties set on " .. tostring(done) .. " tiles (" .. tostring(source) .. ")")
            end
        end
    end
end

pcall(apply, "load")
if Events then
    if Events.OnGameBoot then Events.OnGameBoot.Add(function() pcall(apply, "OnGameBoot") end) end
    if Events.OnGameStart then Events.OnGameStart.Add(function() pcall(apply, "OnGameStart") end) end
    if Events.OnServerStarted then Events.OnServerStarted.Add(function() pcall(apply, "OnServerStarted") end) end
end
'''




def render_optional_lua():
    q = lambda names: ", ".join('"%s"' % n for n in names)
    return (_OPTIONAL_LUA.replace("@LIFESTYLE_MOD@", LIFESTYLE_MOD)
            .replace("@RECORD@", q(piece_sprites("record_player"))))


def write_optional_lua(dest_path):
    """Writes KBWCommunity_DylanOptional.lua, or (OPTIONAL_ENABLED False) removes a copy left by an earlier build, so the
    hook is not shipped. Returns the path written, or None."""
    if not OPTIONAL_ENABLED:
        if os.path.isfile(dest_path):
            os.remove(dest_path)
        return None
    os.makedirs(os.path.dirname(dest_path), exist_ok=True)
    open(dest_path, "w", encoding="utf-8", newline="\n").write(render_optional_lua())
    return dest_path
