# -*- coding: utf-8 -*-
"""Note 99 audit of files 77-84 in the BUILT mod: solid pieces really block (tile props + object flags), walk-through pieces carry no
solidtrans, stacking (solid-on-solid) props, container types, edging, diorama, sign, low table. Prints a report, exits 1 on a failure.
Everything is read from the built output (definitions + .tiles), nothing from the generators."""
import glob
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kbw_tilepatch as k  # noqa: E402

MOD = r"c:\Users\josep\Kiro\zomboid\communitytilepack\mod\KnoxCommunityTilepack\42"
DEFS = os.path.join(MOD, "media", "KnoxBuildworks", "definitions")
FILES = ["77_community_dylan_diorama.json", "78_community_dylan_electronics.json", "79_community_dylan_future_room_more.json",
         "80_community_dylan_random_furniture.json", "81_community_dylan_store_bar_gun.json",
         "82_community_dylan_bookies_store.json", "83_community_dylan_garden_plants.json", "84_community_dylan_garden_decor.json"]
fails = []


def check(cond, msg):
    if not cond:
        fails.append(msg)
        print("FAIL:", msg)


def tile_index():
    idx = {}
    for tf in glob.glob(os.path.join(MOD, "media", "*.tiles")):
        _v, tsets, _o = k._parse(open(tf, "rb").read())
        for tn, t in tsets.items():
            for i, pr in enumerate(t[6]):
                idx["%s_%d" % (tn.decode(), i)] = {a.decode(): b.decode() for a, b in pr}
    return idx


def sprites(b):
    out = []
    for st in b["stages"]:
        for f in st["geometry"]["faces"].values():
            for layer in f["layers"]:
                for row in layer["rows"]:
                    out += [s for s in row if s]
    return out


def main():
    T = tile_index()
    solid_pieces, walk_pieces = [], []
    for fn in FILES:
        doc = json.load(open(os.path.join(DEFS, fn), encoding="utf-8"))
        for b in doc["buildables"]:
            st = b["stages"][0]
            obj = st.get("object") or {}
            sp = sprites(b)
            props = [T.get(s) for s in sp]
            check(all(p is not None for p in props), "%s: sprite without tile data %s" % (b["id"], [s for s in sp if s not in T][:2]))
            props = [p or {} for p in props]
            tags = b.get("tags", [])
            nat = (st.get("nativeObject") or {}).get("type")
            placement = b.get("placement", {}).get("kind")
            if obj.get("blockAllSquare") is True:
                solid_pieces.append(b["id"])
                for s, p in zip(sp, props):
                    check("BlocksPlacement" in p and "solidtrans" in p, "%s: solid piece, tile %s lacks BlocksPlacement/solidtrans %s" % (b["id"], s, sorted(p)))
            elif obj.get("canPassThrough") is True or obj.get("isProp"):
                walk_pieces.append(b["id"])
                if nat not in ("television",):
                    for s, p in zip(sp, props):
                        if "solidtrans" in p and not st.get("container") and "fridge" not in tags:
                            check(False, "%s: walk-through piece but tile %s has solidtrans" % (b["id"], s))
            else:
                print("NOTE: %s object=%s (neither solid nor walk-through flags)" % (b["id"], obj))
            if st.get("container"):
                check("container" in props[0], "%s: container stage but tile has no container prop" % b["id"])
                # note 101: a table-top container (Black Desk Shelf Rack) stands on a table and is walk-through
                check(obj.get("blockAllSquare") is True or "table-top" in tags, "%s: container not blockAllSquare" % b["id"])
    print("solid pieces:", len(solid_pieces), " walk-through / prop pieces:", len(walk_pieces))

    # --- issue 1: edging
    d84 = {b["id"]: b for b in json.load(open(os.path.join(DEFS, FILES[7]), encoding="utf-8"))["buildables"]}
    for slug in ("picket_fence",):     # the Short Wooden Divider is a hoppable fence again (note 102, other session)
        b = d84["community.dylan.garden." + slug]
        check(b["placement"]["kind"] != "wall", "edging %s still kind wall" % slug)
        for s in sprites(b):
            p = T[s]
            check(not any(x in p for x in ("wall", "WallN", "WallW", "HoppableN", "HoppableW", "solidtrans", "BlocksPlacement")), "%s tile %s %s" % (slug, s, sorted(p)))
        check(b["stages"][0]["object"].get("canPassThrough") is True and b["stages"][0]["object"].get("hoppable") is None, slug)
    # --- issue 12
    for slug in ("wheelbarrow", "step_ladder", "bicycle_orange", "bicycle_red", "bicycle_green"):
        b = d84["community.dylan.garden." + slug]
        check(b["stages"][0]["object"].get("blockAllSquare") is False and b["stages"][0]["object"].get("canPassThrough") is True, slug)
        for s in sprites(b):
            check("solidtrans" not in T[s], "%s %s solidtrans" % (slug, s))
    # --- issue 9: diorama bases
    d77 = json.load(open(os.path.join(DEFS, FILES[0]), encoding="utf-8"))["buildables"]
    bases = [b for b in d77 if "table" in b.get("tags", [])]
    check(len(bases) == 16, "diorama bases %d" % len(bases))
    for b in bases:
        for s in sprites(b):
            p = T[s]
            check("IsTable" in p and p.get("Surface") == "21" and "solidtrans" not in p and "BlocksPlacement" in p, "%s %s %s" % (b["id"], s, sorted(p)))
        o = b["stages"][0]["object"]
        check(o.get("blockAllSquare") is False and o.get("canPassThrough") is True, b["id"])
    models = [b for b in d77 if "table-top" in b.get("tags", [])]
    check(len(models) == 18, "diorama models %d" % len(models))
    for b in models:
        for s in sprites(b):
            p = T[s]
            check({"IsTableTop", "IsSurfaceOffset", "IsMoveAble"} <= set(p) and p.get("Surface") == "21", "%s %s" % (b["id"], sorted(p)))
            check(s in k._TABLETOP_SPRITES, "%s not on the table-top list" % s)
    # --- issue 6: low table
    d79 = {b["id"]: b for b in json.load(open(os.path.join(DEFS, FILES[2]), encoding="utf-8"))["buildables"]}
    lt = d79["community.dylan.future_room_more.black_low_table"]
    faces = lt["stages"][0]["geometry"]["faces"]
    check(set(faces) == {"W", "N"}, "low table faces %s" % list(faces))
    check(len(faces["W"]["layers"][0]["rows"]) == 2 and len(faces["N"]["layers"][0]["rows"][0]) == 2, "low table shape")
    print("low table:", json.dumps({f: v["layers"][0]["rows"] for f, v in faces.items()}))
    # --- issue 10: sign
    d82 = {b["id"]: b for b in json.load(open(os.path.join(DEFS, FILES[5]), encoding="utf-8"))["buildables"]}
    sign = d82["community.dylan.store.bookies_sign"]
    for s in sprites(sign):
        check("IsHigh" in T[s], "bookies sign tile %s not IsHigh" % s)
    # --- issue 11: neon
    d81 = {b["id"]: b for b in json.load(open(os.path.join(DEFS, FILES[4]), encoding="utf-8"))["buildables"]}
    for s in sprites(d81["community.dylan.store.neon_beer_sign"]):
        check("HasLightOnSprite" in T[s] and "lightswitch" in T[s], s)
    # --- issue 2: lamps
    d78 = {b["id"].rsplit(".", 1)[1]: b for b in json.load(open(os.path.join(DEFS, FILES[1]), encoding="utf-8"))["buildables"]}
    for slug in ("tripod_lamp", "spotlight"):
        b = d78[slug]
        for s in sprites(b):
            p = T[s]
            check(s.startswith("KBWCommunityStore_"), "%s still on %s" % (slug, s))
            check({"lightswitch", "HasLightOnSprite", "lightR", "lightG", "lightB", "LightRadius"} <= set(p), "%s %s %s" % (slug, s, sorted(p)))
            check("KBWCommunityStore_on_" + s.rsplit("_", 1)[1] in T, "no lit twin of " + s)
        check(b["stages"][0]["nativeObject"] == {"type": "lightSwitch"}, slug)
    # --- issue 4: container titles
    tr = json.load(open(os.path.join(MOD, "media", "lua", "shared", "Translate", "EN", "IG_UI.json"), encoding="utf-8"))
    vanilla = json.load(open(r"C:\Program Files (x86)\Steam\steamapps\common\ProjectZomboid\media\lua\shared\Translate\EN\IG_UI.json", encoding="utf-8-sig"))
    types = set()
    for fn in FILES:
        for b in json.load(open(os.path.join(DEFS, fn), encoding="utf-8"))["buildables"]:
            c = b["stages"][0].get("container")
            if c:
                types.add(c["type"])
    print("container types in files 77-84:", sorted(types))
    for t in types:
        key = "IGUI_ContainerTitle_" + t
        check(key in vanilla or key in tr, "no container title string for " + t)
    print("IGUI_ContainerTitle_safe:", tr.get("IGUI_ContainerTitle_safe"))
    # --- note 103: garden files 83 / 84. Every square-filling piece carries BlocksPlacement on every tile (Knox's solid-on-solid check
    # then refuses a second piece on the square); table-top pieces are complete table-top pieces. Exempt (intended to share a square):
    # wall pieces, the Garden Picket Fence edging and the Short Wooden Divider fence.
    exempt = {"community.dylan.garden.picket_fence", "community.dylan.garden.wooden_divider"}
    n_tt = n_full = 0
    for fn in FILES[6:]:
        for b in json.load(open(os.path.join(DEFS, fn), encoding="utf-8"))["buildables"]:
            if b["id"] in exempt or "wall-decor" in b.get("tags", []):
                continue
            ps = [T[s] for s in sprites(b)]
            if "table-top" in b.get("tags", []):
                n_tt += 1
                for s, p in zip(sprites(b), ps):
                    check({"IsTableTop", "IsSurfaceOffset", "Surface", "IsMoveAble", "BlocksPlacement"} <= set(p), "%s %s table-top props %s" % (b["id"], s, sorted(p)))
                    check("solidtrans" not in p and "IsLow" not in p, "%s %s table-top tile solid / low" % (b["id"], s))
                    check(s in k._TABLETOP_SPRITES, "%s %s not on the table-top list" % (b["id"], s))
                check(b["placement"].get("kind") == "object", b["id"])
            else:
                n_full += 1
                for s, p in zip(sprites(b), ps):
                    check("BlocksPlacement" in p, "%s %s: no BlocksPlacement (can be stacked endlessly)" % (b["id"], s))
    print("garden: table-top pieces %d, square-filling pieces %d" % (n_tt, n_full))
    # note 103: the five catalogue cards of file 83 (user)
    cards = {}
    for b in json.load(open(os.path.join(DEFS, FILES[6]), encoding="utf-8"))["buildables"]:
        if b.get("group"):
            cards.setdefault(b["group"]["name"], []).append(b["id"].rsplit(".", 1)[1])
    for name in ("Plant Displays", "Potted Plants", "Flower Barrels", "Plant Crates", "Raised Garden Beds"):
        check(name in cards, "missing card " + name)
        print("card %-20s %d: %s" % (name, len(cards.get(name, [])), ", ".join(cards.get(name, []))))
    print("FAILS:", len(fails))
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
