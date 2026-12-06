# -*- coding: utf-8 -*-
"""Generate 54_tikitown_railings.json (user, 2026-12): Drazion's fixtures_railings_tterika_01 as railings.
No addon builds this sheet (zomboid/railings/RAILING_MAP.md). Tiles 16-117 are a recolour of vanilla
fixtures_railings_01 (shape match 1.00), so each piece copies the KBW Vanilla Expanded definition for the
same vanilla shape (recipe, knowledge magazine, object flags, placement) with our sprites swapped in, and
WE's catalogue category from its 99_catalogue_finish.json patch.

Stair railing: ONE piece, two layers, as KBW VE's Wooden Stair Railing: the 3-tile rail on the stair
squares and the 2-tile upper part one level up over the first two of them. requiresFloor false, so the
upper end needs no floor (zomboid/TODO_stair_railings.md). WE's own vanilla railings split these into two
pieces with requiresFloor true. Checked by rendering (zomboid/railings/_align_brown.png): the handrail
only joins with the upper part over rows / columns 0-1. All five finishes (and tikitown_railings_02)
have the same tile order; renders in zomboid/railings/_stair_check_*.png (pz_craft_loops/_railing_render.py).

Cost: the stair railing takes the cost of the VE stair railing that matches the finish (wooden, white
wooden, metal), the other pieces the cost of the VE piece they clone. The geometry of every stair railing
is the wooden one's (VE's metal one lists its tiles in another order).

tikitown_railings_more.py reuses the helpers here for tikitown_railings_02 / _01 (file 55).
NOT yet tested in game.
"""
import copy
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

SHEET = "fixtures_railings_tterika_01"
OUT = r"c:\Users\josep\Kiro\zomboid\tikitown\54_tikitown_railings.json"
PREFIX = "worldessentials.tikitown.railing_"
W = r"C:\Program Files (x86)\Steam\steamapps\workshop\content\108600"
VE_FENCING = W + r"\3772269882\mods\KnoxBuildworks_Vanilla_Expanded\42\media\KnoxBuildworks\definitions\fencing.json"
WE_CATALOGUE = (W + r"\3733324672\mods\World Essentials - Knox Buildworks Expansion\42\media\KnoxBuildworks"
                r"\definitions\99_catalogue_finish.json")
VE = "kbw.vanillaexpanded.fencing."
STAIR_LAYOUT = "stair_railings.wooden_stair_railing"   # geometry source for every stair railing


def _stair(a, b, c, d):
    """Roles of the wooden stair railing's sprites (vanilla 80-84 / 97-101) -> tiles: 3-tile W starts at a,
    2-tile W at b, 2-tile N at c, 3-tile N at d."""
    return {80: a, 81: a + 1, 82: a + 2, 83: b, 84: b + 1, 97: c, 98: c + 1, 99: d, 100: d + 1, 101: d + 2}


def _run(slug, label, ve, faces, **kw):
    p = {"slug": slug, "label": label, "ve": ve, "faces": faces}
    p.update(kw)
    return p


def _landing(white, w_top, n_top, w1, n1, corner, post, w2, n2):
    """The flat pieces of the wood-rail finishes (vanilla 85/96, 88/89, 90, 91, 92/93)."""
    pre = "white_wooden_" if white else "wooden_"
    return [
        _run("stair_top", "Stair Top Railing", "railing." + pre + "railing_4", {"W": w_top, "N": n_top}),
        _run("landing", "Landing Railing", "railing." + pre + "railing_2", {"W": w1, "N": n1}),
        _run("landing_corner", "Landing Railing Corner", "railing." + pre + "railing_corner", {"W": corner},
             drop=("cornerSprite",)),
        _run("landing_post", "Landing Railing Post", "railing." + pre + "railing_post_2", {"W": post}),
        _run("landing_end", "Landing Railing End", "railing." + pre + "railing_3", {"W": w2, "N": n2}),
    ]


# finish -> name; stair tiles; the other pieces (VE id they clone, tile per face)
FINISHES = {
    "darkbrown": {
        "name": "Dark Brown Wood", "enabled": True,
        "stair_ve": "stair_railings.wooden_stair_railing", "stair": _stair(16, 19, 24, 26),
        "pieces": [
            # porch / deck railing: W run 8, N run 9; with a tall post: W 10, N 11
            _run("railing", "Railing", "railing.wooden_railing", {"W": 8, "N": 9}, drop=("cornerSprite",), pillar=0),
            _run("railing_post", "Railing with Tall Post", "railing.wooden_railing_with_tall_post", {"W": 10, "N": 11}),
            # tall posts by corner (feet measured: 0 back, 1 left, 2 right, 3 front)
            _run("post", "Railing Tall Post", "railing.wooden_railing_tall_post", {"W": 0, "E": 1, "N": 2, "S": 3}),
        ],
    },
    "white": {
        "name": "White Wood", "enabled": True,
        "stair_ve": "stair_railings.white_wooden_stair_railing", "stair": _stair(32, 35, 40, 42),
        "pieces": [
            _run("railing", "Railing", "railing.white_wooden_railing", {"W": 12, "N": 13}, drop=("cornerSprite",), pillar=4),
            _run("railing_post", "Railing with Tall Post", "railing.white_wooden_railing_with_tall_post", {"W": 14, "N": 15}),
            _run("post", "Railing Tall Post", "railing.white_wooden_railing_tall_post", {"W": 4, "E": 5, "N": 6, "S": 7}),
        ],
    },
    "woodwhite": {
        "name": "Wood and White", "enabled": True,
        "stair_ve": "stair_railings.white_wooden_stair_railing", "stair": _stair(48, 51, 65, 67),
        "pieces": _landing(True, 53, 64, 56, 57, 58, 59, 60, 61) + [
            # 54 (W) / 70 (N): a one-tile diagonal rail ending in a white post (partial pieces of the stair rail);
            # a stub, so it clones the pass-through post, not a hoppable run
            _run("stair_stub", "Stair Rail Stub", "railing.white_wooden_railing_post_2", {"W": 54, "N": 70}),
        ],
    },
    "darkwood": {
        "name": "Dark Wood", "enabled": True,
        "stair_ve": "stair_railings.wooden_stair_railing", "stair": _stair(72, 75, 89, 91),
        "pieces": _landing(False, 77, 88, 80, 81, 82, 83, 84, 85),
    },
    # grey metal: stair railing here; its flat pieces (104-112 = vanilla 48-56) clone WE's own "Stair Fence"
    # definitions (not in VE), see METAL_PIECES / build_metal.
    "metal": {
        # flat pieces: see METAL_PIECES / build_metal below
        "name": "Grey Metal", "enabled": True,
        "stair_ve": "stair_railings.metal_stair_railing", "stair": _stair(96, 99, 113, 115),
        # the Stair Fence Sloped End (107 W / 112 N, METAL_PIECES) is this finish's stair top tile
        "stair_top_tiles": {"W": 107, "N": 112},
        "pieces": [],
    },
}


def s(sheet, i):
    return "%s_%d" % (sheet, i)


def _load():
    ve = {b["id"]: b for b in json.load(open(VE_FENCING, encoding="utf-8"))["buildables"]}
    cat = json.load(open(WE_CATALOGUE, encoding="utf-8-sig")).get("patches", {})
    return ve, cat


def _clone(ve, cat, ve_id, slug, finish, name, faces, drop_object=(), icon=None):
    src = ve[VE + ve_id]
    b = copy.deepcopy(src)
    b["id"] = PREFIX + finish + "_" + slug
    b["translationKey"] = "IGUI_WETiki_railing_%s_%s" % (finish, slug)
    b["displayName"] = name
    b["allowSpriteReuse"] = True
    patch = cat.get(VE + ve_id, {})
    b["category"] = patch.get("category", b.get("category"))
    b["subcategory"] = patch.get("subcategory", b.get("subcategory"))
    b["tags"] = ["tikitown", "drazion", "world-essentials", "railing", "tterika"]
    b.pop("group", None)
    st = b["stages"][-1]
    st["geometry"] = {"faces": faces}
    for k in drop_object:
        st.get("object", {}).pop(k, None)
    b["iconSprite"] = icon or faces[next(iter(faces))]["layers"][0]["rows"][0][0]
    return b


def _swap_layers(sheet, faces, roles):
    """VE geometry with vanilla sprites -> the same geometry with ours (roles: vanilla index -> ours)."""
    out = {}
    for f, fd in faces.items():
        layers = []
        for L in fd["layers"]:
            L2 = dict(L)
            L2["rows"] = [[s(sheet, roles[int(c.rsplit("_", 1)[1])]) for c in row] for row in L["rows"]]
            layers.append(L2)
        out[f] = {"layers": layers}
    return out


def _one(sheet, i):
    return {"layers": [{"rows": [[s(sheet, i)]]}]}


def build_finish(ve, cat, sheet, finish, F, stair_label="Stair Railing"):
    """The stair railing and the other pieces of one finish / colour."""
    n = F["name"]
    out = []
    layout = ve[VE + STAIR_LAYOUT]["stages"][-1]["geometry"]["faces"]
    roles = F["stair"]
    out.append(_clone(ve, cat, F["stair_ve"], "stair", finish, "%s %s" % (n, stair_label),
                      _swap_layers(sheet, layout, roles), icon=s(sheet, roles[80])))
    # Second stair railing that ends in the finish's Stair Top tile (user, 2026-11-30): the stair railing is one
    # two-level piece, so a separate Stair Top can't go where its upper end is. The Stair Top tile has its own last
    # sloped section plus the turn into the landing, so it replaces only the HIGHEST upper tile (W row 0 = vanilla
    # 84, N column 0 = vanilla 97); the other upper tile stays. Checked by render: zomboid/railings/_stairtop_final.png.
    top = next((p["faces"] for p in F["pieces"] if p["slug"] == "stair_top"), None) or F.get("stair_top_tiles")
    if top:
        # Grey Metal too (user, 2026-12): 107 / 112 are its stair top tiles; checked by render
        # zomboid/railings/_stairtop_metal.png (same sloped end + turn as the wood ones)
        faces = _swap_layers(sheet, layout, roles)
        faces["W"]["layers"][1]["rows"][0] = [s(sheet, top["W"])]
        faces["N"]["layers"][1]["rows"][0][0] = s(sheet, top["N"])
        out.append(_clone(ve, cat, F["stair_ve"], "stair_topend", finish,
                          "%s %s (Stair Top End)" % (n, stair_label), faces, icon=s(sheet, roles[80])))
    for p in F["pieces"]:
        b = _clone(ve, cat, p["ve"], p["slug"], finish, "%s %s" % (n, p["label"]),
                   {f: _one(sheet, i) for f, i in p["faces"].items()}, drop_object=p.get("drop", ()))
        if "pillar" in p:
            b["stages"][-1]["object"]["pillarSprite"] = s(sheet, p["pillar"])
        if p["slug"] == "stair_top":
            # it sits one level up, over the stairwell, where there's no floor (user, 2026-11-30)
            b["placement"]["requiresFloor"] = False
        out.append(b)
    return out


WE_FENCES = (W + r"\3733324672\mods\World Essentials - Knox Buildworks Expansion\42\media\KnoxBuildworks"
             r"\definitions\04_fences.json")
WE = "worldessentials.kbw.fixtures_railings_01_"

# Grey Metal flat pieces (tterika 104-112 = vanilla fixtures_railings_01 48-56). WE's own "Stair Fence" definitions
# (48 = style 1, 50 = style 3, 52 = style 2) are the cost / object source; floor requirement dropped like the stair
# railings; hoppable where the tile has HoppableW/N. Variant tiles (107 / 112 sloped end, 110 / 109 second run) have
# no Knox definition, so they clone style 1.
_F4 = lambda w, o: {"W": w, "N": o, "E": o, "S": o}
METAL_PIECES = [
    ("fence", "Stair Fence", "48", _F4(104, 105), True),
    ("fence_b", "Stair Fence B", "48", _F4(110, 109), True),
    ("fence_slope", "Stair Top Railing", "48", _F4(107, 112), True),
    ("fence_corner", "Stair Fence Corner", "52", {"W": 108, "N": 108, "E": 108, "S": 108}, True),
    ("fence_post", "Stair Fence Post", "50", {"W": 106, "N": 106}, False),
]


def build_metal(cat, ve):
    we = {b["id"]: b for b in json.load(open(WE_FENCES, encoding="utf-8-sig"))["buildables"]}
    ref = ve[VE + "stair_railings.metal_stair_railing"]
    patch = cat.get(VE + "stair_railings.metal_stair_railing", {})
    out = []
    for slug, label, num, faces, hop in METAL_PIECES:
        b = copy.deepcopy(we[WE + num])
        b["id"] = PREFIX + "metal_" + slug
        b["translationKey"] = "IGUI_WETiki_railing_metal_" + slug
        b["displayName"] = "Grey Metal " + label
        b["allowSpriteReuse"] = True
        b["category"] = patch.get("category", ref.get("category"))
        b["subcategory"] = patch.get("subcategory", ref.get("subcategory"))
        b["tags"] = ["tikitown", "drazion", "world-essentials", "railing", "tterika"]
        if b["placement"].get("kind") == "object":
            b["placement"]["requiresFloor"] = False
        if slug == "fence_slope":
            # the finish's stair top: sits one level up over the stairwell, like the wood ones
            b["placement"]["requiresFloor"] = False
        st = b["stages"][-1]
        st["geometry"] = {"faces": {f: _one(SHEET, i) for f, i in faces.items()}}
        if hop:
            st["object"]["hoppable"] = True
            st["object"]["blockAllSquare"] = False
        b["iconSprite"] = s(SHEET, faces["W"])
        out.append(b)
    return out


def build():
    ve, cat = _load()
    out = []
    for finish, F in FINISHES.items():
        if F.get("enabled"):
            out += build_finish(ve, cat, SHEET, finish, F)
    out += build_metal(cat, ve)
    return out


def main():
    out = build()
    ids = [b["id"] for b in out]
    assert len(ids) == len(set(ids))
    doc = {"schemaVersion": 1, "category": "Fences and Gates",
           "source": ("TikiTown fixtures_railings_tterika_01 (Drazion's Tilepack): stair railings, railings and "
                      "posts on KBW Vanilla Expanded's wooden railing setup; one-piece stair railing with no floor "
                      "requirement. Generated by pz_craft_loops/tterika_railings.py."),
           "buildables": out}
    json.dump(doc, open(OUT, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    print("wrote %s (%d buildables): %s" % (OUT, len(out), ", ".join(b["displayName"] for b in out)))


if __name__ == "__main__":
    main()
