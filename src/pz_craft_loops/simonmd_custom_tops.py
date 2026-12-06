# -*- coding: utf-8 -*-
"""Custom counter-top art (user, 2026-12): a flat texture mapped onto the Raven Creek marble counter-top shapes.

Used by simonmd_countertops.py (tiles appended to KBWRavenCreekTops, buildable + Lua) and run as a script it
renders zomboid/simonmd/countertops/_custom_top_preview.png.

Method (note 115):
  * The 8 marble shapes (4 straight, 4 corner; overlays_Simon_MD 64-71, the White Marble set, as the shading
    reference) are slabs: a flat top face plus a ~5 px front lip (the last LIP rows of every column run).
  * Top face: standard 2:1 iso. A screen pixel (sx, sy) of a 128 px wide tile is the floor-plane point
    u - v = (sx - 64) / 64, u + v = (sy - TOP_C) / 32 (u, v = 0..1 across the square; TOP_C = 123 fitted so the
    corner shapes span u, v = 0..1 exactly: the counter top is ~69 px above the floor diamond). The texture is
    sampled at (u, v) wrapped, REPEATS times per tile, with 4x4 supersampling from a box-filtered copy.
    All shapes use the same world mapping, so straight and corner tops, and every facing, line up. Because every
    square shows the same sprite, the pattern period must be one tile (or 1/n), so the texture has to tile
    seamlessly (made so by seamless_texture() if it is not).
  * Shading: the lip keeps the marble's lip shading (per-pixel luminance relative to the marble's mean top
    luminance) over the texture's edge colour extruded straight down; the 1 px rim of the top face keeps the marble's
    edge darkening / highlight (luminance relative to its local top-face mean). The marble veins are not transferred.
"""
import os

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
CT_DIR = r"c:\Users\josep\Kiro\zomboid\simonmd\countertops"
# (slug, name, file in source/). Order = buildable level (6 on) and tile block (index 96 + 32 * position). APPEND only.
# note 115: green (user's 461223169.jpg). note 119 (zomboid/new_countertops): red + 11 more; the PBR "unity" sets use
# the albedo map only, the MARBLE SET slabs are centre-cropped square from the -diffuse photo (never the sphere previews).
# Files in source/ are 1024 px copies (the generator only needs 256).
TEXTURES = [
    ("green", "Green Marble", "461223169.jpg"),
    ("red", "Red Marble", "461223163.jpg"),
    ("almond_granite", "Almond Speckled Granite", "almond_granite.png"),
    ("cloudy_quartz", "Panda White Marble", "cloudy_quartz.png"),
    ("gray_granite", "Gray Granite", "gray_granite.png"),
    ("stringy_marble", "Beige Veined Marble", "stringy_marble.png"),
    ("white_marble", "Cloud White Marble", "white_marble.png"),
    ("bardiglio", "Bardiglio Dark Marble", "bardiglio.png"),
    ("azul", "Azul Valverde Limestone", "azul.png"),
    ("basalt", "Brushed Basalt", "basalt.png"),
    ("fantastico", "Bianco Fantastico Marble", "fantastico.png"),
    ("babylon", "Babylon White Marble", "babylon.png"),
    ("bamboo", "Bamboo Quartzite", "bamboo.png"),
]
# note 122: removed from the game (no buildable). Their tile blocks (96-159) stay in the tileset, still generated, so
# no later index moves; the Lua topIndex mapping is unchanged (these colours are simply never built any more).
RETIRED = set()              # (green / red were retired in note 122, then restored at the user's request the same day)
JOIN_TOL = 0.06              # note 122: top pixels this close (in u / v) to a tile boundary a neighbouring top shares
JOIN_FIX = True              # False = the pre-note-122 look (only _seam_fix.py turns it off, for the before picture)
JOIN_EXTENT = 0.025          # an edge counts as a tile-boundary edge when the shape's top reaches within this of u / v = 0 or 1
SRC_TEXTURE = os.path.join(CT_DIR, "source", TEXTURES[0][2])
TEXTURE_SLUG, TEXTURE_NAME = TEXTURES[0][0], TEXTURES[0][1]
REPEATS = 1                  # texture repeats per tile edge (must be an integer: every square shares one sprite)
TOP_C = 123                  # screen row of the floor-plane origin (u = v = 0) lifted to the counter-top height
LIP = 5                      # front lip rows (bottom of every column run)
REF_FIRST = 64               # overlays_Simon_MD: White Marble set (8 shapes) = the shading reference
SHEET = "overlays_Simon_MD"
CACHE = os.path.join(HERE, "_cache_simonmd")


def _ref_tile(shape):
    import simonmd_doors_furniture as sdf
    import kbw_tilepatch as k
    name = sdf._s(SHEET, REF_FIRST + shape)
    k._extract_from_pack(sdf.RC_PACK, [name], CACHE)
    return Image.open(os.path.join(CACHE, name + ".png")).convert("RGBA")


def seamless_texture(img, report=None):
    """Return (periodic float array HxWx3 0..255, was_made_seamless). A texture counts as seamless when the step
    across the wrap seam is no bigger than a typical neighbouring-pixel step; if not, a cross-fade of the image with
    itself shifted by half a period (offset blend) makes it periodic."""
    a = np.asarray(img.convert("RGB"), dtype=float)
    h, w = a.shape[:2]
    inner = (np.abs(a[1:] - a[:-1]).mean() + np.abs(a[:, 1:] - a[:, :-1]).mean()) / 2
    seam = (np.abs(a[0] - a[-1]).mean() + np.abs(a[:, 0] - a[:, -1]).mean()) / 2
    if report is not None:
        report.update(inner_step=inner, seam_step=seam)
    if seam <= inner * 1.5:
        return a, False
    # offset blend: weight 1 in the middle, 0 at the borders; the shifted copy has its seam in the middle
    sh = np.roll(np.roll(a, h // 2, axis=0), w // 2, axis=1)
    wy = 1 - np.abs(np.linspace(-1, 1, h))[:, None, None]
    wx = 1 - np.abs(np.linspace(-1, 1, w))[None, :, None]
    wgt = np.minimum(wy, wx) ** 0.5
    wgt = np.clip(wgt, 0, 1)
    return a * wgt + sh * (1 - wgt), True


_TEX = {}


def texture_array(ti=0, size=256):
    """Periodic texture number ti of TEXTURES box-filtered to size x size, float 0..255."""
    if (ti, size) not in _TEX:
        rep = {}
        a, made = seamless_texture(Image.open(os.path.join(CT_DIR, "source", TEXTURES[ti][2])), rep)
        small = np.asarray(Image.fromarray(np.clip(a + .5, 0, 255).astype(np.uint8)).resize((size, size), Image.BOX), dtype=float)
        _TEX[(ti, size)] = (small, made, rep)
    return _TEX[(ti, size)][0]


def seamless_info(ti=0):
    texture_array(ti)
    return _TEX[(ti, 256)][1], _TEX[(ti, 256)][2]


def _sample(u, v, tex):
    """Bilinear periodic lookup at floor coordinates (u, v) (arrays), REPEATS repeats per tile; u -> texture x."""
    n = tex.shape[0]
    x = (u * REPEATS % 1.0) * n - .5
    y = (v * REPEATS % 1.0) * n - .5
    x0 = np.floor(x).astype(int)
    y0 = np.floor(y).astype(int)
    fx = (x - x0)[..., None]
    fy = (y - y0)[..., None]
    x0 %= n
    y0 %= n
    x1 = (x0 + 1) % n
    y1 = (y0 + 1) % n
    return (tex[y0, x0] * (1 - fx) * (1 - fy) + tex[y0, x1] * fx * (1 - fy)
            + tex[y1, x0] * (1 - fx) * fy + tex[y1, x1] * fx * fy)


def _masks(alpha):
    """(top, lip) boolean masks from the silhouette: lip = the last LIP rows of every vertical run of every column."""
    top = alpha.copy()
    lip = np.zeros_like(alpha)
    top[:110] = False
    lip_cols = alpha.copy()
    lip_cols[:110] = False
    for x in range(alpha.shape[1]):
        col = lip_cols[:, x]
        ys = np.where(col)[0]
        if not len(ys):
            continue
        ends = ys[np.r_[np.diff(ys) > 1, True]]
        for e in ends:
            lip[max(e - LIP + 1, 0):e + 1, x] = True
    top &= ~lip
    return top, lip


def make_tile(shape, ti=0):
    """One 128x256 RGBA tile of the custom top, shape 0-7 as the marble sets."""
    ref = np.asarray(_ref_tile(shape), dtype=float)
    alpha = ref[:, :, 3] > 0
    alpha[:110] = False                                        # the stray pixel rows (simonmd_doors_furniture._CT_STRAY_ROWS)
    top, lip = _masks(alpha)
    tex = texture_array(ti)
    H, W = alpha.shape
    ss = 4
    acc = np.zeros((H, W, 3))
    for j in range(ss):
        for i in range(ss):
            sx = np.arange(W)[None, :] + (i + .5) / ss + np.zeros((H, 1))
            sy = np.arange(H)[:, None] + (j + .5) / ss + np.zeros((1, W))
            a = (sx - 64) / 64.0
            b = (sy - TOP_C) / 32.0
            acc += _sample((a + b) / 2, (b - a) / 2, tex)
    col = acc / (ss * ss)
    lum = ref[:, :, :3].mean(axis=2)
    top_mean = lum[top].mean()
    out = np.zeros((H, W, 4))
    # top face: texture, rim shaded like the marble's rim
    k1 = np.zeros_like(top)
    inner = top.copy()
    for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        inner &= np.roll(np.roll(top, dy, 0), dx, 1)
    rim = top & ~inner
    fac = np.ones((H, W))
    # local mean of the marble's top luminance (3x3 over top pixels) -> rim ratio
    m = np.zeros((H, W))
    c = np.zeros((H, W))
    for dy in (-2, -1, 0, 1, 2):
        for dx in (-2, -1, 0, 1, 2):
            t = np.roll(np.roll(top & ~rim, dy, 0), dx, 1)
            m += np.roll(np.roll(lum, dy, 0), dx, 1) * t
            c += t
    loc = np.where(c > 0, m / np.maximum(c, 1), top_mean)
    fac[rim] = np.clip(lum[rim] / np.maximum(loc[rim], 1), .55, 1.12)
    # note 122: edges on a tile boundary (u or v = 0 / 1 that the shape reaches) join the neighbouring square's top:
    # no rim shading and fully opaque there, so the two tops read as one slab. The rim stays on the other edges.
    yy, xx = np.mgrid[0:H, 0:W]
    U = ((xx + .5 - 64) / 64.0 + (yy + .5 - TOP_C) / 32.0) / 2
    V = ((yy + .5 - TOP_C) / 32.0 - (xx + .5 - 64) / 64.0) / 2
    join = np.zeros_like(top)
    for coord in (U, V):
        for edge in (0.0, 1.0):
            if np.abs(coord[top] - edge).min() <= JOIN_EXTENT:
                join |= top & (np.abs(coord - edge) <= JOIN_TOL)
    if JOIN_FIX:
        fac[join] = 1.0
    out[top, :3] = col[top] * fac[top, None]
    # lip: the colour of the top face's bottom edge in that column, extruded down, shaded like the marble's lip
    edge = np.zeros((W, 3))
    have = np.zeros(W, bool)
    for x in range(W):
        ys = np.where(top[:, x])[0]
        if len(ys):
            edge[x] = col[ys.max(), x]
            have[x] = True
    lf = np.clip(lum / max(top_mean, 1), .35, 1.0)
    ys, xs = np.where(lip)
    for y, x in zip(ys, xs):
        base = edge[x] if have[x] else col[y, x]
        out[y, x, :3] = base * lf[y, x] * .82
    out[:, :, 3] = np.where(alpha, ref[:, :, 3], 0)
    if JOIN_FIX:
        out[join, 3] = 255
    return Image.fromarray(np.clip(out + .5, 0, 255).astype(np.uint8), "RGBA")


def make_tiles(ti=0):
    return [make_tile(s, ti) for s in range(8)]


# ------------------------------------------------------------------ preview
def _vanilla_counter_tile(idx):
    import kbw_tilepatch as k
    name = "fixtures_counters_01_%d" % idx
    k._extract_from_pack(k._VANILLA_TILES2X, [name], CACHE)
    return Image.open(os.path.join(CACHE, name + ".png")).convert("RGBA")


def main():
    import simonmd_doors_furniture as sdf
    os.makedirs(CT_DIR, exist_ok=True)
    made, rep = seamless_info()
    print("texture", Image.open(SRC_TEXTURE).size, "seamless fix applied:", made, rep)
    tiles = make_tiles()
    marble = [_ref_tile(s) for s in range(8)]
    # row 1: marble vs custom per shape (3x scale)
    S = 3
    cw, ch = 128 * S, 82 * S
    sheet = Image.new("RGBA", (cw * 8, ch * 2 + 10), (70, 70, 70, 255))
    for s in range(8):
        for r, im in enumerate((marble[s], tiles[s])):
            c = im.crop((0, 118, 128, 200)).resize((cw, ch), Image.NEAREST)
            sheet.alpha_composite(c, (s * cw, r * (ch + 10)))
    # row 2: arrangement over vanilla counters: 3x2 straight run + corner
    ex = 128
    W, H = 128 * 6, 64 * 6 + 320
    arr = Image.new("RGBA", (W, H), (70, 70, 70, 255))
    # floor diamonds
    from PIL import ImageDraw
    d = ImageDraw.Draw(arr)
    ox, oy = W // 2, 150

    def screen(X, Y):                    # tile (X, Y) origin: the sprite's (64, 192) floor diamond top corner... placed here
        return ox + (X - Y) * 64 - 64, oy + (X + Y) * 32 - 192

    shape_of = {}                        # (X, Y) -> shape: 3x2 run: E-facing straight (0) rows, corner at the end
    for X in range(3):
        for Y in range(2):
            shape_of[(X, Y)] = 0
    shape_of[(3, 0)] = 6
    shape_of[(3, 1)] = 6
    for X, Y in sorted(shape_of, key=lambda p: p[0] + p[1]):
        sx, sy = screen(X, Y)
        pts = [(sx + 64, sy + 192), (sx + 128, sy + 224), (sx + 64, sy + 256), (sx, sy + 224)]
        d.polygon(pts, fill=(110, 105, 95, 255), outline=(60, 60, 60, 255))
    for X, Y in sorted(shape_of, key=lambda p: p[0] + p[1]):
        sx, sy = screen(X, Y)
        cnt = _vanilla_counter_tile({0: 75, 6: 74}[shape_of[(X, Y)]])
        arr.alpha_composite(cnt, (sx, sy))
        arr.alpha_composite(tiles[shape_of[(X, Y)]], (sx, sy))
    arr = arr.crop(arr.getbbox() if False else (0, 0, W, H))
    # same arrangement with the marble for comparison
    arr2 = arr.copy()
    d2 = ImageDraw.Draw(arr2)
    d2.rectangle((0, 0, W, H), fill=(70, 70, 70, 255))
    for X, Y in sorted(shape_of, key=lambda p: p[0] + p[1]):
        sx, sy = screen(X, Y)
        pts = [(sx + 64, sy + 192), (sx + 128, sy + 224), (sx + 64, sy + 256), (sx, sy + 224)]
        d2.polygon(pts, fill=(110, 105, 95, 255), outline=(60, 60, 60, 255))
    for X, Y in sorted(shape_of, key=lambda p: p[0] + p[1]):
        sx, sy = screen(X, Y)
        arr2.alpha_composite(_vanilla_counter_tile({0: 75, 6: 74}[shape_of[(X, Y)]]), (sx, sy))
        arr2.alpha_composite(marble[shape_of[(X, Y)]], (sx, sy))
    both = Image.new("RGBA", (max(sheet.size[0], W * 2), sheet.size[1] + H), (70, 70, 70, 255))
    both.alpha_composite(sheet, (0, 0))
    both.alpha_composite(arr2, (0, sheet.size[1]))
    both.alpha_composite(arr, (W, sheet.size[1]))
    out = os.path.join(CT_DIR, "_custom_top_preview.png")
    both.save(out)
    print("wrote", out, both.size)


def preview_many(indices, out_name="_new_tops_preview.png", cols=4):
    """note 119 preview: per texture its 8 shapes (3x, marble above) and a run of counters with a corner over vanilla
    counters (as _custom_top_preview.png, 1x), all textures of `indices`."""
    from PIL import ImageDraw
    marble = [_ref_tile(s) for s in range(8)]
    S = 2
    cw, ch = 128 * S, 82 * S
    bg = (70, 70, 70, 255)
    sheet = Image.new("RGBA", (cw * 8, (ch + 22) * (len(indices) + 1)), bg)
    d = ImageDraw.Draw(sheet)
    for s in range(8):
        sheet.alpha_composite(marble[s].crop((0, 118, 128, 200)).resize((cw, ch), Image.NEAREST), (s * cw, 22))
    d.text((4, 4), "White Marble (reference)", fill=(255, 255, 0, 255))
    allt = {}
    for r, ti in enumerate(indices, 1):
        allt[ti] = make_tiles(ti)
        d.text((4, r * (ch + 22) + 4), "%s (%s) %s" % (TEXTURES[ti][1], TEXTURES[ti][2], "seam-blended" if seamless_info(ti)[0] else "already seamless"),
               fill=(255, 255, 0, 255))
        for s in range(8):
            sheet.alpha_composite(allt[ti][s].crop((0, 118, 128, 200)).resize((cw, ch), Image.NEAREST), (s * cw, r * (ch + 22) + 22))
    W, H = 128 * 6, 64 * 6 + 120
    shape_of = {(X, Y): 0 for X in range(3) for Y in range(2)}
    shape_of[(3, 0)] = shape_of[(3, 1)] = 6
    ox, oy = W // 2, 40
    cells = []
    for ti in indices:
        arr = Image.new("RGBA", (W, H), bg)
        dd = ImageDraw.Draw(arr)
        dd.text((4, 4), TEXTURES[ti][1], fill=(255, 255, 0, 255))
        order = sorted(shape_of, key=lambda q: q[0] + q[1])
        pos = {q: (ox + (q[0] - q[1]) * 64 - 64, oy + (q[0] + q[1]) * 32 - 192 + 150) for q in order}
        for q in order:
            sx, sy = pos[q]
            dd.polygon([(sx + 64, sy + 192), (sx + 128, sy + 224), (sx + 64, sy + 256), (sx, sy + 224)], fill=(110, 105, 95, 255), outline=(60, 60, 60, 255))
        for q in order:
            sx, sy = pos[q]
            arr.alpha_composite(_vanilla_counter_tile({0: 75, 6: 74}[shape_of[q]]), (sx, sy))
            arr.alpha_composite(allt[ti][shape_of[q]], (sx, sy))
        cells.append(arr.crop((60, 70, W - 40, H - 40)))
    cw2, ch2 = cells[0].size
    rows = (len(cells) + cols - 1) // cols
    grid = Image.new("RGBA", (max(cw2 * cols, sheet.size[0]), sheet.size[1] + ch2 * rows), bg)
    grid.alpha_composite(sheet, (0, 0))
    for i, c in enumerate(cells):
        grid.alpha_composite(c, ((i % cols) * cw2, sheet.size[1] + (i // cols) * ch2))
    out = os.path.join(CT_DIR, out_name)
    grid.save(out)
    print("wrote", out, grid.size)


if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1 and sys.argv[1] == "new":
        preview_many(list(range(1, len(TEXTURES))))
    else:
        main()
