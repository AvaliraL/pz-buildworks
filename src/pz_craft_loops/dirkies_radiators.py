# -*- coding: utf-8 -*-
"""Generate 76_community_dirkies_radiators.json (user, 2026-12; zomboid/TODO_electric_heating.md step 4).

Dirkies' cast-iron radiators, Community pack sheet edit_ddd_RUS_decor_house_01 (diederiks_tile_palooza).
The tiles carry only Material / Material2 and pick-up / place tools: no container, no heat, no solid flag.
Two styles, four facings each (read off the art, contact sheet zomboid/electric_heating/radiators_contact.png):

  white      4 W, 5 N, 6 E, 7 S      (clean white paint)
  weathered 13 W, 12 N, 15 E, 14 S   (stained / aged)

The KBW face is the wall edge the radiator stands against (same as the drawer cabinets in
dirkies_decor_house.py). They stand on the floor against a wall (placement needToBeAgainstWall), are thin
(about a third of a square) and are WALK-THROUGH, with the same object flags as the wall vents (file 39 /
tikitown_industry.OBJ_WALL): the pack tiles are not solid, so a radiator never blocks a corridor.

They heat like the TikiTown wall vents (electric_heating.py): the stage's onCreate callback is
KBWElectricHeat.OnCreate, tag "electric-heater". The pack tiles are used as they are (no copies), and
only pieces built from these definitions heat: map-placed radiator tiles do nothing.

Cost: read from Knox VE's Air Conditioner (appliances.json), the nearest metal-and-pipe electric
appliance, scaled down: screwdriver + wrench kept, 2 sheet metal, 2 small sheet metal, 2 thin copper
pipe, 3 electric wire, 2 electronics scrap, 8 screws. Skills Electricity 4 and MetalWelding 2.
NOT tested in game.
"""
import copy
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

SHEET = "edit_ddd_RUS_decor_house_01"
DELIV = r"c:\Users\josep\Kiro\zomboid\communitytilepack\deliverables"
OUT = os.path.join(DELIV, "76_community_dirkies_radiators.json")
PREFIX = "community.dirkies.radiators."
VE_APPLIANCES = (r"C:\Program Files (x86)\Steam\steamapps\workshop\content\108600\3772269882\mods"
                 r"\KnoxBuildworks_Vanilla_Expanded\42\media\KnoxBuildworks\definitions\world_pieces\appliances.json")
VE_AC_ID = "kbw.vanillaexpanded.world.appliances.air_conditioner"

# (slug, name, {face: tile index})
STYLES = [
    ("white", "Cast Iron Radiator (White)", {"W": 4, "N": 5, "E": 6, "S": 7}),
    ("weathered", "Cast Iron Radiator (Weathered)", {"W": 13, "N": 12, "E": 15, "S": 14}),
]
# ingredient -> amount, in VE's order; tools (amount 1, keep) come first
WANT = [("base:screwdriver", 1), ("base:wrench", 1), ("Base.SheetMetal", 2), ("Base.SmallSheetMetal", 2),
        ("KnoxBuildworks.ThinCopperPipe", 2), ("Base.ElectricWire", 3), ("Base.ElectronicsScrap", 2),
        ("Base.Screws", 8)]
SKILLS = {"Electricity": 4, "MetalWelding": 2}
CONSTRUCTION = {"time": 150, "timedAction": "BuildWallMetal", "completionSound": "BuildMetalStructureSmall",
                "canWalk": False, "category": "Electrical", "xp": {"Electricity": 10}}
# walk-through, thin, against a wall (same flags as the wall vents)
OBJ = {"isThumpable": False, "canPassThrough": True, "blockAllSquare": False, "dismantable": True}
PLACEMENT = {"kind": "object", "requiresFloor": True, "needToBeAgainstWall": True}

HEAT_PIECE_IDS = [PREFIX + "radiator_" + slug for slug, _n, _f in STYLES]
HEAT_SPRITES = ["%s_%d" % (SHEET, i) for _s, _n, faces in STYLES for i in faces.values()]


def _inputs():
    d = json.load(open(VE_APPLIANCES, encoding="utf-8"))
    ac = next(b for b in d["buildables"] if b["id"] == VE_AC_ID)
    have = {}
    for inp in ac["stages"][0]["requirements"]["inputs"]:
        for key in (inp.get("items") or []) + (inp.get("tags") or []):
            have[key] = inp
    out = []
    for key, amount in WANT:
        inp = copy.deepcopy(have[key])      # KeyError = VE changed: look at it before shipping
        inp["amount"] = amount
        out.append(inp)
    return out


def _one(sprite):
    return {"layers": [{"rows": [[sprite]]}]}


def build_document():
    inputs = _inputs()
    builds = []
    for slug, name, faces in STYLES:
        bid = PREFIX + "radiator_" + slug
        builds.append({
            "id": bid,
            "allowSpriteReuse": True,
            "translationKey": "IGUI_" + bid.replace(".", "_"),
            "displayName": name,
            "category": "Furniture and Appliances",
            "subcategory": "Climate",
            "material": "Metal",
            "materialTags": ["Metal"],
            "iconSprite": "%s_%d" % (SHEET, faces["W"]),
            "placement": dict(PLACEMENT),
            "tags": ["community-tilepack", "dirkies", "climate", "electric-heater"],
            "construction": copy.deepcopy(CONSTRUCTION),
            "stages": [{
                "id": "built",
                "geometry": {"faces": {f: _one("%s_%d" % (SHEET, i)) for f, i in faces.items()}},
                "requirements": {"inputs": copy.deepcopy(inputs), "skills": dict(SKILLS)},
                "object": dict(OBJ),
                "callbacks": {"onCreate": "KBWElectricHeat.OnCreate"},
            }],
        })
    return {
        "schemaVersion": 1,
        "category": "Furniture and Appliances",
        "source": ("Dirkies edit_ddd_RUS_decor_house_01 tiles 4-7 and 12-15 (Community pack): cast-iron "
                   "radiators in two styles. They heat on electricity (electric_heating.py). "
                   "Generated by pz_craft_loops/dirkies_radiators.py."),
        "buildables": builds,
    }


def main():
    doc = build_document()
    ids = [b["id"] for b in doc["buildables"]]
    assert len(ids) == len(set(ids)) and ids == HEAT_PIECE_IDS
    json.dump(doc, open(OUT, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    print("wrote %s (%d buildables)" % (OUT, len(ids)))


if __name__ == "__main__":
    main()
