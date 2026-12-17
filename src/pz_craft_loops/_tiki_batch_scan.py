"""Batch 2026-12-14: tile props + existing coverage for the requested TikiTown sheets, and contact sheets."""
import glob, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kbw_tilepatch as k
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
SHEETS = sys.argv[1:] or ["tikitown_trim_01", "tikitown_wall_decoration_05", "tikitown_wall_decoration_06",
                          "tikitown_walls_decoration_09", "tikitown_whatthefun_01", "tikitown_windows_01",
                          "tikitown_windows_02", "tikitown-props-05"]
KEEP = ("CustomName", "GroupName", "Facing", "SpriteGridPos", "MoveType", "container", "ContainerCapacity",
        "lightswitch", "lightR", "lightG", "lightB", "LightRadius", "WallOverlay", "windowW", "windowN", "WindowW",
        "WindowN", "WallW", "WallN", "WallNW", "IsHigh", "Surface", "IsTableTop", "solidtrans", "SmashedTileOffset",
        "GlassRemovedOffset", "OpenTileOffset", "IsClosedState", "HasLightOnSprite", "solid", "solidfloor",
        "IsLow", "IsTrashCan", "IsMoveAble", "BlocksPlacement", "waterPiped", "WaterAmount", "IsWaterCollector")
OUT = os.path.join(HERE, "_tiki_batch")
os.makedirs(OUT, exist_ok=True)

# tile defs of the TikiTown pack
tiles_path = None
for p in glob.glob(r"C:\Program Files (x86)\Steam\steamapps\workshop\content\108600\*\mods\*\**\tikitown_tiles.tiles", recursive=True):
    tiles_path = p
    break
print("tiles:", tiles_path)
_v, ts, _o = k._parse(open(tiles_path, "rb").read())
names = {n.decode().lower(): n.decode() for n in ts}

# coverage: every sprite name in any definition JSON we ship or test
used = {}
roots = [r"c:\Users\josep\Kiro\zomboid\WE_submods\work", r"c:\Users\josep\Kiro\zomboid\WE_submods\upstream",
         r"c:\Users\josep\Kiro\zomboid\tikitown", r"c:\Users\josep\Kiro\zomboid\communitytilepack\deliverables",
         r"c:\Users\josep\Kiro\reference\pz-knox-buildworks\Contents"]
pat = re.compile(r'"(tikitown[-_][a-z0-9_-]+?_\d+)"', re.I)
for r in roots:
    for f in glob.glob(os.path.join(r, "**", "*.json"), recursive=True):
        try:
            t = open(f, encoding="utf-8", errors="ignore").read()
        except Exception:
            continue
        for m in pat.finditer(t):
            used.setdefault(m.group(1).lower(), set()).add(os.path.relpath(f, r"c:\Users\josep\Kiro"))

pack = None
for p in glob.glob(os.path.join(os.path.dirname(os.path.dirname(tiles_path)), "**", "tikitown_tiles.pack"), recursive=True):
    pack = p
    break
if not pack:
    for p in glob.glob(r"C:\Program Files (x86)\Steam\steamapps\workshop\content\108600\*\mods\*\**\*.pack", recursive=True):
        if "tikitown" in p.lower():
            pack = p
            break
print("pack:", pack)
cache = os.path.join(HERE, "_cache_tiki_batch")
lines = []
for sh in SHEETS:
    real = names.get(sh.lower())
    if not real:
        lines.append("## %s: NOT FOUND" % sh)
        continue
    t = ts[real.encode()]
    lines.append("## %s (%d tiles)" % (real, len(t[6])))
    want = ["%s_%d" % (real, i) for i in range(len(t[6]))]
    for n in want:
        if not os.path.isfile(os.path.join(cache, n + ".png")):
            try:
                k._extract_from_pack(pack, {n}, cache)
            except Exception:
                pass
    for i, raw in enumerate(t[6]):
        d = {}
        for kv in raw:
            try:
                d[kv[0].decode()] = kv[1].decode()
            except Exception:
                pass
        n = "%s_%d" % (real, i)
        has_art = os.path.isfile(os.path.join(cache, n + ".png"))
        if not d and not has_art:
            continue
        u = used.get(n.lower())
        short = " ".join(("%s=%s" % (a, b) if b else a) for a, b in d.items() if a in KEEP or a.startswith("attached"))
        lines.append("  %3d%s %s %s" % (i, "" if has_art else " NOART",
                                         ("USED:" + sorted(u)[0].split("\\")[-1]) if u else "-", short))
    # contact sheet
    cw, ch = 128, 256
    n_t = len(t[6])
    rows = (n_t + 7) // 8
    img = Image.new("RGBA", (cw * 8, (ch + 16) * rows), (60, 60, 70, 255))
    dr = ImageDraw.Draw(img)
    for i in range(n_t):
        x, y = (i % 8) * cw, (i // 8) * (ch + 16)
        p = os.path.join(cache, "%s_%d.png" % (real, i))
        if os.path.isfile(p):
            img.alpha_composite(Image.open(p).convert("RGBA"), (x, y + 16))
        col = (255, 80, 80) if ("%s_%d" % (real, i)).lower() in used else (255, 255, 0)
        dr.text((x + 4, y + 2), str(i), fill=col)
    img.save(os.path.join(OUT, real + ".png"))
open(os.path.join(OUT, "scan2.txt" if sys.argv[1:] else "scan.txt"), "w", encoding="utf-8").write("\n".join(lines))
print("ok")
