# -*- coding: utf-8 -*-
"""Generate 85_community_dirkies_furniture_more.json (user, 2026-12-14): everything on Dirkies' furniture_more_ddd_01 and
furniture_seating_outdoor_ddd_01 (Community pack). Nothing built any of their tiles before (checked: our files, WE, Knox).

Geometry: each tile sits at its own SpriteGridPos (dx, dy); Knox face from the pack Facing, as Knox VE does it
(Facing S -> N face, E -> W, N -> S, W -> E: vanilla bathtub / toilets). Pack tiles, except the fixes below.

Pack data fixes (Community tile patch, kbw_tilepatch._PATCH_GROUPS / _PATCH_OVERRIDES; they also apply to map-placed copies):
  * every bed model is "Swikea Bed" and every 2-tile table "Large Dark Table" in one group per facing, so the engine's sprite
    grid for e.g. "Swikea Bed W" holds four beds at the same positions. Each model gets its own GroupName (BED_MODELS,
    TABLE_COLOURS). Two broken positions fixed: 71 (W) 1,1 -> 1,0 and 102 (E, bunk bed) 0,3 -> 1,0.
  * the bath's N / W tiles (4-7) lack the water of its S / E tiles (0-3): waterAmount / waterMaxAmount 100 + waterPiped added.
NOT tested in game.
"""
import copy
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kbw_tilepatch as k   # noqa: E402

OUT = r"c:\Users\josep\Kiro\zomboid\communitytilepack\deliverables\85_community_dirkies_furniture_more.json"
FM, SO = "furniture_more_ddd_01", "furniture_seating_outdoor_ddd_01"
NS = "community.dirkies.furniture_more."
KNOX_FACE = {"S": "N", "E": "W", "N": "S", "W": "E"}

# beds: the pack's SpriteGridPos are mostly transposed or scrambled, so each layout is read from composites of every
# permutation (_bed_solve.py, _tiki_batch/bed_pt.png, perm2.png; 2026-12-14). (slug, name, group name, {Facing: [(tile, x, y)]})
def _t(*cells):
    return [tuple(c) for c in cells]


BEDS = [
    ("slat_single", "Black Slat Single Bed", "Black Slat Single",
     {"S": _t((65, 0, 0), (64, 0, 1)), "E": _t((66, 0, 0), (67, 1, 0))}),
    ("wood_single_black", "Wooden Single Bed (Black Sheets)", "Wooden Single",
     {"S": _t((73, 0, 0), (72, 0, 1)), "E": _t((74, 0, 0), (75, 1, 0))}),
    ("slat_double", "Black Slat Double Bed", "Black Slat Double",
     {"N": _t((69, 0, 0), (71, 1, 0), (68, 0, 1), (70, 1, 1)), "W": _t((78, 0, 0), (79, 1, 0), (76, 0, 1), (77, 1, 1))}),
    ("dark_double", "Dark Wood Double Bed", "Dark Wood Double",
     {"E": _t((82, 0, 0), (83, 1, 0), (80, 0, 1), (81, 1, 1)), "N": _t((85, 0, 0), (87, 1, 0), (84, 0, 1), (86, 1, 1)),
      "S": _t((89, 0, 0), (91, 1, 0), (88, 0, 1), (90, 1, 1)), "W": _t((94, 0, 0), (95, 1, 0), (92, 0, 1), (93, 1, 1))}),
    ("wood_single_blue", "Wooden Single Bed (Light Blue Sheets)", "Light Wood Single",
     {"S": _t((96, 0, 0), (97, 1, 0)), "E": _t((99, 0, 0), (98, 0, 1))}),
    ("bunk_green", "Green Bunk Bed", "Green Bunk",
     {"N": _t((100, 0, 0), (101, 1, 0)), "E": _t((103, 0, 0), (102, 0, 1))}),
    ("wood_double_blue", "Wooden Double Bed (Blue Sheets)", "Wooden Double",
     {"W": _t((106, 0, 0), (107, 1, 0), (104, 0, 1), (105, 1, 1)), "S": _t((109, 0, 0), (111, 1, 0), (108, 0, 1), (110, 1, 1)),
      "E": _t((114, 0, 0), (115, 1, 0), (112, 0, 1), (113, 1, 1)), "N": _t((117, 0, 0), (119, 1, 0), (116, 0, 1), (118, 1, 1))}),
]
# legacy view for the composite scripts: (slug, name, tiles, group)
BED_MODELS = [(s, n, [c[0] for cs in f.values() for c in cs], g) for s, n, g, f in BEDS]
GRID_FIX = {}
# tables: (first tile, colour); first = the 1-tile table, +1..+4 the 2-tile table (E 0,1 / 0,0, S 0,0 / 1,0)
TABLE_COLOURS = [(8, "Red"), (16, "Blue"), (24, "Oak"), (32, "Green"), (40, "Teal")]
CHAIRS = [((37, 45, 46, 47), "Blue"), ((48, 49, 50, 51), "Green"), ((52, 53, 54, 55), "Tan"),
          ((56, 57, 58, 59), "Burgundy"), ((60, 61, 62, 63), "Teal")]
TOILETS = [("low_tank", "Fancy Toilet", (13, 14, 15, 21)), ("high_tank", "Fancy High-Tank Toilet", (22, 23, 29, 30))]
BATH = range(0, 8)
BATH_WATER = [(b"waterAmount", b"100"), (b"waterMaxAmount", b"100"), (b"waterPiped", b"")]
# outdoor seating: the pack gives these no Facing; orientation read from the art (W, N, E, S)
# the deck chair is ONE 2-tile object (user 2026-12-14); Knox face -> rows (y) of tiles (x), from _deck_solve.png
DECK_CHAIR_2 = {"N": [[1], [0]], "W": [[2, 3]], "S": [[5], [4]], "E": [[6, 7]]}
GARDEN_ARMCHAIR = {"N": 8, "W": 9, "S": 10, "E": 11}


def patch_groups():
    """(add groups, overrides) for kbw_tilepatch's Community patch."""
    adds = [(FM, set(range(4, 8)), list(BATH_WATER), set())]
    ov = {}
    for _slug, _n, gname, faces in BEDS:
        for facing, cells in faces.items():
            for i, x, y in cells:
                ov.setdefault(i, []).extend([(b"GroupName", gname.encode()), (b"Facing", facing.encode()),
                                             (b"SpriteGridPos", ("%d,%d" % (x, y)).encode())])
    for first, colour in TABLE_COLOURS:
        for i in range(first + 1, first + 5):
            ov.setdefault(i, []).append((b"GroupName", ("Large %s" % colour).encode()))
    for i, v in GRID_FIX.items():
        ov.setdefault(i, []).append((b"SpriteGridPos", v.encode()))
    return adds, [(FM, ov)]


def _props():
    _v, ts, _o = k._parse(open(os.path.join(os.path.dirname(k._COMMUNITY_TILES), "diederikv_tile_def.tiles"), "rb").read())
    return {sh: [{a.decode(): b.decode() for a, b in t} for t in ts[sh.encode()][6]] for sh in (FM, SO)}


def _grid(p, i):
    return tuple(int(x) for x in GRID_FIX.get(i, p[i].get("SpriteGridPos", "0,0")).split(","))


def grid_faces(p, sheet, tiles):
    """{Knox face: layer rows} from each tile's Facing + SpriteGridPos."""
    by = {}
    for i in tiles:
        by.setdefault(KNOX_FACE[p[i]["Facing"]], {})[_grid(p, i)] = "%s_%d" % (sheet, i)
    out = {}
    for f, cells in by.items():
        w = max(x for x, _y in cells) + 1
        h = max(y for _x, y in cells) + 1
        assert len(cells) == w * h, (sheet, f, cells)
        out[f] = {"layers": [{"rows": [[cells[(x, y)] for x in range(w)] for y in range(h)]}]}
    return out


def _one(faces):
    return {f: {"layers": [{"rows": [["%s_%d" % s]]}]} for f, s in faces.items()}


def _hammer():
    return {"id": "tool_hammer", "role": "tool", "mode": "keep", "resourceType": "Item", "tags": ["base:hammer"], "amount": 1}


def _mat(n, item, amount):
    return {"id": "source_material_%d" % n, "role": "material", "mode": "consume", "resourceType": "Item",
            "items": [item], "amount": amount}


def _wood(planks, nails, skill, time, xp):
    return ({"inputs": [_hammer(), _mat(1, "Base.Plank", planks), _mat(2, "Base.Nails", nails)], "skills": {"Woodwork": skill}},
            {"time": time, "timedAction": "BuildWoodenStructureSmall", "completionSound": "BuildWoodenStructureLarge",
             "xp": {"Woodwork": xp}, "category": "Carpentry"})


def _b(slug, name, cat, sub, faces, req, con, obj, material="Wood", group=None, level=None, tags=()):
    first = next(iter(faces.values()))["layers"][0]["rows"][0][0]
    b = {"id": NS + slug, "allowSpriteReuse": True, "translationKey": "IGUI_" + (NS + slug).replace(".", "_"),
         "displayName": name, "category": cat, "subcategory": sub, "material": material, "materialTags": [material],
         "iconSprite": first, "placement": {"kind": "object", "requiresFloor": True},
         "tags": ["community-tilepack", "dirkies"] + list(tags),
         "stages": [{"id": "built", "geometry": {"faces": faces}, "requirements": req, "construction": con, "object": obj}]}
    if group:
        b["group"] = dict(group, level=level)
    return b


def _group(slug, name):
    return {"id": NS + slug, "name": name, "translationKey": "IGUI_%s_group" % (NS + slug).replace(".", "_")}


def _ve(id_suffix):
    import pump_sinks as ps
    doc = json.load(open(os.path.join(ps.VE, "bathroom.json"), encoding="utf-8-sig"))
    b = copy.deepcopy(next(x for x in doc["buildables"] if x["id"] == ps.VE_PREFIX + id_suffix))
    for kk, v in ps._templates().get(b.pop("extends", None), {}).items():
        b.setdefault(kk, copy.deepcopy(v))
    return b


def build_document():
    p = _props()[FM]
    out = []
    furn = ("Furniture and Appliances", "Beds")
    obj = {"isThumpable": True, "dismantable": True}
    g = _group("beds", "Dirkies Beds")
    for lvl, (slug, name, _gn, layout) in enumerate(BEDS, 1):
        big = len(next(iter(layout.values()))) == 4
        req, con = _wood(12 if big else 8, 8 if big else 6, 5, 300 if big else 240, 60 if big else 50)
        if slug.startswith("bunk"):
            req, con = _wood(14, 10, 5, 360, 60)
        faces = {}
        for facing, cells in layout.items():
            w, h = max(c[1] for c in cells) + 1, max(c[2] for c in cells) + 1
            at = {(x, y): "%s_%d" % (FM, i) for i, x, y in cells}
            faces[KNOX_FACE[facing]] = {"layers": [{"rows": [[at[(x, y)] for x in range(w)] for y in range(h)]}]}
        out.append(_b("bed_" + slug, name, furn[0], furn[1], faces, req, con, dict(obj), group=g,
                      level=lvl, tags=["bedroom"]))
    g = _group("tables", "Dirkies Dining Tables")
    lvl = 0
    for first, colour in TABLE_COLOURS:
        lvl += 1
        req, con = _wood(3, 4, 3, 150, 30)
        out.append(_b("table_%s" % colour.lower(), "%s Dining Table" % colour, "Furniture and Appliances", "Tables",
                      _one({"W": (FM, first)}), req, con, dict(obj), group=g, level=lvl, tags=["table"]))
        lvl += 1
        req, con = _wood(5, 6, 3, 200, 40)
        out.append(_b("table_%s_large" % colour.lower(), "Large %s Dining Table (2 Wide)" % colour, "Furniture and Appliances",
                      "Tables", grid_faces(p, FM, range(first + 1, first + 5)), req, con, dict(obj), group=g, level=lvl,
                      tags=["table"]))
    g = _group("chairs", "Dirkies Dining Chairs")
    for lvl, (tiles, colour) in enumerate(CHAIRS, 1):
        req, con = _wood(2, 2, 2, 120, 20)
        faces = {KNOX_FACE[p[i]["Facing"]]: {"layers": [{"rows": [["%s_%d" % (FM, i)]]}]} for i in tiles}
        assert len(faces) == 4
        out.append(_b("chair_%s" % colour.lower(), "%s Dining Chair" % colour, "Furniture and Appliances", "Seating",
                      faces, req, con, dict(obj, canPassThrough=True), group=g, level=lvl, tags=["chair"]))
    # bathroom: Knox VE's Deluxe Bathtub / Fancy Toilet (plumbed, same recipe and magazine)
    ve = _ve("deluxe_bathtub")
    st = ve["stages"][0]
    bath = _b("bath_deluxe", "Large Deluxe Bathtub", ve["category"], ve["subcategory"], grid_faces(p, FM, BATH),
              st["requirements"], copy.deepcopy(ve["construction"]), dict(st["object"]), material="Metal", tags=["bathroom"])
    out.append(bath)
    ve = _ve("fancy_toilet")
    st = ve["stages"][0]
    g = _group("toilets", "Dirkies Fancy Toilets")
    for lvl, (slug, name, tiles) in enumerate(TOILETS, 1):
        faces = {KNOX_FACE[p[i]["Facing"]]: {"layers": [{"rows": [["%s_%d" % (FM, i)]]}]} for i in tiles}
        assert len(faces) == 4, faces
        out.append(_b("toilet_" + slug, name, ve["category"], ve["subcategory"], faces, copy.deepcopy(st["requirements"]),
                      copy.deepcopy(ve["construction"]), dict(st["object"]), material="Metal", group=g, level=lvl,
                      tags=["bathroom"]))
    # outdoor seating
    g = _group("outdoor_seating", "Dirkies Garden Seating")
    fabric = {"id": "source_material_3", "role": "consumable", "mode": "drain", "resourceType": "Item",
              "items": ["Base.FabricRoll_Cotton"], "amount": 1, "uses": 4}
    req, con = _wood(2, 2, 2, 120, 20)
    req["inputs"].append(fabric)
    # one 2-tile deck chair (user, in game 2026-12-14: the chair and the "reclined" one are the two ends of one object);
    # layout per facing read from renders of every arrangement (_deck_solve.py)
    deck = {f: {"layers": [{"rows": [["%s_%d" % (SO, i) for i in row] for row in rows]}]} for f, rows in DECK_CHAIR_2.items()}
    for i in req["inputs"]:
        if i["id"] in ("source_material_1", "source_material_2"):
            i["amount"] *= 2
    out.append(_b("deck_chair", "Red Striped Deck Chair (2 Tile)", "Furniture and Appliances", "Outdoor Seating",
                  deck, req, dict(con, time=180), dict(obj, canPassThrough=True), group=g,
                  level=1, tags=["chair", "outdoor"]))
    req, con = _wood(3, 4, 3, 150, 30)
    req["inputs"].append(_mat(3, "Base.MetalBar", 2))
    out.append(_b("garden_armchair", "Garden Armchair", "Furniture and Appliances", "Outdoor Seating",
                  _one({f: (SO, i) for f, i in GARDEN_ARMCHAIR.items()}), req, con, dict(obj), group=g, level=3,
                  tags=["chair", "outdoor"]))
    return {"schemaVersion": 1, "category": "Furniture and Appliances",
            "source": ("Dirkies furniture_more_ddd_01 + furniture_seating_outdoor_ddd_01 (Community pack): beds, dining tables, "
                       "chairs, deluxe bathtub, fancy toilets, garden seating. Generated by pz_craft_loops/dirkies_furniture_more.py."),
            "buildables": out}


def use_recut_copies(doc):
    """Beds, bathtub and 2-wide tables on the re-cut IceShell copies (note 148, dirkies_fm_copies): every pack sprite of a
    multi-tile face -> its copy (icons too). In place; returns the sprites swapped."""
    import re
    import dirkies_fm_copies as dfm
    names = {"%s_%d" % (FM, i): dfm.copy_name(i) for i in dfm.COPY_SRC}
    pat = re.compile(r'"(%s_\d+)"' % FM)
    n = 0
    for j, b in enumerate(doc["buildables"]):
        s = json.dumps(b)
        s2 = pat.sub(lambda m: '"%s"' % names.get(m.group(1), m.group(1)), s)
        if s2 != s:
            n += sum(1 for m in pat.finditer(s) if m.group(1) in names)
            doc["buildables"][j] = json.loads(s2)
    return n


def main():
    doc = build_document()
    print("re-cut copies used: %d sprites" % use_recut_copies(doc))
    ids = [b["id"] for b in doc["buildables"]]
    assert len(ids) == len(set(ids))
    json.dump(doc, open(OUT, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    print("wrote %s (%d buildables)" % (OUT, len(ids)))


if __name__ == "__main__":
    main()
