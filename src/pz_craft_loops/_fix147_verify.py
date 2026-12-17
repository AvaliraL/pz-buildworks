# Verify the 2026-12-14 fixes: escalator rail copies (props, depth never behind the floor plane, definitions use them),
# LED lights centred on their wall (copies, definitions), in the WE work copies and the test bundle.
import glob, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image
import kbw_tilepatch as k
import escalator_railings as er
import tikitown_decor_batch as tdb

WORK = r"c:\Users\josep\Kiro\zomboid\WE_submods\work"
EXP = er.WORK_EXP
B = r"C:\Users\josep\Zomboid\Workshop\TikiTownCommunityTest\Contents\mods\TikiTownCommunityTest"
bad = []


def check(c, m):
    print(("ok   " if c else "FAIL ") + m)
    if not c:
        bad.append(m)


floor = 637.0 - 2.0 * np.mgrid[0:256, 0:128][0].astype(float)
rails = er.rail_tiles()
for root, label in ((EXP, "Expansion"), (B, "bundle")):
    tiles = os.path.join(root, "42", "media", "kbwravencreekelevator.tiles")
    _v, ts, _o = k._parse(open(tiles, "rb").read())
    check(set(ts) >= {b"KBWRavenCreekElevator", er.RAIL_TILESET.encode()}, "%s: both tilesets in the elevator tiles file" % label)
    rp = ts[er.RAIL_TILESET.encode()][6]
    check(all(sorted(rp[j]) == sorted(p) for j, (_n, _im, p) in enumerate(rails))
          and not any(a in (b"wall", b"WallNTrans", b"WallWTrans") for t in rp for a, _b in t),
          "%s: rail copies: vanilla props with collideN / collideW, no wall type" % label)
    dp = os.path.join(root, "common", "media", "depthmaps", "DEPTH_%s.png" % er.RAIL_TILESET)
    check(os.path.isfile(dp), "%s: rail depth map" % label)
    if os.path.isfile(dp):
        d = np.asarray(Image.open(dp).convert("RGBA")).astype(float)
        worst, holes = 0, 0
        for j, (_n, im, _p) in enumerate(rails):
            c = d[(j // 8) * 256:(j // 8) * 256 + 256, (j % 8) * 128:(j % 8) * 128 + 128]
            a = np.asarray(im)[:, :, 3] > 0
            holes += int((a & (c[:, :, 3] == 0)).sum())
            behind = a & (c[:, :, 0] > floor - er.RAIL_BIAS + 0.5)
            worst = max(worst, int(behind.sum()))
        check(worst == 0 and holes == 0, "%s: no rail art px behind its floor plane (%d) or without depth (%d)" % (label, worst, holes))
d11 = json.load(open(os.path.join(EXP, "42", "media", "KnoxBuildworks", "definitions", er.FILE), encoding="utf-8"))
s = json.dumps(d11)
check("fixtures_escalators_01" not in s and len(set(re.findall(er.RAIL_TILESET + r"_\d+", s))) == len(er.RAILS),
      "file 11 uses only the rail copies")
d57 = glob.glob(os.path.join(WORK, "World Essentials - TikiTown Buildworks", "42", "media", "KnoxBuildworks", "definitions",
                             "57_tikitown_decor_batch.json"))[0]
leds = [b for b in json.load(open(d57, encoding="utf-8-sig"))["buildables"] if "_led_" in b["id"]]
s = json.dumps([b["stages"] for b in leds])
check(len(leds) == 10 and "whatthefun" not in s and s.count("KBWTikiTownExtras_") == 20, "LED pieces use the centred copies")
for root, label in ((os.path.join(WORK, "World Essentials - TikiTown Buildworks"), "TikiTown"), (B, "bundle")):
    _v, ts, _o = k._parse(open(os.path.join(root, "42", "media", "kbwtikitown_walloverlays.tiles"), "rb").read())
    ex = ts[b"KBWTikiTownExtras"][6]
    _v, tts, _o = k._parse(open(k._TIKITOWN_TILES, "rb").read())
    src = tts[tdb.WTF.encode()][6]
    ok = all(sorted(ex[tdb.LED_BASE + 2 * ci + f]) == sorted(src[s_]) for ci, (_s, _c, n, w) in enumerate(tdb.LEDS)
             for f, s_ in ((0, n), (1, w)))
    check(ok, "%s: LED copies 12-19 carry the pack props" % label)
# art: centroid on the wall centre, height kept on the wall plane
cache = os.path.join(os.path.dirname(os.path.abspath(__file__)), "_cache_walloverlays")
_v, tts, _o = k._parse(open(k._TIKITOWN_TILES, "rb").read())
for name, im, _p, src_name in tdb.led_tiles(tts, cache):
    a = np.asarray(im)[:, :, 3].astype(float)
    cx = (a.sum(0) * np.arange(128)).sum() / a.sum()
    face = "N" if int(name.rsplit("_", 1)[1]) % 2 == 0 else "W"
    check(abs(cx - tdb.LED_CENTRE_X[face]) <= 1.0, "%s (%s, %s wall): centroid x %.1f" % (name, src_name, face, cx))
print("FAILURES:", len(bad))
