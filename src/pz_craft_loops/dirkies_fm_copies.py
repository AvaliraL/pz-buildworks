# -*- coding: utf-8 -*-
"""Re-cut copies of Dirkies' furniture_more_ddd_01 multi-tile pieces (beds, bathtub, 2-wide tables; file 85), in
KBWCommunityIceShellB (user, in game 2026-12-14: the beds still have seams after the depth fix (note 145), the N / S
bathtub has a seam, the 2-wide tables "have a texture issue in the middle").

Cause (measured by _fm_join_view.py): the pack's tiles OVERLAP. The double beds' tiles both draw 2,400-7,000 px of the same
screen area, the tables ~950 px (mostly their semi-transparent floor shadow), and every tile is depth-sorted on its own
square, so in game the shared pixels fight: one tile's shadow / anti-aliased rim is drawn over the other's art (the darker
half of the table tops, the lines across the beds, the rectangle in the bath). There are also 1-99 px holes on the joins
(alpha < 250 inside the silhouette) where the floor shows through. A depth map can't fix either: the art has to be cut.

Fix, per piece face (the couch_recut_art idea, generalised):
  1. composite the tiles as the placement ghost draws them (back to front), which is the picture the pack intends;
  2. close the holes in that composite (a pixel with alpha < 250 and opaque art within 3 px left AND right, and above or
     below, becomes opaque; a fully transparent one takes the mean colour of its opaque neighbours);
  3. give every composite pixel to ONE tile: the square under the surface it shows, from the same box geometry as the depth
     (dirkies_furniture_depth: box top -> the floor point under it, front faces -> the front edge, art above the box -> the
     back edge, floor-level shadow -> itself); a pixel outside that tile's 128 x 256 frame goes to the nearest tile that
     frames it. Nothing is drawn twice and nothing is dropped;
  4. depth per copy = that box geometry under the copy's own (new) art, capped at the floor plane 2 steps nearer
     (_dylan_floor_cap), so floor-level shadow pixels are not hidden by the floor.
Props: the pack tile's, with the Community patch for these tiles applied (bed GroupName / Facing / SpriteGridPos, table
GroupName, bath water on 4-7). Copies at FIXED slots BASE.. (IceShell numbering over both tilesets), in COPY_SRC order.
Map-placed pack furniture is untouched.
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np                     # noqa: E402
from PIL import Image                  # noqa: E402
import kbw_tilepatch as k              # noqa: E402
import dirkies_furniture_depth as fd   # noqa: E402
import dirkies_furniture_more as fm    # noqa: E402

SHEET = fm.FM
BASE = 600                             # IceShell slot of the first copy (KBWCommunityIceShellB_88); Dylan copies end at 588
HOLE_REACH = 3
BLEED = 1                              # px each tile draws past its own region (note 148b)
PACK_MARGIN = 12                       # depth steps the pack's value must favour another surface by (note 148b)
CACHE = fd.CACHE
_PACK_DEPTH = []


def _pack_cell(i):
    """The pack's own depth cell of tile i (H x W x 4 float), from the original DEPTH_furniture_more_ddd_01.png."""
    if not _PACK_DEPTH:
        _PACK_DEPTH.append(np.asarray(Image.open(fd.SRC).convert("RGBA")).astype(float))
    d = _PACK_DEPTH[0]
    cols = d.shape[1] // 128
    return d[(i // cols) * 256:(i // cols) * 256 + 256, (i % cols) * 128:(i % cols) * 128 + 128]


def _faces():
    """[(piece name, Knox face, [(pack tile, x, y)])] of every multi-tile face of file 85 (pack sprites)."""
    out = []
    for b in fm.build_document()["buildables"]:
        for f, face in sorted(b["stages"][0]["geometry"]["faces"].items()):
            cells = [(int(s.rsplit("_", 1)[1]), x, y) for y, row in enumerate(face["layers"][0]["rows"])
                     for x, s in enumerate(row) if s.startswith(SHEET + "_")]
            if len(cells) > 1:
                out.append((b["displayName"], f, cells))
    return out


FACES = _faces()
COPY_SRC = [i for _n, _f, cells in FACES for i, _x, _y in cells]
assert len(COPY_SRC) == len(set(COPY_SRC)), "a pack tile serves two faces"


def slot(i):
    return BASE + COPY_SRC.index(i)


def copy_name(i):
    import dylan_more_data as _dmd
    return _dmd.slot_name(slot(i))


def _rgba(i):
    p = os.path.join(CACHE, "%s_%d.png" % (SHEET, i))
    if not os.path.isfile(p):
        k._extract_from_pack(k._DECOR_PACK, {"%s_%d" % (SHEET, i)}, CACHE)
    return np.asarray(Image.open(p).convert("RGBA")).astype(float)


def _close_holes(c, zone):
    """In place on an H x W x 4 float composite, only inside `zone` (bool H x W). Returns the pixels filled."""
    a = c[:, :, 3]
    op = a > 250
    H, W = op.shape
    L = np.zeros_like(op)
    R = np.zeros_like(op)
    U = np.zeros_like(op)
    D = np.zeros_like(op)
    for d in range(1, HOLE_REACH + 1):
        L[:, d:] |= op[:, :-d]
        R[:, :-d] |= op[:, d:]
    U[1:, :] = op[:-1, :]
    D[:-1, :] = op[1:, :]
    hole = (~op) & L & R & (U | D) & zone
    ys, xs = np.nonzero(hole)
    for y, x in zip(ys, xs):
        if a[y, x] <= 0:
            win = c[max(0, y - 2):y + 3, max(0, x - 2):x + 3]
            m = win[:, :, 3] > 250
            if m.any():
                c[y, x, :3] = win[m][:, :3].mean(0)
        c[y, x, 3] = 255
    return int(hole.sum())


def fit_lift(cells, alpha_fn):
    """The box height (16-200 px) whose silhouette best matches the art (IoU), as dirkies_furniture_depth._piece."""
    w = max(x for _i, x, _y in cells) + 1
    h = max(y for _i, _x, y in cells) + 1
    top, right, bottom, left = fd._edges(w, h)
    pos = {i: ((x - y) * 64, (x + y) * 32) for i, x, y in cells}
    minx = min(p[0] for p in pos.values())
    miny = min(p[1] for p in pos.values())
    W = max(p[0] for p in pos.values()) - minx + 128
    H = max(p[1] for p in pos.values()) - miny + 256
    Y, X = np.mgrid[0:H, 0:W].astype(float)
    X += minx
    Y += miny
    art = np.zeros((H, W), bool)
    for i, (sx, sy) in pos.items():
        art[sy - miny:sy - miny + 256, sx - minx:sx - minx + 128] |= alpha_fn(i) > 0
    Xc = np.clip(X, left[0], right[0])
    yfront = np.where(Xc <= bottom[0], fd._line_y(left, bottom, Xc), fd._line_y(bottom, right, Xc))
    yback = np.where(Xc <= top[0], fd._line_y(left, top, Xc), fd._line_y(top, right, Xc))
    best = None
    for L in range(16, 201, 4):
        s = (X >= left[0]) & (X <= right[0]) & (Y <= yfront) & (Y >= yback - L)
        iou = (s & art).sum() / float((s | art).sum())
        if best is None or iou > best[0]:
            best = (iou, L)
    return best[1]


def _piece_copies(cells, rgba=None, pack=None, lift=None):
    """{pack tile: (RGBA uint8 art, depth cell uint8)} for one face, plus a report dict. rgba / pack: tile -> art / pack depth
    cell (H x W x 4 float); default the Dirkies furniture_more sheet (file 85)."""
    global _rgba, _pack_cell
    if rgba is not None:
        saved = (_rgba, _pack_cell)
        _rgba, _pack_cell = rgba, (pack or (lambda i: np.zeros((256, 128, 4))))
        try:
            return _piece_copies(cells, None, None, lift if lift is not None else fit_lift(cells, lambda i: rgba(i)[:, :, 3]))
        finally:
            _rgba, _pack_cell = saved
    if lift is None:
        _cellmap, lift = fd._piece(cells)           # the box height that best matches the pack art (as note 145)
    w = max(x for _i, x, _y in cells) + 1
    h = max(y for _i, _x, y in cells) + 1
    top, right, bottom, left = fd._edges(w, h)
    pos = {i: ((x - y) * 64, (x + y) * 32) for i, x, y in cells}
    grid = {i: (x, y) for i, x, y in cells}
    minx = min(p[0] for p in pos.values())
    miny = min(p[1] for p in pos.values())
    Wd = max(p[0] for p in pos.values()) - minx + 128
    Hd = max(p[1] for p in pos.values()) - miny + 256
    comp = np.zeros((Hd, Wd, 4))
    before = 0
    for i, x, y in sorted(cells, key=lambda c: (c[1] + c[2], c[1])):      # back to front, as the ghost
        sx, sy = pos[i][0] - minx, pos[i][1] - miny
        a = _rgba(i)
        sl = comp[sy:sy + 256, sx:sx + 128]
        al = a[:, :, 3:4] / 255.0
        before += int(((sl[:, :, 3] > 0) & (a[:, :, 3] > 0)).sum())
        out_a = al + sl[:, :, 3:4] / 255.0 * (1 - al)
        safe = np.where(out_a > 0, out_a, 1)
        sl[:, :, :3] = (a[:, :, :3] * al + sl[:, :, :3] * (sl[:, :, 3:4] / 255.0) * (1 - al)) / safe
        sl[:, :, 3:4] = out_a * 255
    # geometry (piece coordinates): which floor point each pixel shows
    Y, X = np.mgrid[0:Hd, 0:Wd].astype(float)
    X += minx
    Y += miny
    Xc = np.clip(X, left[0], right[0])
    yfront = np.where(Xc <= bottom[0], fd._line_y(left, bottom, Xc), fd._line_y(bottom, right, Xc))
    yback = np.where(Xc <= top[0], fd._line_y(left, top, Xc), fd._line_y(top, right, Xc))
    L = float(lift)
    on_top = (Y + L >= yback) & (Y + L <= yfront)
    front = (Y > yfront - L) & (Y <= yfront)
    # Surface per pixel (note 148b, user: "the bed head board has a weird texture issue in one orientation": a headboard on the
    # FRONT edge rose above the box and was given the BACK plane, so it sorted behind things). Candidates: box top, front plane
    # (extended up: footboards / front headboards), back plane (headboards at the back), floor. Default as before; the pack's own
    # depth (converted to piece coordinates, front-most tile) picks another candidate when it is clearly closer (by PACK_MARGIN).
    cb = fd._vertical_gradient()

    def floor(yy):
        return 637.0 - 2.0 * yy
    cand = np.stack([floor(Y + L) - cb * L, floor(yfront) + cb * (Y - yfront), floor(yback) + cb * (Y - yback),
                     np.where(Y > yfront, floor(yfront), floor(Y))])
    valid = np.stack([on_top, Y <= yfront, Y <= yback, (Y >= yback) | (Y > yfront)])
    default = np.where(front, 1, np.where(on_top, 0, np.where(Y > yfront, 3, 2)))
    pack = np.full((Hd, Wd), np.nan)
    for i, x, y in sorted(cells, key=lambda c: (c[1] + c[2], c[1])):
        sx, sy = pos[i][0] - minx, pos[i][1] - miny
        pc = _pack_cell(i)
        m = (pc[:, :, 3] > 0) & (_rgba(i)[:, :, 3] > 0)
        sub = pack[sy:sy + 256, sx:sx + 128]
        sub[m] = pc[:, :, 0][m] - 64 * (x + y)
    err = np.where(valid, np.abs(cand - np.nan_to_num(pack)[None]), np.inf)
    best = np.argmin(err, axis=0)
    derr = np.take_along_axis(err, default[None], 0)[0]
    berr = np.take_along_axis(err, best[None], 0)[0]
    # only the case that was wrong: art above the box given the back plane where the pack says front plane (a front headboard /
    # footboard). Everything else keeps the continuous box (the pack's per-tile offsets would bring the seams back).
    use = ~np.isnan(pack) & (berr + PACK_MARGIN < derr) & (default == 2) & (best == 1)
    surf = np.where(use, best, default)
    switched = int((use & (comp[:, :, 3] > 0)).sum())
    fy = np.choose(surf, [Y + L, yfront - 1, yback + 1, Y])
    ga = ((Xc - 64) / 64.0 + (fy - 192) / 32.0) / 2.0
    gb = ((fy - 192) / 32.0 - (Xc - 64) / 64.0) / 2.0
    gx = np.clip(np.floor(ga), 0, w - 1).astype(int)
    gy = np.clip(np.floor(gb), 0, h - 1).astype(int)
    tiles = list(pos)
    frame = {}
    for i in tiles:
        sx, sy = pos[i][0] - minx, pos[i][1] - miny
        f = np.zeros((Hd, Wd), bool)
        f[sy:sy + 256, sx:sx + 128] = True
        frame[i] = f
    owner = np.full((Hd, Wd), -1, int)
    at = {grid[i]: n for n, i in enumerate(tiles)}
    want = np.vectorize(lambda a_, b_: at.get((a_, b_), -1))(gx, gy)
    # holes are closed only on the joins (within HOLE_REACH of a square boundary of the cut or of a tile frame edge), so real
    # gaps in the art (the slat beds' slats, the space under the tables) stay open
    edge = np.zeros((Hd, Wd), bool)
    edge[:, 1:] |= want[:, 1:] != want[:, :-1]
    edge[1:, :] |= want[1:, :] != want[:-1, :]
    for i in tiles:
        sx, sy = pos[i][0] - minx, pos[i][1] - miny
        edge[sy:sy + 256, sx] = True
        edge[sy:sy + 256, min(sx + 127, Wd - 1)] = True
    zone = edge.copy()
    for d in range(1, HOLE_REACH + 1):
        zone[:, d:] |= edge[:, :-d]
        zone[:, :-d] |= edge[:, d:]
        zone[d:, :] |= edge[:-d, :]
        zone[:-d, :] |= edge[d:, :]
    filled = 0
    for _pass in range(40):
        n_ = _close_holes(comp, zone)
        filled += n_
        if not n_:
            break
    residual = _close_holes(comp.copy(), zone)
    for n, i in enumerate(tiles):
        owner[(want == n) & frame[i]] = n
    art = comp[:, :, 3] > 0
    left_over = art & (owner < 0)
    if left_over.any():
        ys, xs = np.nonzero(left_over)
        for y_, x_ in zip(ys, xs):
            best = None
            for n, i in enumerate(tiles):
                if frame[i][y_, x_]:
                    d = abs(grid[i][0] - gx[y_, x_]) + abs(grid[i][1] - gy[y_, x_])
                    if best is None or d < best[0]:
                        best = (d, n)
            owner[y_, x_] = best[1]
    assert not (art & (owner < 0)).any()
    # depth: the chosen surface of the box geometry, under the new art, capped at the floor plane
    dpt = np.take_along_axis(cand, surf[None], 0)[0]
    # 1 px bleed (note 148b, user: seams at some zoom levels and in the faded "see-through" view): at zoom the texture is
    # filtered, and a hard cut edge blends with the transparent pixel beside it. Each tile also draws the opaque pixels within
    # BLEED px of its own region (same colour, same depth as the neighbour's, so nothing changes at 1x).
    own = {}
    for n, i in enumerate(tiles):
        m = owner == n
        g = m.copy()
        for d in range(1, BLEED + 1):
            g[:, d:] |= m[:, :-d]
            g[:, :-d] |= m[:, d:]
            g[d:, :] |= m[:-d, :]
            g[:-d, :] |= m[d:, :]
        own[n] = g & frame[i] & (comp[:, :, 3] >= 254.5) | m
    out = {}
    for n, i in enumerate(tiles):
        x, y = grid[i]
        sx, sy = pos[i][0] - minx, pos[i][1] - miny
        mine = own[n][sy:sy + 256, sx:sx + 128]
        a = np.clip(np.rint(comp[sy:sy + 256, sx:sx + 128]), 0, 255).astype(np.uint8)
        a[~mine] = 0
        local = dpt[sy:sy + 256, sx:sx + 128] + 64 * (x + y) - fd.BIAS
        cap = 637.0 - 2.0 * np.arange(256)[:, None] - 2
        local = np.minimum(local, cap)
        v = np.clip(np.rint(local), 1, 255).astype(np.uint8)
        on = a[:, :, 3] > 0
        cell = np.zeros((256, 128, 4), np.uint8)
        for ch in range(3):
            cell[:, :, ch] = np.where(on, v, 0)
        cell[:, :, 3] = np.where(on, 255, 0)
        out[i] = (a, cell)
    return out, {"overlap_before": before, "holes_filled": filled, "holes_left": residual, "lift": lift,
                 "switched": switched}


def _props():
    """{pack tile: [(key, value)]} with the file-85 Community patch applied (bed grid / group, table group, bath water)."""
    _v, ts, _o = k._parse(open(os.path.join(os.path.dirname(k._COMMUNITY_TILES), "diederikv_tile_def.tiles"), "rb").read())
    src = ts[SHEET.encode()][6]
    adds, overrides = fm.patch_groups()
    ov = dict(overrides[0][1])
    out = {}
    for i in COPY_SRC:
        p = list(src[i])
        for sh, idxs, add, rem in adds:
            if sh == SHEET and i in idxs:
                p = [(a, b) for a, b in p if a not in rem]
                have = {a for a, _b in p}
                p += [(a, b) for a, b in add if a not in have]
        for key, val in ov.get(i, []):
            p = [(a, b) for a, b in p if a != key] + [(key, val)]
        out[i] = sorted(p)
    return out


_CACHE_TILES = []
REPORT = {}                           # (piece, face) -> {overlap_before, holes_filled, holes_left, lift}


def tiles():
    """[(slot, copy name, RGBA image, props, depth cell image)] in slot order (cached) and a report."""
    if _CACHE_TILES:
        return _CACHE_TILES[0]
    props = _props()
    art, rep = {}, []
    for name, f, cells in FACES:
        pc, r = _piece_copies(cells)
        art.update(pc)
        rep.append("%s %s: overlap %d px re-cut, %d join holes closed (%d left), lift %d, %d px on another surface" % (
            name, f, r["overlap_before"], r["holes_filled"], r["holes_left"], r["lift"], r["switched"]))
        REPORT[(name, f)] = r
    out = [(slot(i), copy_name(i), Image.fromarray(art[i][0], "RGBA"), props[i], Image.fromarray(art[i][1], "RGBA"))
           for i in COPY_SRC]
    _CACHE_TILES.append((out, rep))
    return out, rep


# Double-hung windows (fixtures_windows_ddd_02 8-15 white, 16-23 chrome; file 86; user, in game 2026-12-14: they show wrong
# on a north wall). The pack's tileDepthTextureAssignments gives EVERY tile of 8-23 vanilla's WEST window depth
# (fixtures_windows_01_0), the north ones (odd) included, and its N open state 11 / 19 is flagged attachedW. Copies of the
# whole block (closed / open / smashed / glass removed, so the tiles' state offsets 2 / 4 / 6 still land on our copies) at
# fixed slots DH_BASE + (i - 8), with vanilla's window cell of their own edge (fixtures_windows_01_0 W, _1 N) and attachedN on
# the north tiles. Art unchanged.
DH_SHEET = "fixtures_windows_ddd_02"
DH_SRC = list(range(8, 24))
DH_BASE = 688                         # IceShell slot (KBWCommunityIceShellB_176); keep a multiple of 8 after the furniture copies
_VAN_WIN_DEPTH = os.path.join(os.path.dirname(k._VANILLA_DEPTH_ASSIGN), "depthmaps", "DEPTH_fixtures_windows_01.png")


def dh_slot(i):
    return DH_BASE + DH_SRC.index(i)


def dh_name(i):
    import dylan_more_data as _dmd
    return _dmd.slot_name(dh_slot(i))


def dh_tiles():
    """[(slot, copy name, RGBA image, props, depth cell image)] for the double-hung block."""
    _v, ts, _o = k._parse(open(os.path.join(os.path.dirname(k._COMMUNITY_TILES), "diederikv_tile_def.tiles"), "rb").read())
    src = ts[DH_SHEET.encode()][6]
    k._extract_from_pack(k._DECOR_PACK, {"%s_%d" % (DH_SHEET, i) for i in DH_SRC}, CACHE)
    dep = Image.open(_VAN_WIN_DEPTH).convert("RGBA")
    dcols = dep.size[0] // 128
    out = []
    for i in DH_SRC:
        north = i % 2 == 1
        p = [(a, b) for a, b in src[i] if a not in (b"attachedW", b"attachedN")]
        if any(a in (b"attachedW", b"attachedN") for a, _b in src[i]):
            p.append((b"attachedN" if north else b"attachedW", b""))
        c = k._vanilla_depth_cell_index("fixtures_windows_01", 1 if north else 0)
        cell = dep.crop(((c % dcols) * 128, (c // dcols) * 256, (c % dcols) * 128 + 128, (c // dcols) * 256 + 256))
        im = Image.open(os.path.join(CACHE, "%s_%d.png" % (DH_SHEET, i))).convert("RGBA")
        # art the vanilla cell does not cover (e.g. 20, a few px of the frame): the cell's own plane, as write_own_depth
        a = np.array(cell)
        hole = (np.asarray(im)[:, :, 3] > 0) & (a[:, :, 3] == 0)
        if hole.any():
            import tikitown_wall_overlays as two
            ca, cb_, cc = two._plane(cell)
            ys, xs = np.nonzero(hole)
            v = np.clip(np.rint(ca * xs + cb_ * ys + cc), 1, 255).astype(np.uint8)
            a[ys, xs, 0] = a[ys, xs, 1] = a[ys, xs, 2] = v
            a[ys, xs, 3] = 255
            cell = Image.fromarray(a, "RGBA")
        out.append((dh_slot(i), dh_name(i), im, sorted(p), cell))
    return out


if __name__ == "__main__":
    for s, n, _im, p, _c in dh_tiles():
        print(s, n, sorted(a.decode() for a, _b in p if a.startswith(b"attached") or a.startswith(b"window")))
    t, rep = tiles()
    print("\n".join(rep))
    print(len(t), "copies, slots", t[0][0], "-", t[-1][0], t[0][1], "-", t[-1][1])
