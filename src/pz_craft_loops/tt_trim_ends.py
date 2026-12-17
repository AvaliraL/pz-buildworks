# -*- coding: utf-8 -*-
"""Trim END pieces on both wall edges (user, in game 2026-12-14: "the crown moulding ends cant be placed, nor can the base trim ends ... it should
be the same system shouldnt it?").

It is the same system (kind overlay + needToBeAgainstWall, an attached sprite on the wall). The difference is the number of faces. Knox pins a
piece's facing to the faces it HAS (KBWBuildingObject normalizedDirection / explicitDirections): the runs have a W tile and an N tile, so the cursor
switches between the W and the N wall edge as the player aims; the ends have ONE tile (Drazion's pack gives one end per sheet), so cursor.north is
always false and they can only go on a W-edge wall, never on an N wall. In addition:
  * White Crown Moulding End (tikitown_trim_01_6) has NO tile properties in the pack (no attached flag): Knox does not even treat it as a wall
    decoration, it would be built as a loose object;
  * the Newburbs Base Trim End (<sheet>_67) is a single E-face tile flagged attachedE (a wall on the NEIGHBOUR square): Knox's wall check looks only at
    the piece's own square.
Every end tile is a thin cap at the north corner of the tile (x 60-66), the right end of the W strip. In every sheet the N run tile is exactly the
mirror of the W run tile (checked, _trim_end_art.py: IoU 1.0, shift 0 on trim01, -2 px on the Newburbs sheets and the crown), so the missing N end
is the mirrored end tile with the same shift.

Fix: our own copies in KBWTikiTownExtras (appended after the wall-art copies), props = the pack tile's with the attach flag set to the edge the
copy hangs on (+ WallOverlay), depth = the wall preset of that flag (the other copies' rule), and every end piece gets a W face and an N face:
  * TikiTown Tan / Gray / Black Base Trim End: W = the pack tile (already attachedW), N = mirrored copy;
  * White Crown Moulding End: W = copy of tile 6 flagged attachedW, N = mirrored copy;
  * Newburbs Base Trim End (10 colours): W = tile 67 re-flagged attachedW, N = mirrored copy shifted -2.
Ids, names and costs unchanged. Map-placed pack tiles untouched.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np                     # noqa: E402
from PIL import Image, ImageOps        # noqa: E402
import kbw_tilepatch as k              # noqa: E402

TILESET = "KBWTikiTownExtras"
BASE = 54                              # after the wall-art copies (34-53); append only
TRIM01 = "tikitown_trim_01"
NB_SHEETS = ("tt_newburbs_trim_01_white", "tt_newburbs_trim_02_red", "tt_newburbs_trim_05_darkgreen", "tt_newburbs_trim_06_darkblue",
             "tt_newburbs_trim_08_black", "tt_newburbs_trim_add_01_brightred", "tt_newburbs_trim_add_01_orange",
             "tikitown_trim_02_yellow", "tikitown_trim_03_orange", "tikitown_trim_04_gray")
TRIM01_END_TILE = {"trim01_tan_stone_end": 3, "trim01_gray_stone_end": 11, "trim01_black_end": 19, "trim01_crown_white_end": 6}
# copy index (BASE + position) -> (pack sprite, edge the copy hangs on, mirror shift dx or None for "not mirrored"): FIXED, append only
COPY_KEYS = (
    (TRIM01 + "_3", "N", 0),         # Tan Stone Base Trim, End
    (TRIM01 + "_11", "N", 0),        # Gray Stone Base Trim, End
    (TRIM01 + "_19", "N", 0),        # Black Base Trim, End
    # White Crown Moulding, End (the pack tile has NO properties, so the pack does not say which wall it is drawn for): the first build used the
    # pack art for W and its mirror for N; user, in game 2026-12-14: "the two orientations are reversed on the crown moulding end piece", so
    # the pack art is now the N face and its mirror (x -> 125 - x, keeps the box x 50-75) the W face.
    (TRIM01 + "_6", "W", -2),
    (TRIM01 + "_6", "N", None),
) + tuple(c for sh in NB_SHEETS for c in ((sh + "_67", "W", None), (sh + "_67", "N", -2)))


def _index(sprite, edge):
    for j, (s, e, _m) in enumerate(COPY_KEYS):
        if s == sprite and e == edge:
            return j
    raise KeyError((sprite, edge))


def copy_name(sprite, edge):
    return "%s_%d" % (TILESET, BASE + _index(sprite, edge))


def source_names():
    return {s for s, _e, _m in COPY_KEYS}


def tiles(tts, cache):
    """[(copy sprite, image, props)] in copy order, for tikitown_wall_overlays.write_overlay_assets."""
    out = []
    for j, (s, edge, mirror_dx) in enumerate(COPY_KEYS):
        sheet, _, i = s.rpartition("_")
        im = Image.open(os.path.join(cache, s + ".png")).convert("RGBA")
        if mirror_dx is not None:
            im = k._shift(ImageOps.mirror(im), mirror_dx, 0)
        assert np.asarray(im)[:, :, 3].any(), s
        props = [kv for kv in tts[sheet.encode()][6][int(i)] if not kv[0].startswith(b"attached")]
        if not any(kv[0] == b"WallOverlay" for kv in props):
            props.append((b"WallOverlay", b""))
        props.append((("attached" + edge).encode(), b""))
        out.append(("%s_%d" % (TILESET, BASE + j), im, sorted(props)))
    return out


def _faces(w_name, n_name):
    return {"W": {"layers": [{"rows": [[w_name]]}]}, "N": {"layers": [{"rows": [[n_name]]}]}}


def patch_trim01(doc):
    """File 57: the four trim01 End pieces get a W and an N face. Returns the number changed."""
    n = 0
    have_w = {(s, e) for s, e, _m in COPY_KEYS}
    for b in doc["buildables"]:
        tile = TRIM01_END_TILE.get(b["id"].rpartition(".")[2])
        if tile is None:
            continue
        src = "%s_%d" % (TRIM01, tile)
        w_name = copy_name(src, "W") if (src, "W") in have_w else src      # the crown end's pack tile has no flags: use our copy
        b["stages"][0]["geometry"]["faces"] = _faces(w_name, copy_name(src, "N"))
        n += 1
    return n


def patch_newburbs(doc):
    """File 35: every Base Trim End gets a W and an N face (was one E face). Returns the number changed."""
    n = 0
    for b in doc["buildables"]:
        if not b["id"].endswith("_base_end"):
            continue
        sheet = b["id"].split(".", 2)[2][:-len("_base_end")]
        src = "%s_67" % sheet
        st = b["stages"][0]
        st["geometry"]["faces"] = _faces(copy_name(src, "W"), copy_name(src, "N"))
        n += 1
    return n
