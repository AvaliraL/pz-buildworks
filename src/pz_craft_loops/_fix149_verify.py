# Verify note 149 in the test bundle and the Community work copy: Block Trasher rack depth covers its food overlays, the wall
# signs have no partly transparent pixels, the raised wall letters have depth under every art pixel.
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image
import kbw_tilepatch as k
import store_data as D

roots = {"work": r"c:\Users\josep\Kiro\zomboid\WE_submods\work\World Essentials - Community Buildworks",
         "bundle": r"C:\Users\josep\Zomboid\Workshop\TikiTownCommunityTest\Contents\mods\TikiTownCommunityTest"}
vc = os.path.join(os.path.dirname(os.path.abspath(__file__)), "_cache_escalator")
bad = []


def check(c, m):
    print(("ok   " if c else "FAIL ") + m)
    if not c:
        bad.append(m)


def tiles_of(slug):
    p = [p for p in D.PIECES if p["slug"] == slug][0]
    return [key for rows in p["faces"].values() for row in rows for key in row]


for label, root in roots.items():
    dep = np.asarray(Image.open(os.path.join(root, "common", "media", "depthmaps", "DEPTH_KBWCommunityStore.png")).convert("RGBA"))
    pk = os.path.join(root, "42", "media", "texturepacks", "KBWCommunityStore.pack")
    cache = os.path.join(os.path.dirname(os.path.abspath(__file__)), "_cache_verify149_" + label)
    names = {D.copy_name(key) for s in ("bt.display_rack", "bt.store_rack", "bt.sign_large", "bt.sign_letters", "bt.sign_small",
                                         "bt.sign_all_you_can_watch", "bt.sign_newest_releases") for key in tiles_of(s)}
    k._extract_from_pack(pk, names, cache)

    def cell(key):
        j = D.COPY_INDEX[key]
        return dep[(j // 8) * 256:(j // 8) * 256 + 256, (j % 8) * 128:(j % 8) * 128 + 128]

    def art(key):
        return np.asarray(Image.open(os.path.join(cache, D.copy_name(key) + ".png")).convert("RGBA"))
    miss = 0
    for s in ("bt.display_rack", "bt.store_rack"):
        for key in tiles_of(s):
            c = cell(key)
            for o in D.OVERLAYS[key]:
                oa = np.asarray(Image.open(os.path.join(vc, o + ".png")).convert("RGBA"))[:, :, 3] > 0
                miss += int((oa & (c[:, :, 3] == 0)).sum())
    check(miss == 0, "%s: rack depth covers every food overlay pixel (%d without)" % (label, miss))
    part = 0
    for s in ("bt.sign_large", "bt.sign_letters", "bt.sign_small", "bt.sign_all_you_can_watch", "bt.sign_newest_releases"):
        for key in tiles_of(s):
            a = art(key)[:, :, 3]
            part += int(((a > 0) & (a < 255)).sum())
    check(part == 0, "%s: wall signs have no partly transparent pixels (%d)" % (label, part))
    nd = sum(int(((art(key)[:, :, 3] > 0) & (cell(key)[:, :, 3] == 0)).sum()) for key in tiles_of("bt.sign_letters"))
    top = min(Image.open(os.path.join(cache, D.copy_name(key) + ".png")).getbbox()[1] for key in tiles_of("bt.sign_letters"))
    check(nd == 0 and top == 0, "%s: raised letters: depth under all art (%d without), top row %d" % (label, nd, top))
print("FAILURES:", len(bad))
