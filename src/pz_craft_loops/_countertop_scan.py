"""Scan every counter tile (container=counter) of vanilla, the Community pack and TikiTown: simulate our
marble top (the copy the Lua would pick, with its built depth cell) drawn after the counter with a LEQUAL depth
test, and report how much of the marble is visible plus the counter's top-edge offset against the vanilla
counter shape the marble art was drawn for. Writes _countertop_scan.txt (and _countertop_scan.json).
Usage: python -W ignore _countertop_scan.py [built|fixed]   (reads the built KBWRavenCreek pack + depth)"""
import glob
import json
import os
import sys
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kbw_tilepatch as k  # noqa: E402
import simonmd_doors_furniture as sdf  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
VM = r"C:\Program Files (x86)\Steam\steamapps\common\ProjectZomboid\media"
CPM = r"C:\Program Files (x86)\Steam\steamapps\workshop\content\108600\3628736763\mods\CommunityTilePack"
TT = r"C:\Program Files (x86)\Steam\steamapps\workshop\content\108600\3046728955\mods\Drazions Tile Pack"
BUILD = r"c:\Users\josep\Kiro\zomboid\simonmd\mod_build\RavenCreekKBW\Contents\mods\RavenCreekKBW"
CACHE = os.path.join(HERE, "_cache_scan")


def assignments(path):
    out = {}
    if os.path.isfile(path):
        for line in open(path, encoding="utf-8", errors="replace"):
            p = line.strip().rstrip(",").split("=")
            if len(p) == 2:
                out[p[0].strip()] = p[1].strip()
    return out


ASSIGN = {}
for p in (VM + r"\tileDepthTextureAssignments.txt", CPM + r"\common\media\tileDepthTextureAssignments.txt",
          TT + r"\common\media\tileDepthTextureAssignments.txt"):
    ASSIGN.update(assignments(p))
DEPTH_DIRS = [CPM + r"\common\media\depthmaps", TT + r"\common\media\depthmaps", VM + r"\depthmaps"]
_dcache = {}


def split(name):
    s, i = name.rsplit("_", 1)
    return s, int(i)


def depth_cell(name):
    tgt = ASSIGN.get(name, name)
    sh, i = split(tgt)
    if sh not in _dcache:
        _dcache[sh] = None
        for d in DEPTH_DIRS:
            p = os.path.join(d, "DEPTH_%s.png" % sh)
            if os.path.isfile(p):
                _dcache[sh] = Image.open(p).convert("RGBA")
                break
    im = _dcache[sh]
    if im is None:
        return None
    cols = im.size[0] // 128
    if (i // cols + 1) * 256 > im.size[1]:
        return None
    return im.crop(((i % cols) * 128, (i // cols) * 256, (i % cols) * 128 + 128, (i // cols) * 256 + 256))


def tiles_of(path):
    _v, ts, _o = k._parse(open(path, "rb").read())
    return ts


def counters(ts, label):
    out = []
    for name, t in ts.items():
        for i, pr in enumerate(t[6]):
            p = {a.decode(): b.decode() for a, b in pr}
            if p.get("container") == "counter":
                out.append((label, "%s_%d" % (name.decode(), i), p))
    return out


def classify(r):
    """Marble set for one scanned counter, None = the plain copies (set A) fit. Only counters whose silhouette
    matches the vanilla shape the art was drawn for (IoU >= 0.88 after the vertical shift)."""
    if r["iou"] < 0.88:
        return None
    if r["shift"] <= -2:
        return "C3" if r["shift"] >= -3 else "C4"
    if r["vis"] < 0.99 and r["breq"] <= 2:
        return "B"
    return None


def main():
    allc = []
    allc += counters(tiles_of(k._VANILLA_TILES), "vanilla")
    for p in sorted(glob.glob(CPM + r"\common\media\*.tiles")):
        allc += counters(tiles_of(p), "community")
    allc += counters(tiles_of(TT + r"\common\media\tikitown_tiles.tiles"), "tikitown")
    seen = set()
    allc = [c for c in allc if not (c[1] in seen or seen.add(c[1]))]
    # art
    van = [c[1] for c in allc if c[0] == "vanilla"]
    tik = [c[1] for c in allc if c[0] == "tikitown"]
    k._extract_from_pack(VM + r"\texturepacks\Tiles2x.pack", van, os.path.join(CACHE, "vanilla"))
    k._extract_from_pack(TT + r"\common\media\texturepacks\tikitown_tiles.pack", tik, os.path.join(CACHE, "tikitown"))
    sheets = {}
    for p in glob.glob(CPM + r"\Resources\*\*.png"):
        sheets[os.path.splitext(os.path.basename(p))[0]] = p

    def art(label, name):
        if label in ("vanilla", "tikitown"):
            return Image.open(os.path.join(CACHE, label, name + ".png")).convert("RGBA")
        sh, i = split(name)
        if sh not in sheets:
            return None
        im = Image.open(sheets[sh]).convert("RGBA")
        cols = im.size[0] // 128
        return im.crop(((i % cols) * 128, (i // cols) * 256, (i % cols) * 128 + 128, (i // cols) * 256 + 256))

    # marble copies (dark) + depth as built
    names = ["%s_%d" % (sdf.COPY_TILESET, c) for c in range(28, 60)]
    k._extract_from_pack(os.path.join(BUILD, "42", "media", "texturepacks", "KBWRavenCreek.pack"), names,
                         os.path.join(HERE, "_cache_ct_built"))
    bd = Image.open(os.path.join(BUILD, "common", "media", "depthmaps", "DEPTH_KBWRavenCreek.png")).convert("RGBA")
    bcols = bd.size[0] // 128

    def marble(copy):
        a = Image.open(os.path.join(HERE, "_cache_ct_built", "%s_%d.png" % (sdf.COPY_TILESET, copy))).convert("RGBA")
        d = bd.crop(((copy % bcols) * 128, (copy // bcols) * 256, (copy % bcols) * 128 + 128, (copy // bcols) * 256 + 256))
        return a, d

    # reference silhouettes: the vanilla counter shape each marble shape was drawn for
    ref_names = ["fixtures_counters_01_%d" % n for n in sdf.CT_SHAPE_COUNTER.values()]
    k._extract_from_pack(VM + r"\texturepacks\Tiles2x.pack", ref_names, os.path.join(CACHE, "vanilla"))

    def tops(im):
        a = np.array(im)[:, :, 3] > 40
        return np.array([(np.nonzero(a[:, x])[0].min() if a[:, x].any() else -1) for x in range(128)])

    TOPS = os.path.join(BUILD, "42", "media", "texturepacks", "KBWRavenCreekTops.pack")
    fixed = "--fixed" in sys.argv
    if fixed:
        tn = ["KBWRavenCreekTops_%d" % i for i in range(96)]
        k._extract_from_pack(TOPS, tn, os.path.join(HERE, "_cache_tops_built"))
        td = Image.open(os.path.join(BUILD, "common", "media", "depthmaps", "DEPTH_KBWRavenCreekTops.png")).convert("RGBA")

    def marble_tops(i):
        a = Image.open(os.path.join(HERE, "_cache_tops_built", "KBWRavenCreekTops_%d.png" % i)).convert("RGBA")
        return a, td.crop(((i % 8) * 128, (i // 8) * 256, (i % 8) * 128 + 128, (i // 8) * 256 + 256))

    def gap(mart, cart):
        t1, t2 = tops(mart), tops(cart)
        mk = (t1 >= 0) & (t2 >= 0)
        return float(np.median((t1 - t2)[mk])) if mk.any() else 0.0

    rows, res = [], []
    for label, name, p in allc:
        a = art(label, name)
        if a is None:
            rows.append("%-10s %-42s NO ART (sheet not found)" % (label, name))
            continue
        face = p.get("Facing")
        shapes = sdf.CT_SHAPES.get(face)
        if shapes:
            shape = shapes["corner" if "Corner" in p.get("GroupName", "") else "straight"]
        else:
            shape = sdf.CT_SHAPES["E"]["straight"]
        copy = sdf.CT_FIRST_COPY + shape
        m, md = marble(copy)
        d = depth_cell(name)
        ma = np.array(m)[:, :, 3] > 40
        aa = np.array(a)[:, :, 3] > 40
        if d is None:
            vis, note = 1.0, "no depth"
        else:
            dn = np.array(d)[:, :, 0].astype(int)
            has = np.array(d)[:, :, 3] > 0
            mn = np.array(md)[:, :, 0].astype(int)
            ok = ~has | (mn <= dn)
            vis, note = float((ma & ok).sum() / ma.sum()), ""
        ref = Image.open(os.path.join(CACHE, "vanilla", "fixtures_counters_01_%d.png" % sdf.CT_SHAPE_COUNTER[shape])).convert("RGBA")
        t1, t2 = tops(a), tops(ref)
        mk = (t1 >= 0) & (t2 >= 0)
        topdiff = float(np.median((t1 - t2)[mk])) if mk.any() else 0.0
        outside = float((ma & ~aa).sum() / ma.sum())
        refa = np.array(ref)[:, :, 3] > 40
        best = max(range(-8, 9), key=lambda s_: (np.roll(refa, s_, axis=0) & aa).sum() / max(1, (np.roll(refa, s_, axis=0) | aa).sum()))
        iou = float((np.roll(refa, best, axis=0) & aa).sum() / (np.roll(refa, best, axis=0) | aa).sum())
        if d is None:
            breq = 0
        else:
            both = ma & has
            breq = int((mn - dn)[both].max()) if both.any() else 0
            breq95 = int(np.percentile((mn - dn)[both], 95)) if both.any() else 0
        gap0 = gap(m, a)
        if fixed and classify({"iou": iou, "shift": best, "vis": vis, "breq": breq}):
            si = ["B", "C3", "C4"].index(classify({"iou": iou, "shift": best, "vis": vis, "breq": breq}))
            m, md = marble_tops(si * 32 + (copy - sdf.CT_FIRST_COPY))
            ma = np.array(m)[:, :, 3] > 40
            if d is not None:
                mn = np.array(md)[:, :, 0].astype(int)
                vis = float((ma & (~has | (mn <= dn))).sum() / ma.sum())
                breq = int((mn - dn)[ma & has].max()) if (ma & has).any() else 0
        res.append({"gap": gap0, "gap_now": gap(m, a), "src": label, "sprite": name, "vis": round(vis, 3), "topdiff": topdiff, "outside": round(outside, 3),
                    "surface": p.get("Surface"), "shift": best, "iou": round(iou, 3), "breq": breq, "group": p.get("GroupName"), "facing": face, "note": note})
    res.sort(key=lambda r: (r["vis"], r["sprite"]))
    if "--write" in sys.argv:
        # which marble set each counter needs: B = depth 2 steps nearer (counter's depth leads ours by 1-2),
        # C3 / C4 = art 3 / 4 rows higher as well (counter's top is drawn higher than vanilla's)
        var = {"B": {}, "C3": {}, "C4": {}}
        for r in res:
            s = classify(r)
            r["set"] = s
            if s:
                sh, i = r["sprite"].rsplit("_", 1)
                var[s].setdefault(sh, []).append(int(i))
        for s in var:
            for sh in var[s]:
                var[s][sh].sort()
        json.dump(var, open(os.path.join(HERE, "simonmd_countertop_variants.json"), "w"), indent=0, sort_keys=True)
        print("wrote simonmd_countertop_variants.json:", {s: sum(len(v) for v in var[s].values()) for s in var})
    lines = ["%-10s %-46s vis %.3f  topdiff %+.1f  outside %.3f  surface %-4s %s %s %s" % (
        r["src"], r["sprite"], r["vis"], r["topdiff"], r["outside"], r["surface"], r["facing"], r["group"], r["note"]) for r in res]
    open(os.path.join(HERE, "_countertop_scan.txt"), "w").write("\n".join(rows + lines) + "\n")
    json.dump(res, open(os.path.join(HERE, "_countertop_scan.json"), "w"), indent=0)
    fam = [r for r in res if r["iou"] >= 0.88]
    print("same-shape counters (IoU>=0.88 after shift):", len(fam))
    import collections as _c
    gg = _c.defaultdict(list)
    for r in fam:
        gg[r["sprite"].rsplit("_", 1)[0]].append(r)
    for sh, v in sorted(gg.items()):
        print("  %-44s n=%-3d shift %s  vis %.2f-%.2f  breq %s" % (sh, len(v), sorted(set(x["shift"] for x in v)),
              min(x["vis"] for x in v), max(x["vis"] for x in v), sorted(set(x["breq"] for x in v))))
    bad = [r for r in res if r["vis"] < 0.95 or abs(r["topdiff"]) >= 2 or r["outside"] > 0.05]
    print("counters scanned", len(res), "flagged", len(bad))
    import collections
    g = collections.defaultdict(list)
    for r in bad:
        g[r["sprite"].rsplit("_", 1)[0]].append(r)
    for sh, v in sorted(g.items()):
        print("%-48s n=%-3d vis min %.2f max %.2f  topdiff %s  surface %s" % (
            sh, len(v), min(x["vis"] for x in v), max(x["vis"] for x in v),
            sorted(set(x["topdiff"] for x in v)), sorted(set(str(x["surface"]) for x in v))))


if __name__ == "__main__":
    main()

