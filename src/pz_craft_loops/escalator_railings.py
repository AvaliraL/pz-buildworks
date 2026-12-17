"""Glass escalator railings (vanilla fixtures_escalators_01) as Knox Buildworks Expansion buildables.

Vanilla has the glass rails only as map tiles; Knox VE builds the escalator stairs ("Elevator Stairs") but
not the rails. Layout read from the Muldraugh mall placements (_escalator_map_scan.py, 2026-12-14):

  Stairs along x (Knox face "N": E2 E1 E0, top at X0), rails are WallNTrans pieces:
    back rail  (row Y-1): z0 E26@X0 E27@X1 E28@X2 E29@X3   z1 E24@X-1 E25@X0
    front rail (row Y+1): z0        E19@X1 E20@X2 E21@X3   z1 E16@X-1 E17@X0
  Stairs along y (Knox face "W": E10 E9 E8, top at Y0), rails are WallWTrans pieces:
    back rail  (col X-1): z0 E43@Y0 E42@Y1 E41@Y2 E40@Y3   z1 E45@Y-1 E44@Y0
    front rail (col X+1): z0        E34@Y1 E33@Y2 E32@Y3   z1 E37@Y-1 E36@Y0

One buildable per side, anchored on the bottom end cap (X3 / Y3, ground level), so the z1 pieces land on the
upper floor one square past the stair top. Layer 2 of the geometry is z+1 (Matrix.expandFace default).
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
OUT_DIR = r"c:\Users\josep\Kiro\zomboid\knox_expansion"
FILE = "11_escalator_railings.json"
WORK_EXP = r"c:\Users\josep\Kiro\zomboid\WE_submods\work\World Essentials - Knox Buildworks Expansion (our files only)"
IG_UI_REL = os.path.join("42", "media", "lua", "shared", "Translate", "EN", "IG_UI.json")
SHEET = "fixtures_escalators_01"

# side -> (display suffix, N face (z0 x offset, z0 sprites, z1 x offset, z1 sprites), W face (same along y))
SIDES = {
    "back": ("Back", (-3, [26, 27, 28, 29], -4, [24, 25]), (-3, [43, 42, 41, 40], -4, [45, 44]), 28),
    "front": ("Front", (-2, [19, 20, 21], -4, [16, 17]), (-2, [34, 33, 32], -4, [37, 36]), 20),
}

# Depth (user, in game 2026-12-14: "the floor pieces are drawing over them"). Vanilla draws the rails with the cells of
# 16 / 24 / 32 / 40 (tileDepthTextureAssignments). Measured (_esc_floor_check.py): the upper-floor pieces 17, 36 (16-22 % of
# their art, up to 79-92 steps), 37, 44, 45 (4-5 %) are FARTHER than the floor plane of their own level, so any floor on
# that level wins over them (the mall has none there). Our copies (tileset RAIL_TILESET, in the elevator's tiledef 8173
# file, so no new mod.info line) carry the vanilla props and art; their depth is vanilla's cell with every art pixel
# clamped to at most the floor plane, RAIL_BIAS steps nearer (637 - 2y: the encoding of dirkies_furniture_depth). Pixels
# already in front of the floor keep vanilla's value. Map-placed vanilla rails are untouched.
RAIL_TILESET = "WEKBWEscalatorRails"
RAILS = sorted({i for _l, n, w, _ic in SIDES.values() for spec in (n, w) for i in spec[1] + spec[3]})
RAIL_BIAS = 2
_VANILLA_MEDIA = r"C:\Program Files (x86)\Steam\steamapps\common\ProjectZomboid\media"


def rail_sprite(i):
    return "%s_%d" % (RAIL_TILESET, RAILS.index(i))


class _E:
    """E % i -> our copy of fixtures_escalators_01_<i>."""
    def __mod__(self, i):
        return rail_sprite(i)


E = _E()


def rail_tiles():
    """[(copy sprite, image, props)] in copy order (simonmd_elevators.write_assets appends them as a second tileset)."""
    from PIL import Image
    import kbw_tilepatch as k
    cache = os.path.join(HERE, "_cache_escalator")
    k._extract_from_pack(k._VANILLA_TILES2X_PACK, {"%s_%d" % (SHEET, i) for i in RAILS}, cache)
    _v, vts, _o = k._parse(open(k._VANILLA_TILES, "rb").read())
    src = vts[SHEET.encode()][6]
    out = []
    for i in RAILS:
        p = list(src[i])
        keys = {a for a, _b in p}
        assert b"WallNTrans" in keys or b"WallWTrans" in keys, i
        # (user, in game 2026-12-14: the upper part needs a floor). A WallNTrans / WallWTrans tile is a WALL sprite type, and
        # Knox's Placement runs its wall-support test (a floor on the square, or a wall below) on every wall-type tile of any
        # placement kind. Vanilla's stair railings block the edge with collideN / collideW instead and are no wall type, so
        # they go over a stairwell. Our copies do the same: collideN / collideW, no "wall"; glass, not hoppable.
        edge = b"collideN" if b"WallNTrans" in keys else b"collideW"
        p = [(a, b) for a, b in p if a not in (b"WallNTrans", b"WallWTrans", b"wall")] + [(edge, b"")]
        out.append((rail_sprite(i), Image.open(os.path.join(cache, "%s_%d.png" % (SHEET, i))).convert("RGBA"), sorted(p)))
    return out


def write_rail_depth(common_media_dir, cols=8):
    """<common_media_dir>/depthmaps/DEPTH_<RAIL_TILESET>.png. Returns {copy: art px moved in front of the floor}."""
    import numpy as np
    from PIL import Image
    dep = np.asarray(Image.open(os.path.join(_VANILLA_MEDIA, "depthmaps", "DEPTH_%s.png" % SHEET)).convert("RGBA"))
    dcols = dep.shape[1] // 128
    assign = {}
    for line in open(os.path.join(_VANILLA_MEDIA, "tileDepthTextureAssignments.txt"), encoding="utf-8", errors="replace"):
        q = line.strip().rstrip(",").split("=")
        if len(q) == 2:
            assign[q[0].strip()] = q[1].strip()
    floor = 637.0 - 2.0 * np.mgrid[0:256, 0:128][0].astype(float) - RAIL_BIAS
    rows = (len(RAILS) + cols - 1) // cols
    out = np.zeros((rows * 256, cols * 128, 4), np.uint8)
    moved = {}
    for j, (name, im, _p) in enumerate(rail_tiles()):
        i = RAILS[j]
        tgt = assign.get("%s_%d" % (SHEET, i), "%s_%d" % (SHEET, i))
        c = int(tgt.rsplit("_", 1)[1])
        cell = dep[(c // dcols) * 256:(c // dcols) * 256 + 256, (c % dcols) * 128:(c % dcols) * 128 + 128].copy()
        art = np.asarray(im)[:, :, 3] > 0
        hole = art & (cell[:, :, 3] == 0)          # 25: 26 art px outside vanilla's cell (hidden in game): floor plane
        v = np.where(hole, 255.0, cell[:, :, 0].astype(float))
        cell[:, :, 3] = np.where(hole, 255, cell[:, :, 3])
        fix = art & (v > floor)
        nv = np.clip(np.rint(np.minimum(v, floor)), 1, 255).astype(np.uint8)
        for ch in range(3):
            cell[:, :, ch] = np.where(fix, nv, cell[:, :, ch])
        moved[name] = int(fix.sum())
        out[(j // cols) * 256:(j // cols) * 256 + 256, (j % cols) * 128:(j % cols) * 128 + 128] = cell
    d = os.path.join(common_media_dir, "depthmaps")
    os.makedirs(d, exist_ok=True)
    Image.fromarray(out, "RGBA").save(os.path.join(d, "DEPTH_%s.png" % RAIL_TILESET))
    return moved


def _face(spec, along_x):
    o0, s0, o1, s1 = spec
    if along_x:
        return {"layers": [{"x": o0, "z": 0, "rows": [[E % i for i in s0]]},
                           {"x": o1, "z": 1, "rows": [[E % i for i in s1]]}]}
    return {"layers": [{"y": o0, "z": 0, "rows": [[E % i] for i in s0]},
                       {"y": o1, "z": 1, "rows": [[E % i] for i in s1]}]}


def _requirements():
    # metal frame + glass, on the level of Knox VE's Elevator Stairs (same magazine and skills)
    return {
        "inputs": [
            {"id": "tool_welding_mask", "role": "tool", "mode": "keep", "resourceType": "Item",
             "tags": ["base:weldingmask"], "amount": 1},
            {"id": "sheet_metal", "role": "material", "mode": "consume", "resourceType": "Item",
             "items": ["Base.SmallSheetMetal"], "amount": 2},
            {"id": "metal_stock", "role": "material", "mode": "consume", "resourceType": "Item",
             "items": ["Base.IronBar", "Base.MetalBar", "Base.SteelBar", "Base.MetalPipe"], "amount": 3},
            {"id": "glass_pane", "role": "material", "mode": "consume", "resourceType": "Item",
             "items": ["Base.GlassPanel"], "amount": 2},
            {"id": "fasteners_screws", "role": "material", "mode": "consume", "resourceType": "Item",
             "items": ["Base.Screws"], "amount": 4},
            {"id": "tool_screwdriver", "role": "tool", "mode": "keep", "resourceType": "Item",
             "tags": ["base:screwdriver"], "amount": 1, "flags": ["Prop2", "MayDegradeVeryLight"]},
            {"id": "torch_fuel", "role": "consumable", "mode": "drain", "resourceType": "Item",
             "items": ["Base.BlowTorch"], "amount": 1, "uses": 5},
            {"id": "welding_rods", "role": "consumable", "mode": "drain", "resourceType": "Item",
             "items": ["Base.WeldingRods"], "amount": 1, "uses": 3},
        ],
        "skills": {"MetalWelding": 5},
        "knowledge": {
            "recipes": ["KBWKnowledge_TheFamilyHandyman_StairsFences"],
            "hideUntilLearned": True, "needToBeLearned": True,
            "sources": [{"type": "magazine", "item": "KnoxBuildworks.TheFamilyHandyman_StairsFences"}],
            "skillAlternatives": [{"mode": "all", "skills": {"MetalWelding": 5, "Woodwork": 6}}],
        },
    }


def buildables():
    out = []
    for slug, (label, n_spec, w_spec, icon) in SIDES.items():
        out.append({
            "id": "worldessentials.kbw.escalator_rail_%s" % slug,
            "translationKey": "IGUI_WEKBW_escalator_rail_%s" % slug,
            "displayName": "Escalator Glass Railing (%s)" % label,
            "tooltipKey": "Tooltip_KBW_Shared_Stairs",
            "category": "Stairs",
            "subcategory": "Metal Stairs",
            "material": "Metal",
            "iconSprite": E % icon,
            # same placement as our TikiTown stair railings (files 54 / 55, cloned from VE's stair railings; user
            # 2026-12-14): an object, no floor needed, so the upper pieces over the stairwell need no wall support
            "placement": {"kind": "object", "requiresFloor": False},
            "stages": [{
                "id": "built",
                "geometry": {"faces": {"N": _face(n_spec, True), "W": _face(w_spec, False)}},
                "requirements": _requirements(),
                "construction": {"time": 300, "timedAction": "BuildWallMetal",
                                 "completionSound": "BuildMetalStructureMedium",
                                 "xp": {"MetalWelding": 40}, "category": "Welding"},
                "object": {"isThumpable": True, "blockAllSquare": False},
            }],
            "allowSpriteReuse": True,
            "tags": ["world-essentials", "escalator", "railing", "glass"],
        })
    return out


def insert_expansion_keys():
    """Add the name keys to the Expansion's IG_UI.json (work/). knox_vegetation rewrites that file from WE's
    copy, so it calls this again afterwards."""
    import simonmd_elevators as _sel
    dst = os.path.join(WORK_EXP, IG_UI_REL)
    return _sel._insert_json_lines(dst, [(b["translationKey"], b["displayName"]) for b in buildables()])


def main():
    bs = buildables()
    doc = {"schemaVersion": 1, "buildables": bs}
    os.makedirs(OUT_DIR, exist_ok=True)
    json.dump(doc, open(os.path.join(OUT_DIR, FILE), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    dst = os.path.join(WORK_EXP, "42", "media", "KnoxBuildworks", "definitions", FILE)
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    json.dump(doc, open(dst, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    print("wrote %d buildables; IG_UI keys added: %d" % (len(bs), insert_expansion_keys()))
    # rail copies: the elevator's tiles / pack (they hold both tilesets) + the rails' depth, in the Expansion work copy
    import simonmd_elevators as _sel
    n = _sel.write_assets(os.path.join(WORK_EXP, "42", "media"), os.path.join(WORK_EXP, "common", "media"))
    print("elevator + escalator rail tiles written: %d" % n)


if __name__ == "__main__":
    main()
