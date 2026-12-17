# Note 166c checks (read-only, built files): LED bar floor lights (tiles / pack / depth / definitions / icons), WE LED floor icons, the vanilla
# _on sheet is a registered tileset, the theatre strip link Lua, the fish tank NW glass.
import glob, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import kbw_tilepatch as k
import led_floor_lights as lfl
import light_group
import tt_polish_copies as P

M = r"c:\Users\josep\Kiro\zomboid\tikitown\merged_test_upload\Contents\mods\TikiTownCommunityTest"
W = r"c:\Users\josep\Kiro\zomboid\WE_submods\work\World Essentials - Community Buildworks"
fails = []


def check(ok, msg):
    print(("ok   " if ok else "FAIL ") + msg)
    if not ok:
        fails.append(msg)


for root, label in ((os.path.join(M, "42", "media"), "bundle"), (os.path.join(W, "42", "media"), "work Community")):
    _v, ts, order = k._parse(open(os.path.join(root, "kbwcommunity_store.tiles"), "rb").read())
    check([o.decode() for o in order][:4] == ["KBWCommunityStore", "KBWCommunityStore_on", lfl.TILESET, lfl.ON_TILESET],
          "%s store tiles: tilesets %s" % (label, [o.decode() for o in order]))
    ids = [ts[o][4] for o in order]
    check(len(set(ids)) == len(ids), "%s: tileset ids unique %s" % (label, ids))
    pr = [dict((a.decode(), b.decode()) for a, b in p) for p in ts[lfl.TILESET.encode()][6][:7]]
    check(all({"lightswitch", "HasLightOnSprite", "IsMoveAble", "lightR", "lightG", "lightB", "CanScrap"} <= set(p) for p in pr)
          and not any("solidfloor" in p for p in pr), "%s: 7 LED copies are lights (colour, IsMoveAble, lit sprite, scrap), no solidfloor" % label)
    data = open(os.path.join(root, "texturepacks", "KBWCommunityStore.pack"), "rb").read()
    miss = [n for j in range(7) for n in (lfl.copy_name(j), lfl.lit_name(j)) if n.encode() not in data]
    check(not miss, "%s pack: 14 LED textures %s" % (label, miss[:3]))
common = os.path.join(M, "common", "media", "depthmaps")
for fn in ("DEPTH_%s.png" % lfl.TILESET, "DEPTH_%s.png" % lfl.ON_TILESET):
    check(os.path.isfile(os.path.join(common, fn)), "bundle depth map %s" % fn)
defs = {}
for p in glob.glob(os.path.join(M, "42", "media", "KnoxBuildworks", "definitions", "*.json")):
    d = json.load(open(p, encoding="utf-8-sig"))
    for b in d.get("buildables", []) if isinstance(d, dict) else []:
        defs[b["id"]] = b
mine = [defs.get("community.vanilla.led_bar_floor_light_" + c[1]) for c in lfl.COPIES]
check(all(mine), "bundle: 7 LED Bar Floor Light buildables")
check(all(b["iconSprite"] == lfl.lit_name(j) and b["stages"][0]["nativeObject"]["type"] == "lightSwitch" for j, b in enumerate(mine) if b),
      "LED lights: lit icon, built as light switches")
we = [defs.get("worldessentials.kbw.recreational_01_%d" % t) for t, _s, _n, _c in lfl.COPIES]
check(all(b and b.get("iconSprite") == "recreational_01_on_%d" % t for b, (t, _s, _n, _c) in zip(we, lfl.COPIES)),
      "bundle: WE's 7 LED Bar Floors show the coloured icon")
pt = json.load(open(os.path.join(r"c:\Users\josep\Kiro\zomboid\WE_submods\work\World Essentials - Knox Buildworks Expansion (our files only)",
                                 "42", "media", "KnoxBuildworks", "definitions", "99b_neon_strip_names.json"), encoding="utf-8"))["patches"]
check(pt["worldessentials.kbw.recreational_01_88"].get("iconSprite") == "recreational_01_on_88", "WE hand-off patch: icon for the LED floors")
_v, vt, _o = k._parse(open(k._VANILLA_TILES, "rb").read())
check(b"recreational_01_on" in vt, "vanilla tiledefs register recreational_01_on (so the icon sprite resolves)")
lua = open(os.path.join(M, "42", "media", "lua", "shared", light_group.LUA_NAME), encoding="utf-8").read()
check(lua == light_group.lua() and "stripLinkFrom" in lua, "bundle LightGroup Lua has the theatre strip link")
for s in ("tikitown-props-05_8", "tikitown-props-05_9"):
    im = [t for t in P.tiles() if t[0] == P.copy_name(s)][0][1]
    a = np.asarray(im)[:, :, 3]
    surf = 18 if s.endswith("_8") else 20
    nw = P._nw_glass_mask(Image.new("RGBA", (128, 256), (0, 0, 0, 100)) if False else im, surf)
    check(int(nw.sum()) == 0 and int(((a >= 41) & (a < 200)).sum()) > 500, "%s: no see-through glass over the NW square, the rest still glass" % s)
print("FAILURES: %d" % len(fails))
sys.exit(1 if fails else 0)
