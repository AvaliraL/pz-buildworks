# Verify note 152 in the TikiTown work copy and the test bundle: polish copies (props, depth under all art, no faint pixels
# except the fish tank glass), definitions use them, toilet roll / blue LED copies, statuses.
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image
import kbw_tilepatch as k
import tt_polish_copies as tpc
import tikitown_decor_batch as tdb

WORK = r"c:\Users\josep\Kiro\zomboid\WE_submods\work\World Essentials - TikiTown Buildworks"
B = r"C:\Users\josep\Zomboid\Workshop\TikiTownCommunityTest\Contents\mods\TikiTownCommunityTest"
bad = []


def check(c, m):
    print(("ok   " if c else "FAIL ") + m)
    if not c:
        bad.append(m)


t = tpc.tiles()
for label, root in (("work", WORK), ("bundle", B)):
    _v, ts, _o = k._parse(open(os.path.join(root, "42", "media", "kbwtikitown_walloverlays.tiles"), "rb").read())
    pol = ts[tpc.TILESET.encode()][6]
    check(all(sorted(pol[j]) == sorted(p) for j, (_n, _im, p, _c) in enumerate(t)), "%s: polish copies carry the pack props" % label)
    d = np.asarray(Image.open(os.path.join(root, "common", "media", "depthmaps", "DEPTH_%s.png" % tpc.TILESET)).convert("RGBA"))
    nd = 0
    for j, (_n, im, _p, _c) in enumerate(t):
        a = np.asarray(im)[:, :, 3] > 0
        nd += int((a & (d[(j // 8) * 256:(j // 8) * 256 + 256, (j % 8) * 128:(j % 8) * 128 + 128][:, :, 3] == 0)).sum())
    check(nd == 0, "%s: depth under every polish copy pixel (%d without)" % (label, nd))
    dz = open(os.path.join(root, "common", "media", "tileDepthTextureAssignments.txt"), encoding="utf-8").read()
    check(tpc.TILESET + "_" not in dz, "%s: no assignment overrides the polish depth map" % label)
    ex = ts[b"KBWTikiTownExtras"][6]
    check(dict(ex[32]).get(b"attachedW") is not None and dict(ex[33]).get(b"attachedN") is not None,
          "%s: toilet roll copies 32 (W) / 33 (N)" % label)
faint = sum(int(((np.asarray(im)[:, :, 3] > 0) & (np.asarray(im)[:, :, 3] < 255)).sum())
            for n, im, _p, _c in t if not n.endswith(("_36", "_37")))
check(faint == 0, "polish copies (but the fish tank glass): no partly transparent pixels (%d)" % faint)
defs = {}
for fn in ("57_tikitown_decor_batch.json", "58_tikitown_bins_raised_floors.json", "59_tikitown_tterika_batch.json"):
    for b in json.load(open(os.path.join(WORK, "42", "media", "KnoxBuildworks", "definitions", fn), encoding="utf-8-sig"))["buildables"]:
        defs[b["id"]] = b
for _fn, sfx, _k in tpc.PIECES:
    b = [b for i, b in defs.items() if i.endswith(sfx)][0]
    s = json.dumps(b["stages"])
    check(tpc.TILESET + "_" in s and not any(x in s for x in ("furniture_seating_outdoor_tterika_01_", "tt_flooring_raised_02_ddd_add_",
                                                                "tikitown-props-05_8", "tikitown-props-05_9")),
          "%s uses only the polish copies" % b["displayName"])
tr = defs["worldessentials.tikitown.props05_toilet_roll_holder"]
check(json.dumps(tr["stages"]).count("KBWTikiTownExtras_3") == 2, "toilet roll holder uses copies 32 / 33")
m = json.load(open(os.path.join(B, "42", "media", "KnoxBuildworks", "definitions", "90_merged_test_all.json"), encoding="utf-8"))
st = {b["id"]: b["category"] for b in m["buildables"]}
done = [i for i in ("graffiti_onelife_emblem", "graffiti_onelife_heart_knife", "props05_planter_tt_blue", "tt_well_spigot",
                    "tterika.seat_picnic_table", "tterika.seat_bench_blue") if st["worldessentials.tikitown." + i].endswith("Completed")]
check(len(done) == 6, "bundle: confirmed TikiTown pieces Completed (%d / 6 sampled)" % len(done))
tl = open(os.path.join(B, "42", "media", "lua", "shared", "KBWTikiTown_TableTop.lua"), encoding="utf-8").read()
check('"KBWTikiTownPolish_36"' in tl and '"KBWTikiTownPolish_37"' in tl, "bundle: fish tank copies on the table-top list")
print("FAILURES:", len(bad))
