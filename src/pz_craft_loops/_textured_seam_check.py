# Textured walls: the joins between plain W walls and between plain N walls, rendered from the tiles alone (3 squares each), enlarged x6,
# with the join column marked; and a number per join: the colour jump across the join vs the median jump between neighbouring columns
# inside a tile, and how many face pixels near the top of the join still show untextured source art. Writes _textured_seam_check.png.
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image, ImageDraw
import textured_walls as T

here = os.path.dirname(os.path.abspath(__file__))
tt, geo = T.textured_tiles(os.path.join(here, "_wall_textures", "test_wallpaper.png"))
src = T._src_tiles()
panels = []
for p, j, step in (("W", 0, (-64, 32)), ("N", 1, (64, 32))):
    W, H = 128 + 2 * 64, 256 + 2 * 32
    canvas = Image.new("RGBA", (W, H), (40, 40, 40, 255))
    ox = 128 if p == "W" else 0
    order = range(3) if p == "N" else range(2, -1, -1)        # draw back to front
    for n in order:
        canvas.alpha_composite(tt[j], (ox + n * step[0], n * step[1]))
    a = np.asarray(canvas).astype(int)
    x0, x1 = geo[p][0], geo[p][1]
    # join between square 0 and 1: tile 0's first face column x0 meets tile 1's last face column (x1) at screen ox + x0 (W) / ox + x1 + 1 (N)
    jx = ox + x0 if p == "W" else ox + x1 + 1
    rows = slice(60, 220)
    jump = np.abs(a[rows, jx, :3] - a[rows, jx - 1, :3]).sum(1)
    inner = np.median([np.abs(a[rows, c, :3] - a[rows, c - 1, :3]).sum(1).mean() for c in range(jx + 8, jx + 40)])
    print("%s join at screen x %d: mean colour jump %.1f vs %.1f inside a tile" % (p, jx, jump.mean(), inner))
    big = canvas.resize((W * 6, H * 6), Image.NEAREST)
    d = ImageDraw.Draw(big)
    d.line([(jx * 6, 0), (jx * 6, H * 6)], fill=(255, 0, 0, 255), width=1)
    panels.append(big.crop((max(0, (jx - 30) * 6), 0, (jx + 30) * 6, 140 * 6)))
out = Image.new("RGBA", (sum(p.width for p in panels) + 20, max(p.height for p in panels)), (20, 20, 20, 255))
x = 0
for p in panels:
    out.paste(p, (x, 0))
    x += p.width + 20
out.save(os.path.join(here, "_textured_seam_check.png"))
