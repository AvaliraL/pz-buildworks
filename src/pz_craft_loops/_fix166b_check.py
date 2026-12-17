# Note 166b (read-only): bundle fish tank is the note-162 glass (part-transparent glass px, glass depth 255) with LightRadius 3; statuses.
import glob, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image
import kbw_tilepatch as k
import tt_polish_copies as P

M = r"c:\Users\josep\Kiro\zomboid\tikitown\merged_test_upload\Contents\mods\TikiTownCommunityTest"
fails = []


def check(ok, msg):
    print(("ok   " if ok else "FAIL ") + msg)
    if not ok:
        fails.append(msg)


dep = np.asarray(Image.open(os.path.join(M, "common", "media", "depthmaps", "DEPTH_%s.png" % P.TILESET)).convert("RGBA")).astype(int)
_v, ts, _o = k._parse(open(os.path.join(M, "42", "media", "kbwtikitown_walloverlays.tiles"), "rb").read())
for s in ("tikitown-props-05_8", "tikitown-props-05_9"):
    j = P.COPY_KEYS.index(s)
    im = [t for t in P.tiles() if t[0] == P.copy_name(s)][0][1]
    a = np.asarray(im)[:, :, 3]
    glass = (a >= 41) & (a < 200)
    c = dep[(j // 8) * 256:(j // 8) * 256 + 256, (j % 8) * 128:(j % 8) * 128 + 128]
    check(glass.sum() > 1000 and (c[:, :, 0][glass] == 255).all(), "%s: %d see-through glass px, all at depth 255 (note 162)" % (s, glass.sum()))
    pr = dict((x.decode(), y.decode()) for x, y in ts[P.TILESET.encode()][6][j])
    check(pr.get("LightRadius") == "3", "%s: LightRadius %s" % (s, pr.get("LightRadius")))
cat = {}
for p in glob.glob(os.path.join(M, "42", "media", "KnoxBuildworks", "definitions", "*.json")):
    d = json.load(open(p, encoding="utf-8-sig"))
    for b in d.get("buildables", []) if isinstance(d, dict) else []:
        cat[b["id"]] = b.get("category", "")
want = {"worldessentials.tikitown.props05_fish_tank": False}
for s in ("pole_position", "show_girls_pink", "live_show_pink", "show_girls_blue", "live_show_blue"):
    want["community.vanilla.neon_sign_" + s] = True
for r in ("run", "corner", "end"):
    want["worldessentials.tikitown.trim01_crown_white_" + r] = True
for i, done in want.items():
    c = cat.get(i)
    check(c is not None and (("In Progress" not in c) == done), "%s: %s" % (i, c))
print("FAILURES: %d" % len(fails))
sys.exit(1 if fails else 0)
