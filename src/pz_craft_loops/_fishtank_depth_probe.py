# Fish tank glass depth vs the table-top cap and the floor cap, per row (the glass must be behind the table top but in front of the floor).
# Read-only.
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image
import kbw_tilepatch as k
import tt_polish_copies as P

t = {n: (im, c) for n, im, _p, c in P.tiles()}
for s, surf in (("tikitown-props-05_8", 18), ("tikitown-props-05_9", 20)):
    im, cell = t[P.copy_name(s)]
    a = np.asarray(im)[:, :, 3]
    d = np.asarray(cell).astype(int)[:, :, 0]
    full = Image.new("RGBA", (128, 256), (255,) * 4)
    tcap = np.asarray(k._dylan_table_cap(full, surf)).astype(int)[:, 0, 0]
    fcap = np.asarray(k._dylan_floor_cap(full, surf)).astype(int)[:, 0, 0]
    glass = (a >= 41) & (a < 200)
    rows = sorted(set(np.nonzero(glass)[0].tolist()))
    print(s, "Surface", surf, "glass px", int(glass.sum()), "rows", rows[0], "-", rows[-1])
    for y in rows[::8]:
        gd = d[y][glass[y]]
        print("   row %3d  glass depth %3d-%3d | table-top cap %3d | floor cap %3d | opaque depth %s" % (
            y, gd.min(), gd.max(), tcap[y], fcap[y], sorted(set(d[y][a[y] >= 200].tolist()))[:3]))
    print("   rows where floor cap <= table-top cap + 4:", int(sum(fcap[y] <= tcap[y] + 4 for y in rows)), "of", len(rows))
