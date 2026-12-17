"""Which tiles of the given TikiTown / Community sheets any definition builds (ours, WE installed, Knox).
usage: python _sheet_cover.py <sheet> [<sheet> ...]"""
import glob, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kbw_tilepatch as k

sheets = sys.argv[1:]
_v, ts, _o = k._parse(open(k._TIKITOWN_TILES, "rb").read())
for f in glob.glob(os.path.join(os.path.dirname(k._COMMUNITY_TILES), "*.tiles")):
    ts.update(k._parse(open(f, "rb").read())[1])
used = {}
pat = re.compile(r'"((?:%s)_\d+)"' % "|".join(re.escape(s) for s in sheets))
for r in [r"c:\Users\josep\Kiro\zomboid\WE_submods\work", r"c:\Users\josep\Kiro\zomboid\tikitown",
          r"c:\Users\josep\Kiro\zomboid\communitytilepack\deliverables", r"c:\Users\josep\Kiro\reference\pz-knox-buildworks\Contents",
          r"C:\Program Files (x86)\Steam\steamapps\workshop\content\108600\3733324672\mods"]:
    for f in glob.glob(os.path.join(r, "**", "*.json"), recursive=True):
        t = open(f, encoding="utf-8", errors="ignore").read()
        for m in pat.finditer(t):
            used.setdefault(m.group(1), set()).add(os.path.basename(f))
for s in sheets:
    t = ts[s.encode()][6]
    withp = [i for i, x in enumerate(t) if x]
    u = sorted(int(n.rsplit("_", 1)[1]) for n in used if n.rsplit("_", 1)[0] == s)
    files = sorted({f for n in used if n.rsplit("_", 1)[0] == s for f in used[n]})
    left = [i for i in withp if i not in u]
    print("%s: tiles with props %d, built %d; files %s; NOT built: %s" % (s, len(withp), len(u), files[:5], left))
