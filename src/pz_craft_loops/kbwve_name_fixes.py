# -*- coding: utf-8 -*-
"""Names of Knox Vanilla Expanded pieces that describe the wrong thing (user, 2026-12-16: "security spotlight and security spotlight 2 ...
they arent security spotlights, they are walk / dont walk signs for sidewalk crossings").

The two pieces are Knox VE's (`kbw.vanillaexpanded.tiles.appliances_com_01_154` / `_158`, `lighting/outdoor.json`, names from its own
IG_UI keys `IGUI_KBWVE_Tiles_appliances_com_01_154 / _158`), not ours; the art is vanilla's pedestrian signal head on its bracket
(`_walk_sign_view.png`). We do not edit Knox VE and do not ship its keys. Instead the Community submod (which requires Knox VE) carries a
Knox `patches` entry per piece that points it at a translation key of ours, with our name. Knox merges a patch onto the definition only
when that definition is loaded, so without Knox VE nothing happens. Ids, recipes, sprites, category unchanged.
Flag to the KBW dev too: the right fix is in Knox VE's IG_UI.json.
"""
PATCH_FILE = "89_community_kbwve_names.json"
# Knox VE id -> (our translation key, name)
RENAMES = {
    "kbw.vanillaexpanded.tiles.appliances_com_01_154": ("IGUI_community_kbwve_appliances_com_01_154", "Pedestrian Crossing Signal"),
    "kbw.vanillaexpanded.tiles.appliances_com_01_158": ("IGUI_community_kbwve_appliances_com_01_158", "Pedestrian Crossing Signal (2)"),
}


def patches():
    return {bid: {"translationKey": tk, "displayName": name} for bid, (tk, name) in RENAMES.items()}


def translations():
    return {tk: name for tk, name in RENAMES.values()}


def document():
    return {"schemaVersion": 1, "buildables": [], "patches": patches(),
            "source": "Knox VE name fixes (kbwve_name_fixes.py): pieces of Knox Vanilla Expanded renamed through patches; nothing else changed."}
