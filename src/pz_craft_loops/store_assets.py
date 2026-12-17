# -*- coding: utf-8 -*-
"""Assets of the KBWCommunityStore tileset (note 92): texture pack, tiledef (with the lit-state tileset
KBWCommunityStore_on), depth maps and the container-overlay Lua. Catalogue: store_data.py.

Built with the same kbw_tilepatch helpers as the other Community copy tilesets (_extract_from_pack, _write_pack:
2 px sprite gaps, _ser_tileset, _fill_depth_holes)."""
import os
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import store_data as D  # noqa: E402
import kbw_tilepatch as k  # noqa: E402

CACHE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "_cache_store_src")
DEPTH_DERIVED = {}      # copy name -> how its depth cell was derived because the pack has none (note 104)
STORE_RIM_SNAP = {}     # copy name -> (rim pixels cleared, rim pixels made opaque) by k._depth_rim_snap (note 104)
DEPTH_NODEPTH = []      # copies that got no depth cell (filled by write_store_assets, for the report)


_FIT = {}


def _fit_params(group):
    """(umin, F) of a WALL_FIT group: absolute x of the sign's left-most art pixel, and the scale along the wall."""
    if group not in _FIT:
        import numpy as np
        keys, s, dy, lo, hi = D.WALL_FIT[group]
        umin, umax = 10 ** 6, -10 ** 6
        for kk, key in enumerate(keys):
            a = np.array(_raw(key))[:, :, 3] > 0
            xs = np.nonzero(a.any(axis=0))[0]
            umin, umax = min(umin, xs.min() + 64 * kk), max(umax, xs.max() + 64 * kk)
        _FIT[group] = (umin, (hi - lo) / float(umax + 1 - umin))
    return _FIT[group]


def _art(key):
    from PIL import Image
    im = _raw(key)
    if key in D.FIT_OF:                     # note 102: compress the BOOKIES sign along its wall so it ends inside the wall
        group, kk = D.FIT_OF[key]
        _keys, s, dy, lo, hi = D.WALL_FIT[group]
        umin, F = _fit_params(group)
        a = 1.0 / F
        c = (64 * kk - lo) / F + umin - 64 * kk
        pm = im.convert("RGBa")             # premultiplied: the resample must not bleed colour into transparent pixels
        pm = pm.transform(pm.size, Image.AFFINE, (a, 0, c, s * (a - 1), 1, s * c), resample=Image.BICUBIC)
        im = pm.convert("RGBA")
    meta = D.META.get(key)
    if meta and meta["slug"] in D.WALL_PLANE_SLUGS:
        # note 102: nothing of the piece may leave its own wall square: the faint halo above the wall's slanted top edge is cut
        # off with vanilla's wall silhouette (the preset depth cell of the edge), so the art and the depth end on the same line
        import numpy as np
        a = np.array(im)
        a[~_wall_silhouette(meta["face"]), 3] = 0
        im = Image.fromarray(a, "RGBA")
    return im


def _wall_silhouette(edge):
    """Boolean 256 x 128: vanilla's wall preset depth cell of the edge (W -> preset 4, N -> 5), i.e. the wall's own footprint."""
    import numpy as np
    from PIL import Image
    pre = Image.open(k._VANILLA_DEPTH_PRESET).convert("RGBA")
    pcols = pre.size[0] // 128
    pi = {"W": 4, "N": 5}[edge]
    return np.array(pre.crop(((pi % pcols) * 128, (pi // pcols) * 256, (pi % pcols) * 128 + 128,
                              (pi // pcols) * 256 + 256)))[:, :, 3] > 0


def _raw(key):
    from PIL import Image, ImageOps
    sheet, src = key
    sheet = D.base_sheet(sheet)             # note 106: a lantern colour variant reads the White Lantern's pack tile
    im = Image.open(os.path.join(CACHE, "%s_%d.png" % (sheet, src % D.MIRROR))).convert("RGBA")
    im = ImageOps.mirror(im) if src >= D.MIRROR else im
    up = D.SHIFTED.get(key, 0)
    if up:                                  # note 99: BOOKIES sign moved up the wall (rows above the tile would be lost: none)
        from PIL import Image as _I
        moved = _I.new("RGBA", im.size, (0, 0, 0, 0))
        moved.alpha_composite(im.crop((0, up, im.width, im.height)), (0, 0))
        top_lost = im.crop((0, 0, im.width, up)).getbbox()
        assert top_lost is None, (key, "art would leave the tile", top_lost)
        im = moved
    return im


def _dim(im, factor):
    import numpy as np
    from PIL import Image
    a = np.array(im).astype(float)
    a[:, :, :3] *= factor
    return Image.fromarray(a.astype(np.uint8), "RGBA")


def lit_lamp(im, kind, mirrored=False):
    """Lit twin of a lamp tile (note 99): the white shade of the Tripod Table Lamp / the light panel of the Studio Spotlight
    pulled to a warm bright white, so the lit state reads as switched on. Everything else (legs, stand, body) is unchanged."""
    import numpy as np
    from PIL import Image
    a = np.array(im.convert("RGBA")).astype(float)
    rgb, alpha = a[:, :, :3], a[:, :, 3]
    lum = rgb.mean(axis=2)
    rows = np.arange(a.shape[0])[:, None] * np.ones((1, a.shape[1]))
    cols = np.ones((a.shape[0], 1)) * np.arange(a.shape[1])[None, :]
    if mirrored:
        cols = a.shape[1] - 1 - cols
    if kind == "lamp":      # the shade: rows 105-130, light pixels
        mask = (alpha > 0) & (rows <= 130) & (lum >= 120)
        strength = 0.85
    else:                   # the head: the light grey panel (lum >= 170) of the box, rows 127-157, cols 79-96
        mask = (alpha > 0) & (rows >= 120) & (rows <= 160) & (cols >= 76) & (lum >= 150)
        strength = 0.9
    warm = np.array([255.0, 250.0, 215.0])
    boosted = np.clip(rgb + (warm - rgb) * strength * (0.5 + 0.5 * (lum[:, :, None] / 255.0)), 0, 255)
    out = np.where(mask[:, :, None], boosted, rgb)
    res = np.dstack([out, alpha]).astype(np.uint8)
    return Image.fromarray(res, "RGBA")


LANTERN_RED_MIN_R = 80       # note 104: panel limits of lit_lantern: hue, not brightness (the panel's shaded part is dark red too)
LANTERN_RED_MIN_RG = 55
LANTERN_RED_MAX_GR = 0.37    # panel g / r = 0.25-0.36; the brown post 0.7-0.85; blends of the two 0.40-0.6 (closer to the post: unlit)
LANTERN_WHITE_MIN_LUM = 100     # white panel: neutral grey (spread <= LANTERN_WHITE_MAX_SPREAD); the post / blends with it are brown (spread >= 10)
LANTERN_WHITE_MAX_SPREAD = 8


LANTERN_EDGE_COVER_WHITE = 0.5
LANTERN_EDGE_COVER = 0.75    # note 106: a panel pixel on the panel / frame border must be at least this much panel (see lantern_masks)


def lantern_masks(rgb, alpha):
    """(red, white) boolean panel masks of an UNLIT lantern tile (rgb float H x W x 3, alpha H x W). Note 104 decided panel membership by
    hue; that still let through the anti-aliased pixels ALONG the panel / frame border whose hue is the panel's (a darker red or grey
    with the frame mixed in: red (102, 36, 29) beside the dark post (47, 40, 25), the bottom diagonals r ~ 90). Note 106 (user: 3 pixels
    on the right of the red lamp stuck into the post): every mask pixel that touches a frame pixel (an opaque non-mask 4-neighbour) is
    given a coverage c = (own - frame) / (panel - frame), own / frame / panel = mean channel of the pixel / its frame neighbours / the
    interior panel pixels within 4 px. c < LANTERN_EDGE_COVER means the pixel is mostly frame: it stays the unlit pixel (not brightened).
    Pixels that are plain panel on the border (c ~ 1, e.g. the panel's own left edge) stay lit."""
    import numpy as np
    lum = rgb.mean(axis=2)
    spread = rgb.max(axis=2) - rgb.min(axis=2)
    op = alpha > 0
    red = (op & (rgb[:, :, 0] >= LANTERN_RED_MIN_R) & (rgb[:, :, 0] - rgb[:, :, 1] >= LANTERN_RED_MIN_RG)
           & (rgb[:, :, 1] <= LANTERN_RED_MAX_GR * rgb[:, :, 0]))
    white = op & (lum >= LANTERN_WHITE_MIN_LUM) & (spread <= LANTERN_WHITE_MAX_SPREAD) & ~red
    mask = red | white
    H, W = mask.shape
    pad_op = np.pad(op, 1)
    pad_mask = np.pad(mask, 1)
    frame_nb = np.zeros((4, H, W), bool)
    nb_lum = np.zeros((4, H, W))
    plum = np.pad(lum, 1)
    for i, (dy, dx) in enumerate(((-1, 0), (1, 0), (0, -1), (0, 1))):
        sl = (slice(1 + dy, 1 + dy + H), slice(1 + dx, 1 + dx + W))
        frame_nb[i] = pad_op[sl] & ~pad_mask[sl]
        nb_lum[i] = plum[sl]
    touch = frame_nb.any(axis=0)
    edge = mask & touch
    interior = mask & ~touch
    demote = np.zeros_like(mask)
    for y, x in zip(*np.nonzero(edge)):
        fl = nb_lum[:, y, x][frame_nb[:, y, x]].mean()
        # panel reference = the 1-2 pixels straight inward from the frame neighbour(s) (the panel shades along its width, so a
        # window mean over-demotes the darker panel edge columns)
        ins = []
        for i, (dy, dx) in enumerate(((-1, 0), (1, 0), (0, -1), (0, 1))):
            if frame_nb[i, y, x]:
                for s in (1, 2):
                    yy, xx = y - dy * s, x - dx * s
                    if 0 <= yy < H and 0 <= xx < W and mask[yy, xx]:
                        ins.append(lum[yy, xx])
        if not ins:
            continue
        pl = float(np.mean(ins))
        if pl - fl < 8:
            continue
        # the grey panel's own edge columns are a real shade (neutral grey, no brown in them): only a clearer blend counts there
        if (lum[y, x] - fl) / (pl - fl) < (LANTERN_EDGE_COVER if red[y, x] else LANTERN_EDGE_COVER_WHITE):
            demote[y, x] = True
    return red & ~demote, white & ~demote


LANTERN_FRAME_RGB = (58, 46, 33)     # note 110: the lantern frame / post brown (rows 200-215 of the white tile: 55-60 / 43-49 / 30-37)
LANTERN_FRAME_SPREAD = 25.0          # its max - min channel
LANTERN_FRINGE_REACH = 2             # px beyond the white panel mask that are tested for grey-panel blends


LANTERN_FRINGE_MIN_C = 0.10          # note 125: smallest panel share (c, see recolour_lantern) that is still recoloured (was 0.25)
LANTERN_FRINGE_MIN_G = 75.0          # note 125: a darker blend (mean <= 60) counts when its implied grey panel share is at least this bright


def fringe_blend(rgb):
    """(c, G) of a pixel taken as a blend (1 - c) F + c G of the frame colour F and a neutral grey G: c = 1 - spread / frame spread, G = the
    mean channel of the grey share. Post shading (G ~ 25-40) and pure frame (c ~ 0) give small c or small G."""
    import numpy as np
    spread = rgb.max(axis=2) - rgb.min(axis=2)
    c = np.clip(1.0 - spread / LANTERN_FRAME_SPREAD, 0, 1)
    F = np.array(LANTERN_FRAME_RGB, float)[None, None, :]
    G = (rgb - (1 - c[:, :, None]) * F) / np.maximum(c[:, :, None], 1e-3)
    return c, np.clip(G.mean(axis=2), 0, 255)


def fringe_ok(rgb):
    """Pixels that could be a grey / frame blend: not darker than the frame (mean > 60; a blend is never below it). Note 125 (user: the
    lit Blue Lantern still shows odd pixels near the bottom): the panel's right border column next to the post is a blend with mean
    56-66, and the old `mean > 60` alone converted its upper rows and left the lower ones light grey beside the saturated panel. A darker
    pixel now also counts when it is clearly a blend of a bright grey (c >= LANTERN_FRINGE_MIN_C, G >= LANTERN_FRINGE_MIN_G)."""
    c, G = fringe_blend(rgb)
    return (rgb.mean(axis=2) > 60) | ((c >= LANTERN_FRINGE_MIN_C) & (G >= LANTERN_FRINGE_MIN_G))


def recolour_lantern(im, rgb_light):
    """Colour variant of the White Lantern (note 106): (unlit, lit) tiles with the paper panels of `im` (the unlit WHITE tile) recoloured to
    `rgb_light` (the neon colour, 0-255). The panel set is exactly the white lantern's lit mask (lantern_masks), so the frame, the post and the
    blends along them stay the original pixels. Unlit panel = the colour at the grey panel's own brightness (max channel = the grey's mean
    channel, like the dark red of the Red Lantern); lit panel = pulled toward the colour glow (the colour lightened 15 % toward white) with
    the White Lantern's strength 0.65 + 0.3 lum / 255."""
    import numpy as np
    from PIL import Image
    a = np.array(im.convert("RGBA")).astype(float)
    rgb, alpha = a[:, :, :3], a[:, :, 3]
    lum = rgb.mean(axis=2)
    red, white = lantern_masks(rgb, alpha)
    panel = (red | white)[:, :, None]
    tint = np.array(rgb_light, float) / max(rgb_light)
    unlit_panel = np.clip(tint[None, None, :] * lum[:, :, None], 0, 255)
    glow = np.array(rgb_light, float) * 0.85 + 255.0 * 0.15
    lit_panel = np.clip(unlit_panel + (glow - unlit_panel) * (0.65 + 0.3 * lum[:, :, None] / 255.0), 0, 255)
    unlit = np.where(panel, unlit_panel, rgb)
    lit = np.where(panel, lit_panel, rgb)
    # Note 110 (user: "invisible pixels around the coloured part" on blue / purple / magenta / pink): the anti-aliased pixels just outside
    # the mask (grey panel mixed with the brown frame, spread 9-20, lum 70-170) were left GREY, a light fringe against a dark saturated
    # panel. Each such pixel is a blend  orig = (1 - c) F + c G  of the frame colour F and a neutral grey G, so its spread is (1 - c) * spread(F)
    # and c = 1 - spread / LANTERN_FRAME_SPREAD. The panel share is recoloured: new = (1 - c) F + c * recoloured(G). Pixels with c < 0.25 stay.
    H, W = alpha.shape
    near = (red | white) & (alpha > 0)
    for _ in range(LANTERN_FRINGE_REACH):
        p = np.pad(near, 1)
        grown = np.zeros_like(near)
        for dy in (0, 1, 2):
            for dx in (0, 1, 2):
                grown |= p[dy:dy + H, dx:dx + W]
        near = near | (grown & (alpha > 0) & ~(red | white) & fringe_ok(rgb))
    fringe = near & ~(red | white)
    if fringe.any():
        spread = rgb.max(axis=2) - rgb.min(axis=2)
        c = np.clip(1.0 - spread / LANTERN_FRAME_SPREAD, 0, 1)[:, :, None]
        F = np.array(LANTERN_FRAME_RGB, float)[None, None, :]
        G = (rgb - (1 - c) * F) / np.maximum(c, 1e-3)
        g = np.clip(G.mean(axis=2, keepdims=True), 0, 255)
        u_g = np.clip(tint[None, None, :] * g, 0, 255)
        l_g = np.clip(u_g + (glow - u_g) * (0.65 + 0.3 * g / 255.0), 0, 255)
        sel = (fringe & (c[:, :, 0] >= LANTERN_FRINGE_MIN_C))[:, :, None]      # note 125: was 0.25 (left a light grey strip beside the post)
        unlit = np.where(sel, (1 - c) * F + c * u_g, unlit)
        lit = np.where(sel, (1 - c) * F + c * l_g, lit)
    return (Image.fromarray(np.dstack([unlit, alpha]).astype(np.uint8), "RGBA"),
            Image.fromarray(np.dstack([lit, alpha]).astype(np.uint8), "RGBA"))


def lit_lantern(im):
    """Lit twin of a Dylan lantern (note 101): the paper panels brightened, the dark wood frame / shadow unchanged. White lantern: the
    grey-white panel (light, nearly colourless) goes to warm bright white; red lantern: the red panel (r high, r - g > 50) goes to a
    glowing red-orange. Same silhouette, so the unlit tile's depth cell serves both."""
    import numpy as np
    from PIL import Image
    a = np.array(im.convert("RGBA")).astype(float)
    rgb, alpha = a[:, :, :3], a[:, :, 3]
    lum = rgb.mean(axis=2)
    spread = rgb.max(axis=2) - rgb.min(axis=2)
    # Note 104 (user: a strip of the dark centre post, on its left edge, lit up half bright): the panel is decided from the UNLIT art
    # and only its core counts. The post / frame colour is dark (max channel < 110); the anti-aliased pixels where a panel meets the
    # post are blends of both (red 0x76312b = 118 / 49 / 43, white 0x777271 = lum 116), and the old limits (red r > 110, white lum >= 110)
    # let those blends through. Panel core: red r >= LANTERN_RED_MIN_R and r - g >= LANTERN_RED_MIN_RG (the panels are r 134-165, g ~ 48);
    # white: lum >= LANTERN_WHITE_MIN_LUM and a neutral grey (spread <= 8; the panel is lum 112-210). Everything below stays exactly the unlit pixel.
    red, white = lantern_masks(rgb, alpha)
    out = rgb.copy()
    glow_w = np.array([255.0, 246.0, 215.0])
    out = np.where(white[:, :, None], np.clip(rgb + (glow_w - rgb) * (0.65 + 0.3 * lum[:, :, None] / 255.0), 0, 255), out)
    glow_r = np.array([255.0, 85.0, 60.0])
    out = np.where(red[:, :, None], np.clip(rgb + (glow_r - rgb) * 0.7 + 25, 0, 255), out)
    return Image.fromarray(np.dstack([out, alpha]).astype(np.uint8), "RGBA")


_PACK_TS = []


def pack_props(key):
    """{name: value} of the source tile's properties in the Community pack's dylanstiles.tiles (str -> str)."""
    if not _PACK_TS:
        tiles = os.path.join(os.path.dirname(os.path.dirname(k._GUN_PACK)), "dylanstiles.tiles")
        _PACK_TS.append(k._parse(open(tiles, "rb").read())[1])
    sheet, src = key
    return {a.decode(): b.decode() for a, b in _PACK_TS[0][sheet.encode()][6][src % D.MIRROR]}


# pack properties carried over to a garden copy as they are
_GARDEN_KEEP = ("BlocksPlacement", "CanScrap", "IsMoveAble", "PickUpWeight", "solidtrans", "IsLow", "Material",
                "Material2", "Material3", "ForceSingleItem")


def _garden_props(key, meta):
    """Garden copies (note 95): the pack tile's properties + what the KBW piece needs (facing, grid, wall / fence /
    table-top flags). No raw Dylan sprite name appears: GroupName is the piece name, never the pack's colour label."""
    pk = pack_props(key)
    face, kind = meta["face"], meta["kind"]
    p = {b"CustomName": meta["name"].encode()}
    for n in _GARDEN_KEEP:
        if n in pk:
            p[n.encode()] = pk[n].encode()
    if "Facing" in pk:                      # facing of the copy = opposite of its KBW face (the pack's Facing, unmirrored)
        p[b"Facing"] = D.OPP[face].encode()
    if b"solidtrans" in p and meta["slug"] in D.WALK_SLUGS:      # note 99: no collision (user)
        assert not meta["solid"]
        del p[b"solidtrans"]
    solid = b"solidtrans" in p
    assert solid == bool(meta["solid"]), (key, "solidtrans in the pack tile != piece solid flag")
    if kind == "wall":                      # wall-hung: no BlocksPlacement (a wall object must not be solid)
        p.pop(b"BlocksPlacement", None)
        p.update({b"MoveType": b"WallObject", ("attached" + face).encode(): b"", b"IsMoveAble": b""})
        if pk.get("IsHigh") is not None or meta["high"]:
            p[b"IsHigh"] = b""
    elif kind == "edging":                  # note 99 (user): planter-box edging, a plain walk-through decoration. The first
        # build made these tiles real wall tiles (wall / WallN / HoppableN) and Knox replaced the wall on the edge.
        # No wall flags, no BlocksPlacement (an N and a W edging may share a corner square)
        p.pop(b"BlocksPlacement", None)
        p[b"Facing"] = D.OPP[face].encode()
        p[b"IsMoveAble"] = b""
    elif kind == "fence":                   # note 102 (user): a real low fence again, but NOT a wall tile. Only the hoppable edge flag of
        # its own edge (HoppableN / HoppableW): no wall / WallN / WallW (Knox would take it for a wall and replace the wall on the
        # edge), no BlocksPlacement (an N and a W fence share a corner square), not IsMoveAble / MoveType (not a pick-up piece)
        for n in (b"BlocksPlacement", b"IsMoveAble", b"MoveType", b"PickUpWeight", b"wall", b"WallN", b"WallW",
                  b"HoppableN", b"HoppableW"):
            p.pop(n, None)
        p[b"Facing"] = D.OPP[face].encode()
        p[b"HoppableN" if face == "N" else b"HoppableW"] = b""
    elif kind == "tt":
        # note 103: IsMoveAble too (vanilla canPlaceMoveableInternal refuses a table-top tile without it, so Knox would refuse every
        # table), no IsLow (a table-top item is not a low floor object); BlocksPlacement + IsTableTop make a second piece on the square
        # fail vanilla's "not square:has(IsTableTop)" test, so the pots can no longer be stacked endlessly
        p.pop(b"IsLow", None)
        p.update({b"IsTableTop": b"", b"IsSurfaceOffset": b"", b"Surface": b"34", b"BlocksPlacement": b"", b"IsMoveAble": b""})
    if meta["grid"]:
        p[b"SpriteGridPos"] = ("%d,%d" % meta["grid"]).encode()
        p[b"GroupName"] = meta["name"].encode()
    return sorted(p.items())


GARDEN_HALO_CLEARED = {}     # copy key -> faint pixels cleared (for the report / tests)
GARDEN_SHIFT = {}            # copy key -> (dx, dy) the art was moved by (its depth cell moves with it)


def _garden_polish(key, art, meta):
    """Note 103: the note 101 clean-up of the Dylan copies on the garden copies. (1) clear the faint halo ring (alpha < 64 on a single
    table-top copy, < 41 on every other: kbw_tilepatch._dylan_clear_halo, the helper _dylan_polish uses); (2) pieces that were floor art
    and are table-top pieces now: raise the art like vanilla's table-top art (kbw_tilepatch._dylan_recentre for centred pieces, a plain
    2 x Surface px lift for the corner-standing stacked pots). Depth: see write_store_assets (shifted with the art, masked to it)."""
    art, n = k._dylan_clear_halo(art, meta["kind"] == "tt" and not meta["grid"])
    if n:
        GARDEN_HALO_CLEARED[key] = n
    if meta["slug"] in D.TT_RECENTRE:
        art, GARDEN_SHIFT[key] = k._dylan_recentre(art)
    elif meta["slug"] in D.TT_RAISE:
        GARDEN_SHIFT[key] = (0, -68)
        art = k._shift(art, 0, -68)
    return _store_snap(key, art, meta)


def _store_snap(key, art, meta):
    """Note 104: hard edge (k._depth_rim_snap: rim pixels < RIM_ALPHA cleared, the rest opaque) so that no semi-transparent pixel writes depth.
    Not on wall-hung pieces: their depth is the wall plane, which is meant to cover the wall behind them (and neon art keeps its glow)."""
    if meta["kind"] in ("wall", "neon"):
        return art
    art, nc, ns = k._depth_rim_snap(art)
    STORE_RIM_SNAP[D.copy_name(key)] = (nc, ns)
    return art


def _store_polish(key, art, meta):
    """Note 104: the garden clean-up (halo + hard edge) on the other store copies that have art of their own: lamps, spotlights, lanterns,
    shelves, boxes (the 314 faint pixels of the lanterns, the rims of the Bookies / gun shelves). Their lit twins are built from this art."""
    bt_sign = meta["kind"] == "wall" and meta["slug"].startswith("bt.")
    if meta["kind"] in ("wall", "neon") and not bt_sign:
        return art
    art, n = k._dylan_clear_halo(art, meta["kind"] == "tt" and not meta["grid"])
    if n:
        GARDEN_HALO_CLEARED[key] = n
    if bt_sign:
        # Block Trasher wall signs (user, in game 2026-12-14: "invisible pixels" at the sign's ends): the faint anti-aliased rim
        # wrote depth at full strength and punched a see-through line into the wall. Hard edge like the other copies (note 104).
        art, nc, ns = k._depth_rim_snap(art)
        STORE_RIM_SNAP[D.copy_name(key)] = (nc, ns)
        return art
    return _store_snap(key, art, meta)


def tile_props(key):
    """Tile properties of one copy (bytes pairs, sorted). Overlay tiles carry none, as in the pack."""
    meta = D.META.get(key)
    if meta is None:
        return []
    face, kind = meta["face"], meta["kind"]
    if meta.get("src"):
        return _garden_props(key, meta)
    p = {b"CustomName": meta["name"].encode(), b"Facing": D.OPP[face].encode()}
    if kind == "neon":
        r, g, b = D.NEON_RGB
        p.update({b"MoveType": b"WallObject", ("attached" + face).encode(): b"", b"IsMoveAble": b"", b"IsHigh": b"",
                  b"PickUpWeight": b"50", b"lightswitch": b"", b"lightR": str(r).encode(), b"lightG": str(g).encode(),
                  b"lightB": str(b).encode(), b"LightRadius": str(D.NEON_RADIUS).encode(),
                  b"HasLightOnSprite": b""})
    elif kind in ("lamp", "spot"):
        # note 99: vanilla Lamp (lighting_indoor_01_8, table-top) / Floor Lamp (_56) flags: lightswitch + colour + radius +
        # HasLightOnSprite (lit art KBWCommunityStore_on_<i>); walk-through like vanilla's lamps (no solidtrans)
        r, g, b = D.LAMP_RGB if kind == "lamp" else D.SPOT_RGB
        rad = D.LAMP_RADIUS if kind == "lamp" else D.SPOT_RADIUS
        p.update({b"BlocksPlacement": b"", b"IsMoveAble": b"", b"lightswitch": b"", b"HasLightOnSprite": b"",
                  b"lightR": str(r).encode(), b"lightG": str(g).encode(), b"lightB": str(b).encode(),
                  b"LightRadius": str(rad).encode(), b"Material": b"Electric",
                  b"PickUpWeight": b"20" if kind == "lamp" else b"100"})
        if kind == "lamp":
            p.update({b"IsTableTop": b"", b"IsSurfaceOffset": b"", b"Surface": str(meta["surface"] or 34).encode()})
    elif kind == "lantern":
        # note 101: a floor lantern, switched like the Studio Spotlight (lightswitch + colour + radius + HasLightOnSprite, lit art
        # KBWCommunityStore_on_<i>), walk-through; colour = the lit panel colour (white / red)
        _lc = D.lantern_colour(key)
        r, g, b = D.LANTERN_LIGHT.get(_lc, D.LANTERN_RGB[_lc])     # note 117: emitted light (art keeps LANTERN_RGB)
        p.update({b"BlocksPlacement": b"", b"IsMoveAble": b"", b"IsLow": b"", b"lightswitch": b"", b"HasLightOnSprite": b"",
                  b"lightR": str(r).encode(), b"lightG": str(g).encode(), b"lightB": str(b).encode(),
                  b"LightRadius": str(D.LANTERN_RADIUS).encode(), b"Material": b"Wood", b"PickUpWeight": b"50"})
        p.pop(b"Facing", None)
    elif kind == "wall":
        p.update({b"MoveType": b"WallObject", ("attached" + face).encode(): b"", b"IsMoveAble": b""})
        if meta["high"]:
            p[b"IsHigh"] = b""
    elif kind == "tt":
        # bug scan 2026-12-12 item 10: + IsMoveAble (Stacked Storage Boxes, KBWCommunityStore_38 / 39). Same reason as
        # note 103 for the garden pots (_garden_props): vanilla canPlaceMoveableInternal refuses a table-top tile without
        # it; every other IsTableTop tile of ours (lamps above, pots, Dylan table-tops) has it.
        p.update({b"BlocksPlacement": b"", b"IsTableTop": b"", b"IsSurfaceOffset": b"", b"IsMoveAble": b"",
                  b"Surface": str(meta["surface"] or 34).encode()})
    elif kind == "cont":
        ctype, cap = meta["cont"]
        p.update({b"BlocksPlacement": b"", b"solidtrans": b"", b"container": ctype.encode(),
                  b"ContainerCapacity": str(cap).encode()})
    else:
        raise RuntimeError("unknown store copy kind %r" % kind)
    if meta["grid"]:
        p[b"SpriteGridPos"] = ("%d,%d" % meta["grid"]).encode()
        p[b"GroupName"] = meta["name"].encode()
    return sorted(p.items())


def write_store_assets(media_dir, common_media_dir):
    """Texture pack + tiledef in <media_dir>; depth maps in <common_media_dir>/depthmaps."""
    from PIL import Image, ImageOps
    names = {"%s_%d" % (D.base_sheet(s), i % D.MIRROR) for s, i in D.COPY_KEYS}
    k._extract_from_pack(k._GUN_PACK, names, CACHE)
    tiles, lit, props, arts = [], [], [], {}
    for j, key in enumerate(D.COPY_KEYS):
        art = _art(key)
        meta = D.META.get(key)
        if meta and meta.get("src"):
            art = _garden_polish(key, art, meta)
        elif meta:
            art = _store_polish(key, art, meta)      # note 104: halo + hard edge on every other store copy with art of its own
        arts[key] = art
        if meta and meta["kind"] == "neon":
            tiles.append((D.copy_name(key), _dim(art, D.NEON_DIM)))      # unlit: dimmed
            lit.append((D.lit_name(key), art))                           # lit: the pack art
        elif meta and meta["kind"] in ("lamp", "spot"):
            tiles.append((D.copy_name(key), art))                        # unlit: the pack art
            lit.append((D.lit_name(key), lit_lamp(art, meta["kind"], key[1] >= D.MIRROR)))   # lit: the shade / light panel brightened
        elif meta and meta["kind"] == "lantern":
            if "#" in key[0]:        # note 106: colour variant of the White Lantern (art = the white tile, panels recoloured)
                u, l_ = recolour_lantern(art, D.LANTERN_RGB[D.lantern_colour(key)])
                arts[key] = u
                tiles.append((D.copy_name(key), u))
                lit.append((D.lit_name(key), l_))
            else:
                tiles.append((D.copy_name(key), art))                    # unlit: the pack art
                lit.append((D.lit_name(key), lit_lantern(art)))          # lit: the panels brightened (note 101)
        else:
            tiles.append((D.copy_name(key), art))
        props.append(tile_props(key))
    # note 166: the LED bar floor lights (led_floor_lights.py) ride in this pack / tiles file as two more tilesets (no mod.info line)
    import led_floor_lights as _lfl
    _led_tiles, _led_sets, _led_depth = _lfl.assets()
    # (note 166d's gap-free theatre strip copies, tileset id 5, withdrawn in note 166f with the theatre strips)
    n = k._write_pack(os.path.join(media_dir, "texturepacks", D.PACK + ".pack"), D.PACK + "0", tiles + lit + _led_tiles)

    cols = 8
    rows = (len(props) + cols - 1) // cols
    props += [[] for _ in range(cols * rows - len(props))]
    t_main = [D.TILESET.encode(), (D.TILESET + ".png").encode(), cols, rows, 1, cols * rows, props]
    # the lit-state tileset: same grid, no properties (the game shows <tileset>_on_<i> for a lit HasLightOnSprite tile)
    t_on = [D.ON_TILESET.encode(), (D.ON_TILESET + ".png").encode(), cols, rows, 2, cols * rows,
            [[] for _ in range(cols * rows)]]
    blob = (b"tdef" + struct.pack("<ii", 1, 2 + len(_led_sets)) + k._ser_tileset(t_main) + k._ser_tileset(t_on)
            + b"".join(k._ser_tileset(t) for t in _led_sets))
    k._parse(blob)
    open(os.path.join(media_dir, D.TILEDEF_NAME + ".tiles"), "wb").write(blob)

    # depth: the pack's own cell for the source tile (flipped with the art). DylansBar01 0 / 1 have one; the shop shelves
    # (DarthGunStore 36-39, whose cells are empty in DEPTH_DarthGunStore) and Bookies_Store (no depth map at all) have
    # none and draw with the engine default, like the other Dylan copies without a cell.
    cw, ch = 128, 256
    depth = Image.new("RGBA", (cols * cw, rows * ch), (0, 0, 0, 0))
    depth_on = Image.new("RGBA", (cols * cw, rows * ch), (0, 0, 0, 0))
    srcs, missing = {}, []
    ovl_keys = {D.copy_name(s): [o for o in ovs if o in arts] for s, ovs in D.OVERLAYS.items() if s in D.COPY_INDEX}
    # vanilla overlay sprites (named by string, e.g. the Block Trasher racks' food_01_* / food_02_*; user, in game 2026-12-14: the
    # rack's food showed only where it overlapped the rack's own art): the shelf's cell must cover their art too
    _van = sorted({o for ovs in D.OVERLAYS.values() for o in ovs if isinstance(o, str)})
    if _van:
        _vc = os.path.join(os.path.dirname(os.path.abspath(__file__)), "_cache_escalator")
        k._extract_from_pack(k._VANILLA_TILES2X_PACK, set(_van), _vc)
        for o in _van:
            arts[o] = Image.open(os.path.join(_vc, o + ".png")).convert("RGBA")
        for s, ovs in D.OVERLAYS.items():
            if s in D.COPY_INDEX:
                ovl_keys[D.copy_name(s)] += [o for o in ovs if isinstance(o, str)]
    for j, key in enumerate(D.COPY_KEYS):
        sheet, src = key
        sheet = D.base_sheet(sheet)      # note 106: lantern colour variants use the White Lantern's depth cell
        if sheet not in srcs:
            pth = k._decor_depth_png(sheet)
            srcs[sheet] = Image.open(pth).convert("RGBA") if os.path.isfile(pth) else None
        dsrc = srcs[sheet]
        cell = None
        meta0 = D.META.get(key)
        if meta0 and (meta0["kind"] == "neon" or meta0["slug"] in D.WALL_PLANE_SLUGS):
            # note 99 (user, in game): the pack's own depth cell put the sign behind the wall. Vanilla's wall plane of the
            # sign's own edge (tile 0 = N, tile 1 = W: checked by composite, _neon_walls.png), NEON_DEPTH_BIAS nearer, as the
            # pegboard gun racks / Simon MD chalkboard (GUNRACK_DEPTH_BIAS). Same cell for the lit twin.
            cell = k._wall_plane_depth(meta0["face"], arts[key], D.NEON_DEPTH_BIAS)
            pos = ((j % cols) * cw, (j // cols) * ch)
            depth.paste(cell, pos)
            if meta0["kind"] == "neon":
                depth_on.paste(cell, pos)
            continue
        if meta0 and meta0["kind"] == "wall" and key in D.SHIFTED and key[0] == "Block_Trasher":
            # raised letters: the pack cell no longer lines up with the art; the wall plane of their edge (as the neon sign)
            cell = k._mask_depth(k._wall_plane_depth(meta0["face"], arts[key], D.NEON_DEPTH_BIAS), arts[key])
            depth.paste(cell, ((j % cols) * cw, (j // cols) * ch))
            continue
        if meta0 and meta0["slug"] == "garden.wooden_divider":
            # note 105 (user: the divider drew over players): vanilla's depth cell for a hoppable low fence / railing of this edge
            cell = k._hoppable_edge_depth(meta0["face"], arts[key])
            depth.paste(cell, ((j % cols) * cw, (j // cols) * ch))
            continue
        if dsrc is not None:
            dcols = dsrc.size[0] // cw
            si = src % D.MIRROR
            sx, sy = (si % dcols) * cw, (si // dcols) * ch
            if sy + ch <= dsrc.size[1]:
                cell = dsrc.crop((sx, sy, sx + cw, sy + ch))
        meta = D.META.get(key)
        if cell is None or not cell.getbbox():
            missing.append(D.copy_name(key))
            if not meta:
                continue                 # fill overlay tile: drawn with its shelf's cell
            # note 104: no pack cell: the engine would draw the copy with the whole-tile slab (every transparent pixel of the tile
            # writes depth). Own cell: the wall plane for a wall-hung piece, else the slab's own values under the art only.
            if meta["kind"] == "wall":
                cell = k._wall_plane_depth(meta["face"], arts[key], D.NEON_DEPTH_BIAS)
                DEPTH_DERIVED[D.copy_name(key)] = "wall plane"
            else:
                cell = k._default_depth_cell(arts[key])
                DEPTH_DERIVED[D.copy_name(key)] = "default slab masked"
        else:
            if src >= D.MIRROR:
                cell = ImageOps.mirror(cell)
            if meta and meta.get("src") and key in GARDEN_SHIFT:
                # note 103 (as note 101's Dylan copies): the depth moves with the art
                cell = k._shift(cell, *GARDEN_SHIFT[key])
        # note 103 / 104: depth only exists where the cleaned art is (a table-top piece is never farther than the floor it is drawn
        # over, k._dylan_floor_cap); every art pixel has depth
        # the fill overlays of a shelf are drawn with its cell: the cell covers the union of their art too (note 104)
        cover = k._art_union(arts[key], [arts[o] for o in ovl_keys.get(D.copy_name(key), [])])
        cell = k._mask_depth(cell, cover)
        try:
            cell = k._fill_depth_holes(cell, cover)
        except RuntimeError:             # the pack cell does not overlap the art at all (garden tiles, note 95)
            missing.append(D.copy_name(key))
            cell = k._default_depth_cell(arts[key])
            DEPTH_DERIVED[D.copy_name(key)] = "default slab masked (pack cell off the art)"
        cell = k._depth_no_zero(cell, cover)
        if meta and meta["kind"] == "tt":
            # note 105: not farther than the table top it stands on (the pots clipped into tables) and not behind the floor
            cell = k._dylan_table_cap(cell, meta["surface"] or 34)
        pos = ((j % cols) * cw, (j // cols) * ch)
        depth.paste(cell, pos)
        if meta and meta["kind"] in ("neon", "lamp", "spot", "lantern"):
            depth_on.paste(cell, pos)
    DEPTH_NODEPTH[:] = missing
    os.makedirs(os.path.join(common_media_dir, "depthmaps"), exist_ok=True)
    depth.save(os.path.join(common_media_dir, "depthmaps", "DEPTH_%s.png" % D.TILESET))
    depth_on.save(os.path.join(common_media_dir, "depthmaps", "DEPTH_%s.png" % D.ON_TILESET))
    for _fn, _im in _led_depth.items():
        _im.save(os.path.join(common_media_dir, "depthmaps", _fn))
    # the depth-map loader only runs for mods that ship a tileGeometry.txt; never replace one
    tg = os.path.join(common_media_dir, "tileGeometry.txt")
    if not os.path.isfile(tg):
        open(tg, "w", encoding="utf-8").write("tileGeometry\n{\n    VERSION = 2,\n}\n")
    return n


def write_overlay_lua(dest_path):
    """Fill overlays for our store shelves: the same vanilla ContainerOverlays registration the pack uses for its own
    Bookies_Store / DarthGunStore tiles (WorldFiller_dylan.lua), on our copies."""
    rows = "\n".join('overlayMap["%s"] = {{ name = "other", tiles = {%s} }}' % (
        shelf, ", ".join('"%s"' % o for o in ovs)) for shelf, ovs in sorted(D.overlay_map().items()))
    lua = ("-- AUTO-GENERATED by pz_craft_loops/store_assets.py -- do not edit by hand.\n"
           "-- Fill overlays for our store shelves (Bookies_Store, DarthGunStore 38 / 39 and the generated mirror).\n"
           "local overlayMap = {}\noverlayMap.VERSION = 1\n%s\n"
           "if not TILEZED and getContainerOverlays then\n"
           "    getContainerOverlays():addOverlays(overlayMap)\nend\n" % rows)
    for bad in ("next(", "goto ", "<<", ">>"):
        assert bad not in lua, bad
    os.makedirs(os.path.dirname(dest_path), exist_ok=True)
    open(dest_path, "w", encoding="utf-8", newline="\n").write(lua)
    return dest_path

