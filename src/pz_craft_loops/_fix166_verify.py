# Note 166 checks (read-only, built files): fish tank copies opaque glass + LightRadius 3 (bundle tiles + depth), crown end cap depth nearer than the
# run where they overlap (bundle depth map), theatre neon names distinct from our Simon MD strip names (bundle definitions), the LightGroup lift Lua
# in the bundle / Community / work copy. Writes _fix166_fishtank.png (the two tank copies over the debug green).
import glob, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image
import kbw_tilepatch as k
import tt_polish_copies as P
import tt_trim_depth as ttd
import light_group

B = r"c:\Users\josep\Kiro\zomboid\tikitown\merged_test_upload\Contents\mods\TikiTownCommunityTest\42\media"
fails = []


def check(ok, msg):
    print(("ok   " if ok else "FAIL ") + msg)
    if not ok:
        fails.append(msg)


_v, ts, _o = k._parse(open(os.path.join(B, "kbwtikitown_walloverlays.tiles"), "rb").read())
pol = ts[P.TILESET.encode()][6]
for s in ("tikitown-props-05_8", "tikitown-props-05_9"):
    j = P.COPY_KEYS.index(s)
    pr = dict((a.decode(), b.decode()) for a, b in pol[j])
    check(pr.get("LightRadius") == "3" and "lightswitch" in pr, "%s (%s): LightRadius %s, lightswitch kept" % (P.copy_name(s), s, pr.get("LightRadius")))
t = {n: (im, c) for n, im, _p, c in P.tiles()}
panels = []
for s in ("tikitown-props-05_8", "tikitown-props-05_9"):
    im, cell = t[P.copy_name(s)]
    a = np.asarray(im)[:, :, 3]
    part = int(((a > 0) & (a < 200)).sum())
    check(part == 0, "%s: %d see-through px (alpha < 200) left (was ~2,400 glass)" % (s, part))
    d = np.asarray(cell)
    check(((d[:, :, 3] > 0) == (a > 0)).all() and not ((d[:, :, 0] == 0) & (a > 0)).any(), "%s: depth on every art px, none off the art" % s)
    bg = Image.new("RGBA", im.size, (0, 200, 0, 255))
    bg.alpha_composite(im)
    panels.append(bg)
out = Image.new("RGBA", (256, 256))
out.paste(panels[0], (0, 0)); out.paste(panels[1], (128, 0))
out.resize((768, 768), Image.NEAREST).save(os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fix166_fishtank.png"))

# crown end vs run, from the bundle's depth map
dep = np.asarray(Image.open(os.path.join(os.path.dirname(os.path.dirname(B)), "common", "media", "depthmaps", "DEPTH_%s.png" % ttd.TILESET)).convert("RGBA")).astype(int)
cols = dep.shape[1] // 128


def cell(j):
    return dep[(j // cols) * 256:(j // cols) * 256 + 256, (j % cols) * 128:(j % cols) * 128 + 128]


for edge in ("W", "N"):
    run, end = cell(ttd.COPY_KEYS.index(("run", "crown_white", edge))), cell(ttd.COPY_KEYS.index(("end", "crown_white", edge)))
    ov = (run[:, :, 3] > 0) & (end[:, :, 3] > 0)
    diff = (run[:, :, 0] - end[:, :, 0])[ov]
    check(ov.sum() > 0 and diff.min() >= 4, "crown %s: end cap nearer than the run on all %d overlap px (by %d-%d steps)" % (edge, ov.sum(), diff.min(), diff.max()))
    for slug in ("tan_stone", "gray_stone", "black"):
        r2, e2 = cell(ttd.COPY_KEYS.index(("run", slug, edge))), cell(ttd.COPY_KEYS.index(("end", slug, edge)))
        o2 = (r2[:, :, 3] > 0) & (e2[:, :, 3] > 0)
        same = (o2.sum() == 0) or ((r2[:, :, 0] - e2[:, :, 0])[o2] == 0).all()
        check(same, "%s %s: base trim end depth unchanged (same plane as its run)" % (slug, edge))

# names
names = {}
for p in glob.glob(os.path.join(B, "KnoxBuildworks", "definitions", "*.json")):
    d = json.load(open(p, encoding="utf-8-sig"))
    for b in d.get("buildables", []) if isinstance(d, dict) else []:
        names[b["id"]] = (b.get("displayName"), (b.get("group") or {}).get("name"))
th = {i: v for i, v in names.items() if "location_entertainment_theatre_01" in i or i.startswith("community.vanilla.neon_cap_")}
sm = {i: v for i, v in names.items() if i.startswith("worldessentials.simonmd.") and "Neon Strip" in (v[0] or "")}
check(len(th) == 36 and all("Theatre Neon" in v[0] and "Theatre Neon Strips" == v[1] for v in th.values()),
      "36 theatre pieces (24 WE strips + 12 caps) named / carded 'Theatre Neon' (%d)" % len(th))
clash = ({v[0] for v in th.values()} & {v[0] for v in sm.values()}) | ({v[1] for v in th.values()} & {v[1] for v in sm.values()})
check(len(sm) > 0 and not clash, "no name or card shared with our %d Simon MD strips %s" % (len(sm), sorted(clash)[:3]))
print("   e.g.", sorted({v[0] for v in th.values()})[:3], "| ours e.g.", sorted({v[0] for v in sm.values()})[:2])
ig = os.path.join(r"c:\Users\josep\Kiro\zomboid\WE_submods\work\World Essentials - Knox Buildworks Expansion (our files only)", "42", "media", "lua",
                  "shared", "Translate", "EN", "IG_UI.json")
igd = json.load(open(ig, encoding="utf-8"))
check(igd.get("IGUI_WEKBW_neon_strips_red_group") == "Red Theatre Neon Strips", "WE work IG_UI: card key renamed (%s)" % igd.get("IGUI_WEKBW_neon_strips_red_group"))

src = light_group.lua()
for p in (os.path.join(B, "lua", "shared", light_group.LUA_NAME),
          os.path.join(r"c:\Users\josep\Kiro\zomboid\WE_submods\work\World Essentials - Community Buildworks\42\media\lua\shared", light_group.LUA_NAME)):
    check(os.path.isfile(p) and open(p, encoding="utf-8").read() == src, "LightGroup lift Lua current: %s" % p)
print("FAILURES: %d" % len(fails))
sys.exit(1 if fails else 0)
