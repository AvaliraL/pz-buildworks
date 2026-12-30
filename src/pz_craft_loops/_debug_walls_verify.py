# Verify the test-only debug walls / floor in the bundle, and that none of it reaches the WE work copy.
import glob, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kbw_tilepatch as k
import debug_test_walls as D

B = r"C:\Users\josep\Zomboid\Workshop\TikiTownCommunityTest\Contents\mods\TikiTownCommunityTest"
WORK = r"c:\Users\josep\Kiro\zomboid\WE_submods\work"
bad = []


def check(c, m):
    print(("ok   " if c else "FAIL ") + m)
    if not c:
        bad.append(m)


mi = open(os.path.join(B, "42", "mod.info"), encoding="utf-8").read()
check("pack=KBWTestDebug" in mi and "tiledef=kbwtestdebug 8171" in mi, "mod.info lines")
check(mi.count(" 8171") == 1, "8171 used once in mod.info")
check(os.path.isfile(os.path.join(B, "42", "media", "texturepacks", "KBWTestDebug.pack")), "pack written")
_v, ts, _o = k._parse(open(os.path.join(B, "42", "media", "kbwtestdebug.tiles"), "rb").read())
props = ts[b"KBWTestDebug"][6]
_v, tts, _o = k._parse(open(k._TIKITOWN_TILES, "rb").read())
src = tts[b"tt_newburbs_interiors_01"][6]
check(all(sorted(props[i]) == sorted(src[i]) for i in range(32)), "wall copies carry the source props exactly")
fp = dict(props[32])
check(b"solidfloor" in fp and fp.get(b"MoveType") == b"FloorTile" and fp.get(b"CustomName") == b"Debug Floor", "floor props")
defs = json.load(open(os.path.join(B, "42", "media", "KnoxBuildworks", "definitions", "90_merged_test_all.json"), encoding="utf-8"))
dbg = [b for b in defs["buildables"] if b["id"].startswith(D.ID_PREFIX)]
check(len(dbg) == 16 and all(b["category"] == D.CATEGORY for b in dbg), "16 debug pieces in '%s'" % D.CATEGORY)
s = json.dumps(dbg)
used = {int(x) for x in __import__("re").findall(r"KBWTestDebug_(\d+)", s)}
check(all(props[i] for i in used), "every sprite used has props (%d sprites)" % len(used))
check("tt_newburbs_interiors" not in json.dumps([b["stages"] for b in dbg]), "no pack sprites left in the geometry")
ig = json.load(open(os.path.join(B, "42", "media", "lua", "shared", "Translate", "EN", "IG_UI.json"), encoding="utf-8"))
check(all(ig.get(b["translationKey"]) == b["displayName"] for b in dbg), "names in IG_UI")
dz = open(os.path.join(B, "common", "media", "tileDepthTextureAssignments.txt"), encoding="utf-8").read()
check(dz.count("KBWTestDebug_") == 12 and dz.rstrip().endswith("}"), "12 depth lines appended (6 debug + 6 wallpaper copies), file closed")
# textured-wall capability test: the 15 wallpaper pieces, on copies 40-71 with the source tiles' props, depth assignment and card
wp = [b for b in defs["buildables"] if b["id"].startswith(D.WALLPAPER_PREFIX)]
check(len(wp) == 15 and all(b["displayName"].startswith(D.WALLPAPER_NAME) and (b.get("group") or {}).get("name") == D.WALLPAPER_NAME
                            for b in wp), "15 wallpaper pieces, one card")
wsp = {s for b in wp for f in b["stages"][0]["geometry"]["faces"].values() for L in f["layers"] for r in L["rows"] for s in r}
check(wsp and all(int(s.rsplit("_", 1)[1]) >= D.WALLPAPER_BASE for s in wsp), "wallpaper pieces use only the textured copies (%d sprites)" % len(wsp))
src_of = {s: int(s.rsplit("_", 1)[1]) - D.WALLPAPER_BASE for s in wsp}
check(all(sorted(dict(ts[D.TILESET.encode()][6][int(s.rsplit("_", 1)[1])]).items()) == sorted(dict(ts[D.TILESET.encode()][6][j]).items())
          for s, j in src_of.items()), "wallpaper copies carry the same props as the debug copies")
check(all(ig.get(b["translationKey"]) == b["displayName"] for b in wp) and ig.get("IGUI_kbwtest_wallpaper_group") == D.WALLPAPER_NAME,
      "wallpaper names + card in IG_UI")
leak = [p for p in glob.glob(os.path.join(WORK, "**", "*"), recursive=True)
        if os.path.isfile(p) and ("KBWTestDebug" in os.path.basename(p) or "kbwtestdebug" in os.path.basename(p))]
check(not leak, "nothing in the WE work copy %s" % leak[:3])
print("FAILURES:", len(bad))
