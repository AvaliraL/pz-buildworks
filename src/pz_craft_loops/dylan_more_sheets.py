# -*- coding: utf-8 -*-
"""Generate files 77-80 (user, 2026-12): the rest of Dylan's DylansDiorama01 (77), DylansElectronics01 (78),
DylansFutureRoom01 tiles 4-11 (79) and DylansRandomFurniture01-04 (80; the user wrote "FandomFurniture",
the tileset in dylanstiles.tiles is RandomFurniture) from the Community pack. Catalogue: dylan_more_data.py.

All pieces use OUR copies (KBWCommunityIceShell_320.., kbw_tilepatch.DYLAN_MORE_BASE) of the pack art:
Fort Waterfront's different `dylanstiles` clobbers raw Dylan names, and World Essentials' private
WECommunity_* set only covers 139 sprites. Functional beyond storage and the fridge (note 91,
dylan_more_data.FUNC): the two Electronics TVs, four radios (Orange Retro, Boombox, Black / Brown Alarm Clock Radio),
a table lamp and a studio spotlight; the record player works with Lifestyle: Hobbies when it is active
(KBWCommunity_DylanOptional.lua; the Sapph's Cooking blender hook was removed by the user, the blender is decoration).
The rest is decoration. Costs are copied
from the closest existing pieces (see COST_FROM). Containers are tagged "reinforce" (counter_variants adds
the Reinforced version). NOT yet tested in game.
"""
import copy
import json
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dylan_more_data as D  # noqa: E402
from kbw_tilepatch import dylan_more_copy_name, dylan_tv_face_sprites  # noqa: E402
import tikitown_lighting as TL  # noqa: E402

DELIV = r"c:\Users\josep\Kiro\zomboid\communitytilepack\deliverables"
PREFIX = {"diorama": "community.dylan.diorama.", "electronics": "community.dylan.electronics.",
          "future": "community.dylan.future_room_more.", "furniture": "community.dylan.rf."}
# cost class -> (file, id) of the closest existing piece
COST_FROM = {
    "elec": ("53_community_dylan_rf02_misc.json", "community.dylan.rf02.tv_crt_small"),        # Dylan CRT Television
    "metal": ("50_community_dylan_futureroom.json", "community.dylan.futureroom.lowtable"),    # Future low table
    "wood": ("50_community_dylan_futureroom.json", "community.dylan.futureroom.bed"),          # Future bed
    "fabric": ("53_community_dylan_rf02_misc.json", "community.dylan.rf02.punching_bag"),      # Dylan decor
    "metalcont": ("41_community_dylan_containers.json", "community.dylan.containers.DylansRandomFurniture03_37"),  # locker
    "crate": ("41_community_dylan_containers.json", "community.dylan.containers.DylansGardenStuff01_8"),           # crate
    "planter": ("67_community_dylan_future_room_extras.json", "community.dylan.future_room.planter"),
}
SCALED = {"elec_s": ("elec", 0.5), "wood_s": ("wood", 0.5)}
WALKTHROUGH = {"isThumpable": False, "blockAllSquare": False, "canPassThrough": True, "dismantable": True}
# note 99: blockAllSquare is explicit. Knox's applyPartFlags sets it from the tile's BlocksPlacement flag, which the IceShell tiles
# did not have in the 2026-12-04 test (512-tile limit), and a thumpable without it blocks only ONE edge ("solid only when
# walking in from the east"). With the flag set here the piece blocks its whole square whatever the tile says.
SOLID = {"isThumpable": True, "dismantable": True, "blockAllSquare": True}
FLOOR = {"kind": "object", "requiresFloor": True}
WALL = {"kind": "object", "requiresFloor": True, "needToBeAgainstWall": True}
VE_REFRIG = (r"C:\Program Files (x86)\Steam\steamapps\workshop\content\108600\3772269882\mods"
             r"\KnoxBuildworks_Vanilla_Expanded\42\media\KnoxBuildworks\definitions\appliances")
VE_FRIDGE_ID = "kbw.vanillaexpanded.appliances.refrigeration.white_refrigerator"
VE_WORLD = (r"C:\Program Files (x86)\Steam\steamapps\workshop\content\108600\3772269882\mods"
            r"\KnoxBuildworks_Vanilla_Expanded\42\media\KnoxBuildworks\definitions\world_pieces\appliances.json")
VE_RADIO_ID = "kbw.vanillaexpanded.world.appliances.valutech_radio"
VE_HAM_ID = "kbw.vanillaexpanded.world.appliances.premium_ham_radio"   # note 117: Ham Radio Transceiver costs the vanilla ham tile's
_DOCS = {}


def _mat(n, item, amount):
    return {"id": "source_material_%d" % n, "role": "material", "mode": "consume", "resourceType": "Item",
            "items": [item], "amount": amount}


def _ve_radio(bid=None):
    """VE's ValuTech Radio (functional radio buildable): requirements, construction, object, tooltip."""
    doc = json.load(open(VE_WORLD, encoding="utf-8-sig"))
    ve = next(b for b in doc["buildables"] if b["id"] == (bid or VE_RADIO_ID))
    st = ve["stages"][0]
    return (copy.deepcopy(st["requirements"]), copy.deepcopy(st["construction"]), copy.deepcopy(st["object"]),
            ve.get("tooltipKey"), ve.get("material", "Electronics"), ve.get("materialTags") or ["Electronics", "Metal"])


def _lifestyle_gramophone():
    """Lifestyle: Hobbies' Gramophone invention (Inv_Toys.lua, invResult LS_Inventions_2, its own Inventions level 7):
    20 scrap metal, 10 electronics scrap, 10 brass scrap, 20 screws, 2 amplifiers, 3 electric wire, 1 speaker,
    1 CD player, 1 plank. Level 7 of its own skill has no KBW equivalent: Electricity 5 (as the VE radio) instead."""
    inputs = [copy.deepcopy(TL.SCREWDRIVER)]
    for n, (item, amount) in enumerate([("Base.ScrapMetal", 20), ("Base.ElectronicsScrap", 10), ("Base.BrassScrap", 10),
                                        ("Base.Screws", 20), ("Base.Amplifier", 2), ("Base.ElectricWire", 3),
                                        ("Base.Speaker", 1), ("Base.CDplayer", 1), ("Base.Plank", 1)], 1):
        inputs.append(_mat(n, item, amount))
    return {"inputs": inputs, "skills": {"Electricity": 5}}, 300, 40


def _find(fn, bid):
    if fn not in _DOCS:
        _DOCS[fn] = json.load(open(os.path.join(DELIV, fn), encoding="utf-8"))
    return copy.deepcopy(next(b for b in _DOCS[fn]["buildables"] if b["id"] == bid))


def _cost(name):
    """(requirements, construction, object, tooltipKey, material, materialTags) of a cost class."""
    scale = None
    if name in SCALED:
        name, scale = SCALED[name]
    b = _find(*COST_FROM[name])
    st = b["stages"][0]
    req = copy.deepcopy(st["requirements"])
    con = copy.deepcopy(b.get("construction") or st.get("construction"))
    if scale:
        for i in req.get("inputs", []):
            if i.get("mode") == "consume" and i.get("amount"):
                i["amount"] = max(1, math.ceil(i["amount"] * scale))
        con["time"] = max(40, int(con["time"] * scale))
        con["xp"] = {k: max(1, int(v * scale)) for k, v in con.get("xp", {}).items()}
    return (req, con, copy.deepcopy(st.get("object") or {}), b.get("tooltipKey"), b.get("material", "Metal"),
            b.get("materialTags") or [b.get("material", "Metal")])


def _fridge():
    import pump_sinks as ps
    doc = json.load(open(os.path.join(VE_REFRIG, "refrigeration.json"), encoding="utf-8-sig"))
    ve = next(b for b in doc["buildables"] if b["id"] == VE_FRIDGE_ID)
    tmpl = ps._templates().get(ve.get("extends"), {})
    st = ve["stages"][0]
    con = copy.deepcopy(ve.get("construction") or tmpl.get("construction"))
    return (copy.deepcopy(st["requirements"]), con, copy.deepcopy(st.get("object") or {"isProp": True, "dismantable": True}),
            ve.get("tooltipKey"), tmpl.get("category", "Appliances"), tmpl.get("subcategory", "Refrigeration"))


def _geometry(p):
    faces = {}
    for face, rows in p["faces"].items():
        faces[face] = {"layers": [{"rows": [[dylan_more_copy_name(p["sheet"], t) for t in row] for row in rows]}]}
    return faces


def build_piece(p):
    bid = PREFIX[p["file"]] + p["slug"]
    kind = p["kind"]
    tags = ["community-tilepack", "dylan", p["file"]] + list(p["tags"])
    cat, sub = p["cat"], p["sub"]
    if kind == "fridge":
        req, con, obj, tip, cat, sub = _fridge()
        material, mtags = "Metal", ["Metal", "Electrical"]
        tags += ["appliance", "fridge"]
    else:
        req, con, obj, tip, material, mtags = _cost(p["cost"])
    placement = FLOOR
    if kind == "wall":
        obj, placement = dict(WALKTHROUGH), WALL
        tags += ["wall-decor", "walkthrough"]
    elif kind in ("tt", "floor"):
        obj = dict(WALKTHROUGH)
        tags += ["decoration", "walkthrough"] + (["table-top"] if kind == "tt" else [])
    elif kind == "ttcont":
        # note 101: Black Desk Shelf Rack = a table-top container (sits on a table / counter, walk-through, holds items; fill overlays
        # registered by dylan_more_data.write_overlay_lua; Reinforced version through the "reinforce" tag)
        obj = dict(WALKTHROUGH)
        tags += ["container", "table-top", "decoration", "walkthrough"]
    elif kind == "slab":
        # diorama block (note 99, user): no collision on any side, but still a table surface the models raise to
        obj = dict(WALKTHROUGH)
        tags += ["decoration", "table", "walkthrough"]
    elif kind == "solid":
        obj = dict(SOLID)
        tags += ["decoration"]
    elif kind == "cont":
        obj = dict(obj or SOLID)
        obj["blockAllSquare"] = True       # note 99: the source piece's object (locker / crate) has no such flag
        tags += ["container", "reinforce"]
    geometry = _geometry(p)
    native = None
    func = p.get("func")
    if func == "tv":
        # working TV on tiles in KBWCommunityTVScreens (screens at +16 / +32 / +48); cost = the Dylan CRT Television
        # (file 53), the working TV it copies; object / tooltip from it too
        req, con, obj, tip, material, mtags = _cost("elec")
        geometry = {f: {"layers": [{"rows": [[s]]}]} for f, s in dylan_tv_face_sprites(p["slug"]).items()}
        native, cat, sub = {"type": "television"}, "Appliances", "Radios & TVs"
        tags += ["television", "appliance"]
    elif func == "radio":
        # nativeObject radio (IsoRadio from the tile's signal=radio); cost = VE's ValuTech Radio
        req, con, obj, tip, material, mtags = _ve_radio()
        native, cat, sub = {"type": "radio"}, "Appliances", "Radios & TVs"
        tags += ["radio", "appliance"]
    elif func == "ham":
        # note 117: nativeObject radio on a tile with CustomItem Base.HamRadio1 (two-way); cost = VE's Premium Technologies Ham Radio
        req, con, obj, tip, material, mtags = _ve_radio(VE_HAM_ID)
        native, cat, sub = {"type": "radio"}, "Appliances", "Radios & TVs"
        tags += ["radio", "ham-radio", "appliance"]
    elif func in ("lamp", "spot", "lantern"):
        # nativeObject lightSwitch (light from the tile's lightR/G/B + LightRadius, no lit art); cost = the TikiTown
        # lamps' (VE's basic light setup), a metal pipe more for the stand
        req, con = TL._req(pipes=1 if func == "spot" else 0), copy.deepcopy(TL.CONSTRUCTION)
        obj, tip = {"isProp": True, "dismantable": True, "blockAllSquare": False}, "Tooltip_KBW_Shared_TableLamp"
        material, mtags = "Electronics", ["Electronics", "Metal"]
        if func == "lantern":                     # note 101: wooden paper lantern, lit by the floor-lamp light setup
            material, mtags = "Wood", ["Wood", "Electronics"]
        native, cat, sub = {"type": "lightSwitch"}, "Lighting", ("Table Lamps" if func == "lamp" else "Floor Lamps")
        tags += ["lighting", "electrical"]
        # note 99: now on KBWCommunityStore copies WITH lit art (HasLightOnSprite -> KBWCommunityStore_on_<i>); the IceShell
        # copies of these tiles stay where they are, unused (indexes never move)
        import store_data as SD
        sp = next(q for q in SD.PIECES if q["slug"] in ("elec." + p["slug"], "rf." + p["slug"]))
        geometry = {f: {"layers": [{"rows": [[SD.copy_name(k) for k in row] for row in rows]}]}
                    for f, rows in sp["faces"].items()}
    elif func == "record":
        # decoration + optional-mod behaviour (KBWCommunity_DylanOptional.lua); cost = Lifestyle's gramophone recipe
        r, time, xp = _lifestyle_gramophone()
        req = {"inputs": r["inputs"], "skills": r["skills"]}
        con = dict(con, time=time, xp={"Electricity": xp})
        tip = None                                  # not the television tooltip of the cost class
        tags += ["lifestyle-hobbies-optional"]
    st = {"id": "built", "geometry": {"faces": geometry}, "requirements": req, "construction": con, "object": obj}
    if native:
        st["nativeObject"] = native
    if kind in ("cont", "ttcont"):
        st["container"] = {"type": p["cont"][0], "capacity": p["cont"][1]}
    first = next(iter(p["faces"].values()))[0][0]
    icon = dylan_more_copy_name(p["sheet"], first)
    if func in ("tv", "lamp", "spot", "lantern"):
        icon = next(iter(geometry.values()))["layers"][0]["rows"][0][0]
    b = {"id": bid, "allowSpriteReuse": True, "translationKey": "IGUI_" + bid.replace(".", "_"),
         "displayName": p["name"], "category": cat, "subcategory": sub, "material": material,
         "materialTags": mtags, "iconSprite": icon,
         "placement": dict(placement), "tags": tags, "stages": [st]}
    if tip:
        b["tooltipKey"] = tip
    if p["group"]:
        g = p["group"]
        b["group"] = {"id": g["id"], "name": g["name"], "translationKey": "IGUI_" + g["id"].replace(".", "_") + "_group",
                      "level": p["level"]}
    return b


SOURCES = {"diorama": "Dylan DylansDiorama01 (Community pack): diorama blocks, space / primitive models, posters",
           "electronics": "Dylan DylansElectronics01 (Community pack): computers, printers, radios, vacuum cleaners, fridge ...",
           "future": "Dylan DylansFutureRoom01 tiles 4-11 (Community pack): plant pod, delivery robot, low table, chair",
           "furniture": "Dylan DylansRandomFurniture01-04 (Community pack): pet beds, cradles, safes, machines, lab / radio gear"}
CATEGORY = {"diorama": "Decorations and Landscaping", "electronics": "Furniture and Appliances",
            "future": "Furniture and Appliances", "furniture": "Furniture and Appliances"}


def main():
    total = 0
    for key, fn in D.FILES.items():
        out = [build_piece(p) for p in D.PIECES if p["file"] == key and not p["retired"]]
        if key == "furniture":
            # note 101: the lanterns are lamps on KBWCommunityStore copies with lit art (store_data, appended): same ids as before
            import store_data as SD
            # user (2026-12-05): one tile in 10 colours, so ONE card "Lanterns" with the colours as levels (white first)
            lantern_card = dict(id="community.dylan.rf.lanterns", name="Lanterns")
            level = 0
            for sp in SD.PIECES:
                if sp["kind"] == "lantern":
                    level += 1
                    out.append(build_piece(dict(file="furniture", sheet=SD.R1, slug=sp["slug"][3:], name=sp["name"], cat=sp["cat"],
                                                sub=sp["sub"], faces={f: [[r[0][0][1]]] for f, r in sp["faces"].items()}, kind="floor",
                                                cost=sp["cost"], cont=None, group=lantern_card, level=level, surface=None, high=False,
                                                tags=[], retired=False, func="lantern")))
        ids = [b["id"] for b in out]
        assert len(ids) == len(set(ids)), "duplicate ids in %s" % fn
        doc = {"schemaVersion": 1, "category": CATEGORY[key],
               "source": ("%s on our copies (KBWCommunityIceShell_%d..). Generated by pz_craft_loops/dylan_more_sheets.py."
                          % (SOURCES[key], D.BASE)),
               "buildables": out}
        json.dump(doc, open(os.path.join(DELIV, fn), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
        print("wrote %s (%d buildables)" % (fn, len(out)))
        total += len(out)
    print("total", total, "pieces,", len(D.COPIES), "copies at", D.BASE, "..", D.BASE + len(D.COPIES) - 1)


if __name__ == "__main__":
    main()
