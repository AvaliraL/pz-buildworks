# -*- coding: utf-8 -*-
"""Generate files 83 (plants and planters, Vegetation) and 84 (garden tools, decor, bicycles, wall pieces, low fences),
note 95: Dylan's DylansGardenStuff01 / 02 on OUR copies (KBWCommunityStore, tiledef 8170, appended after files 81 / 82).
Catalogue: the end of PIECES in store_data.py. Tile properties: store_assets._garden_props. NOT yet tested in game.

Costs: PlantCrateRecipe / FlowerBedRecipe of the Building Menu Dylan addon (BuildingMenu02_Recipes.lua; default sandbox
values: 4 planks, 5 nails (0.75 x 6, rounded), Woodwork 4 + Farming 2, 2 dirt bags; flower bed: 5 stones, 1 dirt bag,
Farming 4) for the plant crates, beds, stands and stone planters, WITHOUT the addon's water buckets (no KBW piece takes
water); everything else = the closest existing piece (COST_SRC). Planters are decoration (Vegetation, not farming plots),
like the Dirkies pots and the TikiTown barrel planters. No container among them, so no Reinforced versions."""
import copy
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import store_data as D  # noqa: E402
import dylan_more_sheets as DS  # noqa: E402
import store_sheets  # noqa: E402,F401  (adds the "decor" cost class to DS.COST_FROM)

DELIV = DS.DELIV
TIKI46 = r"c:\Users\josep\Kiro\zomboid\tikitown\46_tikitown_barrel_planters.json"
FILES = {"83": "83_community_dylan_garden_plants.json", "84": "84_community_dylan_garden_decor.json"}
CATEGORY = {"83": "Vegetation", "84": "Decorations and Landscaping"}
SOURCES = {"83": "Dylan DylansGardenStuff01 / 02 (Community pack): plant crates, planters, raised beds, barrels, potted plants",
           "84": "Dylan DylansGardenStuff01 / 02 (Community pack): garden tools, gnomes, bicycles, wall pieces, low fences"}
DS.SCALED["metal_s"] = ("metal", 0.5)
WALKTHROUGH, SOLID, FLOOR, WALL = DS.WALKTHROUGH, DS.SOLID, DS.FLOOR, DS.WALL
FENCE_PLACEMENT = {"kind": "wall"}
# what each cost class copies (reported in note 95)
COST_SRC = {
    "plant_crate": "Building Menu Dylan addon PlantCrateRecipe (no water)",
    "stone_bed": "Building Menu Dylan addon FlowerBedRecipe (no water)",
    "barrel": "TikiTown barrel planter (file 46)",
    "pot": "Dirkies Marigold Pot (file 64)",
    "metal": "Dylan Future low table (file 50)",
    "metal_s": "Dylan Future low table (file 50) x 0.5",
    "metal_bike": "Dylan Future low table (file 50)",
    "decor": "Dylan punching bag decor (file 53)",
    "wood_deco": "addon PlantCrateRecipe wood (4 planks, 5 nails, Woodwork 4)",
    "picket": "Dirkies Picket Fence (file 59)",
    "divider": "Dirkies Picket Fence (file 59) without the paint",
}


def _tool(i, tags):
    return {"id": i, "role": "tool", "mode": "keep", "resourceType": "Item", "tags": tags, "amount": 1,
            "flags": ["Prop1", "MayDegradeVeryLight"]}


def _mat(n, items, amount):
    return {"id": "source_material_%d" % n, "role": "material", "mode": "consume", "resourceType": "Item",
            "items": items, "amount": amount}


def _dirt(n, uses):
    return {"id": "source_material_%d" % n, "role": "consumable", "mode": "drain", "resourceType": "Item",
            "items": ["Base.Dirtbag"], "amount": 1, "uses": uses}


def _find(path, bid):
    doc = json.load(open(path, encoding="utf-8"))
    return copy.deepcopy(next(b for b in doc["buildables"] if b["id"] == bid))


def _from(path, bid):
    b = _find(path, bid)
    st = b["stages"][0]
    return (copy.deepcopy(st["requirements"]), copy.deepcopy(st.get("construction") or b.get("construction")),
            copy.deepcopy(st.get("object") or {}), None, b.get("material", "Wood"), b.get("materialTags") or ["Wood"])


def cost(name):
    """(requirements, construction, object, tooltipKey, material, materialTags)"""
    if name == "plant_crate":
        req = {"inputs": [_tool("tool_hammer", ["base:hammer"]), _tool("tool_dig", ["base:digplow"]),
                          _mat(1, ["Base.Plank"], 4), _mat(2, ["Base.Nails"], 5), _dirt(3, 2)],
               "skills": {"Woodwork": 4, "Farming": 2}}
        con = {"time": 100, "timedAction": "BuildLowHammer", "completionSound": "DropSoilFromGravelBag",
               "xp": {"Woodwork": 10, "Farming": 15}, "category": "Carpentry"}
        return req, con, {}, None, "Wood", ["Wood"]
    if name == "stone_bed":
        req = {"inputs": [_tool("tool_dig", ["base:digplow"]), _mat(1, ["Base.Stone2"], 5), _dirt(2, 1)],
               "skills": {"Farming": 4}}
        con = {"time": 100, "timedAction": "BuildLowNoTool", "completionSound": "DropSoilFromGravelBag",
               "xp": {"Farming": 15}, "category": "Farming"}
        return req, con, {}, None, "Stone", ["Stone"]
    if name == "wood_deco":
        req = {"inputs": [_tool("tool_hammer", ["base:hammer"]), _mat(1, ["Base.Plank"], 4), _mat(2, ["Base.Nails"], 5)],
               "skills": {"Woodwork": 4}}
        con = {"time": 75, "timedAction": "BuildWoodenStructureMedium", "completionSound": "BuildWoodenStructureMedium",
               "xp": {"Woodwork": 10}, "category": "Furniture"}
        return req, con, {}, None, "Wood", ["Wood"]
    if name == "barrel":
        return _from(TIKI46, "worldessentials.tikitown.barrel_planter_white_rose")
    if name == "pot":
        return _from(os.path.join(DELIV, "64_community_dirkies_window_decor.json"),
                     "community.dirkies.window_decor.pot_marigold")
    if name in ("picket", "divider"):
        r = _from(os.path.join(DELIV, "59_community_dirkies_fencing.json"), "community.dirkies.fencing.picket")
        if name == "divider":
            r[0]["inputs"] = [i for i in r[0]["inputs"] if i["id"] not in ("tool_paintbrush", "finish_paint")]
        return r
    if name == "metal_bike":
        name = "metal"
    return DS._cost(name)


def _geometry(p):
    return {face: {"layers": [{"rows": [[D.copy_name(k) for k in row] for row in rows]}]}
            for face, rows in p["faces"].items()}


def build_piece(p, levels):
    bid = "community.dylan." + p["slug"]
    kind = p["kind"]
    req, con, obj, tip, material, mtags = cost(p["cost"])
    tags = ["community-tilepack", "dylan", "garden"]
    placement = FLOOR
    if kind == "wall":
        obj, placement = dict(WALKTHROUGH), WALL
        tags += ["wall-decor", "walkthrough"]
    elif kind == "edging":
        # note 99 (user): planter-box edging, NOT a fence. kind "object", walk-through, never touches a wall (as kind "wall" it
        # replaced the wall on its edge through Knox's findReplaceableWall)
        obj = dict(WALKTHROUGH)
        tags += ["decoration", "walkthrough", "edging"]
    elif kind == "fence":
        # note 102 (user): a low hoppable fence that blocks its edge, built like the TikiTown railings of file 54: kind "object"
        # (NOT "wall": Knox's findReplaceableWall replaced the wall on the edge), thumpable, blockAllSquare false, hoppable
        obj = {"isThumpable": True, "blockAllSquare": False, "hoppable": True}
        tags += ["fence", "low-fence", "hoppable"]
    else:
        obj = dict(SOLID if p["solid"] else WALKTHROUGH)
        tags += ["decoration"] + (["walkthrough"] if not p["solid"] else [])
        if kind == "tt":
            tags += ["table-top"]
        if p["cat"] == "Vegetation":
            tags += ["vegetation", "planter"] if "Planter" in p["sub"] or "Crate" in p["sub"] or "Beds" in p["sub"] \
                else ["vegetation"]
    st = {"id": "built", "geometry": {"faces": _geometry(p)}, "requirements": req, "construction": con, "object": obj}
    first = p["faces"].get("N") or next(iter(p["faces"].values()))
    b = {"id": bid, "allowSpriteReuse": True, "translationKey": "IGUI_" + bid.replace(".", "_"),
         "displayName": p["name"], "category": p["cat"], "subcategory": p["sub"], "material": material,
         "materialTags": mtags, "iconSprite": D.copy_name(first[0][0]),
         "placement": dict(placement), "tags": tags, "stages": [st]}
    if p["group"]:
        gid, gname = p["group"]
        gid = "community.dylan.garden." + gid
        levels[gid] = levels.get(gid, 0) + 1
        b["group"] = {"id": gid, "name": gname, "translationKey": "IGUI_" + gid.replace(".", "_") + "_group",
                      "level": levels[gid]}
    return b


def main():
    total = 0
    for key, fn in FILES.items():
        levels = {}
        out = [build_piece(p, levels) for p in D.PIECES if p["file"] == key]
        ids = [b["id"] for b in out]
        assert len(ids) == len(set(ids)), "duplicate ids in %s" % fn
        doc = {"schemaVersion": 1, "category": CATEGORY[key],
               "source": ("%s on our copies (%s_0.., tiledef %d). Generated by pz_craft_loops/garden_sheets.py."
                          % (SOURCES[key], D.TILESET, D.TILEDEF_ID)),
               "buildables": out}
        json.dump(doc, open(os.path.join(DELIV, fn), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
        print("wrote %s (%d buildables)" % (fn, len(out)))
        total += len(out)
    print("total", total, "pieces,", len(D.COPY_KEYS), "copies of", D.TILESET)


if __name__ == "__main__":
    main()
