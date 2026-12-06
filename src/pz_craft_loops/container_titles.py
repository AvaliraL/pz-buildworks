# -*- coding: utf-8 -*-
"""Note 99 (issue 4): container types our definitions use that vanilla has no IGUI_ContainerTitle_<type> string for
(the in-game "Needs IGUI_ContainerTitle defined for: safe" warning and a blank container title). Vanilla B42 has no "safe"
type (its IG_UI.json lists none), so the Dylan Heavy Safe's type gets its own string in our IG_UI translation.
usage: ig_ui.update(container_titles.missing_titles(all_buildables))"""
import json
import os

VANILLA_IG_UI = (r"C:\Program Files (x86)\Steam\steamapps\common\ProjectZomboid\media\lua\shared\Translate\EN\IG_UI.json")
# English title per type (anything not listed gets the capitalised type)
TITLES = {"safe": "Safe"}


def container_types(buildables):
    out = set()
    for b in buildables:
        for st in b.get("stages", []):
            c = st.get("container") or {}
            if c.get("type"):
                out.add(c["type"])
    return out


def missing_titles(buildables, vanilla_path=VANILLA_IG_UI):
    have = json.load(open(vanilla_path, encoding="utf-8-sig"))
    out = {}
    for t in sorted(container_types(buildables)):
        key = "IGUI_ContainerTitle_" + t
        if key not in have:
            out[key] = TITLES.get(t, t[:1].upper() + t[1:])
    return out
