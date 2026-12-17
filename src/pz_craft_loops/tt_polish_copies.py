# -*- coding: utf-8 -*-
"""TikiTown pieces on cleaned-up copies (user, in game 2026-12-14), tileset KBWTikiTownPolish in the wall-overlay tiles file
(kbwtikitown_walloverlays.tiles, tiledef 8179: no new mod.info line), with its OWN depth map DEPTH_KBWTikiTownPolish.png.

Reports and causes (_tt_round_scan.py):
  * Red / Yellow / Green Beach Chair (file 59, 2 tiles, 4 facings): clipping. Drazion's pack gives most of these tiles NO depth
    (only 24 / 27 / 29 / 30 / 32 / 35 / 37 / 38 are assigned), so the engine draws them with the whole-tile slab.
  * Fancy Dark Outdoor Bench (file 59, 2 tiles): invisible pixels, worst on the two rear-facing ones. No depth either, and 2,500-3,200
    partly transparent px per tile: every one wrote depth and hid what is behind it. (The gaps between the slats are art.)
  * Concrete Platform Steps (2 Wide) (file 58, floor overlay pieces): clipping in the N orientation. No depth.
  * Fish Tank (file 57, table-top): invisible pixels and clipping on a table: pack depth fitted for the floor (the table drew over the
    tank) and a faint halo.
Fix, per piece face (dirkies_fm_copies._piece_copies, the bed re-cut, note 148): the tiles composited as the ghost draws them, holes
on the joins closed, every pixel given to one tile (+ 1 px bleed), depth = one box over the footprint (height fitted to the art)
capped 2 steps in front of the floor. Halo (alpha < 41) cleared and the rim made hard (k._depth_rim_snap) on everything but the
fish tank's glass. Fish tank (single tiles): the pack's own cell, capped at the table top it stands on (k._dylan_table_cap, its
Surface 18 / 20) and at the floor. Props = the pack tile's. Copies in COPY order (append only). Map-placed pack tiles untouched.
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np                     # noqa: E402
from PIL import Image                  # noqa: E402
import kbw_tilepatch as k              # noqa: E402

TILESET = "KBWTikiTownPolish"
TT = r"c:\Users\josep\Kiro\zomboid\tikitown"
SEAT, RAISED, P5 = "furniture_seating_outdoor_tterika_01", "tt_flooring_raised_02_ddd_add", "tikitown-props-05"
# (definition file, buildable id suffix, kind) -- the pieces whose faces move to our copies; APPEND ONLY
PIECES = [("59_tikitown_tterika_batch.json", ".tterika.seat_beach_chair_red", "box"),
          ("59_tikitown_tterika_batch.json", ".tterika.seat_beach_chair_yellow", "box"),
          ("59_tikitown_tterika_batch.json", ".tterika.seat_beach_chair_green", "box"),
          ("59_tikitown_tterika_batch.json", ".tterika.seat_bench_fancy_dark", "box"),
          ("58_tikitown_bins_raised_floors.json", ".tt_raised_steps_concrete_2w", "box"),
          ("57_tikitown_decor_batch.json", ".props05_fish_tank", "tabletop")]
CACHE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "_cache_walloverlays")
_MEDIA = None


def _media():
    import tikitown_wall_overlays as two
    return os.path.dirname(os.path.dirname(two._TIKITOWN_PACK))


def _pieces():
    """[(buildable id, kind, {face: [(sprite, x, y)]})] from the generated definitions (pack sprites)."""
    out = []
    for fn, suffix, kind in PIECES:
        doc = json.load(open(os.path.join(TT, fn), encoding="utf-8"))
        b = [b for b in doc["buildables"] if b["id"].endswith(suffix)]
        if len(b) != 1:
            raise RuntimeError("%s: %d buildables end with %s" % (fn, len(b), suffix))
        faces = {}
        back = {"%s_%d" % (TILESET, j): s for j, s in enumerate(COPY_KEYS)}     # definitions may already use the copies
        for f, face in b[0]["stages"][0]["geometry"]["faces"].items():
            faces[f] = [(back.get(s, s), x, y) for y, row in enumerate(face["layers"][0]["rows"]) for x, s in enumerate(row)]
        out.append((b[0]["id"], kind, faces))
    return out


# copy index -> pack sprite, FIXED (append only; frozen from the first build's order)
COPY_KEYS = (["%s_%d" % (SEAT, i) for i in (22, 23, 17, 16, 21, 20, 18, 19, 30, 31, 25, 24, 29, 28, 26, 27,
                                            38, 39, 33, 32, 37, 36, 34, 35, 7, 6, 3, 2, 4, 5, 1, 0)]
             + ["%s_%d" % (RAISED, i) for i in (9, 11, 8, 10)] + ["%s_%d" % (P5, i) for i in (8, 9)])


def copy_name(sprite):
    return "%s_%d" % (TILESET, COPY_KEYS.index(sprite))


def _load_keys():
    """Every sprite of the PIECES' faces must have a fixed copy slot."""
    used = {s for _b, _k, faces in _pieces() for cs in faces.values() for s, _x, _y in cs}
    missing = used - set(COPY_KEYS)
    if missing:
        raise RuntimeError("no copy slot for %s: append them to COPY_KEYS" % sorted(missing))


_ART, _DEP = {}, {}


def _raw(s):
    if s not in _ART:
        import tikitown_wall_overlays as two
        if not os.path.isfile(os.path.join(CACHE, s + ".png")):
            k._extract_from_pack(two._TIKITOWN_PACK, {s}, CACHE)
        _ART[s] = Image.open(os.path.join(CACHE, s + ".png")).convert("RGBA")
    return _ART[s]


def _clean(im, glass=False):
    im, _n = k._dylan_clear_halo(im, False)
    if not glass:
        im, _c, _s = k._depth_rim_snap(im)
    return im


def _pack_cell(s):
    """The pack's depth cell for sprite s (its assignment target on the same sheet, else its own index), H x W x 4 float."""
    import tikitown_wall_overlays as two
    if not _DEP:
        dz = {}
        for line in open(os.path.join(_media(), two.DEPTH_ASSIGNMENTS), encoding="utf-8", errors="replace"):
            m = line.strip().rstrip(",").split("=")
            if len(m) == 2:
                dz[m[0].strip()] = m[1].strip()
        _DEP["assign"] = dz
    sheet, idx = s.rsplit("_", 1)
    tgt = _DEP["assign"].get(s, s)
    tsheet, tidx = tgt.rsplit("_", 1)
    if tsheet != sheet:
        return np.zeros((256, 128, 4))
    if sheet not in _DEP:
        p = os.path.join(_media(), "depthmaps", "DEPTH_%s.png" % sheet)
        _DEP[sheet] = np.asarray(Image.open(p).convert("RGBA")).astype(float) if os.path.isfile(p) else None
    d = _DEP[sheet]
    if d is None:
        return np.zeros((256, 128, 4))
    c = int(tidx)
    cols = d.shape[1] // 128
    if (c // cols + 1) * 256 > d.shape[0]:
        return np.zeros((256, 128, 4))
    return d[(c // cols) * 256:(c // cols) * 256 + 256, (c % cols) * 128:(c % cols) * 128 + 128]


_TILES = []
FISH_SHIFT = {}          # fish tank sprite -> (dx, dy) its art and depth cell were moved by
GLASS_ALPHA = (41, 200)  # partly transparent art = the tank's glass (the frame, gravel and fish are >= 200)
GLASS_BEHIND = 4         # depth steps the glass sits behind the table-top cap at the very least
GLASS_MAX_DEPTH = 255    # the farthest value a depth map holds (note 162: 250 left a triangle at the top of the tank where the surface behind
                         # it is stored saturated at 255, so the glass won over it and the floor showed)


GLASS_BACKDROP = (30, 56, 66)   # note 166: the dark water colour the glass is laid over (an aquarium back wall)
OPAQUE_GLASS = False             # note 166b: back to the note-162 glass (depth 255) for a test after a full restart
FISH_LIGHT_RADIUS = "3"          # note 166: the pack's LightRadius 1 lit only the tank's own square


def _behind_glass_mask(im, surface):
    """Note 166d (user, in game after 166c: "its actually worse, and the triangle is still there. why cant the same fix for the other sides work
    for this?"). The glass over the tank's OWN square works because what it is seen against (its own table) is drawn before it. The glass that
    reaches over a square behind (NW, N or NE) is drawn before THAT square's table / floor; the table then fails the depth test against the
    glass (its far part is stored saturated at 255, so the glass cannot be put behind it, note 162), and the floor drawn first is what the glass
    tints: the green triangle. 166c made part of it opaque (only the NW side, and dark: "worse"). Now the glass pixels over any square behind
    are removed: there the table / floor behind draws itself; the frame, gravel and plants stay. Geometry as _nw_glass_mask."""
    a = np.asarray(im)[:, :, 3]
    glass = (a >= GLASS_ALPHA[0]) & (a < GLASS_ALPHA[1])
    yy, xx = np.mgrid[0:a.shape[0], 0:a.shape[1]]
    ys = yy - 2 * (34 - surface)
    behind = (ys < 156) & (np.abs(xx - 64) / 64.0 + (156 - ys) / 32.0 > 1.0)
    return glass & behind


def _clear_glass(im, mask):
    a = np.array(im.convert("RGBA"))
    a[mask] = 0
    return Image.fromarray(a, "RGBA")


def _nw_glass_mask(im, surface):
    """Note 166c (user, in game, note-162 glass after a full restart: "very close, its just that top corner that extends into the tile NW"): the
    glass pixels drawn over the NW neighbour square. On a table the tank is drawn 2 * (34 - surface) px higher than its copy art and its own
    table-top diamond is centred at (64, 156), half size 64 x 32 (k._dylan_recentre); a pixel left of x 64 above that diamond's upper-left edge
    lies over the NW square, whose table / floor is drawn after the tank there and shows instead of the glass."""
    a = np.asarray(im)[:, :, 3]
    glass = (a >= GLASS_ALPHA[0]) & (a < GLASS_ALPHA[1])
    yy, xx = np.mgrid[0:a.shape[0], 0:a.shape[1]]
    ys = yy - 2 * (34 - surface)
    nw = (xx < 64) & (ys < 156) & ((64 - xx) / 64.0 + (156 - ys) / 32.0 > 1.0)
    return glass & nw


def _opaque_glass(im, mask=None):
    """Note 166 (user, in game, after notes 158 / 162: "the fishtanks still have the triangle see through texture issue"): a part-transparent
    pixel blends with whatever the game drew before it. Behind the top of a tank on a table that is the floor of the square behind the table
    (the green triangle), which no depth value can hide, since it was drawn first. The glass is now composited over GLASS_BACKDROP and made
    opaque, so the tank looks the same on a table, a counter or the floor (nothing shows through its back panes)."""
    a = np.asarray(im).astype(float)
    al = a[:, :, 3]
    glass = (al >= GLASS_ALPHA[0]) & (al < GLASS_ALPHA[1])
    if mask is not None:
        glass = glass & mask
    f = (al / 255.0)[:, :, None]
    mix = a[:, :, :3] * f + np.array(GLASS_BACKDROP, float)[None, None, :] * (1 - f)
    a[:, :, :3] = np.where(glass[:, :, None], mix, a[:, :, :3])
    a[:, :, 3] = np.where(glass, 255, al)
    return Image.fromarray(np.clip(np.rint(a), 0, 255).astype(np.uint8), "RGBA")


def _glass_behind_table(cell, im, surface):
    """User, in game 2026-12-14: "when you look through the fishtank glass, you dont see the table, but the floor below". The glass
    pixels wrote depth in front of the table, so the table under the tank lost the depth test there. Glass pixels get the table-top
    cap of their row (k._dylan_table_cap on a full cell) + GLASS_BEHIND steps, no farther than the floor cap, so the table wins
    behind the glass and the floor still loses. Opaque pixels keep their capped depth (in front of the table)."""
    full = Image.new("RGBA", (128, 256), (255, 255, 255, 255))
    tcap = np.asarray(k._dylan_table_cap(full, surface)).astype(int)[:, 0, 0]
    fcap = np.asarray(k._dylan_floor_cap(full, surface)).astype(int)[:, 0, 0]
    # note 158 (user, in game, still: "the interior glass shows through to the floor, not the table"): table-top cap + 4 only
    # put the glass 2 steps behind a VANILLA table top; a table of another sheet sits farther back and still lost to the glass.
    # The glass first sat as far back as the floor cap allows (50-70 steps behind the table-top cap). Note 162 (user, in game: "close", a
    # green triangle left at the back-top of the glass): the surfaces behind the top of the tank (the table's far part, the next table) are stored at
    # 250-255 in a depth map, so a glass at <= 250 still beat them. Now every glass pixel is at the maximum, behind anything that can stand
    # behind it; the floor under a tank standing on the FLOOR then wins over the glass (the glass tint is not drawn over the floor, its
    # frame, gravel and fish are).
    want = np.full_like(tcap, GLASS_MAX_DEPTH)
    a = np.asarray(im)[:, :, 3]
    glass = (a >= GLASS_ALPHA[0]) & (a < GLASS_ALPHA[1])
    d = np.array(cell.convert("RGBA")).astype(int)
    on = glass & (d[:, :, 3] > 0)
    for ch in range(3):
        d[:, :, ch] = np.where(on, np.maximum(d[:, :, ch], want[:, None]), d[:, :, ch])
    return Image.fromarray(np.clip(d, 0, 255).astype(np.uint8), "RGBA")


def tiles():
    """[(copy name, RGBA image, props, depth cell image)] in copy order (cached)."""
    if _TILES:
        return _TILES[0]
    import dirkies_fm_copies as dfm
    _load_keys()
    _v, ts, _o = k._parse(open(k._TIKITOWN_TILES, "rb").read())
    art, cells = {}, {}
    for _bid, kind, faces in _pieces():
        for f, cs in faces.items():
            if kind == "tabletop":
                for s, _x, _y in cs:
                    # note 166b (user: test the note-162 version with a full restart first): opaque glass OFF; set OPAQUE_GLASS to use it
                    im = _clean(_raw(s), glass=True)
                    if OPAQUE_GLASS:
                        im = _opaque_glass(im)
                    pc = _pack_cell(s)
                    props = {a.decode(): b.decode() for a, b in ts[s.rsplit("_", 1)[0].encode()][6][int(s.rsplit("_", 1)[1])]}
                    surf = int(props.get("Surface", "18"))
                    # user, in game 2026-12-14: "its table placement spot is off the table". The table-top Lua lifts a piece by
                    # (table Surface - own Surface) units = 2 px each, so this Surface 18 / 20 tank rose 32 / 28 px on a Surface-34
                    # table and its art (bottom row 193 / 192) landed 12 / 8 px above the table-top plane. Seat it as vanilla's
                    # table-top items (k._dylan_recentre: footprint centre on the Surface-34 plane) plus that lift; the depth
                    # cell moves with the art.
                    _im, (dx, dy) = k._dylan_recentre(im)
                    dy += 2 * (34 - surf)
                    im = k._shift(im, dx, dy)
                    if not OPAQUE_GLASS:
                        im = _clear_glass(im, _behind_glass_mask(im, surf))  # note 166d: no glass over the squares behind
                    FISH_SHIFT[s] = (dx, dy)
                    cell = k._shift(Image.fromarray(np.clip(pc, 0, 255).astype(np.uint8), "RGBA"), dx, dy)
                    cell = k._mask_depth(cell, im)
                    cell = k._fill_depth_holes(cell, im)
                    cell = k._depth_no_zero(cell, im)
                    cell = k._dylan_table_cap(cell, surf)
                    cell = _glass_behind_table(cell, im, surf)     # no-op with OPAQUE_GLASS (no glass px left)
                    art[s], cells[s] = im, cell
                continue
            idx = {s: n for n, (s, _x, _y) in enumerate(cs)}
            ids = [(idx[s], x, y) for s, x, y in cs]
            rgba = lambda n: np.asarray(_clean(_raw(cs[n][0]))).astype(float)
            pack = lambda n: _pack_cell(cs[n][0])
            pc, _r = dfm._piece_copies(ids, rgba=rgba, pack=pack)
            for n, (a, c) in pc.items():
                art[cs[n][0]] = Image.fromarray(a, "RGBA")
                cells[cs[n][0]] = Image.fromarray(c, "RGBA")
    out = []
    for s in COPY_KEYS:
        sheet, i = s.rsplit("_", 1)
        props = list(ts[sheet.encode()][6][int(i)])
        if sheet == P5:      # the fish tank: light the squares around it (user, in game: "it doesnt light the table tiles around it")
            props = [kv for kv in props if kv[0] != b"LightRadius"] + [(b"LightRadius", FISH_LIGHT_RADIUS.encode())]
        out.append((copy_name(s), art[s], sorted(props), cells[s]))
    _TILES.append(out)
    return out


def write_depth(common_media_dir, cols=8):
    t = tiles()
    rows = (len(t) + cols - 1) // cols
    d = Image.new("RGBA", (cols * 128, rows * 256), (0, 0, 0, 0))
    for j, (_n, _im, _p, cell) in enumerate(t):
        d.paste(cell, ((j % cols) * 128, (j // cols) * 256))
    os.makedirs(os.path.join(common_media_dir, "depthmaps"), exist_ok=True)
    d.save(os.path.join(common_media_dir, "depthmaps", "DEPTH_%s.png" % TILESET))
    return len(t)


def swap_sprites(doc):
    """In place: every pack sprite of the PIECES' faces / icons -> its copy. Returns the count."""
    import re
    _load_keys()
    names = {s: copy_name(s) for s in COPY_KEYS}
    n = 0
    suffixes = tuple(sfx for _fn, sfx, _k in PIECES)
    for j, b in enumerate(doc["buildables"]):
        if not b["id"].endswith(suffixes):
            continue
        s = json.dumps(b)
        s2 = re.sub(r'"([A-Za-z0-9_\-]+_\d+)"', lambda m: '"%s"' % names.get(m.group(1), m.group(1)), s)
        if s2 != s:
            n += 1
            doc["buildables"][j] = json.loads(s2)
    return n


def preview(path):
    """Every PIECES face composited from the copies over the debug green (and the depth as grey below)."""
    t = {n: (im, c) for n, im, _p, c in tiles()}
    panels = []
    for _bid, _kind, faces in _pieces():
        for f, cs in sorted(faces.items()):
            pos = {s: ((x - y) * 64, (x + y) * 32) for s, x, y in cs}
            mx, my = min(v[0] for v in pos.values()), min(v[1] for v in pos.values())
            W, H = max(v[0] for v in pos.values()) - mx + 128, max(v[1] for v in pos.values()) - my + 256
            a = Image.new("RGBA", (W, H * 2), (0, 200, 0, 255))
            for s, x, y in sorted(cs, key=lambda c: c[1] + c[2]):
                im, c = t[copy_name(s)]
                a.alpha_composite(im, (pos[s][0] - mx, pos[s][1] - my))
                a.alpha_composite(c, (pos[s][0] - mx, pos[s][1] - my + H))
            panels.append(a)
    out = Image.new("RGBA", (sum(p.width for p in panels), max(p.height for p in panels)), (40, 40, 40, 255))
    x = 0
    for p in panels:
        out.alpha_composite(p, (x, 0))
        x += p.width
    out.save(path)
    return path


if __name__ == "__main__":
    _load_keys()
    print(len(COPY_KEYS), "copies")
    print(preview(os.path.join(os.path.dirname(os.path.abspath(__file__)), "_tt_polish_preview.png")))
