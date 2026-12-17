# Verify note 148 (Dirkies in-game round 2026-12-14) in the Community work copy and the test bundle: re-cut furniture copies
# (no pixel drawn twice, no holes, depth under every art pixel), double-hung window copies (north depth = vanilla N window),
# file 85 / 86 definitions, statuses. Also renders the re-cut pieces over the debug green: _fix148_preview.png.
import json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image
import kbw_tilepatch as k
import dirkies_fm_copies as C

WORK = r"c:\Users\josep\Kiro\zomboid\WE_submods\work\World Essentials - Community Buildworks"
B = r"C:\Users\josep\Zomboid\Workshop\TikiTownCommunityTest\Contents\mods\TikiTownCommunityTest"
bad = []


def check(c, m):
    print(("ok   " if c else "FAIL ") + m)
    if not c:
        bad.append(m)


tiles, _rep = C.tiles()
dh = C.dh_tiles()
# 1. art: per face, no overlap, no holes, same picture as the ghost composite
art = {n: np.asarray(im) for _s, n, im, _p, _c in tiles}
cells = {n: np.asarray(c) for _s, n, _im, _p, c in tiles}
worst_ov, worst_hole, nodepth = 0, 0, 0
panels = []
for name, f, cs in C.FACES:
    pos = {i: ((x - y) * 64, (x + y) * 32) for i, x, y in cs}
    mx, my = min(p[0] for p in pos.values()), min(p[1] for p in pos.values())
    W, H = max(p[0] for p in pos.values()) - mx + 128, max(p[1] for p in pos.values()) - my + 256
    cnt = np.zeros((H, W), int)
    first = np.zeros((H, W, 4), int)
    comp = Image.new("RGBA", (W, H), (0, 200, 0, 255))
    for i, x, y in sorted(cs, key=lambda c: c[1] + c[2]):
        n = C.copy_name(i)
        sx, sy = pos[i][0] - mx, pos[i][1] - my
        a = art[n][:, :, 3] > 0
        sub = first[sy:sy + 256, sx:sx + 128]
        both = a & (cnt[sy:sy + 256, sx:sx + 128] > 0)
        # 1 px bleed (note 148b): a pixel two tiles draw must be opaque and the same colour in both
        bad_bleed = both & ((art[n][:, :, 3] < 251) | (np.abs(sub[:, :, :3] - art[n][:, :, :3].astype(int)).max(2) > 0))
        cnt[sy:sy + 256, sx:sx + 128] += a
        cnt[sy:sy + 256, sx:sx + 128][bad_bleed] += 100
        sub[a & (sub[:, :, 3] == 0)] = art[n][a & (sub[:, :, 3] == 0)]
        nodepth += int((a & (cells[n][:, :, 3] == 0)).sum())
        comp.alpha_composite(Image.fromarray(art[n], "RGBA"), (sx, sy))
    al = np.zeros((H, W))
    for i, x, y in cs:
        sx, sy = pos[i][0] - mx, pos[i][1] - my
        al[sy:sy + 256, sx:sx + 128] = np.maximum(al[sy:sy + 256, sx:sx + 128], art[C.copy_name(i)][:, :, 3])
    op = al > 250
    Lm = np.zeros_like(op); Rm = np.zeros_like(op)
    for d in (1, 2, 3):
        Lm[:, d:] |= op[:, :-d]; Rm[:, :-d] |= op[:, d:]
    Um = np.zeros_like(op); Dm = np.zeros_like(op)
    Um[1:] = op[:-1]; Dm[:-1] = op[1:]
    holes = int(((~op) & Lm & Rm & (Um | Dm)).sum())
    worst_ov = max(worst_ov, int((cnt > 50).sum()))
    worst_hole = max(worst_hole, holes)
    if f in ("N", "S") or "Table" in name:
        panels.append(comp)
check(worst_ov == 0, "re-cut: pixels two tiles draw (1 px bleed) are opaque and identical (worst face %d bad)" % worst_ov)
left = max(r["holes_left"] for r in C.REPORT.values())
check(left == 0, "re-cut: no holes left on the joins (worst face %d; %d hole-like px elsewhere, e.g. between slats, kept)"
      % (left, worst_hole))
check(nodepth == 0, "re-cut: every art pixel has depth (%d without)" % nodepth)
# 2. built tiledefs
for root, label in ((WORK, "work"), (B, "bundle")):
    _v, ts, _o = k._parse(open(os.path.join(root, "42", "media", "kbwcommunity_iceshell.tiles"), "rb").read())
    pb = ts[b"KBWCommunityIceShellB"][6]
    ok = all(sorted(pb[s - 512]) == sorted(p) for s, _n, _im, p, _c in tiles + dh)
    check(ok and ts[b"KBWCommunityIceShellB"][5] <= 512, "%s: IceShellB slots carry the copies' props (%d tiles)" % (label, ts[b"KBWCommunityIceShellB"][5]))
    dp = os.path.join(root, "common", "media", "depthmaps", "DEPTH_KBWCommunityIceShellB.png")
    d = np.asarray(Image.open(dp).convert("RGBA"))
    empty = [n for s, n, im, _p, _c in tiles + dh
             if ((np.asarray(im)[:, :, 3] > 0) & (d[((s - 512) // 8) * 256:((s - 512) // 8) * 256 + 256,
                                                     ((s - 512) % 8) * 128:((s - 512) % 8) * 128 + 128][:, :, 3] == 0)).any()]
    check(not empty, "%s: depth under every copy's art %s" % (label, empty[:3]))
# 3. double-hung: north copies use vanilla's NORTH window cell
dep = np.asarray(Image.open(C._VAN_WIN_DEPTH).convert("RGBA"))
dc = dep.shape[1] // 128
cN = k._vanilla_depth_cell_index("fixtures_windows_01", 1)
cellN = dep[(cN // dc) * 256:(cN // dc) * 256 + 256, (cN % dc) * 128:(cN % dc) * 128 + 128]
check(all(np.array_equal(np.asarray(c), cellN) for s, n, im, p, c in dh if (s - C.DH_BASE) % 2 == 1), "double-hung N copies: N window depth")
check(all((b"attachedN", b"") in p for s, n, im, p, c in dh if (s - C.DH_BASE) % 2 == 1), "double-hung N copies: attachedN")
# 4. definitions
d85 = json.load(open(os.path.join(WORK, "42", "media", "KnoxBuildworks", "definitions", "85_community_dirkies_furniture_more.json"), encoding="utf-8-sig"))
d86 = json.load(open(os.path.join(WORK, "42", "media", "KnoxBuildworks", "definitions", "86_community_dirkies_walls_windows.json"), encoding="utf-8-sig"))
by85 = {b["id"].rsplit(".", 1)[1]: b for b in d85["buildables"]}
by86 = {b["id"].rsplit(".", 1)[1]: b for b in d86["buildables"]}
multi = [b for b in d85["buildables"] if b["id"].rsplit(".", 1)[1].startswith(("bed_", "bath_")) or b["id"].endswith("_large")]
check(len(multi) == 13 and not re.search(r"furniture_more_ddd_01_\d+", json.dumps([b["stages"] for b in multi])),
      "beds / bath / 2-wide tables use only the re-cut copies")
dc_ = by85.get("deck_chair")
fs = dc_["stages"][0]["geometry"]["faces"] if dc_ else {}
check("deck_lounger" not in by85 and all(sum(len(r) for r in fs[f]["layers"][0]["rows"]) == 2 for f in "NWSE"),
      "deck chair: one 2-tile piece, 4 facings")
check(all(by86[s]["stages"][0]["geometry"]["faces"][f]["layers"][0]["rows"][0][0].startswith("KBWCommunityIceShellB_")
          for s in ("double_hung_white", "double_hung_chrome") for f in "WN"), "double-hung pieces use the copies")
panes = [by86[s] for s in ("paneled_end", "paneled_corner_1", "paneled_middle", "paneled_corner_2")]
check(all(p["placement"].get("kind") == "wall" and p["placement"].get("providesWindowFrame") and
          p["stages"][0].get("callbacks", {}).get("onCreate") == "BuildRecipeCode.windowGlass.OnCreate" for p in panes),
      "paneled storefront: standalone wall-type windows (%s)" % ", ".join(p["displayName"] for p in panes))
# 5. statuses in the bundle
m = json.load(open(os.path.join(B, "42", "media", "KnoxBuildworks", "definitions", "90_merged_test_all.json"), encoding="utf-8"))
st = {b["id"]: b["category"] for b in m["buildables"]}
done = [i for i in st if i.startswith(("community.dirkies.furniture_more.", "community.dirkies.walls_windows.")) and st[i].endswith("Completed")]
check(len(done) == 70, "bundle: %d confirmed Dirkies pieces Completed (expected 70: 5 chairs, 10 tables, armchair, 2 toilets, "
      "50 wall pieces, tall grid, white storefront)" % len(done))
# 6. Restore Window covers Community windows; new LED colours
wr = open(os.path.join(B, "42", "media", "lua", "shared", "KBWTikiTown_WindowRestore.lua"), encoding="utf-8").read()
check('"community."' in wr, "bundle: Restore Window accepts community.* windows")
import tikitown_decor_batch as tdb
d57 = json.load(open(os.path.join(B, "42", "media", "KnoxBuildworks", "definitions", "90_merged_test_all.json"), encoding="utf-8"))
leds = sorted(b["displayName"] for b in d57["buildables"] if ".light_led_" in b["id"])
check(len(leds) == 10, "bundle: 10 LED wall lights: %s" % ", ".join(leds))
_v, ts, _o = k._parse(open(os.path.join(B, "42", "media", "kbwtikitown_walloverlays.tiles"), "rb").read())
ex = ts[b"KBWTikiTownExtras"][6]
okl = True
for k_, (_s, _c, _h, rgb) in enumerate(tdb.LED_EXTRA):
    for f in (0, 1):
        p = dict(ex[tdb.LED_BASE + 2 * (len(tdb.LEDS) + k_) + f])
        okl &= (p.get(b"lightR"), p.get(b"lightG"), p.get(b"lightB")) == tuple(str(v).encode() for v in rgb) and b"lightswitch" in p
check(okl, "bundle: new LED copies carry their light colour")
check(st.get("community.dirkies.furniture_more.bed_dark_double", "").endswith("In Progress"), "bundle: beds stay In Progress")
# preview
Wp = sum(p.width for p in panels[:8]); Hp = max(p.height for p in panels[:8])
pv = Image.new("RGBA", (Wp, Hp), (0, 200, 0, 255)); x = 0
for p in panels[:8]:
    pv.alpha_composite(p, (x, 0)); x += p.width
pv.save(os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fix148_preview.png"))
print("FAILURES:", len(bad))
