# -*- coding: utf-8 -*-
"""Vanilla neon lights (user, in game 2026-12-14: location_entertainment_theatre_01_140 "Neon Light", "there is an entire sheet of vanilla neon
lights we havent fully implemented"; then "fix the WE version as well ... giving them proper names as before. yes community is the correct location,
build the signs. yes check the floor strip neon lights for the counter issue. yes build the end caps").

What vanilla has (_vanilla_neon_scan.py, _vanilla_neon_shapes.py, _kve_neon_scan.py):
  * location_entertainment_theatre_01 136-279: neon STRIPS along the edge of a square, 6 colours (red 136, orange 160, blue 184, green 208, pink 232,
    white 256), each 3 blocks of 8: a LOW block (floor level, y 184-247: 4 straight edges W N E S + 4 corners), the END CAPS (8 tiny dots at the 4
    corners of the square, low 4 + high 4, attachedNW, the high ones tagged FasciaEdge), a HIGH block (top of the wall, y 4-67, FasciaEdge).
    WE's Knox Expansion builds the strips as 24 pieces "Neon Light - Style 18..41" (06_furniture.json, light switches, kind object). Knox VE builds
    them too ("Neon Light 1..24", wall overlays) and half of the caps (W / E corners only, 2 faces). Nobody builds the N / S corner caps.
  * lighting_outdoor_01 42/43/46/47 Neon Open and location_restaurant_diner_01 48-55 Diner Neon: Knox VE builds both ("Neon Open Sign", "Diner Neon
    Sign"): not duplicated here.
  * signs_one-off_lights_01 0-31: Pole Position (16 tiles, 8 squares on the north wall over 2 storeys: 0-7 upper, 8-15 below; checked by render,
    _pole_position_A.png), Show Girls / Live Show in pink and blue (2 tiles, both walls). Built by nobody.

This module:
  1. COMMUNITY (deliverable 88): the end caps, one piece per colour and height with all 4 corners as its faces (W / N / E / S corner), on the model of
     WE's strips (kind object, requiresFloor, light switch: the tiles carry the vanilla light and lightswitch flags); and the 5 signs (wall signs:
     kind object + needToBeAgainstWall, so the builders put them on our neon validator, KBWNeonPlacement, which ignores counters / upper cabinets).
  2. WE hand-off (work/ of the Knox Expansion, WE-owned files: flag to the WE dev): WE's 24 strips get proper names ("Red Neon Strip (Low)",
     "Red Neon Strip Corner (High)" ...) and one card per colour (as note 69, which the user had reverted, now with names). A Knox `patches` file
     99b_neon_strip_names.json listed after 99_catalogue_finish.json (displayName + group), the 24 name values replaced in WE's IG_UI.json and the
     6 card keys added, in WE's own layout.
Counter check (code, Knox 3772269882 Placement.validate): WE's strips are kind object with no needToBeAgainstWall, their tiles have neither
solidtrans nor BlocksPlacement, so the "solid placement blocked" test and the against-wall branch never run: a counter / upper cabinet on the square
does not refuse them. No change needed. NOT tested in game.
"""
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

TH = "location_entertainment_theatre_01"
SIGNS = "signs_one-off_lights_01"
OUT = r"c:\Users\josep\Kiro\zomboid\communitytilepack\deliverables\88_community_vanilla_neon.json"
WE_EXP = (r"C:\Program Files (x86)\Steam\steamapps\workshop\content\108600\3733324672\mods"
          r"\World Essentials - Knox Buildworks Expansion\42\media\KnoxBuildworks")
WORK_EXP = r"c:\Users\josep\Kiro\zomboid\WE_submods\work\World Essentials - Knox Buildworks Expansion (our files only)"
IG_UI_REL = os.path.join("42", "media", "lua", "shared", "Translate", "EN", "IG_UI.json")
PATCH_NAME = "99b_neon_strip_names.json"
AFTER = "media/KnoxBuildworks/definitions/99_catalogue_finish.json"
FAMILY = "worldessentials.family.decorations_and_landscaping_neon_signs_"
NS = "community.vanilla."
# (slug, name, first tile of the low block, bulb item)
COLOURS = [("red", "Red", 136, "Base.LightBulbRed"), ("orange", "Orange", 160, "Base.LightBulbOrange"),
           ("blue", "Blue", 184, "Base.LightBulbBlue"), ("green", "Green", 208, "Base.LightBulbGreen"),
           ("pink", "Pink", 232, "Base.LightBulbPurple"), ("white", "White", 256, "Base.LightBulb")]
# end caps in a block of 4 (low = base + 8, high = base + 12): +0 E corner, +1 N corner, +2 W corner, +3 S corner (art boxes)
CAP_FACES = {"W": 2, "N": 1, "E": 0, "S": 3}


def card(slug, name):
    # note 166 (user: "edit the names to differentiate between the vanilla neon strips and the ones we made"): ours (Simon MD) are
    # "<Colour> Neon Strip ..." in cards "<Colour> Neon Strips"; the vanilla theatre sheet's are "<Colour> Theatre Neon ..." (ids / keys unchanged)
    return {"id": FAMILY + slug + "_neon_strips", "name": "%s Theatre Neon Strips" % name,
            "translationKey": "IGUI_WEKBW_neon_strips_%s_group" % slug}


def _sprite(sheet, i):
    return "%s_%d" % (sheet, i)


def _face(rows_by_z):
    return {"layers": [{"z": z, "rows": rows} for z, rows in rows_by_z]}


def _inp(i, item, n, role="material", mode="consume"):
    return {"id": "source_material_%d" % i, "role": role, "mode": mode, "resourceType": "Item", "items": [item], "amount": n}


SCREWDRIVER = {"id": "tool_screwdriver", "role": "tool", "mode": "keep", "resourceType": "Item", "tags": ["base:screwdriver"], "amount": 1}
TAGS = ["community-tilepack", "vanilla-sprites", "neon", "lighting"]


def _b(slug, name, faces, placement, req, con, obj, group=None, icon=None, extra_tags=()):
    first = [c for f in ("W", "N", "E", "S") if f in faces for L in faces[f]["layers"] for r in L["rows"] for c in r][0]
    b = {"id": NS + slug, "allowSpriteReuse": True, "translationKey": "IGUI_community_vanilla_" + slug, "displayName": name,
         "category": "Decorations and Landscaping", "subcategory": "Neon Signs", "material": "Metal",
         "materialTags": ["Metal", "Electrical"], "iconSprite": icon or first, "placement": placement,
         "tags": TAGS + list(extra_tags),
         "stages": [{"id": "built", "geometry": {"faces": faces}, "requirements": req, "construction": con, "object": obj,
                     "nativeObject": {"type": "lightSwitch"}}]}
    if group:
        b["group"] = group
    return b


def end_caps():
    out = []
    con = {"time": 80, "timedAction": "BuildLowNoTool", "completionSound": "BuildMetalStructureSmall", "xp": {"Electricity": 10},
           "category": "Electrical"}
    obj = {"isThumpable": False, "canPassThrough": True, "blockAllSquare": False, "dismantable": True}
    for slug, name, base, bulb in COLOURS:
        req = {"inputs": [SCREWDRIVER, _inp(1, "Base.ElectricWire", 1), _inp(2, "Base.ElectronicsScrap", 1), _inp(3, bulb, 1)],
               "skills": {"Electricity": 3}}
        for lvl, (h, off) in enumerate((("low", 8), ("high", 12)), 5):
            faces = {f: _face([(0, [[_sprite(TH, base + off + d)]])]) for f, d in CAP_FACES.items()}
            g = dict(card(slug, name), level=lvl)
            out.append(_b("neon_cap_%s_%s" % (slug, h), "%s Theatre Neon Strip End Cap (%s)" % (name, h.capitalize()), faces,
                          {"kind": "object", "requiresFloor": True}, req, con, obj, group=g, extra_tags=("neon-strip",)))
    return out


def signs():
    con = {"time": 200, "timedAction": "BuildWallNoTool", "completionSound": "BuildMetalStructureSmall", "category": "Electrical"}
    obj = {"isThumpable": False, "canPassThrough": True, "blockAllSquare": False, "dismantable": True}
    wall = {"kind": "object", "needToBeAgainstWall": True, "requiresFloor": False}
    out = []
    # Pole Position: north wall only (the pack has only Facing S tiles), 8 squares, 2 storeys
    req = {"inputs": [SCREWDRIVER, _inp(1, "Base.ElectricWire", 8), _inp(2, "Base.ElectronicsScrap", 12),
                      _inp(3, "Base.SmallSheetMetal", 4), _inp(4, "Base.LightBulbBlue", 2), _inp(5, "Base.LightBulbPurple", 2)],
           "skills": {"Electricity": 5}}
    faces = {"N": _face([(0, [[_sprite(SIGNS, i) for i in range(8, 16)]]), (1, [[_sprite(SIGNS, i) for i in range(0, 8)]])])}
    out.append(_b("neon_sign_pole_position", "Pole Position Neon Sign (8 Wide, 2 Storeys)", faces, wall, req,
                  dict(con, time=600, xp={"Electricity": 60}), obj, icon=_sprite(SIGNS, 2), extra_tags=("sign",)))
    # Show Girls / Live Show, pink and blue: W wall (Facing E, grid 0,0 north / 0,1 south) and N wall (Facing S, 0,0 west / 1,0 east)
    grp = {"id": NS + "neon_signs_show", "name": "Show Neon Signs", "translationKey": "IGUI_community_vanilla_neon_signs_show_group"}
    lvl = 0
    for colour, bulb, base in (("Pink", "Base.LightBulbPurple", 16), ("Blue", "Base.LightBulbBlue", 24)):
        for label, d in (("Show Girls", 0), ("Live Show", 2)):
            e0, e1, s0, s1 = base + d + 1, base + d, base + 4 + d, base + 5 + d       # E: 0,0 / 0,1   S: 0,0 / 1,0
            faces = {"W": _face([(0, [[_sprite(SIGNS, e0)], [_sprite(SIGNS, e1)]])]),
                     "N": _face([(0, [[_sprite(SIGNS, s0), _sprite(SIGNS, s1)]])])}
            req = {"inputs": [SCREWDRIVER, _inp(1, "Base.ElectricWire", 2), _inp(2, "Base.ElectronicsScrap", 4),
                              _inp(3, "Base.SmallSheetMetal", 1), _inp(4, bulb, 1)], "skills": {"Electricity": 3}}
            lvl += 1
            slug = "neon_sign_%s_%s" % (label.lower().replace(" ", "_"), colour.lower())
            out.append(_b(slug, "%s %s Neon Sign (2 Wide)" % (colour, label), faces, wall, req, dict(con, xp={"Electricity": 20}), obj,
                          group=dict(grp, level=lvl), extra_tags=("sign",)))
    return out


def test_bundle_document():
    """TEST BUNDLE ONLY (user, 2026-12-14: "add both the floors and neon lights to the test bundle for final testing"): WE's 24 theatre strips and 7
    LED bar floors exactly as WE defines them (06_furniture.json / 05_floors.json, read from WE's installed Expansion), with the hand-off patch
    applied (names + cards, the merge Knox does with 99b_neon_strip_names.json) and WE's catalogue category / subcategory. The test bundle runs
    without WE's Expansion, so this is the only way to see them there. Never written to the hand-off (built in memory by build_merged_test_mod)."""
    import copy
    patch, defs = we_patch()
    cat = json.load(open(os.path.join(WE_EXP, "definitions", "99_catalogue_finish.json"), encoding="utf-8-sig")).get("patches", {})
    out = []
    for bid in we_names():
        b = copy.deepcopy(defs[bid])
        c = cat.get(bid, {})
        for kk in ("category", "subcategory"):
            if kk in c:
                b[kk] = c[kk]
        b.update(copy.deepcopy(patch[bid]))
        b.setdefault("allowSpriteReuse", True)
        out.append(b)
    return {"schemaVersion": 1, "category": "Decorations and Landscaping",
            "source": "TEST BUNDLE ONLY: WE's theatre neon strips + LED bar floors with the note 164 names / cards (vanilla_neon.py)",
            "buildables": out}


LED_LIGHT_CARD = {"id": NS + "led_bar_floor_lights", "name": "LED Bar Floor Lights",
                  "translationKey": "IGUI_community_vanilla_led_bar_floor_lights_group"}


def led_floor_lights():
    """Note 166: the 7 LED bar floors as working lights (led_floor_lights.py: our copies, grey off state, the vanilla lit art as the on state).
    A light object lying on the floor (kind object + nativeObject lightSwitch, like the end caps); icon = the lit art."""
    import led_floor_lights as lfl
    con = {"time": 120, "timedAction": "BuildLowNoTool", "completionSound": "BuildMetalStructureSmall", "xp": {"Electricity": 10},
           "category": "Electrical"}
    obj = {"isThumpable": False, "canPassThrough": True, "blockAllSquare": False, "dismantable": True}
    out = []
    for j, (_t, slug, name, _rgb) in enumerate(lfl.COPIES):
        req = {"inputs": [SCREWDRIVER, _inp(1, "Base.ElectricWire", 1), _inp(2, "Base.ElectronicsScrap", 2), _inp(3, lfl.BULBS[slug], 1)],
               "skills": {"Electricity": 3}}
        faces = {"W": _face([(0, [[lfl.copy_name(j)]])])}
        b = _b("led_bar_floor_light_" + slug, "%s LED Bar Floor Light" % name, faces, {"kind": "object", "requiresFloor": True},
               req, con, obj, group=dict(LED_LIGHT_CARD, level=j + 1), icon=lfl.lit_name(j), extra_tags=("floor-light",))
        b["category"], b["subcategory"] = "Floors", "Illuminated Floors"
        out.append(b)
    return out


def build_document():
    return {"schemaVersion": 1, "category": "Decorations and Landscaping",
            "source": ("Vanilla neon: the theatre neon strip end caps (location_entertainment_theatre_01, all 4 corners) and the Pole Position / "
                       "Show Girls / Live Show signs (signs_one-off_lights_01); the LED bar floors as working lights (led_floor_lights.py). "
                       "Generated by pz_craft_loops/vanilla_neon.py."),
            # note 166f: the theatre end caps are withdrawn with the strips (end_caps() kept for reference, not built)
            "buildables": signs() + led_floor_lights()}


def _check():
    import kbw_tilepatch as k
    _v, vt, _o = k._parse(open(k._VANILLA_TILES, "rb").read())
    th = vt[TH.encode()][6]
    for _s, _n, base, _b2 in COLOURS:
        for off in (8, 12):
            for f, d in CAP_FACES.items():
                p = {a.decode() for a, _v2 in th[base + off + d]}
                assert {"attachedNW", "lightswitch"} <= p, (base + off + d, p)
    sg = vt[SIGNS.encode()][6]
    facing = {i: dict((a.decode(), v.decode()) for a, v in sg[i]).get("Facing") for i in range(32)}
    assert all(facing[i] == "S" for i in range(16)), facing
    for base in (16, 24):
        for d in (0, 2):
            assert facing[base + d] == facing[base + d + 1] == "E" and facing[base + 4 + d] == facing[base + 5 + d] == "S"


# ---- WE hand-off: names + colour cards for WE's 24 strips ---------------------------------------------------------------------
# + the vanilla light-up bar floor tiles recreational_01 88-94 (user, in game 2026-12-14: "locate this floor tile, and its other color siblings ...
# rename and recard like we did with the others"). WE builds them in 05_floors.json as "Bar - Style 1 - Glow Floor 1" ... "Bar - Style 7", five with
# no card and two in a card "Bar"; colour = each tile's own lightR / G / B (_led_floor_scan.py).
LED_FLOORS = [(88, "Cyan"), (89, "Green"), (90, "Yellow"), (91, "Red"), (92, "Magenta"), (93, "Blue"), (94, "White")]
LED_FLOOR_CARD = {"id": "worldessentials.family.floors_illuminated_floors_led_bar_floors", "name": "LED Bar Floors",
                  "translationKey": "IGUI_WEKBW_led_bar_floors_group"}
WE_DEF_FILES = ("06_furniture.json", "05_floors.json")


def we_names():
    """{WE buildable id: (name, card, level)} for the 24 theatre strips and the 7 LED bar floors."""
    # note 166f (user: "lets revert our changes to the theatre neon strips and leave them untouched"): WE's 24 theatre strips are no longer
    # renamed / carded / patched; only the LED bar floors remain
    out = {}
    for lvl, (tile, colour) in enumerate(LED_FLOORS, 1):
        out["worldessentials.kbw.recreational_01_%d" % tile] = ("%s LED Bar Floor" % colour, LED_FLOOR_CARD, lvl)
    return out


def _we_defs():
    out = {}
    for fn in WE_DEF_FILES:
        out.update({b["id"]: b for b in json.load(open(os.path.join(WE_EXP, "definitions", fn), encoding="utf-8-sig"))["buildables"]})
    return out


def _n_face_copy(b):
    """Our gap-free copy for the WE strip's N face sprite, or None (not a straight N strip / not a theatre piece)."""
    import theatre_neon_copies as tnc
    f = (((b.get("stages") or [{}])[0].get("geometry") or {}).get("faces") or {}).get("N")
    if not f:
        return None
    rows = f["layers"][0]["rows"]
    if len(f["layers"]) != 1 or len(rows) != 1 or len(rows[0]) != 1 or not rows[0][0].startswith(TH + "_"):
        return None
    return tnc.copy_for(int(rows[0][0].rsplit("_", 1)[1]))


def we_patch():
    furn = _we_defs()
    out = {}
    for bid, (name, g, lvl) in we_names().items():
        if bid not in furn:
            raise RuntimeError("%s is not in WE's Expansion any more" % bid)
        out[bid] = {"displayName": name, "group": dict(g, level=lvl)}
        if "recreational_01_" in bid:
            # note 166 (user: "the icon in knox should show the actual version ... as of now they all show that one grey unlit tile"): the
            # coloured art the floor shows in game is recreational_01_on_<i>; the icon uses it
            out[bid]["iconSprite"] = bid.replace("recreational_01_", "recreational_01_on_").split(".")[-1]
    return out, furn


def write_we():
    """work/: the patch file, its manifest line, and the IG_UI values / card keys. Returns a report string."""
    p, furn = we_patch()
    d = os.path.join(WORK_EXP, "42", "media", "KnoxBuildworks", "definitions")
    os.makedirs(d, exist_ok=True)
    json.dump({"schemaVersion": 1, "patches": p}, open(os.path.join(d, PATCH_NAME), "w", encoding="utf-8", newline="\n"),
              indent=2, ensure_ascii=False)
    man = os.path.join(WORK_EXP, "42", "media", "KnoxBuildworks", "manifest.json")
    if not os.path.isfile(man):
        import shutil
        shutil.copyfile(os.path.join(WE_EXP, "manifest.json"), man)
    raw = open(man, "rb").read().decode("utf-8")
    nl = "\r\n" if "\r\n" in raw else "\n"
    added_man = False
    if PATCH_NAME not in raw:
        anchor = '"%s",' % AFTER
        if anchor not in raw:
            raise RuntimeError("manifest: %s not found" % AFTER)
        i = raw.index(anchor) + len(anchor)
        raw = raw[:i] + nl + '    "media/KnoxBuildworks/definitions/%s",' % PATCH_NAME + raw[i:]
        json.loads(raw)
        open(man, "wb").write(raw.encode("utf-8"))
        added_man = True
    return "%d pieces (the 7 LED bar floors) renamed / carded; manifest line %s; IG_UI: %s" % (len(p), "added" if added_man else "present",
                                                                        apply_we_keys(furn))


def apply_we_keys(furn=None):
    """WE's Expansion IG_UI.json (work/): the 24 strip names replaced in place, the 6 card keys added. knox_vegetation rewrites that file from WE's
    copy, so it calls this again afterwards. Returns a report string."""
    import simonmd_elevators as _sel
    if furn is None:
        furn = _we_defs()
    dst = os.path.join(WORK_EXP, IG_UI_REL)
    if not os.path.isfile(dst):
        return "no IG_UI.json in work/ (run knox_vegetation.py first)"
    raw = open(dst, "rb").read().decode("utf-8")
    n = 0
    for bid, (name, _g, _l) in we_names().items():
        key = furn[bid]["translationKey"]
        pat = re.compile(r'("%s"\s*:\s*)"(?:[^"\\]|\\.)*"' % re.escape(key))
        raw2, c = pat.subn(lambda m: m.group(1) + json.dumps(name, ensure_ascii=False), raw, count=1)
        if c == 0:
            raise RuntimeError("IG_UI: key %s not found" % key)
        if raw2 != raw:
            n += 1
        raw = raw2
    json.loads(raw)
    open(dst, "wb").write(raw.encode("utf-8"))
    cards = {}
    for _bid, (_n, g, _l) in we_names().items():
        cards[g["translationKey"]] = g["name"]
    # card keys already written by an earlier run take the current name (note 166 renamed the cards); new keys are inserted
    raw = open(dst, "rb").read().decode("utf-8")
    renamed = 0
    for key, name in sorted(cards.items()):
        pat = re.compile(r'("%s"\s*:\s*)"(?:[^"\\]|\\.)*"' % re.escape(key))
        raw2, c = pat.subn(lambda m: m.group(1) + json.dumps(name, ensure_ascii=False), raw, count=1)
        if c and raw2 != raw:
            renamed += 1
        raw = raw2
    json.loads(raw)
    open(dst, "wb").write(raw.encode("utf-8"))
    added = _sel._insert_json_lines(dst, sorted(cards.items()))
    return "%d names changed, %d card names changed, %d card keys added" % (n, renamed, added)


def main():
    _check()
    doc = build_document()
    ids = [b["id"] for b in doc["buildables"]]
    assert len(ids) == len(set(ids))
    json.dump(doc, open(OUT, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    print("wrote %s (%d buildables)" % (OUT, len(ids)))
    print("WE:", write_we())


if __name__ == "__main__":
    main()
