# Block_Trasher wall signs (file 87): per face composite of our copies' art, connected components (8-conn, alpha > 0) with their
# size, mean alpha and box, so stray pixels can be told from the sign. Also prints each face's top gap to the wall top. Read-only.
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image
import store_data as D
import store_assets as A


def label(mask):
    """8-connected labels (no scipy here)."""
    H, W = mask.shape
    lab = np.zeros((H, W), int)
    n = 0
    for y0, x0 in zip(*np.nonzero(mask)):
        if lab[y0, x0]:
            continue
        n += 1
        st = [(y0, x0)]
        lab[y0, x0] = n
        while st:
            y, x = st.pop()
            for dy in (-1, 0, 1):
                for dx in (-1, 0, 1):
                    yy, xx = y + dy, x + dx
                    if 0 <= yy < H and 0 <= xx < W and mask[yy, xx] and not lab[yy, xx]:
                        lab[yy, xx] = n
                        st.append((yy, xx))
    return lab, n

top = {}
for edge in "WN":
    sil = A._wall_silhouette(edge)
    top[edge] = np.array([np.nonzero(sil[:, x])[0].min() if sil[:, x].any() else 999 for x in range(128)])
for p in D.PIECES:
    if p["file"] != "87" or p["kind"] != "wall":
        continue
    for face, rows in p["faces"].items():
        cells = [(key, x, y) for y, row in enumerate(rows) for x, key in enumerate(row)]
        pos = {key: ((x - y) * 64, (x + y) * 32) for key, x, y in cells}
        mx, my = min(v[0] for v in pos.values()), min(v[1] for v in pos.values())
        W, H = max(v[0] for v in pos.values()) - mx + 128, max(v[1] for v in pos.values()) - my + 256
        al = np.zeros((H, W))
        gap = 999
        for key, x, y in cells:
            a = np.asarray(A._art(key))[:, :, 3].astype(float)
            sx, sy = pos[key][0] - mx, pos[key][1] - my
            al[sy:sy + 256, sx:sx + 128] = np.maximum(al[sy:sy + 256, sx:sx + 128], a)
            ys, xs = np.nonzero(a > 40)
            if len(ys):
                cols_ = [c for c in set(xs.tolist()) if top[face][c] < 999]
                if cols_:
                    gap = min(gap, int(min(ys[xs == c].min() - top[face][c] for c in cols_)))
        lab, n = label(al > 0)
        sizes = np.bincount(lab.ravel())[1:]
        print("%s %s: %d components, top gap to wall top %d rows" % (p["name"], face, n, gap))
        for c in np.argsort(-sizes)[:6]:
            m = lab == c + 1
            ys, xs = np.nonzero(m)
            print("   size %5d  mean alpha %5.1f  box x %d-%d y %d-%d" % (sizes[c], al[m].mean(), xs.min(), xs.max(), ys.min(), ys.max()))
