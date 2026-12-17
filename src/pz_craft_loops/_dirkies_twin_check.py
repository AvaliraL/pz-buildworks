"""Are Dirkies' Community sheets the same art as the TikiTown copies we built (2026-12-14)? Per index: art hash
match, props match; plus which tiles of each Community sheet any definition already builds."""
import glob, hashlib, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kbw_tilepatch as k
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
PAIRS = [("fixtures_windows_ddd_01", "tikitown_windows_02"), ("fixtures_windows_ddd_02", "tikitown_windows_01"),
         ("flooring_raised_02_ddd", "tt_flooring_raised_02_ddd_add"), ("flooring_raised_ddd", "tt_flooring_raised_ddd_add")]
EXTRA = ["furniture_more_ddd_01", "furniture_seating_outdoor_ddd_01"]
TT_PACK = os.path.join(os.path.dirname(k._TIKITOWN_TILES), "texturepacks", "tikitown_tiles.pack")
cache = os.path.join(HERE, "_cache_dirkies_twin")


def load(tiles_path):
    _v, ts, _o = k._parse(open(tiles_path, "rb").read())
    return {n.decode(): t for n, t in ts.items()}


comm = load(os.path.join(os.path.dirname(k._COMMUNITY_TILES), "diederikv_tile_def.tiles"))
tt = load(k._TIKITOWN_TILES)


def art(pack, name):
    p = os.path.join(cache, name + ".png")
    if not os.path.isfile(p):
        try:
            k._extract_from_pack(pack, {name}, cache)
        except Exception:
            return None
    if not os.path.isfile(p):
        return None
    im = Image.open(p).convert("RGBA")
    return hashlib.md5(im.tobytes()).hexdigest() if im.getbbox() else None


used = {}
pat = re.compile(r'"((?:fixtures_windows_ddd_0[12]|flooring_raised(?:_02)?_ddd|furniture_more_ddd_01|furniture_seating_outdoor_ddd_01)_\d+)"')
for r in [r"c:\Users\josep\Kiro\zomboid\WE_submods\work", r"c:\Users\josep\Kiro\zomboid\communitytilepack\deliverables",
          r"c:\Users\josep\Kiro\reference\pz-knox-buildworks\Contents",
          r"C:\Program Files (x86)\Steam\steamapps\workshop\content\108600\3733324672"]:
    for f in glob.glob(os.path.join(r, "**", "*.json"), recursive=True):
        t = open(f, encoding="utf-8", errors="ignore").read()
        for m in pat.finditer(t):
            used.setdefault(m.group(1), set()).add(os.path.basename(f))

out = []
for c, t in PAIRS:
    a, b = comm[c][6], tt[t][6]
    same_art = same_props = with_art = 0
    diff = []
    for i in range(max(len(a), len(b))):
        ha = art(k._DECOR_PACK, "%s_%d" % (c, i)) if i < len(a) else None
        hb = art(TT_PACK, "%s_%d" % (t, i)) if i < len(b) else None
        if ha is None and hb is None:
            continue
        with_art += 1
        pa = sorted(a[i]) if i < len(a) else None
        pb = sorted(b[i]) if i < len(b) else None
        same_art += ha == hb
        same_props += pa == pb
        if ha != hb or pa != pb:
            diff.append("%d%s%s" % (i, "" if ha == hb else " art", "" if pa == pb else " props"))
    u = sorted(int(n.rsplit("_", 1)[1]) for n in used if n.startswith(c + "_") and n[len(c) + 1:].isdigit())
    out.append("%s vs %s: %d tiles with art, same art %d, same props %d; differ: %s" % (c, t, with_art, same_art, same_props, diff[:40]))
    out.append("   %s built by: %s" % (c, {i: sorted(used["%s_%d" % (c, i)])[:2] for i in u}))
for c in EXTRA:
    u = sorted(int(n.rsplit("_", 1)[1]) for n in used if n.startswith(c + "_"))
    out.append("%s (%d tiles) built: %s" % (c, len(comm[c][6]), {i: sorted(used["%s_%d" % (c, i)])[:2] for i in u}))
open(os.path.join(HERE, "_dirkies_twin_check.txt"), "w", encoding="utf-8").write("\n".join(out))
print("\n".join(out))
