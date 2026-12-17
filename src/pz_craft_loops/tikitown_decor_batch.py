# -*- coding: utf-8 -*-
"""Generate 57_tikitown_decor_batch.json (user, 2026-12-14): a batch of Drazion's TikiTown sheets nothing built yet.

Coverage check first (_tiki_batch_scan.py, every definition we ship, WE's installed Expansion, Knox core / VE):
  * tikitown_wall_decoration_06: WE's own Expansion (20_tikitown.json) already builds 0-47 and 52-63 (single
    tiles, Deer / Brick Building halves as separate posters). Only 48-51 (Framed Tree Landscape, 2 wide) are left,
    and the user holds back the 2-wide pieces of that sheet: nothing new from 06.
  * tikitown_wall_decoration_05: WE builds 29 / 30 (Ren & Stimpy) only. Everything else here is unbuilt.

Pieces (pack tiles unless noted; the user's indexes read off the sheet picture, mapped to the tiles by their art):
  Posters (subcategory "Posters": name_tooltip_pass.strip_poster_xp removes the construction XP at build time).
    WE's wall-art model (Expansion 20_tikitown.json): overlay hung on the host wall, isProp, plank + nails +
    cotton fabric. Facing S tile -> N face, Facing E / W tile -> W face.
    wall_decoration_05: 11/12, 13/14, 15/26, 24/25, 32-47 (8 pairs), 56-63 (4 pairs), Fancy Cat 48-51 (2 wide).
    walls_decoration_09: 6/7, 8/9, 12-19 (4 pairs), Art Decor 3 20-23 (2 wide), PA license plate 28/29.
  Trim (tikitown_trim_01, all but the last tile 24): 3 base trims (tan stone 0-3, gray stone 8-11, black 16-19:
    run W/N, corner NW, end) + white crown moulding 4/5 run, 7 corner, 6 end bracket. Newburbs trim model.
  LED wall lights (tikitown_whatthefun_01 44-47 north wall, 49-52 west wall; the pack's own light colours,
    radius 12, no lit art): TikiTown wall-lamp model (52_tikitown_lighting: native light switch).
  Black half wall (whatthefun 0-3: wall W/N, corner, pillar) as a normal half wall, plus a "Green Glow" version on
    OUR COPIES of 0 / 1 (tileset KBWTikiTownGlowWalls in the wall-overlay tiledef 8179) with a soft green light
    (90/255/60, radius 3) and IsMoveAble (needed for a light outside a map room), built as a native light switch.
    Map-placed half walls are untouched.
  Windows (tikitown_windows_01 / _02): window panes into a window frame (Knox VE window model, needWindowFrame).
    Open / smashed / glass-removed states come from the tiles' own offsets. The tall arched panes 16-18 are north
    only, and their cream frames 19-21 (WindowN walls) are built as window-frame walls (north only).
    windows_02 0-3, 16-19, 32-35 are 2 wide (W face rows [b],[a], N face row [c, d]: composited).
  tikitown-props-05: fish tank 8 (S) / 9 (W); window planters 49-54 (3 pairs, hung like Dirkies' window planters,
    same "Window Planters" card, levels 5-7).
NOT tested in game.
"""
import copy
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kbw_tilepatch as k              # noqa: E402
import newburbs_trim as nt             # noqa: E402
import tikitown_lighting as tl         # noqa: E402

OUT = r"c:\Users\josep\Kiro\zomboid\tikitown\57_tikitown_decor_batch.json"
NS = "worldessentials.tikitown."
D5, D9, TRIM, WTF = "tikitown_wall_decoration_05", "tikitown_walls_decoration_09", "tikitown_trim_01", "tikitown_whatthefun_01"
W1, W2, P5 = "tikitown_windows_01", "tikitown_windows_02", "tikitown-props-05"
TAGS = ["tikitown", "drazion", "world-essentials"]

# ---- posters: (sheet, slug, name, N face rows, W face rows) -------------------------------------------------
POSTERS = [
    (D5, 11, "Sunset Wall Art (Tall)", [[11]], [[12]]),
    (D5, 13, "Traditional Jesus Painting", [[13]], [[14]]),
    (D5, 15, "Nirvana Poster", [[15]], [[26]]),
    (D5, 24, "Blue Landscape Wall Art", [[24]], [[25]]),
    (D5, 32, "Small Blue Landscape Wall Art", [[32]], [[33]]),
    (D5, 34, "Multicolored Vinyl Wall Art", [[34]], [[35]]),
    (D5, 36, "Abstract Clocks Wall Art", [[36]], [[37]]),
    (D5, 38, "Graytoned Sail Boats Wall Art", [[38]], [[39]]),
    (D5, 40, "Oasis Poster", [[40]], [[41]]),
    (D5, 42, "AC/DC Poster", [[42]], [[43]]),
    (D5, 44, "Led Zeppelin Poster", [[44]], [[45]]),
    (D5, 46, "Alice Cooper Poster", [[46]], [[47]]),
    (D5, 48, "Fancy Cat Wall Art (2 Wide)", [[50, 51]], [[49], [48]]),
    (D5, 56, "Smashing Pumpkins Poster", [[56]], [[57]]),
    (D5, 58, "Alice in Chains Poster", [[58]], [[59]]),
    (D5, 60, "Steppenwolf Poster", [[60]], [[61]]),
    (D5, 62, "Rap Poster", [[62]], [[63]]),
    (D9, 6, "\"What?\" Cat Wall Decal", [[6]], [[7]]),
    (D9, 8, "Vampire Bite Wall Decal", [[8]], [[9]]),
    (D9, 12, "\"I Bite\" Cat Wall Decal", [[12]], [[13]]),
    (D9, 14, "Fu Wall Hanging", [[14]], [[15]]),
    (D9, 16, "Plum Blossom Wall Art", [[16]], [[17]]),
    (D9, 18, "Birds on a Branch Wall Art", [[18]], [[19]]),
    (D9, 20, "Chinese Landscape Wall Art (2 Wide)", [[20, 21]], [[23], [22]]),
    (D9, 28, "PA License Plate", [[28]], [[29]]),
]

# ---- trim: (slug, colour name, run W, run N, corner, end) -----------------------------------------------------
TRIMS = [("tan_stone", "Tan Stone Base Trim", 0, 1, 2, 3),
         ("gray_stone", "Gray Stone Base Trim", 8, 9, 10, 11),
         ("black", "Black Base Trim", 16, 17, 18, 19),
         ("crown_white", "White Crown Moulding", 4, 5, 7, 6)]

# ---- LED wall lights: (slug, name, N tile, W tile) -------------------------------------------------------------
LEDS = [("green", "Green", 44, 49), ("blue", "Blue", 45, 51), ("purple", "Purple", 46, 50), ("red", "Red", 47, 52)]

# ---- our copies (one small tileset in the wall-overlay tiledef 8179), FIXED indexes, append only -----------------
#   0 / 1  glow half wall (whatthefun 0 W, 1 N)       2 / 3  well-water spigot (newburbs details 52 W, 53 N)
GLOW_TILESET = "KBWTikiTownExtras"
GLOW_SRC = (0, 1)                       # copy index = source index (W wall, N wall)
GLOW_LIGHT = [(b"lightswitch", b""), (b"lightR", b"90"), (b"lightG", b"255"), (b"lightB", b"60"),
              (b"LightRadius", b"3"), (b"IsMoveAble", b"")]
DET = "tt_newburbs_details_01"
SPIGOT = {2: 52, 3: 53}                 # copy index -> source (52 Facing E attachedW, 53 Facing S attachedN)
# water like our hand-pump sinks (kbw_tilepatch._pump_sink_props): infinite + waterPiped, the moved-sink marker is
# cleared by the pump-sink Lua (its sprite list includes these copies)
SPIGOT_WATER = [(b"waterAmount", b"999999"), (b"waterMaxAmount", b"999999"), (b"waterPiped", b""),
                (b"CustomName", b"(Well Water)")]


def spigot_sprites():
    return [glow_sprite(i) for i in SPIGOT]

# ---- windows: (sheet, slug, name, material, faces {face: rows}, glass panes, frame?) ------------------------------
WINDOWS = [
    (W1, "brown_round", "Brown Round Window", {"W": [[0]], "N": [[1]]}, 1, False),
    (W1, "small_slit", "Small Slit Window (Locked)", {"W": [[8]], "N": [[9]]}, 1, False),
    # (user, in game 2026-12-14) removed: the tall arched windows (16 / 17), the tall paned window (18) and their tall frames
    # (19-21): too big for any window wall piece, wrong angle, misaligned. Never shipped.
    (W1, "brown_double", "Brown Double Window", {"W": [[24]], "N": [[25]]}, 2, False),
    (W1, "white_double", "White Double-Hung Window", {"W": [[32]], "N": [[33]]}, 2, False),
    (W2, "white_casement_2w", "White Casement Window (2 Wide)", {"W": [[1], [0]], "N": [[2, 3]]}, 4, False),
    (W2, "white_sash_2w", "White Sash Window (2 Wide)", {"W": [[17], [16]], "N": [[18, 19]]}, 4, False),
    (W2, "brown_awning_2w", "Brown Awning Window (2 Wide)", {"W": [[33], [32]], "N": [[34, 35]]}, 4, False),
    (W2, "old_style_brown", "Old Style Window (Full Height)", {"W": [[48]], "N": [[49]]}, 4, False),
    (W2, "old_style_white", "Old Style Window with Panel (Full Height)", {"W": [[56]], "N": [[57]]}, 3, False),
]

# ---- window planters: (W tile, slug, name, planted) --------------------------------------------------------------
PLANTERS = [(49, "tt_blue", "Window Planter (Blue Flowers)", True),
            (51, "tt_purple", "Window Planter (Purple Flowers)", True),
            (53, "tt_empty_black", "Black Window Planter (Empty)", False)]
PLANTER_GROUP = {"id": "community.dirkies.window_decor.planters", "name": "Window Planters",
                 "translationKey": "IGUI_community_dirkies_window_decor_planters_group"}


def _s(sheet, i):
    return "%s_%d" % (sheet, i)


def _faces(sheet, spec):
    return {f: {"layers": [{"rows": [[_s(sheet, i) for i in row] for row in rows]}]} for f, rows in spec.items()}


def _first(faces):
    f = faces.get("W") or faces.get("N") or next(iter(faces.values()))
    return f["layers"][0]["rows"][0][0]


def _hammer():
    return {"id": "tool_hammer", "role": "tool", "mode": "keep", "resourceType": "Item", "tags": ["base:hammer"],
            "amount": 1, "flags": ["Prop1", "MayDegradeVeryLight"]}


def _mat(ident, item, amount):
    return {"id": ident, "role": "material", "mode": "consume", "resourceType": "Item", "items": [item], "amount": amount}


def _b(slug, name, cat, sub, faces, placement, req, con, obj, material="Wood", group=None, extra_stage=None, tags=()):
    st = {"id": "built", "geometry": {"faces": faces}, "requirements": req, "construction": con, "object": obj}
    st.update(extra_stage or {})
    b = {"id": NS + slug, "allowSpriteReuse": True, "translationKey": "IGUI_WETiki_" + slug.replace(".", "_"),
         "displayName": name, "category": cat, "subcategory": sub, "material": material, "materialTags": [material],
         "iconSprite": _first(faces), "placement": placement, "tags": TAGS + list(tags), "stages": [st]}
    if group:
        b["group"] = group
    return b


def posters():
    out = []
    for sheet, first, name, n_rows, w_rows in POSTERS:
        tiles = len(n_rows[0]) * len(n_rows)
        req = {"inputs": [_mat("wood_frame", "Base.Plank", tiles), _mat("fasteners_nails", "Base.Nails", 2 * tiles),
                          {"id": "canvas", "role": "consumable", "mode": "drain", "resourceType": "Item",
                           "items": ["Base.FabricRoll_Cotton"], "amount": 1, "uses": 4 * tiles}, _hammer()],
               "skills": {"Woodwork": 1}}
        con = {"time": 200, "timedAction": "BuildWallHammer", "completionSound": "BuildWoodenStructureLarge",
               "category": "Carpentry", "xp": {"Woodwork": 10}}       # xp stripped at build (subcategory Posters)
        obj = {"blockAllSquare": False, "canPassThrough": True, "canBarricade": False, "isProp": True}
        out.append(_b("%s_%d" % (sheet, first), name, "Decorations and Landscaping", "Posters",
                      _faces(sheet, {"N": n_rows, "W": w_rows}), {"kind": "overlay", "needToBeAgainstWall": True},
                      req, con, obj, material="Other", tags=["poster"]))
    return out


def trims():
    out = []
    for slug, name, rw, rn, corner, end in TRIMS:
        group = {"id": NS + "trim01_" + slug, "name": name, "translationKey": "IGUI_WETiki_trim01_%s_group" % slug}
        pieces = [("run", name, {"W": [[rw]], "N": [[rn]]}, "overlay"),
                  ("corner", name + ", Corner", {"W": [[corner]]}, "overlay_corner"),
                  ("end", name + ", End", {"W": [[end]]}, "overlay")]
        for lvl, (p, pname, spec, pc) in enumerate(pieces, 1):
            extra = {"callbacks": {"onIsValid": nt.CORNER_ISVALID}} if pc == "overlay_corner" else None
            b = _b("trim01_%s_%s" % (slug, p), pname, "Decorations and Landscaping", "Newburbs Trim",
                   _faces(TRIM, spec), nt._placement(pc), nt._recipe(), nt._construction(), nt._object_block(pc),
                   group=dict(group, level=lvl), extra_stage=extra, tags=["trim"])
            b["tooltipKey"] = "Tooltip_KBW_DecorativeWallFixture"
            b["pieceClass"] = "decoration"
            out.append(b)
    return out


def leds():
    g = {"id": NS + "light_led_wall", "name": "TikiTown LED Wall Lights",
         "translationKey": "IGUI_WETiki_light_led_wall_group"}
    wall = {"kind": "object", "needToBeAgainstWall": True, "requiresFloor": False}
    out = []
    for lvl, (slug, colour) in enumerate([(s, c) for s, c, _n, _w in LEDS] + [(s, c) for s, c, _h, _r in LED_EXTRA], 1):
        out.append(tl._piece("led_" + slug, "%s LED Wall Light" % colour, "Wall Lights",
                             {"N": {"layers": [{"rows": [[led_sprite(lvl - 1, "N")]]}]},
                              "W": {"layers": [{"rows": [[led_sprite(lvl - 1, "W")]]}]}},
                             tl.OBJ_WALL, tl._req(), wall, g, lvl))
    return out


def glow_sprite(i):
    return "%s_%d" % (GLOW_TILESET, i)


def copy_tiles(tts):
    """[(source sprite, copy sprite, props)] for tikitown_wall_overlays.write_overlay_assets (appended there)."""
    src = tts[WTF.encode()][6]
    out = []
    for i in GLOW_SRC:
        props = [kv for kv in src[i] if kv[0] not in {a for a, _b in GLOW_LIGHT}] + list(GLOW_LIGHT)
        out.append((_s(WTF, i), glow_sprite(i), sorted(props)))
    dsrc = tts[DET.encode()][6]
    for j, s in SPIGOT.items():
        props = [kv for kv in dsrc[s] if kv[0] not in {a for a, _b in SPIGOT_WATER}] + list(SPIGOT_WATER)
        out.append((_s(DET, s), glow_sprite(j), sorted(props)))
    psrc = tts[P5.encode()][6]
    for j, (s, edge, mirrored, ladder) in TRELLIS.items():
        props = [kv for kv in psrc[s] if kv[0] not in _TRELLIS_DROP]
        props.append((("attached" + edge).encode(), b""))
        if ladder:      # a working ladder like ladders.py: the ladder flag + BlocksPlacement + forceFade
            have = {kk for kk, _v in props}
            props += [(kk, b"") for kk in (("ladder" + edge).encode(), b"BlocksPlacement", b"forceFade") if kk not in have]
        out.append((_s(P5, s), glow_sprite(j), sorted(props), mirrored))
    return [t if len(t) == 4 else t + (False,) for t in out]


# OneLife graffiti (user 2026-12-14): WE's two server-branding images as spray-painted wall overlays, about 2/3 up the
# wall, both wall directions. Generated art in KBWTikiTownExtras 8-11 (W, N of each), the vanilla graffiti tile props
# (overlay_graffiti_wall_01_85 / _100: WallOverlay + attachedW / attachedN).
_BRAND = r"C:\Program Files (x86)\Steam\steamapps\workshop\content\108600\3733324672\mods\World Essentials\42\media\ui\ServerBranding"
GRAFFITI = [(8, "OneLife_LoadingEmblem.png", "onelife_emblem", "OneLife Emblem Graffiti"),
            (10, "OneLife_ServerIcon_source.png", "onelife_heart_knife", "OneLife Heart and Knife Graffiti")]
GRAFFITI_SIZE = 58          # wall units (px at 2x) along the wall and up it; a wall square is 64 wide, 192 tall
GRAFFITI_CENTRE = 128       # height of the art's centre above the floor (2/3 of the 192 px wall)
GRAFFITI_ALPHA = 0.92       # sprayed on: a touch of the wall shows through


def graffiti_art(fname, face):
    """128 x 256 tile with the image painted on the W or N wall plane (sheared like the wall)."""
    from PIL import Image
    im = Image.open(os.path.join(_BRAND, fname)).convert("RGBA")
    im = im.crop(im.getbbox())
    side = max(im.size)
    sq = Image.new("RGBA", (side, side), (0, 0, 0, 0))
    sq.paste(im, ((side - im.width) // 2, (side - im.height) // 2))
    s = GRAFFITI_SIZE
    sq = sq.resize((s, s), Image.LANCZOS)
    a = sq.split()[3].point(lambda v: int(v * GRAFFITI_ALPHA))
    sq.putalpha(a)
    # centre on the wall by the art's visual weight (alpha centroid), not its box (user, 2026-12-14: the north-wall
    # versions sat too far east). Vanilla wall art spans x 0-65 (W wall) and 60-124 (N wall): wall-plane centres
    # u = 32.5 (W, x = u) and u = 28 (N, x = 64 + u).
    import numpy as np
    al = np.asarray(sq.split()[3], dtype=float)
    ca = float((al.sum(0) * np.arange(s)).sum() / max(al.sum(), 1.0))
    u0 = (32.5 if face == "W" else 28.0) - ca
    v_top = GRAFFITI_CENTRE + s // 2
    # wall plane (u along the wall, v up) -> screen: W wall x = u, y = 224 - u / 2 - v; N wall x = 64 + u, y = 192 + u / 2 - v
    if face == "W":
        c = 224 - u0 / 2.0 - v_top
        coeffs = (1, 0, -u0, 0.5, 1, -0.5 * u0 - c)
    else:
        c = 192 + u0 / 2.0 - v_top
        coeffs = (1, 0, -(64 + u0), -0.5, 1, 0.5 * (64 + u0) - c)
    return sq.transform((128, 256), Image.AFFINE, coeffs, resample=Image.BICUBIC)


# LED wall lights centred on their wall (user, in game 2026-12-14: "each should be centered along its current height level").
# The pack art sits off-centre (alpha-centroid x: N 88-96 against the wall's 92, W 17-34 against 32.5). Our copies in
# KBWTikiTownExtras 12-19 (N, W of each colour, LEDS order) move the art along its wall plane (W wall: dy = -dx / 2, N wall:
# dy = +dx / 2), so it keeps its height on the wall. Props and depth as the pack tile (no Drazion assignment).
LED_BASE = 12
LED_CENTRE_X = {"N": 92.0, "W": 32.5}


def led_sprite(colour_index, face):
    return glow_sprite(LED_BASE + 2 * colour_index + (0 if face == "N" else 1))


def led_shift(im, face):
    """(dx, dy) that centres the art's alpha centroid on the wall, along the wall plane."""
    import numpy as np
    a = np.asarray(im.convert("RGBA"))[:, :, 3].astype(float)
    cx = float((a.sum(0) * np.arange(a.shape[1])).sum() / max(a.sum(), 1.0))
    dx = int(round(LED_CENTRE_X[face] - cx))
    dy = int(round((-dx if face == "W" else dx) / 2.0))
    return dx, dy


# More LED colours (user, 2026-12-14: "add the missing LED light colors to match our neon lights and lamps"): the neon strip /
# lantern set is red, orange, yellow, green, cyan, blue, purple, magenta, pink, white; the pack has green, blue, purple, red. The
# rest are recoloured copies of the green LED (44 N / 49 W; a hue change of the whole tile, as simonmd_doors_furniture.neon_recolor;
# white: saturation removed) at KBWTikiTownExtras 20-31, centred like the others. Emitted light = the neon / lantern light of that
# colour (store_data.LANTERN_LIGHT, the note 117 / 125 rule).
LED_EXTRA = [("orange", "Orange", 30, (255, 90, 0)), ("yellow", "Yellow", 55, (255, 230, 0)),
             ("cyan", "Cyan", 190, (0, 220, 255)), ("magenta", "Magenta", 300, (255, 0, 255)),
             ("pink", "Pink", 325, (255, 40, 140)), ("white", "White", None, (255, 255, 255))]
LED_EXTRA_SRC = (44, 49)          # green LED, N / W
LED_N_HUE = {"blue": 227}         # pack N tiles whose colour does not match their W twin: recoloured green N instead

# Toilet roll holder (user, in game 2026-12-14: it wanted the OPPOSITE wall). The pack draws 10 (Facing W) on the square's EAST
# edge and 11 (Facing N) on its SOUTH edge (art x 96-126 / 2-32), but flags them attachedW / attachedN, so Knox's wall check
# looked at the other edge. Our copies move the art onto the flagged edge: E edge -> W edge of the same square = one square
# back along x (screen -64, -32); S edge -> N edge = one square back along y (+64, -32). Facing E / S (vanilla's convention for
# W / N wall objects). KBWTikiTownExtras 32 (W) / 33 (N).
TOILET_ROLL = {32: (10, "W", (-64, -32), "E"), 33: (11, "N", (64, -32), "S")}


def toilet_roll_sprite(face):
    return glow_sprite(32 if face == "W" else 33)


def toilet_roll_tiles(tts, cache):
    from PIL import Image
    src = tts[P5.encode()][6]
    out = []
    for j, (s, edge, (dx, dy), facing) in TOILET_ROLL.items():
        im = Image.open(os.path.join(cache, "%s.png" % _s(P5, s))).convert("RGBA")
        moved = Image.new("RGBA", im.size, (0, 0, 0, 0))
        moved.paste(im, (dx, dy), im)
        assert moved.split()[3].getbbox() is not None and im.getbbox()[0] + dx >= 0 and im.getbbox()[2] + dx <= 128, s
        p = [kv for kv in src[s] if kv[0] != b"Facing"] + [(b"Facing", facing.encode())]
        out.append((glow_sprite(j), moved, sorted(p)))
    return out


def _led_recolour(im, hue):
    import numpy as np
    from PIL import Image
    a = np.array(im.convert("RGBA"))
    hsv = np.array(Image.fromarray(a[:, :, :3], "RGB").convert("HSV")).astype(int)
    if hue is None:
        hsv[:, :, 1] = hsv[:, :, 1] * 8 // 100
    else:
        hsv[:, :, 0] = round(hue * 255 / 360)
    out = a.copy()
    out[:, :, :3] = np.array(Image.fromarray(hsv.astype(np.uint8), "HSV").convert("RGB"))
    return Image.fromarray(out, "RGBA")


def led_tiles(tts, cache):
    """[(copy sprite, image, props, source sprite or None)] for tikitown_wall_overlays.write_overlay_assets."""
    from PIL import Image
    src = tts[WTF.encode()][6]
    out = []

    def centred(im, face):
        dx, dy = led_shift(im, face)
        moved = Image.new("RGBA", im.size, (0, 0, 0, 0))
        moved.paste(im, (dx, dy), im)
        assert moved.split()[3].getbbox() is not None
        return moved
    def attached(p, face):
        # the pack's W LEDs carry no attach flag; with it the "one light per wall edge" check (neon_placement) sees them,
        # and they get the wall preset depth of their edge like the N ones
        if not any(a.startswith(b"attached") for a, _b in p):
            p = list(p) + [(("attached" + face).encode(), b"")]
        return sorted(p)
    for ci, (_slug, _c, n, w) in enumerate(LEDS):
        for face, s in (("N", n), ("W", w)):
            im = Image.open(os.path.join(cache, "%s.png" % _s(WTF, s))).convert("RGBA")
            if face == "N" and _slug in LED_N_HUE:
                # (user, in game 2026-12-14) the pack's N blue (45) is a dark teal (rgb ~3 / 60 / 94, hue 202), the W one (51) a
                # bright blue (hue 227): the N copy is the green N LED recoloured to the W one's hue, as the extra colours
                im = _led_recolour(Image.open(os.path.join(cache, "%s.png" % _s(WTF, LED_EXTRA_SRC[0]))).convert("RGBA"),
                                   LED_N_HUE[_slug])
            out.append((led_sprite(ci, face), centred(im, face), attached(src[s], face), _s(WTF, s) if face == "N" else None))
    for k_, (_slug, _c, hue, rgb) in enumerate(LED_EXTRA):
        ci = len(LEDS) + k_
        for face, s in zip(("N", "W"), LED_EXTRA_SRC):
            im = _led_recolour(Image.open(os.path.join(cache, "%s.png" % _s(WTF, s))).convert("RGBA"), hue)
            p = [kv for kv in src[s] if kv[0] not in (b"lightR", b"lightG", b"lightB")]
            p += [(b"lightR", str(rgb[0]).encode()), (b"lightG", str(rgb[1]).encode()), (b"lightB", str(rgb[2]).encode())]
            p = attached(p, face)
            # depth: no Drazion source for a recoloured tile; the N one gets the wall preset from attachedN (as the green one)
            out.append((led_sprite(ci, face), centred(im, face), sorted(p), None))
    return out


def graffiti_tiles():
    """[(copy sprite, image, props)] for tikitown_wall_overlays.write_overlay_assets."""
    out = []
    for j, fname, _slug, _name in GRAFFITI:
        out.append((glow_sprite(j), graffiti_art(fname, "W"), [(b"WallOverlay", b""), (b"attachedW", b"")]))
        out.append((glow_sprite(j + 1), graffiti_art(fname, "N"), [(b"WallOverlay", b""), (b"attachedN", b"")]))
    return out


def graffiti():
    out = []
    for j, _f, slug, name in GRAFFITI:
        b = _b("graffiti_" + slug, name, "Decorations and Landscaping", "Graffiti",
               {"W": {"layers": [{"rows": [[glow_sprite(j)]]}]}, "N": {"layers": [{"rows": [[glow_sprite(j + 1)]]}]}},
               {"kind": "overlay", "needToBeAgainstWall": True},
               {"inputs": [{"id": "graffiti_paint", "role": "consumable", "mode": "drain", "resourceType": "Item",
                            "items": ["Base.SprayPaint"], "amount": 1, "uses": 2}]},
               {"time": 200, "timedAction": "BuildWallNoTool", "category": "Other"},
               {"blockAllSquare": False, "canPassThrough": True, "canBarricade": False}, material="Other",
               tags=["graffiti", "onelife"])
        b["tooltipKey"] = "Tooltip_KBW_Shared_Sign"
        out.append(b)
    return out


# trellises (props-05 62 / 63, user 2026-12-14): two separate pieces, each with a mirrored copy for the other wall.
# 62 (tall, vines) is drawn on the north edge of its square and becomes a working ladder; 63 (short) on the west edge.
# copy index -> (source, wall edge, mirrored, ladder)
TRELLIS = {4: (62, "N", False, True), 5: (62, "W", True, True), 6: (63, "N", False, False), 7: (63, "W", True, False)}
# The small trellis (upper part of the 2-storey ladder) on the SAME square one level up, like the Iron Ladder Top (user, in game
# 2026-12-14: on the neighbour square it clipped). Its art continues the ladder from the square behind the wall, so it is moved
# by that square's screen offset: N face (north neighbour (0, -1)) +64 / -32, W face (west neighbour (-1, 0)) -64 / -32. The
# 1 px column that leaves the 128 px tile is cropped. Edge flags follow the face (attachedN / attachedW).
TRELLIS_SHIFT = {6: (64, -32), 7: (-64, -32)}
_TRELLIS_DROP = {b"WallOverlay", b"attachedS", b"attachedN", b"attachedW", b"attachedE", b"IsHigh", b"MoveType"}


def half_walls():
    req = {"inputs": [_hammer(), _mat("source_material_1", "Base.Plank", 2), _mat("source_material_2", "Base.Nails", 4)],
           "skills": {"Woodwork": 2}}
    con = {"time": 200, "timedAction": "BuildWallHammer", "completionSound": "BuildWoodenStructureLarge",
           "xp": {"Woodwork": 20}, "category": "Carpentry"}
    g = {"id": NS + "wtf_black_half_wall", "name": "Black Half Wall", "translationKey": "IGUI_WETiki_wtf_black_half_wall_group"}
    plain = _b("wtf_black_half_wall", "Black Half Wall", "Walls and Wall Finishes", "Exterior Walls",
               _faces(WTF, {"W": [[0]], "N": [[1]]}), {"kind": "wall", "requiresFloor": False}, req, con,
               {"isThumpable": True, "dismantable": True, "cornerSprite": _s(WTF, 2), "pillarSprite": _s(WTF, 3)},
               group=dict(g, level=1), extra_stage={"health": 800, "skillBaseHealth": 70})
    plain["pieceClass"] = "wall"
    glow_req = copy.deepcopy(req)
    glow_req["inputs"] += [_mat("electric_wire", "Base.ElectricWire", 2), _mat("light_bulb", "Base.LightBulbGreen", 1),
                           {"id": "screwdriver", "role": "tool", "mode": "keep", "resourceType": "Item",
                            "tags": ["base:screwdriver"], "amount": 1}]
    glow_req["skills"]["Electricity"] = 2
    glow_con = dict(con, xp={"Woodwork": 20, "Electricity": 10})
    glow = _b("wtf_black_half_wall_glow", "Black Half Wall (Green Glow)", "Walls and Wall Finishes", "Exterior Walls",
              {"W": {"layers": [{"rows": [[glow_sprite(0)]]}]}, "N": {"layers": [{"rows": [[glow_sprite(1)]]}]}},
              {"kind": "wall", "requiresFloor": False}, glow_req, glow_con, {"dismantable": True},
              group=dict(g, level=2), extra_stage={"nativeObject": {"type": "lightSwitch"}}, tags=["lighting"])
    glow["pieceClass"] = "wall"
    return [plain, glow]


def windows():
    know = {"recipes": ["KBWKnowledge_FineWoodWorking_DoorsWindows"], "hideUntilLearned": True,
            "needToBeLearned": True,
            "sources": [{"type": "magazine", "item": "KnoxBuildworks.FineWoodWorking_DoorsWindows"}],
            "skillAlternatives": [{"mode": "all", "skills": {"Woodwork": 6}}]}
    g = {"id": NS + "tt_windows", "name": "TikiTown Windows", "translationKey": "IGUI_WETiki_tt_windows_group"}
    gf = {"id": NS + "tt_window_frames", "name": "TikiTown Tall Window Frames",
          "translationKey": "IGUI_WETiki_tt_window_frames_group"}
    out, lvl, lvf = [], 0, 0
    for sheet, slug, name, spec, glass, frame in WINDOWS:
        tiles = len(spec[next(iter(spec))]) * len(spec[next(iter(spec))][0])
        if frame:
            lvf += 1
            req = {"inputs": [_hammer(), _mat("source_material_1", "Base.Plank", 2), _mat("source_material_2", "Base.Nails", 3)],
                   "skills": {"Woodwork": 2}}
            con = {"time": 150, "timedAction": "BuildWallHammer", "completionSound": "BuildWoodenStructureLarge",
                   "xp": {"Woodwork": 25}, "category": "Carpentry"}
            b = _b("tt_window_" + slug, name, "Windows", "TikiTown Windows", _faces(sheet, spec),
                   {"kind": "wall", "requiresFloor": False}, req, con,
                   {"isThumpable": True, "dismantable": True, "canBarricade": True, "hoppable": True},
                   group=dict(gf, level=lvf), extra_stage={"health": 180, "skillBaseHealth": 10})
            b["pieceClass"] = "windowsframe"
        else:
            lvl += 1
            req = {"inputs": [_hammer(), _mat("lumber", "Base.Plank", 1 + tiles), _mat("fasteners_nails", "Base.Nails", 2 + 2 * tiles),
                              _mat("glass_panels", "Base.GlassPanel", glass)],
                   "skills": {"Woodwork": 4}, "knowledge": copy.deepcopy(know)}
            con = {"time": 50 * tiles, "timedAction": "BuildWoodenStructureMedium",
                   "completionSound": "BuildWoodenStructureMedium", "xp": {"Woodwork": 15}, "category": "Furniture"}
            b = _b("tt_window_" + slug, name, "Windows", "TikiTown Windows", _faces(sheet, spec),
                   {"kind": "object", "needWindowFrame": True}, req, con, {"canBarricade": True},
                   group=dict(g, level=lvl))
        b["tooltipKey"] = "Tooltip_KBW_Shared_Window"
        out.append(b)
    return out


def props05():
    out = []
    req = {"inputs": [{"id": "screwdriver", "role": "tool", "mode": "keep", "resourceType": "Item",
                       "tags": ["base:screwdriver"], "amount": 1},
                      _mat("glass_panels", "Base.GlassPanel", 2), _mat("sheet_metal", "Base.SmallSheetMetal", 1),
                      _mat("screws", "Base.Screws", 4)]}
    con = {"time": 120, "timedAction": "BuildLowNoTool", "completionSound": "BuildMetalStructureSmall",
           "xp": {"MetalWelding": 5}, "category": "Furniture"}
    out.append(_b("props05_fish_tank", "Fish Tank", "Decorations and Landscaping", "Decorations",
                  _faces(P5, {"S": [[8]], "W": [[9]]}), {"kind": "object", "requiresFloor": True}, req, con,
                  {"isThumpable": True, "dismantable": True, "blockAllSquare": False}, material="Glass"))
    # toilet roll holder (10 W attachedW, 11 N attachedN; user 2026-12-14): on the wall, walk-through
    tr_req = {"inputs": [{"id": "screwdriver", "role": "tool", "mode": "keep", "resourceType": "Item",
                          "tags": ["base:screwdriver"], "amount": 1},
                         _mat("scrap_metal", "Base.ScrapMetal", 1), _mat("screws", "Base.Screws", 2)]}
    tr_con = {"time": 60, "timedAction": "BuildWallNoTool", "completionSound": "BuildMetalStructureSmall",
              "xp": {"MetalWelding": 5}, "category": "Metalworking"}
    out.append(_b("props05_toilet_roll_holder", "Toilet Roll Holder", "Appliances", "Bathroom Fixtures",
                  {"W": {"layers": [{"rows": [[toilet_roll_sprite("W")]]}]},
                   "N": {"layers": [{"rows": [[toilet_roll_sprite("N")]]}]}},
                  {"kind": "object", "needToBeAgainstWall": True, "requiresFloor": False}, tr_req, tr_con,
                  {"isThumpable": False, "canPassThrough": True, "blockAllSquare": False, "dismantable": True},
                  material="Metal", tags=["bathroom"]))
    pl_con = {"time": 100, "timedAction": "BuildWallHammer", "completionSound": "BuildWoodenStructureSmall",
              "xp": {"Woodwork": 10}, "category": "Carpentry"}
    for n, (w, slug, name, planted) in enumerate(PLANTERS):
        inputs = [{"id": "tool_hammer", "role": "tool", "mode": "keep", "resourceType": "Item", "tags": ["base:hammer"],
                   "amount": 1}, _mat("source_material_1", "Base.Plank", 2), _mat("source_material_2", "Base.Nails", 4)]
        if planted:
            inputs.append({"id": "source_material_3", "role": "consumable", "mode": "drain", "resourceType": "Item",
                           "items": ["Base.Dirtbag"], "amount": 1, "uses": 2})
        b = _b("props05_planter_" + slug, name, "Vegetation", "Window Planters", _faces(P5, {"W": [[w]], "N": [[w + 1]]}),
               {"kind": "overlay", "needToBeAgainstWall": True}, {"inputs": inputs, "skills": {"Woodwork": 2}}, pl_con,
               {"isThumpable": False, "canPassThrough": True, "blockAllSquare": False, "dismantable": True},
               group=dict(PLANTER_GROUP, level=5 + n))
        b["pieceClass"] = "decoration"
        out.append(b)
    # trellises on our copies (TRELLIS): walk-through; the tall one climbs like a ladder (ladders.py guard: needs a wall)
    import ladders as lad
    tr_req = {"inputs": [_hammer(), _mat("lumber", "Base.Plank", 3), _mat("fasteners_nails", "Base.Nails", 4),
                         {"id": "source_material_3", "role": "consumable", "mode": "drain", "resourceType": "Item",
                          "items": ["Base.Dirtbag"], "amount": 1, "uses": 2}], "skills": {"Woodwork": 2}}
    tr_con = {"time": 150, "timedAction": "BuildWallHammer", "completionSound": "BuildWoodenStructureSmall",
              "xp": {"Woodwork": 15}, "category": "Carpentry"}
    # ONE two-storey piece (user, in game 2026-12-14: "the small one does line up perfectly with the top of the other one,
    # it just needs to be placed directly on top of it as a two storey item"): layer 1 = the tall ladder (62) on z, layer 2 =
    # the small trellis (63) on z+1, same square and wall edge (N: copies 4 + 7, W: 5 + 6). The upper tile has no ladder
    # flag, so the climb still ends one floor up as before. Ladder guard: wall on the lower square only (upper layer skipped).
    # Cost: both former pieces together. The separate Small Trellis piece is gone (never shipped).
    two_req = copy.deepcopy(tr_req)
    for i in two_req["inputs"]:
        if i["id"] in ("lumber", "fasteners_nails"):
            i["amount"] *= 2
        elif i["id"] == "source_material_3":
            i["uses"] *= 2
    tall = _b("props05_trellis_ladder", "Vine Trellis Ladder (2 Storey)", "Stairs", "Ladders",
              # upper part (user, in game 2026-12-14: "the two orientations are swapped, and they are on the wrong side of the
              # tile"): the small trellis art continues the ladder from the square BEHIND the wall one level up, i.e. the north
              # neighbour for the N face (63 as drawn, copy 6) and the west neighbour for the W face (63 mirrored, copy 7).
              # Checked by render, _trellis_stack2.png.
              # (note 153) the upper part on the ladder's own square one level up, art moved (TRELLIS_SHIFT)
              {"N": {"layers": [{"rows": [[glow_sprite(4)]]}, {"rows": [[glow_sprite(6)]]}]},
               "W": {"layers": [{"rows": [[glow_sprite(5)]]}, {"rows": [[glow_sprite(7)]]}]}},
              {"kind": "object", "requiresFloor": False}, two_req, dict(tr_con, time=250, xp={"Woodwork": 25}),
              dict(lad.OBJECT),
              extra_stage={"callbacks": {"onIsValid": lad.LADDER_ISVALID}}, tags=["ladder", "trellis"])
    out += [tall]
    return out


def _check():
    """The tiles are what the pieces assume (pack props)."""
    _v, ts, _o = k._parse(open(k._TIKITOWN_TILES, "rb").read())

    def p(sheet, i):
        return {a.decode(): b.decode() for a, b in ts[sheet.encode()][6][i]}
    for sheet, _f, _n, n_rows, w_rows in POSTERS:
        for i in sum(n_rows, []):
            assert p(sheet, i).get("Facing") == "S", (sheet, i, p(sheet, i))
        for i in sum(w_rows, []):
            assert p(sheet, i).get("Facing") in ("E", "W"), (sheet, i, p(sheet, i))
    for _s_, _n, rw, rn, corner, end in TRIMS[:3]:
        assert "attachedW" in p(TRIM, rw) and "attachedN" in p(TRIM, rn) and "attachedNW" in p(TRIM, corner)
    for _s_, _c, n, w in LEDS:
        assert "lightswitch" in p(WTF, n) and "lightswitch" in p(WTF, w) and "IsMoveAble" in p(WTF, w)
    assert "WallW" in p(WTF, 0) and "WallN" in p(WTF, 1) and "WallNW" in p(WTF, 2)
    for sheet, _s_, _n, spec, _g, frame in WINDOWS:
        for f, rows in spec.items():
            for i in sum(rows, []):
                q = p(sheet, i)
                if frame:
                    assert "WindowN" in q, (sheet, i)
                else:
                    assert ("windowW" if f == "W" else "windowN") in q, (sheet, i, f)
    assert p(P5, 8).get("GroupName") == "Fancy Fish" and p(P5, 9).get("Facing") == "W"
    assert "attachedW" in p(P5, 10) and "attachedN" in p(P5, 11) and "MoveType" not in p(P5, 10)
    for w, *_r in PLANTERS:
        assert "attachedW" in p(P5, w) and "attachedN" in p(P5, w + 1)


def build_document():
    _check()
    out = posters() + trims() + leds() + half_walls() + windows() + props05() + graffiti()
    return {"schemaVersion": 1, "category": "Decorations and Landscaping",
            "source": ("TikiTown batch 2026-12-14 (Drazion's Tilepack): wall_decoration_05 / walls_decoration_09 "
                       "posters, trim_01, whatthefun_01 LED lights + black half wall, windows_01 / _02, props-05 fish "
                       "tank + window planters. Generated by pz_craft_loops/tikitown_decor_batch.py."),
            "buildables": out}


# =============================================================================================================
# File 58 (user, 2026-12-14, second request): trashcontainers_tterika_01 (all but the wrecked bins 16-23; 12-15 have
# no art), raised floor pieces of tt_flooring_raised_02_ddd_add (walk-through), the well-water spigot of
# tt_newburbs_details_01. Its flags (16-47) are already built: 32_tikitown_newburbs_flags.json (confirmed).
# =============================================================================================================
OUT2 = r"c:\Users\josep\Kiro\zomboid\tikitown\58_tikitown_bins_raised_floors.json"
TT, RF = "trashcontainers_tterika_01", "tt_flooring_raised_02_ddd_add"
FACE_OF = {"S": "S", "E": "E", "N": "N", "W": "W"}
WHEELIES = [(0, "blue", "Blue Wheelie Bin"), (4, "black", "Black Wheelie Bin"), (8, "brown", "Brown Wheelie Bin")]
# (first tile, slug, name): tiles a..a+3 = E (0,1), E (0,0), S (0,0), S (1,0) (SpriteGridPos)
DUMPSTERS = [(24, "green_flat", "Green Dumpster (Flat Lid)"), (28, "black_flat", "Black Dumpster (Flat Lid)"),
             (32, "brown_flat", "Brown Dumpster (Flat Lid)"), (36, "red_flat", "Red Dumpster (Flat Lid)"),
             (40, "yellow_ribbed", "Yellow Dumpster (Ribbed Lid)"), (44, "green_ribbed", "Green Dumpster (Ribbed Lid)"),
             (48, "blue_ribbed", "Blue Dumpster (Ribbed Lid)"), (52, "red_ribbed", "Red Dumpster (Ribbed Lid)")]
GARBAGE = [(56, "black", "Black Garbage Bin"), (57, "grey", "Grey Garbage Bin"), (58, "metal", "Metal Garbage Bin"),
           (59, "barrel", "Barrel Garbage Bin")]
BIN_CAP, DUMPSTER_CAP = 30, 40        # the TK bases' (note 134: cans 30, dumpsters 40 per tile)
# raised floor pieces: (slug, name, cost kind, {face: rows})
RAISED = [
    ("steps_black", "Black Platform Steps", "metal", {"W": [[0]], "N": [[1]]}),
    ("edge_dark", "Dark Raised Floor Edge", "concrete", {"W": [[2]], "N": [[3]]}),
    ("edge_dark_corner", "Dark Raised Floor Edge, Corner", "concrete", {"W": [[4]]}),
    ("edge_dark_small_corner", "Dark Raised Floor Edge, Small Corner", "concrete", {"W": [[5]]}),
    ("edge_dark_end", "Dark Raised Floor Edge, End", "concrete", {"W": [[6]], "N": [[7]]}),
    ("steps_concrete_2w", "Concrete Platform Steps (2 Wide)", "concrete", {"W": [[8], [10]], "N": [[9, 11]]}),
    ("edge_concrete_corner", "Concrete Raised Floor Edge, Corner", "concrete", {"W": [[16]]}),
    ("edge_concrete_small_corner", "Concrete Raised Floor Edge, Small Corner", "concrete", {"W": [[17]]}),
    ("edge_concrete_stepped", "Concrete Raised Floor Edge (Stepped)", "concrete", {"W": [[18]], "N": [[19]]}),
    ("edge_concrete", "Concrete Raised Floor Edge", "concrete", {"W": [[21]], "N": [[20]]}),
    ("steps_concrete_low_2w", "Low Concrete Platform Steps (2 Wide)", "concrete", {"W": [[32], [34]], "N": [[33, 35]]}),
    ("steps_metal", "Metal Platform Steps", "metal", {"W": [[36]], "N": [[37]]}),
    ("steps_wood", "Wooden Platform Steps", "wood", {"W": [[38]], "N": [[39]]}),
]


def _bin_req():
    # the TK trash cans' cost (counter_variants then sets a metal base to half the reinforced cost)
    return {"materials": "kbwve.extended.metal_light", "skills": {"MetalWelding": 3},
            "knowledge": {"recipes": ["KBWKnowledge_ProjectsInMetal_Diverse"], "hideUntilLearned": True,
                          "needToBeLearned": True,
                          "sources": [{"type": "magazine", "item": "KnoxBuildworks.ProjectsInMetal_Diverse"}],
                          "skillAlternatives": [{"mode": "all", "skills": {"MetalWelding": 6}}]}}


def _bin(slug, name, faces, cap, time, icon):
    b = _b("tt_bins_" + slug, name, "Containers", "Trash Cans", faces, {"kind": "object", "requiresFloor": True},
           _bin_req(), None, {"isThumpable": True, "canBePadlocked": True}, material="Metal",
           extra_stage={"container": {"type": "bin", "capacity": cap}},
           tags=["container", "trashcan", "reinforce", "bin-capacity"])
    st = b["stages"][0]
    st.pop("construction")
    b["construction"] = {"time": time, "timedAction": "BuildWallMetal", "completionSound": "BuildMetalStructureMedium",
                         "category": "Welding", "xp": {"MetalWelding": 30}}
    b["tooltipKey"] = "Tooltip_KBW_Shared_StorageFixture"
    b["iconSprite"] = icon
    return b


def bins(ts):
    p = lambda i: {a.decode(): v.decode() for a, v in ts[TT.encode()][6][i]}
    out = []
    g = {"id": NS + "tt_bins_wheelie", "name": "TikiTown Wheelie Bins", "translationKey": "IGUI_WETiki_tt_bins_wheelie_group"}
    for lvl, (a, slug, name) in enumerate(WHEELIES, 1):
        faces = {FACE_OF[p(i)["Facing"]]: {"layers": [{"rows": [[_s(TT, i)]]}]} for i in range(a, a + 4)}
        assert len(faces) == 4, (a, faces)
        b = _bin("wheelie_" + slug, name, faces, BIN_CAP, 75, _s(TT, a))
        b["group"] = dict(g, level=lvl)
        out.append(b)
    g = {"id": NS + "tt_bins_dumpsters", "name": "TikiTown Dumpsters", "translationKey": "IGUI_WETiki_tt_bins_dumpsters_group"}
    for lvl, (a, slug, name) in enumerate(DUMPSTERS, 1):
        assert [p(i)["SpriteGridPos"] for i in range(a, a + 4)] == ["0,1", "0,0", "0,0", "1,0"], a
        assert [p(i)["Facing"] for i in range(a, a + 4)] == ["E", "E", "S", "S"], a
        # the TK dumpsters' layout: W = the S-facing pair along x, N = the E-facing pair along y
        faces = {"W": {"layers": [{"rows": [[_s(TT, a + 2), _s(TT, a + 3)]]}]},
                 "N": {"layers": [{"rows": [[_s(TT, a + 1)], [_s(TT, a)]]}]}}
        b = _bin("dumpster_" + slug, name, faces, DUMPSTER_CAP, 100, _s(TT, a + 3))
        b["tags"] = [t if t != "trashcan" else "dumpster" for t in b["tags"]]
        b["group"] = dict(g, level=lvl)
        out.append(b)
    g = {"id": NS + "tt_bins_garbage", "name": "TikiTown Garbage Bins", "translationKey": "IGUI_WETiki_tt_bins_garbage_group"}
    for lvl, (i, slug, name) in enumerate(GARBAGE, 1):
        b = _bin("garbage_" + slug, name, {"W": {"layers": [{"rows": [[_s(TT, i)]]}]}}, BIN_CAP, 75, _s(TT, i))
        b["group"] = dict(g, level=lvl)
        out.append(b)
    b = _bin("restaurant_grey", "Grey Restaurant Garbage Bin",
             {"S": {"layers": [{"rows": [[_s(TT, 60)]]}]}, "E": {"layers": [{"rows": [[_s(TT, 61)]]}]}},
             BIN_CAP, 75, _s(TT, 60))
    b["group"] = dict(g, level=len(GARBAGE) + 1)
    out.append(b)
    for b in out:
        for f in b["stages"][0]["geometry"]["faces"].values():
            for r in f["layers"][0]["rows"]:
                for s in r:
                    q = p(int(s.rsplit("_", 1)[1]))
                    assert "IsTrashCan" in q and q.get("container") == "bin", s
    return out


def raised_floors(ts):
    trowel = {"id": "tool_trowel", "role": "tool", "mode": "keep", "resourceType": "Item", "tags": ["base:masonstrowel"],
              "amount": 1, "flags": ["Prop1", "MayDegradeLight"]}
    screwdriver = {"id": "tool_screwdriver", "role": "tool", "mode": "keep", "resourceType": "Item",
                   "tags": ["base:screwdriver"], "amount": 1}
    g = {"id": NS + "tt_raised_floors", "name": "Raised Floor Pieces", "translationKey": "IGUI_WETiki_tt_raised_floors_group"}
    out = []
    for lvl, (slug, name, kind, spec) in enumerate(RAISED, 1):
        n = len(sum(spec[next(iter(spec))], []))
        if kind == "concrete":
            inputs = [trowel, {"id": "use_1", "role": "consumable", "mode": "drain", "resourceType": "Item",
                               "items": ["Base.BucketConcreteFull"], "amount": 1, "uses": n}]
            con = {"time": 120 * n, "timedAction": "BuildLowNoTool", "completionSound": "BuildWoodenStructureSmall",
                   "category": "Masonry"}
            mat, skills = "Stone", {}
        elif kind == "metal":
            inputs = [screwdriver, _mat("sheet_metal", "Base.SmallSheetMetal", 2 * n), _mat("screws", "Base.Screws", 4 * n)]
            con = {"time": 120 * n, "timedAction": "BuildLowNoTool", "completionSound": "BuildMetalStructureSmall",
                   "xp": {"MetalWelding": 10}, "category": "Metalworking"}
            mat, skills = "Metal", {"MetalWelding": 1}
        else:
            inputs = [_hammer(), _mat("lumber", "Base.Plank", 2 * n), _mat("fasteners_nails", "Base.Nails", 4 * n)]
            con = {"time": 120 * n, "timedAction": "BuildLowNoTool", "completionSound": "BuildWoodenStructureSmall",
                   "xp": {"Woodwork": 10}, "category": "Carpentry"}
            mat, skills = "Wood", {"Woodwork": 1}
        req = {"inputs": inputs}
        if skills:
            req["skills"] = skills
        b = _b("tt_raised_" + slug, name, "Floors", "Raised Floors", _faces(RF, spec),
               {"kind": "object", "requiresFloor": True}, req, con,
               {"isThumpable": False, "canPassThrough": True, "blockAllSquare": False, "dismantable": True},
               material=mat, group=dict(g, level=lvl), tags=["raised-floor"])
        for f in spec.values():
            for i in sum(f, []):
                q = {a.decode() for a, _v in ts[RF.encode()][6][i]}
                assert "attachedFloor" in q and not ({"solid", "solidtrans"} & q), (RF, i)
        out.append(b)
    return out


def spigot():
    import pump_sinks as ps
    req, con, _src = ps.tank_cost()
    b = _b("tt_well_spigot", "Outdoor Water Spigot (Well Water)", "Appliances", "Bathroom Fixtures",
           {"W": {"layers": [{"rows": [[glow_sprite(2)]]}]}, "N": {"layers": [{"rows": [[glow_sprite(3)]]}]}},
           {"kind": "object", "needToBeAgainstWall": True, "requiresFloor": False}, req, con,
           {"isProp": True, "dismantable": True, "blockAllSquare": False, "canPassThrough": True},
           material="Metal", extra_stage={"well": True}, tags=["water", "hand-pump-sink"])
    b["tooltipKey"] = ps.TOOLTIP[0]
    return b


def build_document2():
    _v, ts, _o = k._parse(open(k._TIKITOWN_TILES, "rb").read())
    d = ts[DET.encode()][6]
    assert {a.decode() for a, _v in d[52]} >= {"attachedW", "waterPiped"} and {a.decode() for a, _v in d[53]} >= {"attachedN"}
    out = bins(ts) + raised_floors(ts) + [spigot()]
    return {"schemaVersion": 1, "category": "Containers",
            "source": ("TikiTown batch 2026-12-14b (Drazion's Tilepack): trashcontainers_tterika_01 bins and dumpsters, "
                       "tt_flooring_raised_02_ddd_add raised floor pieces, tt_newburbs_details_01 well-water spigot (our "
                       "copy). Generated by pz_craft_loops/tikitown_decor_batch.py."),
            "buildables": out}


def main():
    from collections import Counter
    import tt_polish_copies as tpc
    import tt_centre_copies as tcc
    import tt_trim_ends as tte
    import tt_trim_depth as ttd
    for path, doc in ((OUT, build_document()), (OUT2, build_document2())):
        tpc.swap_sprites(doc)          # fish tank / 2-wide concrete steps on the cleaned-up copies (note 152)
        tcc.swap_sprites(doc)          # posters / window planters on copies centred on their wall (note 159)
        tte.patch_trim01(doc)          # the four trim End pieces get a W and an N face (note 160)
        ttd.patch_document(doc)        # every trim01 piece on copies with their own wall-plane depth (note 163)
        ids = [b["id"] for b in doc["buildables"]]
        assert len(ids) == len(set(ids))
        json.dump(doc, open(path, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
        print("wrote %s (%d buildables) %s" % (path, len(ids), dict(Counter(b["subcategory"] for b in doc["buildables"]))))


if __name__ == "__main__":
    main()
