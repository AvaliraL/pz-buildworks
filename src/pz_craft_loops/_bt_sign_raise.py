# How far can the 3-wide BLOCKTRASHER Wall Sign (Block_Trasher 16-18 W, 19-21 N) move up? Prints each tile's top art row
# (alpha > 0, unshifted) and the face minimum (the largest shift that loses no row). Read-only.
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import store_data as D
import store_assets as A

for face, ids in (("W", (16, 17, 18)), ("N", (19, 20, 21))):
    tops = []
    for i in ids:
        key = ("Block_Trasher", i)
        old = D.SHIFTED.pop(key, None)
        a = np.asarray(A._art(key))[:, :, 3]
        if old is not None:
            D.SHIFTED[key] = old
        ys = np.nonzero(a.any(axis=1))[0]
        tops.append(int(ys.min()) if len(ys) else 999)
        print(face, i, "top row", tops[-1], "current shift", old)
    print(face, "max shift", min(tops))
