# -*- coding: utf-8 -*-
"""Generate 59_tikitown_tterika_batch.json (user, 2026-12-14): TikiTown's own Erika sheets ("tterika") nothing built yet.
The BuildingCraft Erika addon has no Erika version of any of these sheets, so pieces come from the tile data and renders.

Coverage first (_sheet_cover.py): WE's Expansion (20_tikitown.json) already builds
  * fixtures_windows_curtains_tterika_02: all 11 colours (open tiles 4-7, ...; the closed tiles 0-3, ... are the same
    curtains' other state) -> nothing left;
  * furniture_tables_low_tterika_01: the Wooden / Fancy coffee and side tables 40-101 (not the TV benches), 124-137.
    Left: TV units 0-7, Light / Black / White / Brown coffee + side tables (8-39), every TV bench, Fancy coffee tables
    104-123 and their side tables 108-125.
New pieces (pack tiles): mirrors (10, W / N wall overlays), outdoor seating (benches, beach chairs, picnic table, plastic
chair), the rest of the low tables, office blinds (curtains_03, WE's curtain model), window frame trims (6 colours, wall
overlays), 4 windows (into a window frame). Multi-tile layouts = the tiles' SpriteGridPos (as WE's coffee tables), checked
in renders (_tiki_batch/tterika_final.png). NOT tested in game.
"""
import copy
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kbw_tilepatch as k   # noqa: E402

OUT = r"c:\Users\josep\Kiro\zomboid\tikitown\59_tikitown_tterika_batch.json"
WE20 = (r"C:\Program Files (x86)\Steam\steamapps\workshop\content\108600\3733324672\mods"
        r"\World Essentials - Knox Buildworks Expansion\42\media\KnoxBuildworks\definitions\20_tikitown.json")
NS = "worldessentials.tikitown.tterika."
MIR, LOW, SEAT = "walls_decoration_mirrors_tterika_01", "furniture_tables_low_tterika_01", "furniture_seating_outdoor_tterika_01"
BLINDS, FRAMES, WIN = "fixtures_windows_curtains_tterika_03", "fixtures_windows_frames_tterika_01", "fixtures_windows_tterika_01"
KNOX_FACE = {"S": "N", "E": "W", "N": "S", "W": "E"}
TAGS = ["tikitown", "drazion", "world-essentials", "tterika"]
# low-table pieces left after WE: (slug, name, tiles, kind)
LOW_PIECES = []
for _c, _base in (("Light", 8), ("Black", 16), ("White", 24), ("Brown", 32)):
    LOW_PIECES += [("%s_coffee" % _c.lower(), "%s Coffee Table" % _c, range(_base, _base + 4), "coffee"),
                   ("%s_side" % _c.lower(), "%s Side Table" % _c, [_base + 4], "side"),
                   ("%s_tv_bench" % _c.lower(), "%s TV Bench" % _c, [_base + 6, _base + 7], "bench")]
for _c, _base in (("Dark Oak Wooden", 46), ("Oak Wooden", 54), ("Brown Oak Wooden", 62), ("Dark Wooden", 70),
                  ("Black Wooden", 78), ("Light Wooden", 86), ("Light Oak Wooden", 94), ("White Wooden", 102)):
    LOW_PIECES.append(("%s_tv_bench" % _c.lower().replace(" ", "_"), "%s TV Bench" % _c, [_base, _base + 1], "bench"))
for _c, _base in (("Fancy Dark", 104), ("Fancy Dark Oak", 112), ("Fancy Black", 120)):
    LOW_PIECES.append(("%s_coffee" % _c.lower().replace(" ", "_"), "%s Coffee Table" % _c, range(_base, _base + 4), "coffee"))
    LOW_PIECES.append(("%s_tv_bench" % _c.lower().replace(" ", "_"), "%s TV Bench" % _c, [_base + 6, _base + 7], "bench"))
TV_UNITS = [("white", "White", 0), ("black", "Black", 2), ("light", "Light", 4), ("dark_brown", "Dark Brown", 6)]
SEATING = [("bench_fancy_dark", "Fancy Dark Outdoor Bench", range(0, 8), "bench"),
           ("bench_blue", "Blue Outdoor Bench", range(8, 12), "bench"),
           ("bench_dark_oak", "Dark Oak Outdoor Bench", range(12, 16), "bench"),
           ("beach_chair_red", "Red Beach Chair", range(16, 24), "beach"),
           ("beach_chair_yellow", "Yellow Beach Chair", range(24, 32), "beach"),
           ("beach_chair_green", "Green Beach Chair", range(32, 40), "beach"),
           ("picnic_table", "Picnic Table", range(40, 48), "picnic"),
           ("plastic_chair_green", "Green Plastic Garden Chair", range(48, 52), "chair")]
MIRRORS = [(0, "Short Wide Mirror"), (4, "Tall Wide Mirror"), (8, "Tall Wooden Framed Mirror"), (12, "Tall Small Mirror"),
           (16, "Slim Mirror"), (20, "Short Victorian Mirror"), (24, "Dark Wooden Framed Mirror"),
           (28, "Tall Dark Wooden Framed Mirror"), (32, "Oak Wooden Framed Mirror"), (36, "Tall Oak Wooden Framed Mirror")]
BLIND_COLOURS = [("white", "White", 4), ("pearl", "Pearl", 12), ("beige", "Beige", 20), ("brown", "Brown", 28)]
FRAME_COLOURS = [("white", "White", 0), ("mahogany", "Mahogany", 2), ("black", "Black", 4), ("light_oak", "Light Oak", 6),
                 ("dark_brown", "Dark Brown", 8), ("brown", "Brown", 10)]
WINDOWS = [("white_half_tiled", "White Half-Tiled Window", 0), ("brown_tiled", "Brown Tiled Window", 8),
           ("brown_slider", "Brown Sliding Window", 16), ("black_slider", "Black Sliding Window", 24)]


def _props():
    _v, ts, _o = k._parse(open(k._TIKITOWN_TILES, "rb").read())
    return {sh: [{a.decode(): b.decode() for a, b in t} for t in ts[sh.encode()][6]]
            for sh in (MIR, LOW, SEAT, BLINDS, FRAMES, WIN)}


def _we():
    bs = json.load(open(WE20, encoding="utf-8"))["buildables"]
    return {b["displayName"]: b for b in bs}


def _s(sheet, i):
    return "%s_%d" % (sheet, i)


def grid_faces(p, sheet, tiles):
    by = {}
    for i in tiles:
        g = tuple(int(x) for x in p[i].get("SpriteGridPos", "0,0").split(","))
        by.setdefault(KNOX_FACE[p[i]["Facing"]], {})[g] = _s(sheet, i)
    out = {}
    for f, cells in by.items():
        w, h = max(x for x, _y in cells) + 1, max(y for _x, y in cells) + 1
        assert len(cells) == w * h, (sheet, f, cells)
        out[f] = {"layers": [{"rows": [[cells[(x, y)] for x in range(w)] for y in range(h)]}]}
    return out


def one_faces(p, sheet, tiles):
    out = {}
    for i in tiles:
        f = KNOX_FACE[p[i]["Facing"]] if "Facing" in p[i] else "N"
        assert f not in out, (sheet, i)
        out[f] = {"layers": [{"rows": [[_s(sheet, i)]]}]}
    return out


def _hammer():
    return {"id": "tool_hammer", "role": "tool", "mode": "keep", "resourceType": "Item", "tags": ["base:hammer"], "amount": 1,
            "flags": ["Prop1", "MayDegradeVeryLight"]}


def _mat(ident, item, amount):
    return {"id": ident, "role": "material", "mode": "consume", "resourceType": "Item", "items": [item], "amount": amount}


def _b(slug, name, cat, sub, faces, placement, req, con, obj, material="Wood", group=None, level=None, extra=None, tags=()):
    st = {"id": "built", "geometry": {"faces": faces}, "requirements": copy.deepcopy(req), "construction": copy.deepcopy(con),
          "object": dict(obj)}
    st.update(extra or {})
    first = (faces.get("N") or faces.get("W") or next(iter(faces.values())))["layers"][0]["rows"][0][0]
    b = {"id": NS + slug, "allowSpriteReuse": True, "translationKey": "IGUI_WETiki_tterika_" + slug, "displayName": name,
         "category": cat, "subcategory": sub, "material": material, "materialTags": [material], "iconSprite": first,
         "placement": placement, "tags": TAGS + list(tags), "stages": [st]}
    if group:
        b["group"] = dict(group, level=level)
    return b


def _grp(slug, name):
    return {"id": NS + slug, "name": name, "translationKey": "IGUI_WETiki_tterika_%s_group" % slug}


def build_document():
    P, we = _props(), _we()
    out = []
    # ---- low tables (WE's coffee / side table recipes and cards)
    coffee, side = we["Black Wooden Coffee Table"], we["Black Wooden Side Table"]
    p = P[LOW]
    bench_g = _grp("tv_benches", "TikiTown TV Benches")
    lv = {"coffee": 100, "side": 100, "bench": 0}
    for slug, name, tiles, kind in LOW_PIECES:
        src = coffee if kind == "coffee" else side
        st = src["stages"][0]
        faces = grid_faces(p, LOW, tiles) if kind == "coffee" else one_faces(p, LOW, tiles)
        lv[kind] += 1
        group = src.get("group") if kind != "bench" else bench_g
        out.append(_b("low_" + slug, name, src["category"], src["subcategory"], faces, {"kind": "object"}, st["requirements"],
                      st["construction"], st["object"], group=group, level=lv[kind], tags=["table"]))
    tv_g = _grp("tv_units", "TikiTown TV Units")
    for lvl, (slug, colour, a) in enumerate(TV_UNITS, 1):
        st = side["stages"][0]
        req = copy.deepcopy(st["requirements"])
        b = _b("low_tv_unit_" + slug, "%s TV Unit" % colour, "Containers", "Shelves", one_faces(p, LOW, [a, a + 1]),
               {"kind": "object"}, req, st["construction"], {"isThumpable": True, "dismantable": True}, group=tv_g, level=lvl,
               extra={"container": {"type": "shelves", "capacity": 20}}, tags=["container", "reinforce"])
        b["tooltipKey"] = "Tooltip_KBW_Shared_StorageFixture"
        out.append(b)
    # ---- outdoor seating
    p = P[SEAT]
    seat_g = _grp("outdoor_seating", "TikiTown Outdoor Seating")
    fabric = {"id": "covering_fabric", "role": "consumable", "mode": "drain", "resourceType": "Item",
              "items": ["Base.FabricRoll_Cotton"], "amount": 1, "uses": 4}
    for lvl, (slug, name, tiles, kind) in enumerate(SEATING, 1):
        planks = {"bench": 4, "beach": 2, "picnic": 8, "chair": 2}[kind]
        inputs = [_hammer(), _mat("lumber", "Base.Plank", planks), _mat("fasteners_nails", "Base.Nails", planks)]
        if kind == "beach":
            inputs.append(fabric)
        if slug == "bench_fancy_dark":
            inputs.append(_mat("metal_bar", "Base.MetalBar", 2))
        con = {"time": 100 + 25 * planks, "timedAction": "BuildWoodenStructureSmall",
               "completionSound": "BuildWoodenStructureLarge", "xp": {"Woodwork": 10 + 5 * planks}, "category": "Carpentry"}
        faces = grid_faces(p, SEAT, tiles) if "SpriteGridPos" in p[tiles[0]] else one_faces(p, SEAT, tiles)
        out.append(_b("seat_" + slug, name, "Furniture and Appliances", "Outdoor Seating", faces, {"kind": "object", "requiresFloor": True},
                      {"inputs": inputs, "skills": {"Woodwork": 2}}, con, {"isThumpable": True, "dismantable": True},
                      group=seat_g, level=lvl, tags=["seating", "outdoor"]))
    # ---- mirrors (wall overlays, W / N walls)
    p = P[MIR]
    mir_g = _grp("mirrors", "TikiTown Mirrors")
    for lvl, (a, name) in enumerate(MIRRORS, 1):
        tiles = [i for i in range(a, a + 4) if p[i]["Facing"] in ("E", "S")]
        req = {"inputs": [_hammer(), _mat("lumber", "Base.Plank", 1), _mat("glass", "Base.GlassPanel", 1),
                          _mat("fasteners_nails", "Base.Nails", 2)], "skills": {"Woodwork": 2}}
        con = {"time": 150, "timedAction": "BuildWallHammer", "completionSound": "BuildWoodenStructureSmall",
               "xp": {"Woodwork": 15}, "category": "Carpentry"}
        out.append(_b("mirror_%d" % a, name, "Decorations and Landscaping", "Mirrors", one_faces(p, MIR, tiles),
                      {"kind": "overlay", "needToBeAgainstWall": True}, req, con,
                      {"blockAllSquare": False, "canPassThrough": True, "canBarricade": False, "isProp": True},
                      material="Glass", group=mir_g, level=lvl, tags=["mirror"]))
    # ---- office blinds (WE's curtain model and recipe)
    p = P[BLINDS]
    cur = we["Small Blue Curtain"]
    cst = cur["stages"][0]
    bl_g = _grp("office_blinds", "TikiTown Office Blinds")
    for lvl, (slug, colour, a) in enumerate(BLIND_COLOURS, 1):
        out.append(_b("blinds_" + slug, "%s Office Blinds" % colour, cur["category"], cur["subcategory"],
                      one_faces(p, BLINDS, range(a, a + 4)), {"kind": "object"}, cst["requirements"], cst["construction"],
                      cst["object"], material=cur.get("material", "Fabric"), group=bl_g, level=lvl, tags=["curtain"]))
    # ---- window frame trims (wall overlays)
    p = P[FRAMES]
    fr_g = _grp("window_frames", "TikiTown Window Frame Trim")
    for lvl, (slug, colour, a) in enumerate(FRAME_COLOURS, 1):
        assert "attachedW" in p[a] and "attachedN" in p[a + 1]
        req = {"inputs": [_hammer(), _mat("lumber", "Base.Plank", 2), _mat("fasteners_nails", "Base.Nails", 2)],
               "skills": {"Woodwork": 2}}
        con = {"time": 80, "timedAction": "BuildWallHammer", "completionSound": "BuildWoodenStructureLarge",
               "xp": {"Woodwork": 10}, "category": "Carpentry"}
        out.append(_b("window_frame_" + slug, "%s Window Frame Trim" % colour, "Wall Trim", "Window Trim",
                      {"W": {"layers": [{"rows": [[_s(FRAMES, a)]]}]}, "N": {"layers": [{"rows": [[_s(FRAMES, a + 1)]]}]}},
                      {"kind": "overlay", "needToBeAgainstWall": True}, req, con,
                      {"isThumpable": False, "canPassThrough": True, "blockAllSquare": False, "dismantable": True},
                      group=fr_g, level=lvl, tags=["trim"]))
    # ---- windows (into a window frame)
    p = P[WIN]
    know = {"recipes": ["KBWKnowledge_FineWoodWorking_DoorsWindows"], "hideUntilLearned": True, "needToBeLearned": True,
            "sources": [{"type": "magazine", "item": "KnoxBuildworks.FineWoodWorking_DoorsWindows"}],
            "skillAlternatives": [{"mode": "all", "skills": {"Woodwork": 6}}]}
    win_g = _grp("windows", "TikiTown Erika Windows")
    for lvl, (slug, name, a) in enumerate(WINDOWS, 1):
        assert "windowW" in p[a] and "windowN" in p[a + 1], slug
        req = {"inputs": [_hammer(), _mat("lumber", "Base.Plank", 2), _mat("fasteners_nails", "Base.Nails", 4),
                          _mat("glass_panels", "Base.GlassPanel", 2)], "skills": {"Woodwork": 4}, "knowledge": copy.deepcopy(know)}
        con = {"time": 50, "timedAction": "BuildWoodenStructureMedium", "completionSound": "BuildWoodenStructureMedium",
               "xp": {"Woodwork": 15}, "category": "Furniture"}
        b = _b("window_" + slug, name, "Windows", "TikiTown Windows",
               {"W": {"layers": [{"rows": [[_s(WIN, a)]]}]}, "N": {"layers": [{"rows": [[_s(WIN, a + 1)]]}]}},
               {"kind": "object", "needWindowFrame": True}, req, con, {"canBarricade": True}, group=win_g, level=lvl)
        b["tooltipKey"] = "Tooltip_KBW_Shared_Window"
        out.append(b)
    return {"schemaVersion": 1, "category": "Furniture and Appliances",
            "source": ("TikiTown tterika sheets: mirrors, low tables (what WE leaves), outdoor seating, office blinds, window "
                       "frame trim, windows. Generated by pz_craft_loops/tterika_batch.py."),
            "buildables": out}


def main():
    doc = build_document()
    import tt_polish_copies as tpc
    tpc.swap_sprites(doc)              # beach chairs / Fancy Dark Outdoor Bench on the cleaned-up copies (note 152)
    ids = [b["id"] for b in doc["buildables"]]
    assert len(ids) == len(set(ids))
    json.dump(doc, open(OUT, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    print("wrote %s (%d buildables)" % (OUT, len(ids)))


if __name__ == "__main__":
    main()
