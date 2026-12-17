# Fish tank (tikitown-props-05 8 / 9): art box, alpha classes, Surface, and where _dylan_recentre would move it. Read-only.
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import kbw_tilepatch as k
import tt_polish_copies as P

_v, ts, _o = k._parse(open(k._TIKITOWN_TILES, "rb").read())
for s in ("tikitown-props-05_8", "tikitown-props-05_9"):
    im = P._raw(s)
    a = np.asarray(im)[:, :, 3]
    ys, xs = np.nonzero(a > 40)
    props = {x.decode(): y.decode() for x, y in ts[b"tikitown-props-05"][6][int(s.rsplit("_", 1)[1])]}
    w = xs.max() + 1 - xs.min()
    print(s, "box x %d-%d y %d-%d w %d cx %.1f" % (xs.min(), xs.max(), ys.min(), ys.max(), w, (xs.min() + xs.max() + 1) / 2.0))
    print("   props", {kk: props[kk] for kk in props if kk in ("Surface", "IsTableTop", "IsSurfaceOffset", "Facing", "IsMoveAble")})
    print("   alpha: opaque(>=200) %d  glass(41-199) %d  faint(1-40) %d" % ((a >= 200).sum(), ((a > 40) & (a < 200)).sum(),
                                                                         ((a > 0) & (a <= 40)).sum()))
    _im2, (dx, dy) = k._dylan_recentre(im)
    surf = int(props.get("Surface", "34"))
    print("   recentre (Surface-34 seat) dx %d dy %d; for Surface %d add dy %d -> total dy %d"
          % (dx, dy, surf, 2 * (34 - surf), dy + 2 * (34 - surf)))
