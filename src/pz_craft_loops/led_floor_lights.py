# -*- coding: utf-8 -*-
"""LED bar floors that work as lights (user, in game, note 166: "the LED floors arent actually lights in the vanilla game. so what we have implemented
is correct, though ... the image shown in knox buildcraft appears to show an unlit version of the LED floor tile. attempt to locate it so we can build a
second copy of the floors that actually work as lights with this as the offstate. the icon in knox should show the actual version as well").

What vanilla has (_led_floor_tex.py): recreational_01_88..94 (Tiles2x.floor.pack) are one grey tile (mean rgb 98, the "off" look Knox shows as the
icon); the coloured art is recreational_01_on_88..94 (Tiles2x.pack). The tiles carry `lightswitch` but a dim (50) colour and no lightR on 88 / 89 / 93,
so the engine makes several of them room switches, and no HasLightOnSprite, so the lit art is never drawn by the light: vanilla does not light them.

This module: 7 copies in our own tileset KBWCommunityLEDFloor (unlit art = the grey tile) with the lit twins in KBWCommunityLEDFloor_on at the same
index (the engine draws <tileset>_on_<i> over a lit HasLightOnSprite tile, javap IsoObject). Both tilesets are added to the Community store tiles file
(kbwcommunity_store.tiles: no mod.info line) and their art to its texture pack. Props: lightswitch, an explicit light colour per channel (the mean of
the lit art), LightRadius 4, IsMoveAble (the engine lets a light outside a map room switch only when it can be modified), MoveType FloorRug (picked up
like a rug), CanScrap + Material Electric (Disassemble with a screwdriver). No solidfloor: the piece is built as a light object lying on the floor
(Knox kind object + nativeObject lightSwitch; a Knox kind floor is a plain floor object and can never be a light). Depth: the floor plane
(637 - 2y, 2 steps nearer), masked to the art, the same cell for the lit twin. The buildables are in vanilla_neon.led_floor_lights() (file 88).
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

TILESET = "KBWCommunityLEDFloor"
ON_TILESET = TILESET + "_on"
FIRST_IDS = (3, 4)               # kbwcommunity_store.tiles already holds KBWCommunityStore (1) and KBWCommunityStore_on (2)
FLOOR_PACK = r"C:\Program Files (x86)\Steam\steamapps\common\ProjectZomboid\media\texturepacks\Tiles2x.floor.pack"
CACHE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "_cache_ledfloor")
# copy index -> (vanilla tile, colour slug, name, light rgb): FIXED, append only.
# Note 166e (user, in game: "the colors dont seem to be correct. many are just white"): the first build used the mean of the lit art (yellow
# 230/230/138, magenta 228/119/228, blue 128/129/228 ...), all three channels high, so the emitted light washed out to white. Now the colour of
# vanilla's matching coloured bulb (scripts: LightBulbCyan 0/255/255, Green 0/255/0, Yellow 255/255/0, Red 255/0/0, Magenta 255/0/255,
# Blue 0/0/255), and the recipe takes that bulb (BULBS), so a bulb swap keeps the colour.
COPIES = ((88, "cyan", "Cyan", (0, 255, 255)), (89, "green", "Green", (0, 255, 0)), (90, "yellow", "Yellow", (255, 255, 0)),
          (91, "red", "Red", (255, 0, 0)), (92, "magenta", "Magenta", (255, 0, 255)), (93, "blue", "Blue", (0, 0, 255)),
          (94, "white", "White", (255, 255, 255)))
BULBS = {"cyan": "Base.LightBulbCyan", "green": "Base.LightBulbGreen", "yellow": "Base.LightBulbYellow", "red": "Base.LightBulbRed",
         "magenta": "Base.LightBulbMagenta", "blue": "Base.LightBulbBlue", "white": "Base.LightBulb"}
LIGHT_RADIUS = 4


def copy_name(j):
    return "%s_%d" % (TILESET, j)


def lit_name(j):
    return "%s_%d" % (ON_TILESET, j)


def _art():
    import kbw_tilepatch as k
    from PIL import Image
    off = {"recreational_01_%d" % t for t, _s, _n, _c in COPIES}
    on = {"recreational_01_on_%d" % t for t, _s, _n, _c in COPIES}
    need_off = [n for n in off if not os.path.isfile(os.path.join(CACHE, n + ".png"))]
    need_on = [n for n in on if not os.path.isfile(os.path.join(CACHE, n + ".png"))]
    os.makedirs(CACHE, exist_ok=True)
    if need_off:
        k._extract_from_pack(FLOOR_PACK, set(need_off), CACHE)
    if need_on:
        k._extract_from_pack(k._VANILLA_TILES2X_PACK, set(need_on), CACHE)
    out = []
    for t, _s, _n, _c in COPIES:
        out.append((Image.open(os.path.join(CACHE, "recreational_01_%d.png" % t)).convert("RGBA"),
                    Image.open(os.path.join(CACHE, "recreational_01_on_%d.png" % t)).convert("RGBA")))
    return out


def _props(j):
    _t, _s, name, (r, g, b) = COPIES[j]
    p = {b"CustomName": b"LED Bar Floor", b"GroupName": name.encode(), b"IsMoveAble": b"", b"MoveType": b"FloorRug",
         b"PickUpWeight": b"10", b"lightswitch": b"", b"HasLightOnSprite": b"", b"lightR": str(r).encode(), b"lightG": str(g).encode(),
         b"lightB": str(b).encode(), b"LightRadius": str(LIGHT_RADIUS).encode(), b"CanScrap": b"", b"Material": b"Electric",
         b"ScrapSize": b"Small"}
    return sorted(p.items())


def _depth(art):
    import numpy as np
    from PIL import Image
    a = np.asarray(art)[:, :, 3] > 0
    v = np.clip(637 - 2 * np.arange(256) - 2, 1, 255).astype(np.uint8)[:, None] * np.ones((1, 128), np.uint8)
    cell = np.zeros((256, 128, 4), np.uint8)
    for ch in range(3):
        cell[:, :, ch] = np.where(a, v, 0)
    cell[:, :, 3] = np.where(a, 255, 0)
    return Image.fromarray(cell, "RGBA")


def assets():
    """(pack tiles [(name, image)], tileset records [main, on], {depth png name: image})."""
    from PIL import Image
    arts = _art()
    tiles, lit = [], []
    for j, (off, on) in enumerate(arts):
        tiles.append((copy_name(j), off))
        lit.append((lit_name(j), on))
    cols, rows = 8, 1
    props = [_props(j) for j in range(len(COPIES))] + [[] for _ in range(cols * rows - len(COPIES))]
    t_main = [TILESET.encode(), (TILESET + ".png").encode(), cols, rows, FIRST_IDS[0], cols * rows, props]
    t_on = [ON_TILESET.encode(), (ON_TILESET + ".png").encode(), cols, rows, FIRST_IDS[1], cols * rows, [[] for _ in range(cols * rows)]]
    d = Image.new("RGBA", (cols * 128, rows * 256), (0, 0, 0, 0))
    d_on = Image.new("RGBA", (cols * 128, rows * 256), (0, 0, 0, 0))
    for j, (off, on) in enumerate(arts):
        d.paste(_depth(off), (j * 128, 0))
        d_on.paste(_depth(on), (j * 128, 0))
    return tiles + lit, [t_main, t_on], {"DEPTH_%s.png" % TILESET: d, "DEPTH_%s.png" % ON_TILESET: d_on}
