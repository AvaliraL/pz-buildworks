# -*- coding: utf-8 -*-
"""Generate 56_tikitown_bar_counters.json (2026-12): tikitown_furniture_02 bar counters (56-63) and the
bar cladding panels (40-43, 48, 49). Pack sprites are used directly (no copies): the pack's own depth map
DEPTH_tikitown_furniture_02.png covers them, except 58 (E corner) and 60 (S corner), which have no depth map.

Tiles (pack tile data + art, checked 2026-12):
  56-63  "Custom Bartop" counters (container counter, 10). Same eight silhouettes as fixtures_counters_tterika_01
         0-7, in the same order (the pack's Facing props on these tiles are inconsistent, so faces follow the art):
         corner  N 56  E 58  S 60  W 62     (notch in the top at back / right / front / left)
         straight N 57 E 59  S 61  W 63
  40-55  NO tile properties at all in the pack (art only):
         40 low panel on the E edge, 41 low panel on the N edge, 42 low corner (W + N panels), 43 thin post,
         48 tall panel with brass foot rail on the W edge, 49 the same on the N edge.
         44-47 / 50-55 are empty.
Counters copy the requirements / construction / container of the existing TikiTown counters (brown countertop modern),
so cost and knowledge gate match; counter_variants adds the Reinforced versions at build time.
Cladding: standalone walk-through edge pieces (like the barrel planters / wall overlays: no solid flags), cost =
hammer + planks + nails, same Woodwork level and Counters knowledge as the counters.
NOT tested in game.
"""
import copy
import json
import os

import tikitown_bar_cladding as bcl

SHEET = "tikitown_furniture_02"
SRC = r"c:\Users\josep\Kiro\zomboid\tikitown\23_tikitown_furniture.json"
OUT = r"c:\Users\josep\Kiro\zomboid\tikitown\56_tikitown_bar_counters.json"
TEMPLATE_ID = "worldessentials.tikitown.fixtures_counters_tterika_01.brown_countertop_modern"
TAGS = ["tikitown", "drazion", "world-essentials"]


def spr(n):
    return "%s_%d" % (SHEET, n)


def faces(d):
    # values: pack tile number, or a full sprite name (our own copies)
    return {f: {"layers": [{"rows": [[n if isinstance(n, str) else spr(n)]]}]} for f, n in d.items()}


def load_template():
    d = json.load(open(SRC, encoding="utf-8"))
    return next(b for b in d["buildables"] if b["id"] == TEMPLATE_ID)


def counter(tpl, slug, name, level, fmap, group):
    st = copy.deepcopy(tpl["stages"][0])
    st["geometry"] = {"faces": faces(fmap)}
    icon = spr(fmap["N"])
    return {
        "id": "worldessentials.tikitown.%s.%s" % (SHEET, slug),
        "translationKey": "IGUI_WETiki_%s_%s" % (SHEET, slug),
        "displayName": name,
        "tooltipKey": tpl["tooltipKey"],
        "category": tpl["category"],
        "subcategory": tpl["subcategory"],
        "iconSprite": icon,
        "placement": {"kind": "object", "requiresFloor": True},
        "tags": list(TAGS),
        "stages": [st],
        "group": dict(group, level=level),
        "material": "Wood",
        "materialTags": ["Wood"],
        "allowSpriteReuse": True,
    }


def cladding(tpl, slug, name, level, fmap, group):
    knowledge = copy.deepcopy(tpl["stages"][0]["requirements"]["knowledge"])
    return {
        "id": "worldessentials.tikitown.%s.%s" % (SHEET, slug),
        "translationKey": "IGUI_WETiki_%s_%s" % (SHEET, slug),
        "displayName": name,
        "category": "Wall Paint & Cladding",
        "subcategory": "Bar Cladding",
        "iconSprite": (lambda v: v if isinstance(v, str) else spr(v))(next(iter(fmap.values()))),
        "placement": {"kind": "object", "requiresFloor": True},
        "tags": list(TAGS) + ["cladding"],
        "stages": [{
            "id": "built",
            "geometry": {"faces": faces(fmap)},
            "requirements": {
                "inputs": [
                    {"id": "tool_hammer", "role": "tool", "mode": "keep", "resourceType": "Item",
                     "tags": ["base:hammer"], "amount": 1},
                    {"id": "source_material_1", "role": "material", "mode": "consume", "resourceType": "Item",
                     "items": ["Base.Plank"], "amount": 3},
                    {"id": "source_material_2", "role": "material", "mode": "consume", "resourceType": "Item",
                     "items": ["Base.Nails"], "amount": 4},
                ],
                "skills": {"Woodwork": 4},
                "knowledge": knowledge,
            },
            "construction": {"time": 60, "timedAction": "BuildWoodenStructureMedium",
                             "completionSound": "BuildWoodenStructureMedium", "category": "Furniture",
                             "xp": {"Woodwork": 15}},
            "object": {"isThumpable": False, "canPassThrough": True, "blockAllSquare": False,
                       "dismantable": True},
        }],
        "group": dict(group, level=level),
        "material": "Wood",
        "materialTags": ["Wood"],
        "allowSpriteReuse": True,
    }


def main():
    tpl = load_template()
    g_bar = {"id": "worldessentials.tikitown.bar_counter_dark_wood",
             "name": "Counter - Dark Wood Bar", "translationKey": "IGUI_WETiki_bar_counter_dark_wood"}
    g_clad = {"id": "worldessentials.tikitown.bar_cladding",
              "name": "Bar Counter Cladding", "translationKey": "IGUI_WETiki_bar_cladding"}
    out = [
        counter(tpl, "bar_corner", "Counter - Dark Wood Bar Corner", 1,
                {"W": 62, "N": 56, "E": 58, "S": 60}, g_bar),
        counter(tpl, "bar_straight", "Counter - Dark Wood Bar", 2,
                {"W": 63, "N": 57, "E": 59, "S": 61}, g_bar),
        cladding(tpl, "cladding_low_panel", "Bar Cladding - Low Panel", 1,
                 {"N": bcl.copy_sprite(0), "E": bcl.copy_sprite(1)}, g_clad),   # note 126: fixed copies of 41 / 40
        cladding(tpl, "cladding_low_corner", "Bar Cladding - Low Corner", 2, {"N": 42}, g_clad),
        cladding(tpl, "cladding_post", "Bar Cladding - Post", 3, {"N": 43}, g_clad),
        cladding(tpl, "cladding_tall_panel", "Bar Cladding - Tall Panel with Foot Rail", 4,
                 {"W": 48, "N": 49}, g_clad),
    ]
    ids = [b["id"] for b in out]
    assert len(ids) == len(set(ids))
    doc = {"schemaVersion": 1, "category": "Containers",
           "source": ("TikiTown tikitown_furniture_02: dark wood bar counters (56-63) and bar cladding panels "
                      "(40-43, 48, 49). Generated by pz_craft_loops/tikitown_bar_counters.py."),
           "buildables": out}
    json.dump(doc, open(OUT, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    print("wrote %s (%d buildables)" % (OUT, len(out)))


if __name__ == "__main__":
    main()
