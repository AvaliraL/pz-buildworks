# Verify the 2026-12-14 in-game fixes landed in the WE work copy and the test bundle (Block_Trasher overlays, Wall Bin trash
# tiles, escalator placement, two-storey trellis, ladder guard).
import glob, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kbw_tilepatch as k

WORK = r"c:\Users\josep\Kiro\zomboid\WE_submods\work"
BUNDLE = r"C:\Users\josep\Zomboid\Workshop\TikiTownCommunityTest\Contents\mods\TikiTownCommunityTest"
bad = []


def check(cond, msg):
    print(("ok   " if cond else "FAIL ") + msg)
    if not cond:
        bad.append(msg)


for root, name in ((os.path.join(WORK, "World Essentials - Community Buildworks"), "work"), (BUNDLE, "bundle")):
    lua = glob.glob(os.path.join(root, "42", "media", "lua", "server", "Items", "KBWCommunity_StoreOverlays.lua"))
    txt = open(lua[0], encoding="utf-8").read() if lua else ""
    check('overlayMap["WECommunity_Block_Trasher_0"] = {{ name = "other", tiles = {"KBWCommunityStore_224", "KBWCommunityStore_225"} }}' in txt,
          "%s: Block_Trasher_0 movie overlays registered" % name)
    check('overlayMap["WECommunity_Block_Trasher_63"]' in txt, "%s: Block_Trasher_63 overlays registered" % name)
    st = glob.glob(os.path.join(root, "42", "media", "kbwcommunity_store.tiles"))
    if st:
        _v, ts, _o = k._parse(open(st[0], "rb").read())
        n = ts[b"KBWCommunityStore"][5]
        check(n >= 236, "%s: KBWCommunityStore has %d tiles (needs >= 236, <= 512)" % (name, n))
    else:
        check(False, "%s: kbwcommunity_store.tiles found" % name)
    ic = glob.glob(os.path.join(root, "42", "media", "kbwcommunity_iceshell.tiles"))
    if ic:
        _v, ts, _o = k._parse(open(ic[0], "rb").read())
        props = ts[b"KBWCommunityIceShell"][6]
        for j, face in ((68, b"E"), (69, b"S")):
            p = dict(props[j])
            check(b"IsTrashCan" in p and p.get(b"container") == b"bin" and p.get(b"Facing") == face,
                  "%s: IceShell_%d trash can, Facing %s: %s" % (name, j, face.decode(), sorted(x.decode() for x in p)))
    else:
        check(False, "%s: kbwcommunity_iceshell.tiles found" % name)

# definitions (work copies)
d42 = glob.glob(os.path.join(WORK, "World Essentials - Community Buildworks", "42", "media", "KnoxBuildworks", "definitions",
                             "42_community_tk_containers.json"))
wb = [b for b in json.load(open(d42[0], encoding="utf-8-sig"))["buildables"] if b["id"].endswith("wall_bin.reinforced")]
s = json.dumps(wb)
check(wb and "KBWCommunityIceShell_68" in s and "KBWCommunityIceShell_69" in s and "trashcontainers_01" not in s,
      "Wall Bin (Reinforced) uses the trash-can copies")
d11 = glob.glob(os.path.join(WORK, "*Expansion*", "42", "media", "KnoxBuildworks", "definitions", "11_escalator_railings.json"))
for b in json.load(open(d11[0], encoding="utf-8"))["buildables"]:
    check(b["placement"] == {"kind": "object", "requiresFloor": False}, "%s placement %s" % (b["id"], b["placement"]))
d57 = glob.glob(os.path.join(WORK, "World Essentials - TikiTown Buildworks", "42", "media", "KnoxBuildworks", "definitions",
                             "57_tikitown_decor_batch.json"))
bs = {b["id"]: b for b in json.load(open(d57[0], encoding="utf-8-sig"))["buildables"]}
check("worldessentials.tikitown.props05_trellis_small" not in bs, "Small Trellis no longer a separate piece")
t = bs.get("worldessentials.tikitown.props05_trellis_ladder")
faces = t["stages"][0]["geometry"]["faces"] if t else {}
check(faces.get("N", {}).get("layers") == [{"rows": [["KBWTikiTownExtras_4"]]}, {"rows": [["KBWTikiTownExtras_7"]]}]
      and faces.get("W", {}).get("layers") == [{"rows": [["KBWTikiTownExtras_5"]]}, {"rows": [["KBWTikiTownExtras_6"]]}],
      "trellis is two layers: %s" % json.dumps(faces))
# ladder guard: upper layer skipped, everywhere it ships
for p in (glob.glob(os.path.join(WORK, "*", "42", "media", "lua", "shared", "KBW*_LadderGuard.lua"))
          + glob.glob(os.path.join(BUNDLE, "42", "media", "lua", "shared", "KBW*_LadderGuard.lua"))):
    check("tonumber(tile.dz) or 0) > 0 then return true end" in open(p, encoding="utf-8").read(), "guard skips upper tile: " + p)
print("FAILURES:", len(bad))
