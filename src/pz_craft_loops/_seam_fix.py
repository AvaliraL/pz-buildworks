# -*- coding: utf-8 -*-
"""note 122: measure + picture the seam between neighbouring custom counter tops, before (JOIN_FIX False) / after.
Writes zomboid/simonmd/countertops/_seam_fix.png. Run: python -W ignore _seam_fix.py"""
import os
import numpy as np
from PIL import Image, ImageDraw
import simonmd_custom_tops as c
import simonmd_doors_furniture as sdf

# an L: corner (0,0), straight E-facing run along Y at (0,1),(0,2), straight S-facing run along X at (1,0),(2,0)
LAYOUT = {(0, 0): 6, (0, 1): 0, (0, 2): 0, (1, 0): 1, (2, 0): 1}
W, H = 128 * 5, 64 * 5 + 150
OX, OY = W // 2 + 64, 10


def pos(X, Y):
    return OX + (X - Y) * 64 - 64, OY + (X + Y) * 32 - 192 + 150


def interior_defects(tiles):
    """Union alpha of the tops alone: partial-alpha pixels and one-pixel holes inside the slab."""
    acc = np.zeros((H, W))
    for q in sorted(LAYOUT, key=lambda q: q[0] + q[1]):
        sx, sy = pos(*q)
        a = np.asarray(tiles[LAYOUT[q]])[:, :, 3] / 255.0
        y0, x0 = max(sy, 0), max(sx, 0)
        acc_part = acc[y0:sy + 256, x0:sx + 128]
        a2 = a[y0 - sy:y0 - sy + acc_part.shape[0], x0 - sx:x0 - sx + acc_part.shape[1]]
        acc[y0:sy + 256, x0:sx + 128] = 1 - (1 - acc_part) * (1 - a2)
    solid = acc > 0
    er = solid.copy()
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            er &= np.roll(np.roll(solid, dy, 0), dx, 1)
    partial = er & (acc < 0.999)
    holes = (acc == 0) & (((np.roll(acc, 1, 1) > 0) & (np.roll(acc, -1, 1) > 0)) | ((np.roll(acc, 1, 0) > 0) & (np.roll(acc, -1, 0) > 0)))
    return acc, int(partial.sum()), int(holes.sum()), float(acc[partial].mean() if partial.any() else 1)


def render(tiles):
    bg = (70, 70, 70, 255)
    im = Image.new("RGBA", (W, H), bg)
    d = ImageDraw.Draw(im)
    order = sorted(LAYOUT, key=lambda q: q[0] + q[1])
    for q in order:
        sx, sy = pos(*q)
        d.polygon([(sx + 64, sy + 192), (sx + 128, sy + 224), (sx + 64, sy + 256), (sx, sy + 224)], fill=(110, 105, 95, 255))
    for q in order:
        sx, sy = pos(*q)
        im.alpha_composite(c._vanilla_counter_tile(sdf.CT_SHAPE_COUNTER[LAYOUT[q]]), (sx, sy))
        im.alpha_composite(tiles[LAYOUT[q]], (sx, sy))
    return im


def main():
    rows = []
    marble = [c._ref_tile(s) for s in range(8)]
    for ti in (3, 6):
        c.JOIN_FIX = False
        before = c.make_tiles(ti)
        c.JOIN_FIX = True
        after = c.make_tiles(ti)
        for lab, tl in (("marble (original Simon MD)", marble), ("before", before), ("after", after)):
            acc, p, h, m = interior_defects(tl)
            print("%-9s %-26s partial-alpha px inside slab: %3d (mean alpha %.2f), 1 px holes: %d" % (c.TEXTURES[ti][1], lab, p, m, h))
        rows.append((c.TEXTURES[ti][1], [("marble", marble), ("before", before), ("after", after)]))
    Z = 4
    # crop around the two joins: corner (0,0) / straight (0,1) and corner / straight (1,0); whole L, then 4x zoom of a seam
    cells = []
    for name, sets in rows:
        for lab, tl in sets:
            im = render(tl)
            L = im.crop((0, 130, W, H - 60))
            sx, sy = pos(0, 1)
            seam = im.crop((sx + 4, sy + 150, sx + 44, sy + 185)).resize((40 * Z * 2, 35 * Z * 2), Image.NEAREST)
            cells.append((name + " " + lab, L, seam))
    cw = cells[0][1].size[0]
    ch = cells[0][1].size[1]
    sw, sh = cells[0][2].size
    out = Image.new("RGBA", (cw + sw, (ch + 20) * len(cells)), (40, 40, 40, 255))
    d = ImageDraw.Draw(out)
    for i, (lab, L, seam) in enumerate(cells):
        y = i * (ch + 20)
        d.text((4, y + 4), lab, fill=(255, 255, 0, 255))
        out.alpha_composite(L, (0, y + 20))
        out.alpha_composite(seam, (cw, y + 20))
    dst = os.path.join(c.CT_DIR, "_seam_fix.png")
    out.save(dst)
    print("wrote", dst, out.size)


if __name__ == "__main__":
    main()
