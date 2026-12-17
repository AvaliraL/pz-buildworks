# -*- coding: utf-8 -*-
"""Generate 86_community_dirkies_walls_windows.json (user, 2026-12-14): Dirkies' walls_interior_house_ddd_01 (all of it)
and fixtures_windows_ddd_02 (Community pack). Nothing built either sheet before. Pack tiles only.

Walls: the standard layout, 2x4 blocks: in each pair of rows the left block (cols 0-3) is one wall type and the right
block (cols 4-7) another; top row = wall W, wall N, corner (WallNW), pillar (WallSE); bottom row = window W, window N,
door frame W, door frame N. 10 wall types. Pieces as the TikiTown walls (file 21): wall, window, door frame, corner, pillar.
Windows (fixtures_windows_ddd_02):
  0 / 1 white storefront glass wall (locked WindowW / N walls, corner 2, pillar 3), 48 / 49 tall grid window wall:
        the TikiTown storefront glass model (file 51: wall that provides the window frame + windowGlass onCreate);
  8 / 9 white and 16 / 17 chrome double-hung windows (window objects, open / broken states by the tiles' offsets):
        into a window frame (Knox VE window model);
  24-31 paneled storefront panes (windowN / windowW, no wall flag, broken 32-39, glass removed 40-47): into a window frame,
        pairs by art: (24, 29) end, (25, 28) middle, (26, 27) and (30, 31) the corner panes. Fit not checked.
NOT tested in game.
"""
import copy
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kbw_tilepatch as k   # noqa: E402

OUT = r"c:\Users\josep\Kiro\zomboid\communitytilepack\deliverables\86_community_dirkies_walls_windows.json"
WS, FS = "walls_interior_house_ddd_01", "fixtures_windows_ddd_02"
NS = "community.dirkies.walls_windows."
# (first tile of the block, slug, name) in sheet order
WALL_TYPES = [(0, "cream_diamond", "Cream Diamond Wallpaper"), (4, "lilac_geometric", "Lilac Geometric Wallpaper"),
              (16, "dark_teal_stone", "Dark Teal Stone Wallpaper"), (20, "teal_geometric", "Teal Geometric Wallpaper"),
              (32, "magenta_scale", "Magenta Scale Wallpaper"), (36, "indigo_brick", "Indigo Brick Wallpaper"),
              (48, "sage_plaster", "Sage Plaster"), (52, "peach_plaster", "Peach Plaster"),
              (64, "orange_lattice", "Orange Lattice Wallpaper"), (68, "green_lattice", "Green Lattice Wallpaper")]
HAMMER = {"id": "tool_hammer", "role": "tool", "mode": "keep", "resourceType": "Item", "tags": ["base:hammer"], "amount": 1,
          "flags": ["Prop1", "MayDegradeVeryLight"]}


def _mat(n, item, amount):
    return {"id": "source_material_%d" % n, "role": "material", "mode": "consume", "resourceType": "Item",
            "items": [item], "amount": amount}


WALL_REQ = {"inputs": [HAMMER, _mat(1, "Base.Plank", 2), _mat(2, "Base.Nails", 4)], "skills": {"Woodwork": 2}}
WALL_CON = {"time": 200, "timedAction": "BuildWallHammer", "completionSound": "BuildWoodenStructureLarge",
            "xp": {"Woodwork": 20}, "category": "Carpentry"}


def _s(sheet, i):
    return "%s_%d" % (sheet, i)


def _faces(sheet, spec):
    return {f: {"layers": [{"rows": [[_s(sheet, i)]]}]} for f, i in spec.items()}


def _b(slug, name, cat, sub, faces, placement, req, con, obj, piece, material="Wood", group=None, level=None,
       extra=None, tags=()):
    st = {"id": "built", "geometry": {"faces": faces}, "requirements": copy.deepcopy(req), "construction": dict(con),
          "object": obj}
    st.update(extra or {})
    first = (faces.get("W") or next(iter(faces.values())))["layers"][0]["rows"][0][0]
    b = {"id": NS + slug, "allowSpriteReuse": True, "translationKey": "IGUI_" + (NS + slug).replace(".", "_"),
         "displayName": name, "category": cat, "subcategory": sub, "material": material, "materialTags": [material],
         "iconSprite": first, "placement": placement, "tags": ["community-tilepack", "dirkies"] + list(tags),
         "pieceClass": piece, "stages": [st]}
    if group:
        b["group"] = dict(group, level=level)
    return b


def walls(p):
    out = []
    wall = {"kind": "wall", "requiresFloor": False}
    for a, slug, name in WALL_TYPES:
        w, n, c, pl = a, a + 1, a + 2, a + 3
        ww, wn, dw, dn = a + 8, a + 9, a + 10, a + 11
        assert "WallW" in p[w] and "WallN" in p[n] and "WallNW" in p[c] and "WallSE" in p[pl], slug
        assert "WindowW" in p[ww] and "WindowN" in p[wn] and "DoorWallW" in p[dw] and "DoorWallN" in p[dn], slug
        g = {"id": NS + slug, "name": name, "translationKey": "IGUI_%s_group" % (NS + slug).replace(".", "_")}
        hp = {"health": 800, "skillBaseHealth": 70}
        cat = ("Walls and Wall Finishes", "Interior Walls")
        out.append(_b(slug + "_wall", "%s Wall" % name, cat[0], cat[1], _faces(WS, {"W": w, "N": n}), dict(wall), WALL_REQ,
                      WALL_CON, {"isThumpable": True, "dismantable": True, "cornerSprite": _s(WS, c),
                                 "pillarSprite": _s(WS, pl)}, "wall", group=g, level=1, extra=hp))
        out.append(_b(slug + "_window", "%s Wall (Window)" % name, cat[0], cat[1], _faces(WS, {"W": ww, "N": wn}),
                      dict(wall, dontNeedFrame=True, providesWindowFrame=True), WALL_REQ, WALL_CON,
                      {"isThumpable": True, "dismantable": True, "pillarSprite": _s(WS, pl)}, "window", group=g, level=2,
                      extra=hp))
        out.append(_b(slug + "_door_frame", "%s Wall (Door Frame)" % name, cat[0], cat[1], _faces(WS, {"W": dw, "N": dn}),
                      dict(wall), WALL_REQ, WALL_CON,
                      {"isThumpable": True, "dismantable": True, "isDoorFrame": True, "canPassThrough": True,
                       "pillarSprite": _s(WS, pl)}, "door", group=g, level=3, extra=hp))
        out.append(_b(slug + "_corner", "%s Wall Corner" % name, cat[0], cat[1], _faces(WS, {"W": c, "N": c}), dict(wall),
                      WALL_REQ, WALL_CON, {"isThumpable": True, "dismantable": True}, "corner", group=g, level=4, extra=hp))
        out.append(_b(slug + "_pillar", "%s Wall Pillar" % name, cat[0], cat[1], _faces(WS, {"W": pl, "N": pl}), dict(wall),
                      WALL_REQ, WALL_CON, {"dismantable": True, "blockAllSquare": False, "canPassThrough": True,
                                           "canBarricade": False, "isCorner": True}, "pillar", group=g, level=5))
    return out


def windows(p):
    out = []
    glass_req = {"inputs": [_mat(1, "Base.SmallSheetMetal", 3), _mat(2, "Base.GlassPanel", 2),
                            {"id": "tool_blowtorch", "role": "consumable", "mode": "drain", "resourceType": "Item",
                             "items": ["Base.BlowTorch"], "amount": 4, "flags": ["DontRecordInput"]}],
                 "skills": {"MetalWelding": 3}}
    glass_con = {"time": 200, "timedAction": "BuildWallMetal", "completionSound": "BuildMetalStructureMedium",
                 "xp": {"MetalWelding": 30}, "category": "Metalworking"}
    gwall = {"kind": "wall", "requiresFloor": False, "dontNeedFrame": True, "providesWindowFrame": True}
    cb = {"callbacks": {"onCreate": "BuildRecipeCode.windowGlass.OnCreate"}}
    g = {"id": NS + "glass_walls", "name": "Dirkies Glass Walls", "translationKey": "IGUI_%sglass_walls_group" % NS.replace(".", "_")}
    assert "WindowW" in p[0] and "WindowN" in p[1] and "WallNW" in p[2] and "WallSE" in p[3]
    assert "WindowW" in p[48] and "WindowN" in p[49]
    out.append(_b("storefront_white", "White Storefront Glass Wall", "Walls and Wall Finishes", "Glass Walls",
                  _faces(FS, {"W": 0, "N": 1}), dict(gwall), glass_req, glass_con,
                  {"isThumpable": True, "dismantable": True, "cornerSprite": _s(FS, 2), "pillarSprite": _s(FS, 3)},
                  "window", material="Metal", group=g, level=1, extra=cb))
    out.append(_b("storefront_white_pillar", "White Storefront Glass Wall Pillar", "Walls and Wall Finishes", "Glass Walls",
                  _faces(FS, {"W": 3, "N": 3}), {"kind": "wall", "requiresFloor": False}, glass_req, glass_con,
                  {"dismantable": True, "blockAllSquare": False, "canPassThrough": True, "canBarricade": False,
                   "isCorner": True}, "pillar", material="Metal", group=g, level=2))
    out.append(_b("tall_grid", "Tall Grid Window Wall", "Walls and Wall Finishes", "Glass Walls",
                  _faces(FS, {"W": 48, "N": 49}), dict(gwall), glass_req, glass_con,
                  {"isThumpable": True, "dismantable": True, "pillarSprite": _s(FS, 3)}, "window", material="Metal",
                  group=g, level=3, extra=cb))
    know = {"recipes": ["KBWKnowledge_FineWoodWorking_DoorsWindows"], "hideUntilLearned": True, "needToBeLearned": True,
            "sources": [{"type": "magazine", "item": "KnoxBuildworks.FineWoodWorking_DoorsWindows"}],
            "skillAlternatives": [{"mode": "all", "skills": {"Woodwork": 6}}]}
    win_req = {"inputs": [HAMMER, _mat(1, "Base.Plank", 2), _mat(2, "Base.Nails", 4), _mat(3, "Base.GlassPanel", 2)],
               "skills": {"Woodwork": 4}, "knowledge": know}
    win_con = {"time": 50, "timedAction": "BuildWoodenStructureMedium", "completionSound": "BuildWoodenStructureMedium",
               "xp": {"Woodwork": 15}, "category": "Furniture"}
    g = {"id": NS + "windows", "name": "Dirkies Windows", "translationKey": "IGUI_%swindows_group" % NS.replace(".", "_")}
    # double-hung windows on our copies (note 148, dirkies_fm_copies.DH_*): the pack draws the north ones with the WEST window
    # depth (its tileDepthTextureAssignments maps 9 / 11 / ... to fixtures_windows_01_0), so they showed wrong on a north wall
    import dirkies_fm_copies as dfm
    pieces = [("double_hung_white", "White Double-Hung Window", 8, 9), ("double_hung_chrome", "Chrome Double-Hung Window", 16, 17)]
    for lvl, (slug, name, w, n) in enumerate(pieces, 1):
        assert "windowW" in p[w] and "windowN" in p[n], (slug, w, n)
        b = _b(slug, name, "Windows", "Dirkies Windows",
               {"W": {"layers": [{"rows": [[dfm.dh_name(w)]]}]}, "N": {"layers": [{"rows": [[dfm.dh_name(n)]]}]}},
               {"kind": "object", "needWindowFrame": True}, win_req, win_con, {"canBarricade": True}, "window", group=g,
               level=lvl)
        b["tooltipKey"] = "Tooltip_KBW_Shared_Window"
        out.append(b)
    # paneled storefront panes (user, in game 2026-12-14): standalone wall-type windows like the storefront glass walls (file 51
    # model: a wall that provides its own window frame, windowGlass onCreate), not panes for a frame. Pairs (W, N) by art:
    # 29 / 24 and 27 / 26 are the two ends of a run ("Corner 1" was the other end), 28 / 25 the middle, 31 / 30 a single
    # standalone pane ("Corner 2"). Same ids as before.
    g = {"id": NS + "glass_walls", "name": "Dirkies Glass Walls", "translationKey": "IGUI_%sglass_walls_group" % NS.replace(".", "_")}
    panes = [("paneled_end", "Paneled Storefront Window (End 1)", 29, 24),
             ("paneled_corner_1", "Paneled Storefront Window (End 2)", 27, 26),
             ("paneled_middle", "Paneled Storefront Window (Middle)", 28, 25),
             ("paneled_corner_2", "Paneled Storefront Window (Single)", 31, 30)]
    for lvl, (slug, name, w, n) in enumerate(panes, 4):
        assert "windowW" in p[w] and "windowN" in p[n], (slug, w, n)
        out.append(_b(slug, name, "Walls and Wall Finishes", "Glass Walls", _faces(FS, {"W": w, "N": n}), dict(gwall),
                      glass_req, glass_con, {"isThumpable": True, "dismantable": True}, "window", material="Metal",
                      group=g, level=lvl, extra=cb))
    return out


def build_document():
    _v, ts, _o = k._parse(open(os.path.join(os.path.dirname(k._COMMUNITY_TILES), "diederikv_tile_def.tiles"), "rb").read())
    pw = [{a.decode() for a, _b in t} for t in ts[WS.encode()][6]]
    pf = [{a.decode() for a, _b in t} for t in ts[FS.encode()][6]]
    return {"schemaVersion": 1, "category": "Walls and Wall Finishes",
            "source": ("Dirkies walls_interior_house_ddd_01 (10 wall types) + fixtures_windows_ddd_02 (Community pack). "
                       "Generated by pz_craft_loops/dirkies_walls_windows.py."),
            "buildables": walls(pw) + windows(pf)}


def main():
    doc = build_document()
    ids = [b["id"] for b in doc["buildables"]]
    assert len(ids) == len(set(ids))
    json.dump(doc, open(OUT, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    print("wrote %s (%d buildables)" % (OUT, len(ids)))


if __name__ == "__main__":
    main()
