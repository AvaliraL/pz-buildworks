# -*- coding: utf-8 -*-
"""TEST BUNDLE ONLY, never shipped (user, 2026-12-14): debug walls and a debug floor for screenshots.

A full Newburbs interior wall set (the 15 pieces of tt_newburbs_interiors_01, colour c1: wall, corner, pillar, window
frame, door frame, wide window L / C / R, tall window, wide tall window L / C / R, garage door frame L / C / R) on our
own copies of the tiles, recoloured, plus a matching floor. The pieces behave exactly like the real Newburbs walls:
same tile props, same depth (Drazion's assignments are reused where he has one), same definitions (file 27), only the
art and the names differ. Category "Debug - Test Only".

Why these colours (they're chosen so problems stand out in a screenshot and can be measured by colour):
  * Walls: magenta (255, 0, 255). No vanilla or pack art uses it, so any magenta pixel inside an object is a hole or a
    depth error that shows the wall behind it. A little of the source shading is kept (75-100 % brightness), so the
    wall's top edge, corners and frame openings stay readable.
  * Floor: chroma green (0, 220, 0), a different hue from the walls, so a gap shows WHICH surface is behind it
    (magenta = wall, green = floor). A 1 px darker green line on the tile's diamond edges marks every square, so
    positions, joins and offsets can be counted in a screenshot.
No grid lines on the walls: lines at wall-tile joins would look like the seams we're looking for.

Tileset KBWTestDebug (tiledef 8171, free across installed mods, checked 2026-12-14): copy j = source tile j of
tt_newburbs_interiors_01 for j in 0..31 (empty source slots stay empty), 32 = the floor.
"""
import copy
import json
import os
import re
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

TILESET = "KBWTestDebug"
TILEDEF_NAME = "kbwtestdebug"
TILEDEF_ID = 8171
MODINFO_LINES = ["pack=%s" % TILESET, "tiledef=%s %d" % (TILEDEF_NAME, TILEDEF_ID)]
CATEGORY = "Debug - Test Only"

SRC_SHEET = "tt_newburbs_interiors_01"
SRC_TILES = range(32)
FLOOR_INDEX = 32
FLOOR_SRC_SHEET, FLOOR_SRC = "floors_interior_tilesandwood_01", 0     # vanilla floor: props + diamond outline
FLOOR_PACK = r"C:\Program Files (x86)\Steam\steamapps\common\ProjectZomboid\media\texturepacks\Tiles2x.floor.pack"
WALL_RGB = (255, 0, 255)
FLOOR_RGB = (0, 220, 0)
FLOOR_LINE = 0.55            # grid line brightness (x FLOOR_RGB)
SHADE_MIN = 0.75             # wall brightness range kept from the source shading
SRC_DEFS = r"c:\Users\josep\Kiro\zomboid\tikitown\27_tikitown_newburbs_interiors.json"
FLOOR_DEFS = r"c:\Users\josep\Kiro\zomboid\tikitown\50_tikitown_tile_floors.json"
ID_PREFIX = "kbwtest.debug."
CACHE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "_cache_debug_walls")
# textured-wall capability test (TEST BUNDLE ONLY, user 2026-12-16): copies 40..71 = the 15 pieces with WALLPAPER_TEX projected on
WALLPAPER_BASE = 40
WALLPAPER_TEX = os.path.join(os.path.dirname(os.path.abspath(__file__)), "_wall_textures", "test_wallpaper.png")
WALLPAPER_NAME = "Retro Striped Wallpaper"
WALLPAPER_PREFIX = "kbwtest.wallpaper."


def sprite(j):
    return "%s_%d" % (TILESET, j)


def _wall_art(im):
    import numpy as np
    from PIL import Image
    a = np.asarray(im.convert("RGBA")).astype(float)
    lum = (0.299 * a[:, :, 0] + 0.587 * a[:, :, 1] + 0.114 * a[:, :, 2]) / 255.0
    op = a[:, :, 3] > 0
    if op.any():
        lo, hi = np.percentile(lum[op], 2), np.percentile(lum[op], 98)
        lum = np.clip((lum - lo) / max(hi - lo, 1e-6), 0, 1)
    f = SHADE_MIN + (1 - SHADE_MIN) * lum
    out = np.zeros_like(a)
    for c in range(3):
        out[:, :, c] = WALL_RGB[c] * f
    out[:, :, 3] = a[:, :, 3]
    return Image.fromarray(np.clip(np.rint(out), 0, 255).astype(np.uint8), "RGBA")


def _floor_art(src):
    """Flat green over the vanilla floor's opaque diamond; 1 px darker line on the diamond's edge."""
    import numpy as np
    from PIL import Image
    a = np.asarray(src.convert("RGBA"))
    m = a[:, :, 3] > 127
    edge = m.copy()
    inner = m.copy()
    inner[1:, :] &= m[:-1, :]
    inner[:-1, :] &= m[1:, :]
    inner[:, 1:] &= m[:, :-1]
    inner[:, :-1] &= m[:, 1:]
    edge &= ~inner
    out = np.zeros(a.shape, dtype=np.uint8)
    for c in range(3):
        out[:, :, c] = np.where(edge, int(FLOOR_RGB[c] * FLOOR_LINE), FLOOR_RGB[c])
    out[:, :, 3] = np.where(m, 255, 0)
    return Image.fromarray(out, "RGBA")


def _floor_props(src_props):
    return sorted([(k, b"Debug Floor" if k == b"CustomName" else v) for k, v in src_props])


def tiles():
    """[(index, image, props)] and {copy sprite: source sprite} (to reuse Drazion's depth assignments)."""
    from PIL import Image
    import kbw_tilepatch as k
    import tikitown_wall_overlays as two
    _v, tts, _o = k._parse(open(k._TIKITOWN_TILES, "rb").read())
    src = tts[SRC_SHEET.encode()][6]
    names = {"%s_%d" % (SRC_SHEET, i) for i in SRC_TILES if src[i]}
    k._extract_from_pack(two._TIKITOWN_PACK, names, CACHE)
    out, source_of = [], {}
    for i in SRC_TILES:
        if not src[i]:
            continue
        p = os.path.join(CACHE, "%s_%d.png" % (SRC_SHEET, i))
        im = Image.open(p).convert("RGBA")
        out.append((i, _wall_art(im), sorted(src[i])))
        source_of[sprite(i)] = "%s_%d" % (SRC_SHEET, i)
    k._extract_from_pack(FLOOR_PACK, {"%s_%d" % (FLOOR_SRC_SHEET, FLOOR_SRC)}, CACHE)
    _v, vts, _o = k._parse(open(k._VANILLA_TILES, "rb").read())
    fim = Image.open(os.path.join(CACHE, "%s_%d.png" % (FLOOR_SRC_SHEET, FLOOR_SRC))).convert("RGBA")
    out.append((FLOOR_INDEX, _floor_art(fim), _floor_props(vts[FLOOR_SRC_SHEET.encode()][6][FLOOR_SRC])))
    # textured-wall capability test (user, 2026-12-16): the same 15 pieces with a flat seamless texture projected onto the wall face
    # (textured_walls.py), copy WALLPAPER_BASE + j = source tile j; same props and depth assignment as the source
    if os.path.isfile(WALLPAPER_TEX):
        import textured_walls as tw
        tt, _g = tw.textured_tiles(WALLPAPER_TEX)
        for i in SRC_TILES:
            if i in tt:
                out.append((WALLPAPER_BASE + i, tt[i], sorted(src[i])))
                source_of[sprite(WALLPAPER_BASE + i)] = "%s_%d" % (SRC_SHEET, i)
    return out, source_of


def write_assets(media_dir, common_media_dir):
    """Texture pack + tiledef in media_dir; depth assignments appended to common_media_dir's
    tileDepthTextureAssignments.txt (the source tiles' own, where Drazion assigns one)."""
    import kbw_tilepatch as k
    import tikitown_wall_overlays as two
    tl, source_of = tiles()
    n = k._write_pack(os.path.join(media_dir, "texturepacks", TILESET + ".pack"), TILESET + "0",
                      [(sprite(j), im) for j, im, _p in tl])
    cols = 8
    by = {j: p for j, _im, p in tl}
    rows = (max(by) + 1 + cols - 1) // cols
    props = [by.get(j, []) for j in range(cols * rows)]
    ts = [TILESET.encode(), (TILESET + ".png").encode(), cols, rows, 1, cols * rows, props]
    blob = b"tdef" + struct.pack("<ii", 1, 1) + k._ser_tileset(ts)
    k._parse(blob)
    open(os.path.join(media_dir, TILEDEF_NAME + ".tiles"), "wb").write(blob)
    # depth: the same assignment the source tile has (Drazion's file), so the debug walls sort like the real ones
    dz = {}
    p = os.path.join(os.path.dirname(os.path.dirname(two._TIKITOWN_PACK)), two.DEPTH_ASSIGNMENTS)
    for line in open(p, encoding="utf-8", errors="replace"):
        m = line.strip().rstrip(",").split("=")
        if len(m) == 2:
            dz[m[0].strip()] = m[1].strip()
    lines = ["    %s = %s," % (c, dz[s]) for c, s in sorted(source_of.items()) if s in dz]
    if lines:
        out = os.path.join(common_media_dir, two.DEPTH_ASSIGNMENTS)
        txt = open(out, encoding="utf-8").read() if os.path.isfile(out) else \
            "tileDepthTextureAssignments\n{\n    VERSION = 1,\n}\n"
        if TILESET + "_" in txt:
            raise RuntimeError("%s already has %s entries" % (out, TILESET))
        cut = txt.rstrip().rfind("}")
        txt = txt[:cut].rstrip("\n") + "\n" + "\n".join(lines) + "\n}\n"
        os.makedirs(common_media_dir, exist_ok=True)
        open(out, "w", encoding="utf-8").write(txt)
    return n, len(lines)


_SRC_RE = re.compile(r"\b%s_(\d+)\b" % SRC_SHEET)


def buildables():
    """The 15 c1 pieces of file 27 on our copies, plus the floor (cloned from a file-50 floor)."""
    out = []
    for b in json.load(open(SRC_DEFS, encoding="utf-8"))["buildables"]:
        if not b["id"].startswith("tikitown.newburbs.%s_c1_" % SRC_SHEET):
            continue
        suffix = b["id"].rsplit("_c1_", 1)[1]
        s = _SRC_RE.sub(lambda m: sprite(int(m.group(1))), json.dumps(b))
        nb = json.loads(s)
        assert SRC_SHEET not in json.dumps([nb["stages"], nb.get("iconSprite")]), b["id"]
        name = b["displayName"]
        name = name[len("White "):] if name.startswith("White ") else name
        nb["id"] = ID_PREFIX + "wall_" + suffix
        nb["translationKey"] = "IGUI_kbwtest_debug_wall_" + suffix
        nb["displayName"] = "Debug " + name
        nb["category"], nb["subcategory"] = CATEGORY, "Debug Walls"
        nb["tags"] = ["test-only", "debug"]
        nb.pop("group", None)
        out.append(nb)
    assert len(out) == 15, len(out)
    f = copy.deepcopy(json.load(open(FLOOR_DEFS, encoding="utf-8"))["buildables"][0])
    f.update({"id": ID_PREFIX + "floor", "translationKey": "IGUI_kbwtest_debug_floor", "displayName": "Debug Floor",
              "category": CATEGORY, "subcategory": "Debug Floors", "iconSprite": sprite(FLOOR_INDEX),
              "tags": ["test-only", "debug"]})
    f["stages"][0]["geometry"] = {"faces": {"W": {"layers": [{"rows": [[sprite(FLOOR_INDEX)]]}]}}}
    f.pop("group", None)
    out.append(f)
    if os.path.isfile(WALLPAPER_TEX):
        out += wallpaper_buildables(out[:15])
    return out


def wallpaper_buildables(debug_walls):
    """The 15 debug pieces again on the textured copies (WALLPAPER_BASE + j), card "Retro Striped Wallpaper"."""
    rx = re.compile(r"\b%s_(\d+)\b" % TILESET)
    out = []
    for lvl, b in enumerate(debug_walls, 1):
        nb = json.loads(rx.sub(lambda m: sprite(WALLPAPER_BASE + int(m.group(1))), json.dumps(b)))
        suffix = b["id"].rsplit("wall_", 1)[1]
        nb["id"] = WALLPAPER_PREFIX + "wall_" + suffix
        nb["translationKey"] = "IGUI_kbwtest_wallpaper_wall_" + suffix
        nb["displayName"] = WALLPAPER_NAME + " " + b["displayName"][len("Debug "):]
        nb["subcategory"] = "Test Wallpaper Walls"
        nb["tags"] = ["test-only", "wallpaper"]
        nb["group"] = {"id": WALLPAPER_PREFIX + "card", "name": WALLPAPER_NAME, "translationKey": "IGUI_kbwtest_wallpaper_group",
                       "level": lvl}
        out.append(nb)
    return out


if __name__ == "__main__":
    # preview: every tile on one sheet (_debug_walls_preview.png)
    from PIL import Image
    tl, _src = tiles()
    sheet = Image.new("RGBA", (8 * 128, 5 * 256), (40, 40, 40, 255))
    for j, im, _p in tl:
        sheet.alpha_composite(im, ((j % 8) * 128, (j // 8) * 256))
    sheet.save(os.path.join(os.path.dirname(os.path.abspath(__file__)), "_debug_walls_preview.png"))
    print("tiles:", len(tl), "buildables:", [b["displayName"] for b in buildables()])
