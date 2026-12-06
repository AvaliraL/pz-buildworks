# -*- coding: utf-8 -*-
"""Own copies of the TikiTown bar "low panel" cladding tiles (note 126, 2026-12).

Pack sheet tikitown_furniture_02, tile 41 (low panel on the N edge) and 40 (low panel on the E edge).
Defects found in the pack art / depth (measured with connected components and the pack's DEPTH png):
  * 41: a 14 px stray fragment (cols 0-1, rows 161-167) far left of the panel, no depth. It floated one
    square away from the panel in game (the panel runs east-west, so this is the "E/W" orientation).
  * 40: the right end of the rail is bevelled down by ~6 px (cols 123-127) and the pack's depth cell is
    shifted 2-3 px against the art: cols 124-127 and an edge pixel per column have NO depth (357 art
    pixels), so the right 4 columns were not drawn and the panels met with a gap / step (the "N/S"
    orientation: the panel runs north-south).
Fix: tileset KBWTikiTownBarCladding (own copies, appended last in KBWTikiTownWallOverlays.pack / tiledef),
  index 0 = tile 41 without the stray, index 1 = tile 40 with the rail and body extended to the tile edge
  (cols 123-127 = cols 121-125 shifted up 1 / 2 / 3 px along the slope: the run is seamless).
  Own depth map DEPTH_KBWTikiTownBarCladding.png: the pack's depth cell, with every art pixel that has no
  depth filled from a least-squares plane of that cell (the same method as write_own_depth).
No tile properties (the pack tiles have none). Pack sprites 40 / 41 stay untouched.
"""
import os

SHEET = "tikitown_furniture_02"
TILESET = "KBWTikiTownBarCladding"
SRC = {0: 41, 1: 40}               # copy index -> pack tile
DEPTH_PNG = (r"C:\Program Files (x86)\Steam\steamapps\workshop\content\108600\3046728955\mods"
             r"\Drazions Tile Pack\common\media\depthmaps\DEPTH_tikitown_furniture_02.png")
STRAY_MAX_X = 10                   # tile 41: art left of this column is the stray


def copy_sprite(i):
    return "%s_%d" % (TILESET, i)


def src_names():
    return {"%s_%d" % (SHEET, n) for n in SRC.values()}


def fix_art(index, im):
    """The corrected art for copy `index` from the pack tile image `im` (128x256 RGBA)."""
    import numpy as np
    from PIL import Image
    a = np.array(im.convert("RGBA"))
    if SRC[index] == 41:
        a[:, :STRAY_MAX_X] = 0
    else:   # 40: extend the rail / body into the bevelled right end, 2 columns per 1 px up (the slope)
        for c in range(123, 128):
            col = a[:, c - 2].copy()
            a[:, c] = 0
            a[:-1, c] = col[1:]            # up by 1 px
        # the left end carries the rail's end face (a block under the rail), which stands out as a step where
        # the next panel's right end meets it: cols 62-71 = cols 72-81 moved 10 columns left, 5 px down
        for c in range(62, 72):
            col = a[:, c + 10].copy()
            a[:, c] = 0
            a[5:, c] = col[:-5]
    return Image.fromarray(a, "RGBA")


def depth_cell(index, art):
    """The pack's depth cell for copy `index`, with art pixels lacking depth filled from its plane."""
    import numpy as np
    from PIL import Image
    n = SRC[index]
    d = Image.open(DEPTH_PNG).convert("RGBA")
    cols = d.size[0] // 128
    x, y = (n % cols) * 128, (n // cols) * 256
    cell = np.array(d.crop((x, y, x + 128, y + 256)))
    ys, xs = np.nonzero(cell[:, :, 3] == 255)
    A = np.stack([xs, ys, np.ones_like(xs)], axis=1).astype(float)
    sol, *_ = np.linalg.lstsq(A, cell[ys, xs, 0].astype(float), rcond=None)
    opaque = np.array(art.convert("RGBA"))[:, :, 3] > 0
    hole = opaque & (cell[:, :, 3] == 0)
    hy, hx = np.nonzero(hole)
    v = np.clip(np.rint(sol[0] * hx + sol[1] * hy + sol[2]), 0, 255).astype(np.uint8)
    cell[hy, hx, 0] = cell[hy, hx, 1] = cell[hy, hx, 2] = v
    cell[hy, hx, 3] = 255
    cell[~opaque] = 0                  # no depth where there is no art
    return Image.fromarray(cell, "RGBA"), int(hole.sum())


def write_depth(common_media_dir, art, cols=8):
    """<common_media_dir>/depthmaps/DEPTH_KBWTikiTownBarCladding.png. art: copy index -> fixed art."""
    from PIL import Image
    n = max(art) + 1
    rows = (n + cols - 1) // cols
    depth = Image.new("RGBA", (cols * 128, rows * 256), (0, 0, 0, 0))
    filled = 0
    for i, im in art.items():
        cell, f = depth_cell(i, im)
        filled += f
        depth.paste(cell, ((i % cols) * 128, (i // cols) * 256))
    d = os.path.join(common_media_dir, "depthmaps")
    os.makedirs(d, exist_ok=True)
    depth.save(os.path.join(d, "DEPTH_%s.png" % TILESET))
    return filled
