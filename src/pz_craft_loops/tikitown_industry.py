# -*- coding: utf-8 -*-
"""Generate 53_tikitown_industry.json (user, 2026-12): Drazion's industry_tterika_01, only the tiles the user
picked. No Building Menu / BuildingCraft addon builds this sheet.

  0-7   wall vents, N / W pairs at four heights: 0/1 high, 2/3 upper, 4/5 middle, 6/7 low
        (WallOverlay + attachedN on the even tiles, attachedW on the odd ones). Walk-through.
        They HEAT (2026-12): electric, switchable, no fuel; see electric_heating.py and
        zomboid/TODO_electric_heating.md. The stage's onCreate callback is KBWElectricHeat.OnCreate.
  8-11  electrical cabinet ("Box", GroupName Electrical), solid, Facing S / E / N / W. Decoration: the
        tile has no container.
  32/33 wall computer (WallOverlay, attachedN / attachedW). Walk-through. Decoration: no game-wide
        "computer" flag exists; Server Economy only accepts vanilla appliances_com_01_72-79 by name.
  40/41 window air conditioner (Facing E attachedW / Facing S attachedN, MoveType WallObject).
        Decoration, built exactly like KBW Vanilla Expanded's Wall Air Conditioner (its recipe and
        object flags are read from VE's definition, so they stay in sync). VE's one is decoration too:
        no callbacks, no Lua.
Our pieces use the pack tiles (no copies): map-placed tiles are unaffected because nothing here adds
behaviour. NOT yet tested in game.
"""
import copy
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kbw_tilepatch as k   # noqa: E402
import electric_heating as eh   # noqa: E402

SHEET = "industry_tterika_01"
OUT = r"c:\Users\josep\Kiro\zomboid\tikitown\53_tikitown_industry.json"
PREFIX = "worldessentials.tikitown.industry_"
VE_APPLIANCES = (r"C:\Program Files (x86)\Steam\steamapps\workshop\content\108600\3772269882\mods"
                 r"\KnoxBuildworks_Vanilla_Expanded\42\media\KnoxBuildworks\definitions\world_pieces\appliances.json")
VE_AC_ID = "kbw.vanillaexpanded.world.appliances.air_conditioner"

SCREWDRIVER = {"id": "tool_screwdriver", "role": "tool", "mode": "keep", "resourceType": "Item",
               "tags": ["base:screwdriver"], "amount": 1, "flags": ["Prop1", "MayDegradeVeryLight"]}
BLOWTORCH = {"id": "tool_blowtorch", "role": "consumable", "mode": "drain", "resourceType": "Item",
             "items": ["Base.BlowTorch"], "amount": 4, "flags": ["DontRecordInput"]}


def _mat(item_id, item, amount):
    return {"id": item_id, "role": "material", "mode": "consume", "resourceType": "Item",
            "items": [item], "amount": amount}


VENT_REQ = {"inputs": [SCREWDRIVER, _mat("sheet_metal", "Base.SmallSheetMetal", 1), _mat("screws", "Base.Screws", 4)],
            "skills": {"MetalWelding": 2}}
VENT_CON = {"time": 100, "timedAction": "BuildWallMetal", "completionSound": "BuildMetalStructureSmall",
            "canWalk": False, "category": "Metalworking", "xp": {"MetalWelding": 5}}
PC_REQ = {"inputs": [SCREWDRIVER, _mat("electronics", "Base.ElectronicsScrap", 4),
                     _mat("electric_wire", "Base.ElectricWire", 2), _mat("sheet_metal", "Base.SmallSheetMetal", 1),
                     _mat("screws", "Base.Screws", 4)],
          "skills": {"Electricity": 3}}
PC_CON = {"time": 150, "timedAction": "BuildWallMetal", "completionSound": "BuildMetalStructureSmall",
          "canWalk": False, "category": "Electrical", "xp": {"Electricity": 10}}
CAB_REQ = {"inputs": [_mat("sheet_metal", "Base.SmallSheetMetal", 3), BLOWTORCH], "skills": {"MetalWelding": 3}}
CAB_CON = {"time": 200, "timedAction": "BuildMetalStructureMedium", "completionSound": "BuildMetalStructureMedium",
           "category": "Metalworking", "xp": {"MetalWelding": 30}}

# walk-through, hung on a wall (the same flags as our wall overlays, file 39)
OBJ_WALL = {"isThumpable": False, "canPassThrough": True, "blockAllSquare": False, "dismantable": True}
OBJ_SOLID = {"isThumpable": True, "dismantable": True}
WALL = {"kind": "object", "needToBeAgainstWall": True, "requiresFloor": False}
FLOOR = {"kind": "object", "requiresFloor": True}

VENTS = [(0, 1, "high", "High"), (2, 3, "upper", "Upper"), (4, 5, "middle", "Middle"), (6, 7, "low", "Low")]
# KBW face -> tile Facing is the opposite side (as in tikitown_lighting._FACE_FACING)
CABINET = {"W": 9, "N": 8, "E": 11, "S": 10}     # Facing E, S, W, N


# Electric heating (electric_heating.py): the vent pieces and their tiles, for the heating Lua
HEAT_PIECE_IDS = [PREFIX + "vent_" + slug for _n, _w, slug, _h in VENTS]
HEAT_SPRITES = [SHEET + "_" + str(i) for n, w, _slug, _h in VENTS for i in (n, w)]
def s(i):
    return "%s_%d" % (SHEET, i)


def _one(sprite):
    return {"layers": [{"rows": [[sprite]]}]}


def _piece(slug, name, cat, sub, faces, obj, req, con, placement, material="Metal", tags=(), group=None,
           level=None, icon=None, tooltip=None, callbacks=None):
    b = {
        "id": PREFIX + slug,
        "allowSpriteReuse": True,
        "translationKey": "IGUI_WETiki_industry_" + slug,
        "displayName": name,
        "category": cat,
        "subcategory": sub,
        "material": material,
        "materialTags": [material],
        "iconSprite": icon or faces[next(iter(faces))]["layers"][-1]["rows"][0][0],
        "placement": dict(placement),
        "tags": ["tikitown", "drazion", "world-essentials", "industry"] + list(tags),
        "stages": [{"id": "built", "geometry": {"faces": faces}, "requirements": copy.deepcopy(req),
                    "construction": copy.deepcopy(con), "object": dict(obj)}],
    }
    if tooltip:
        b["tooltipKey"] = tooltip
    if callbacks:
        b["stages"][0]["callbacks"] = dict(callbacks)
    if group:
        b["group"] = dict(group, level=level)
    return b


def _check(ts):
    """The tiles are what the pieces assume."""
    t = ts[SHEET.encode()][6]
    f = lambda i: {a.decode(): b.decode() for a, b in t[i]}
    for n, w, _slug, _h in VENTS:
        assert "WallOverlay" in f(n) and "attachedN" in f(n), n
        assert "WallOverlay" in f(w) and "attachedW" in f(w), w
    for face, i in CABINET.items():
        p = f(i)
        assert p.get("CustomName") == "Box" and p.get("Facing") == {"W": "E", "N": "S", "E": "W", "S": "N"}[face], (i, p)
        assert "container" not in p, i
    assert "attachedN" in f(32) and "attachedW" in f(33)
    assert f(40).get("CustomName") == "Conditioner" and "attachedW" in f(40)
    assert f(41).get("CustomName") == "Conditioner" and "attachedN" in f(41)


def _ve_ac():
    d = json.load(open(VE_APPLIANCES, encoding="utf-8"))
    for b in d["buildables"]:
        if b["id"] == VE_AC_ID:
            return b
    raise RuntimeError("KBW VE air conditioner not found: " + VE_AC_ID)


def build():
    _v, ts, _o = k._parse(open(k._TIKITOWN_TILES, "rb").read())
    _check(ts)
    out = []
    g = {"id": PREFIX + "vents", "name": "TikiTown Wall Vents", "translationKey": "IGUI_WETiki_industry_vents_group"}
    for lvl, (n, w, slug, height) in enumerate(VENTS, 1):
        out.append(_piece("vent_" + slug, "Wall Vent (%s)" % height, "Furniture and Appliances", "Climate",
                          {"W": _one(s(w)), "N": _one(s(n))}, OBJ_WALL, VENT_REQ, VENT_CON, WALL,
                          tags=("climate", "wall-decoration", "electric-heater"), group=g, level=lvl,
                          callbacks={"onCreate": eh.CALLBACK_ON_CREATE}))
    out.append(_piece("electrical_cabinet", "Electrical Cabinet", "Furniture and Appliances", "Electrical",
                      {f: _one(s(i)) for f, i in CABINET.items()}, OBJ_SOLID, CAB_REQ, CAB_CON, FLOOR,
                      tags=("electrical",), icon=s(8)))
    out.append(_piece("wall_computer", "Wall-Mounted Computer", "Furniture and Appliances", "Electronics",
                      {"W": _one(s(33)), "N": _one(s(32))}, OBJ_WALL, PC_REQ, PC_CON, WALL,
                      material="Electronics", tags=("electronics", "wall-decoration")))
    ve = _ve_ac()
    vst = ve["stages"][0]
    ac = _piece("window_ac", "Window Air Conditioner", "Furniture and Appliances", "Climate",
                {"W": _one(s(40)), "N": _one(s(41))}, vst["object"], vst["requirements"], vst["construction"],
                ve["placement"], material="Electronics", tags=("climate", "electrical"),
                tooltip=ve.get("tooltipKey"))
    ac["materialTags"] = list(ve.get("materialTags", ["Electronics", "Metal"]))
    out.append(ac)
    return out


def main():
    out = build()
    ids = [b["id"] for b in out]
    assert len(ids) == len(set(ids))
    doc = {"schemaVersion": 1, "category": "Furniture and Appliances",
           "source": ("TikiTown industry_tterika_01 (Drazion's Tilepack), tiles 0-11, 32-33, 40-41: wall vents, "
                      "electrical cabinet, wall computer, window air conditioner (VE's setup). Vents heat; the rest is decoration. "
                      "Generated by pz_craft_loops/tikitown_industry.py."),
           "buildables": out}
    json.dump(doc, open(OUT, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    print("wrote %s (%d buildables)" % (OUT, len(out)))


if __name__ == "__main__":
    main()
