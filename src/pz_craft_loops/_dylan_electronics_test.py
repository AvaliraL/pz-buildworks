"""Mock test (lupa, `next` removed): KBWCommunity_DylanOptional.lua (dylan_more_data.write_optional_lua) and the
tile / definition data of the functional Dylan electronics (note 91).
Tested against mocks only: proves the logic, not that the game functions exist or behave this way."""
import json, os, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lupa import LuaRuntime
import dylan_more_data as D
import kbw_tilepatch as k

d = tempfile.mkdtemp()
# 2026-12-06 (user): the Lifestyle hook can be switched off (OPTIONAL_ENABLED); off = nothing written, stale copy removed
_out = os.path.join(d, D.OPTIONAL_LUA_NAME)
if D.OPTIONAL_ENABLED:
    assert D.write_optional_lua(_out) == _out and os.path.isfile(_out)
    assert D.FUNC.get("record_player") == "record"
else:
    open(_out, "w").write("-- stale")
    assert D.write_optional_lua(_out) is None and not os.path.exists(_out)
    assert D.FUNC.get("record_player") is None
# the hook's logic is tested below, from the rendered text
src = D.render_optional_lua()
BLENDER = D.piece_sprites("blender")
RECORD = D.piece_sprites("record_player")
assert len(BLENDER) == 2 and len(RECORD) == 2, (BLENDER, RECORD)


def run(active, items, sprites_ok=True, boot_only=False):
    L = LuaRuntime(unpack_returned_tuples=True)
    L.execute("next = nil")
    assert L.eval("next") is None
    L.execute(r'''
log = {}
function print(s) log[#log + 1] = tostring(s) end
handlers = {}
local function ev(name)
  handlers[name] = {}
  return { Add = function(fn) handlers[name][#handlers[name] + 1] = fn end }
end
Events = {}
for _, n in ipairs({"OnGameBoot", "OnGameStart", "OnServerStarted"}) do Events[n] = ev(n) end
function fire(name) for _, fn in ipairs(handlers[name]) do fn() end end
props = {}
sets = 0
function newProps(name)
  local t = { v = {} }
  function t:has(k) return self.v[k] ~= nil end
  function t:get(k) return self.v[k] end
  function t:set(k, val) self.v[k] = val; sets = sets + 1 end
  props[name] = t
  return t
end
spriteOk = true
function getSprite(name)
  if not spriteOk then return nil end
  local p = props[name] or newProps(name)
  return { getProperties = function() return p end }
end
activeMods = {}
function getActivatedMods() return { contains = function(_, id) return activeMods[id] == true end } end
itemsKnown = {}
function getScriptManager() return { FindItem = function(_, full) if itemsKnown[full] then return {} end return nil end } end
''')
    for m in active:
        L.execute('activeMods["%s"] = true' % m)
    for i in items:
        L.execute('itemsKnown["%s"] = true' % i)
    if not sprites_ok:
        L.execute("spriteOk = false")
    L.execute(src)
    return L


# 1) neither mod: nothing is touched, nothing errors
L = run([], [])
L.execute('fire("OnGameBoot"); fire("OnGameStart"); fire("OnServerStarted")')
assert L.eval("sets") == 0, "no mod -> no property set"

# 2) the Sapph's Cooking hook is gone (user, 2026-12): the mod being active changes nothing
L = run(["SapphCooking_B42"], ["SapphCooking.Blender"])
L.execute('fire("OnGameStart")')
assert L.eval("sets") == 0
assert "Sapph" not in src and "Blender" not in src

# 4) Lifestyle active: record player tiles get exactly the Lifestyle gramophone's properties
L = run([D.LIFESTYLE_MOD], [])
L.execute('fire("OnGameBoot")')
for s in RECORD:
    assert L.eval('props["%s"].v.CustomName' % s) == "Jukebox"
    assert L.eval('props["%s"].v.GroupName' % s) == "Gramophone"

# 5) both mods active: only the record player is touched
L = run([D.LIFESTYLE_MOD, "SapphCooking_B42"], ["SapphCooking.Blender"])
L.execute('fire("OnGameStart")')
assert L.eval("sets") == 2 * 3
for s in RECORD:
    assert L.eval('props["%s"].v.IsMoveAble' % s) == "true"
for s in BLENDER:
    assert L.eval('props["%s"] == nil' % s)

# 6) sprites not loaded yet (getSprite nil): no error, retried at the next event
L = run([D.LIFESTYLE_MOD], [], sprites_ok=False)
L.execute('fire("OnGameBoot")')
L.execute("spriteOk = true")
L.execute('fire("OnGameStart")')
for s in RECORD:
    assert L.eval('props["%s"].v.CustomName' % s) == "Jukebox"

# 7) no Events / no getActivatedMods (very early or odd environment): loading must not error
L7 = LuaRuntime(unpack_returned_tuples=True)
L7.execute("next = nil; print = function() end")
L7.execute(src)

# --- data checks: the tiles of the working pieces
names = set()
for e in D.COPIES:
    if e.get("func") in ("radio", "lamp", "spot"):
        pr = {a.decode(): b.decode() for a, b in k._dylan_more_props(e)}
        if e["func"] == "radio":
            assert pr["signal"] == "radio" and pr["IsoType"] == "IsoRadio" and pr["CustomItem"] == "Base.RadioBlack", pr
        else:
            assert "lightswitch" in pr and int(pr["LightRadius"]) >= 6 and all(c in pr for c in ("lightR", "lightG", "lightB")), pr
        names.add(e["name"])
assert names == {"Orange Retro Radio", "Boombox", "Black Alarm Clock Radio", "Brown Alarm Clock Radio",
                 "Tripod Table Lamp", "Studio Spotlight",
                 "Grey Field Radio", "Yellow Field Radio", "Blue Field Radio", "Orange Field Radio"}, names   # note 113: field radios work too

# TV tiles and screens: fixed layout (screens at +16 / +32 / +48), above the existing 3-per-TV screens, unique names
assert len(k._PACK_TVS) * 3 <= k.DYLAN_TV_BASE
allnames = []
for j in range(len(k.DYLAN_TVS)):
    scr = k.dylan_tv_screen_names(j)
    assert scr == ["%s_%d" % (k.SCREEN_TILESET, k.DYLAN_TV_BASE + j + 16 * (i + 1)) for i in range(3)]
    assert k.TV_SCREEN_MAP[k.dylan_tv_name(j)] == scr
    pr = {a.decode(): b.decode() for a, b in k.dylan_tv_props(j)}
    assert pr["signal"] == "tv" and pr["IsoType"] == "IsoTelevision" and pr["Facing"] == k.DYLAN_TVS[j][1], pr
    # note 98: exactly vanilla's table-top TV flags (they float without IsTableTop, walk-through without solidtrans)
    assert {"IsTableTop", "IsSurfaceOffset", "BlocksPlacement", "solidtrans", "IgnoreSurfaceSnap"} <= set(pr), pr
    assert pr["Surface"] == "15" and "CanScrap" not in pr, pr
    assert k.dylan_tv_name(j) in k._TABLETOP_SPRITES, "TV tile missing from the table-top height list"
    allnames += [k.dylan_tv_name(j)] + scr
assert len(set(allnames)) == len(allnames)
for slug, faces in k.DYLAN_TV_PIECES.items():
    for face, j in faces.items():
        assert {"E": "W", "S": "N"}[k.DYLAN_TVS[j][1]] == face, (slug, face)

# the generated definitions
doc = json.load(open(r"c:\Users\josep\Kiro\zomboid\communitytilepack\deliverables\78_community_dylan_electronics.json", encoding="utf-8"))
nat = {b["id"].rsplit(".", 1)[1]: b["stages"][0].get("nativeObject") for b in doc["buildables"]}
assert nat["grey_crt_tv"] == nat["retro_tv"] == {"type": "television"}
assert (nat["orange_radio"] == nat["boombox"] == nat["black_media_player"] == nat["brown_media_player"]
        == {"type": "radio"})
assert nat["tripod_lamp"] == nat["spotlight"] == {"type": "lightSwitch"}
assert nat["blender"] is None and nat["record_player"] is None
rp = next(b for b in doc["buildables"] if b["id"].endswith(".record_player"))
assert ("lifestyle-hobbies-optional" in rp["tags"]) == D.OPTIONAL_ENABLED, rp["tags"]
names78 = {b["id"].rsplit(".", 1)[1]: b["displayName"] for b in doc["buildables"]}
assert names78["black_media_player"] == "Black Alarm Clock Radio" and names78["brown_media_player"] == "Brown Alarm Clock Radio"
blender = next(b for b in doc["buildables"] if b["id"].endswith(".blender"))
assert not any("sapph" in x for x in blender["tags"]), blender["tags"]
bl = {b["id"].rsplit(".", 1)[1]: b for b in doc["buildables"]}
for s in ("black_media_player", "brown_media_player"):
    assert bl[s]["stages"][0]["requirements"] == bl["orange_radio"]["stages"][0]["requirements"]
    assert bl[s]["stages"][0]["construction"] == bl["orange_radio"]["stages"][0]["construction"]

# --- note 98: the game rejects a tileset of more than 512 tiles (in game 2026-12-04 the whole IceShell lost its props)
import glob
from collections import Counter
assert D.SPLIT == 512 and D.slot_name(511) == "KBWCommunityIceShell_511" and D.slot_name(512) == "KBWCommunityIceShellB_0"
for tf in glob.glob(r"c:\Users\josep\Kiro\zomboid\communitytilepack\mod\KnoxCommunityTilepack\42\media\*.tiles"):
    _v, tsets, _o = k._parse(open(tf, "rb").read())
    for tn, t in tsets.items():
        assert t[5] <= 512, "%s in %s has %d tiles (max 512)" % (tn, os.path.basename(tf), t[5])
_v, tsets, _o = k._parse(open(r"c:\Users\josep\Kiro\zomboid\communitytilepack\mod\KnoxCommunityTilepack\42\media\kbwcommunity_iceshell.tiles", "rb").read())
assert set(tsets) == {b"KBWCommunityIceShell", b"KBWCommunityIceShellB"}
assert len({t[4] for t in tsets.values()}) == 2          # distinct firstIds
known = set()
for tn, t in tsets.items():
    known |= {"%s_%d" % (tn.decode(), i) for i in range(t[5])}
every = set()
for fn in D.FILES.values():
    txt = open(os.path.join(r"c:\Users\josep\Kiro\zomboid\communitytilepack\deliverables", fn), encoding="utf-8").read()
    every |= set(__import__("re").findall(r"KBWCommunityIceShell\w*_\d+", txt))
assert every and every <= known, sorted(every - known)[:5]
# the pieces of the bug report: their tiles carry the props the game needs (table-top art, radio, solid fridge)
A = {n: dict((a.decode(), b.decode()) for a, b in tsets[b"KBWCommunityIceShell"][6][i])
     for n, i in (("blender", 398), ("radio", 400), ("keyboard", 410), ("boombox", 416), ("fridge", 448), ("fridge_e", 449))}
for n in ("blender", "radio", "keyboard", "boombox"):
    assert {"IsTableTop", "IsSurfaceOffset", "BlocksPlacement", "Surface"} <= set(A[n]), (n, A[n])
assert A["radio"]["IsoType"] == "IsoRadio" and A["boombox"]["IsoType"] == "IsoRadio"
for n in ("fridge", "fridge_e"):
    assert {"solidtrans", "IsFridge", "Freezer"} <= set(A[n]) and A[n]["container"] == "fridge", A[n]
# every table-top piece of files 77-80 sits on the height list under the name it really has (also the second tileset)
for e in D.COPIES:
    if e["kind"] == "tt":
        assert D.copy_name(e["sheet"], e["src"]) in k._TABLETOP_SPRITES
print("OK")

# --- note 99: appended-only copies, lit lamps, audit of files 77-84 in the built mod
import store_data as SD
assert D.copy_name(D.R3, 41) == "KBWCommunityIceShellB_66" and D.copy_name(D.R3, 43) == "KBWCommunityIceShellB_67"
assert D.copy_name(D.FR, 1009) == "KBWCommunityIceShellB_68" and D.copy_name(D.FR, 1008) == "KBWCommunityIceShellB_69"
assert D.copy_name(D.FR, 8) == "KBWCommunityIceShell_455" and D.copy_name(D.FR, 9) == "KBWCommunityIceShell_454"
assert SD.COPY_INDEX[(SD.G2, 63)] <= 178 and SD.COPY_INDEX[(SD.EL, 7)] >= 179, "store copies must only be appended"
assert len(SD.COPY_KEYS) <= 512
for key in ((SD.EL, 7), (SD.EL, 16), (SD.EL, 16 + 1000)):
    assert SD.copy_name(key) in k._TABLETOP_SPRITES or key[1] != 7, "tripod lamp must be on the table-top list"
import store_assets as SA
from PIL import ImageStat
for key, kind in (((SD.EL, 7), "lamp"), ((SD.EL, 16), "spot"), ((SD.EL, 1016), "spot")):
    art = SA._art(key)
    lit = SA.lit_lamp(art, kind, key[1] >= 1000)
    assert ImageStat.Stat(lit.convert("L"), mask=art.split()[3]).mean[0] > ImageStat.Stat(art.convert("L"), mask=art.split()[3]).mean[0] + 3, key
    assert lit.split()[3].tobytes() == art.split()[3].tobytes(), "lit art must keep the silhouette"
import _audit99
assert _audit99.main() == 0, "audit of files 77-84 failed"
print("OK note 99")


# --- note 101: copies never move, tile props, merges / removals, art pass, overlays (mock-tested Lua), lanterns
import numpy as np
from PIL import Image
assert len(D.COPIES) == 268 and D.copy_name(D.FR, 1010) == "KBWCommunityIceShellB_70" and D.copy_name(D.FR, 1011) == "KBWCommunityIceShellB_71"
# every copy index of the note-99 build stays where it was (spot checks over the whole range)
for (sh, i), name in (((D.DI, 0), "KBWCommunityIceShell_320"), ((D.EL, 8), "KBWCommunityIceShell_384"),
                      ((D.FR, 10), "KBWCommunityIceShell_456"), ((D.FR, 11), "KBWCommunityIceShell_457"),
                      ((D.R1, 14), "KBWCommunityIceShell_468"), ((D.R3, 8), "KBWCommunityIceShellB_14"),
                      ((D.R3, 22), "KBWCommunityIceShellB_28"), ((D.R3, 52), "KBWCommunityIceShellB_40"),
                      ((D.R4, 24), "KBWCommunityIceShellB_62"), ((D.R4, 26), "KBWCommunityIceShellB_65")):
    assert D.copy_name(sh, i) == name, (sh, i, D.copy_name(sh, i), name)
B = {p["slug"]: p for p in D.PIECES}
for gone in ("desk_papers", "flasks", "flask_rack", "lantern_white", "lantern_red"):
    assert B[gone]["retired"], gone
assert "dark_cabinet" not in B and "telescope_refractor" not in B
assert B["telescope_tripod"]["faces"] == {"S": [[8]], "E": [[9]], "N": [[10]], "W": [[11]]} and B["telescope_tripod"]["kind"] == "floor"
assert B["recorder_cabinet"]["faces"] == {"N": [[20]], "W": [[21]], "S": [[22]], "E": [[23]]}
assert B["treatment_chair"]["faces"] == {"N": [[10, 11]], "W": [[1010], [1011]]}
assert B["whiteboard"]["kind"] == "floor"
assert B["orange_terminal"]["name"] == "Game Console (Orange Cartridge)" and B["orange_terminal"]["surface"] == 15
assert B["electric_cabinet_blue"]["kind"] == "solid"        # a floor cabinet (art bottom 244), left as it is
# table-top tiles: IsMoveAble (vanilla canPlaceMoveableInternal refuses a table-top tile without it), diorama models Surface 21
for e in D.COPIES:
    pr = {a.decode(): b.decode() for a, b in k._dylan_more_props(e)}
    if e["kind"] in ("tt", "ttcont"):
        assert {"IsTableTop", "IsSurfaceOffset", "BlocksPlacement", "IsMoveAble", "Surface"} <= set(pr), (e["name"], pr)
        if e["sheet"] == D.DI:
            assert pr["Surface"] == "21"
    if e["kind"] == "slab":
        assert pr["Surface"] == "21" and "IsTable" in pr
    if e["kind"] == "overlay":
        assert pr == {}
    if e["kind"] == "ttcont":
        assert pr["container"] == ("safe" if "Safe" in e["name"] else "shelves"), e["name"]
# the art pass: halo cleared, radios centred, multi-tile overlap drawn once
def img(sheet, i):
    from _p101_bbox import dyl
    return dyl(sheet, i).copy()
tiles = [(D.copy_name(e["sheet"], e["src"]), img(e["sheet"], e["src"])) for e in D.COPIES]
k._dylan_polish(tiles, D.COPIES)
T = dict(tiles)
for e in D.COPIES:
    n = D.copy_name(e["sheet"], e["src"])
    a = np.array(T[n])[:, :, 3]
    if e["kind"] != "overlay":
        assert not ((a > 0) & (a < k.HALO_ALPHA)).any(), n
    if e["slug"] in D.RECENTRE:
        ys, xs = np.nonzero(a > 40)
        assert abs((xs.min() + xs.max() + 1) / 2.0 - 64) <= 1, (n, xs.min(), xs.max())
        assert 150 <= ys.max() + 1 <= max(168, 156 + (xs.max() + 1 - xs.min()) / 4.0), (n, ys.max())    # note 113: the wide field radios sit at 156 + w / 4
for (n0, g0), (n1, g1) in (((D.copy_name(D.R3, 42), (0, 0)), (D.copy_name(D.R3, 43), (1, 0))),
                           ((D.copy_name(D.R3, 41), (0, 0)), (D.copy_name(D.R3, 40), (0, 1)))):
    A0, A1 = np.zeros((300, 300), int), np.zeros((300, 300), int)
    for A, n, g in ((A0, n0, g0), (A1, n1, g1)):
        x, y = (g[0] - g[1]) * 64 + 64, (g[0] + g[1]) * 32
        A[y:y + 256, x:x + 128] = np.array(T[n])[:, :, 3]
    assert not ((A0 > 0) & (A1 > 0)).any(), "whiteboard halves still overlap"
# floor cap: never behind the floor it is drawn over
c = Image.new("RGBA", (128, 256), (250, 250, 250, 255))
capped = np.array(k._dylan_floor_cap(c, 21))
yy = np.arange(256) + 42
assert (capped[:, 0, 0] <= np.clip(637 - 2 * yy - 2, 0, 255)).all()
# overlay Lua (lupa, next removed): registers exactly the six rows
olua = open(D.write_overlay_lua(os.path.join(d, D.OVERLAY_LUA_NAME)), encoding="utf-8").read()
for bad in ("next(", "goto", "//", "&", "<<", ">>", "~="):
    assert bad not in olua.replace("-- ", ""), bad
LO = LuaRuntime(unpack_returned_tuples=True)
LO.execute("next = nil; TILEZED = nil; got = nil; function getContainerOverlays() return { addOverlays = function(_, m) got = m end } end")
LO.execute(olua)
got = LO.eval("got")
assert got is not None
want = D.overlay_map()
assert set(want) == {"KBWCommunityIceShellB_64", "KBWCommunityIceShellB_65", "WECommunity_DylansRandomFurniture03_54",
                     "WECommunity_DylansRandomFurniture03_55", "WECommunity_DylansRandomFurniture03_60",
                     "WECommunity_DylansRandomFurniture03_61"}
for kname, ovs in want.items():
    assert got[kname][1]["tiles"][1] == ovs[0] and got[kname][1]["name"] == "other"
LO2 = LuaRuntime(unpack_returned_tuples=True)
LO2.execute("next = nil; getContainerOverlays = nil")
LO2.execute(olua)                                            # no ContainerOverlays (TileZed / early): no error
# lanterns: KBWCommunityStore copies appended after the lamps, lit art brighter with the same silhouette
lk = [kk for kk in SD.COPY_KEYS if kk[0] == "DylansRandomFurniture01"]
assert [SD.COPY_INDEX[kk] for kk in lk] == [182, 183], [SD.COPY_INDEX[kk] for kk in lk]
for kk in lk:
    art = SA._art(kk)
    lit = SA.lit_lantern(art)
    assert lit.split()[3].tobytes() == art.split()[3].tobytes()
    assert ImageStat.Stat(lit.convert("L"), mask=art.split()[3]).mean[0] > ImageStat.Stat(art.convert("L"), mask=art.split()[3]).mean[0] + 8, kk
    pr = dict((a.decode(), b.decode()) for a, b in SA.tile_props(kk))
    assert {"lightswitch", "HasLightOnSprite", "LightRadius", "lightR"} <= set(pr) and "solidtrans" not in pr, pr
doc80 = json.load(open(r"c:\Users\josep\Kiro\zomboid\communitytilepack\deliverables\80_community_dylan_random_furniture.json", encoding="utf-8"))
b80 = {b["id"]: b for b in doc80["buildables"]}
for gone in ("desk_papers", "flasks", "flask_rack", "dark_cabinet", "telescope_refractor"):
    assert "community.dylan.rf." + gone not in b80, gone
assert b80["community.dylan.rf.lantern_red"]["stages"][0]["nativeObject"] == {"type": "lightSwitch"}
assert b80["community.dylan.rf.desk_rack"]["stages"][0]["container"]["type"] == "shelves"
assert "reinforce" in b80["community.dylan.rf.desk_rack"]["tags"]
print("OK note 101")

# --- note 107: stackable Cream Equipment Cabinet, container desk safes, renamed Ham Radio Transceiver
cab = [e for e in D.COPIES if e["slug"] == "cream_cabinet"]
assert len(cab) == 2
for e in cab:
    pr = {a.decode(): b.decode() for a, b in k._dylan_more_props(e)}
    assert {"IsStackable", "IsTable", "BlocksPlacement", "solidtrans"} <= set(pr), pr
    assert pr["Surface"] == "36" and pr["container"] == "locker" and pr["ContainerCapacity"] == "30", pr
    assert "IsMoveAble" in pr, pr                    # note 111: without it vanilla's canPlaceMoveableInternal refuses the stack
    assert 36 + 36 <= 96 < 2 * 36 + 36              # note 111: the 2nd is allowed (36 + 36), the 3rd refused (72 + 36): exactly 2 high
for e in D.COPIES:
    if e["slug"] in ("safe_white", "safe_black"):
        pr = {a.decode(): b.decode() for a, b in k._dylan_more_props(e)}
        assert pr["container"] == "safe" and pr["ContainerCapacity"] == "15" and "IsTableTop" in pr and "IsStackable" not in pr, pr
        assert pr["Surface"] == "34"
    elif e["kind"] == "cont" and e["slug"] != "cream_cabinet":
        assert "IsStackable" not in {a.decode() for a, _ in k._dylan_more_props(e)}, e["name"]
doc80 = json.load(open(r"c:\Users\josep\Kiro\zomboid\communitytilepack\deliverables\80_community_dylan_random_furniture.json", encoding="utf-8"))
b80 = {b["id"]: b for b in doc80["buildables"]}
for slug, ctype, cap in (("cream_cabinet", "locker", 30), ("safe_white", "safe", 15), ("safe_black", "safe", 15)):
    b = b80["community.dylan.rf." + slug]
    assert b["stages"][0]["container"] == {"type": ctype, "capacity": cap}, slug
    assert "reinforce" in b["tags"], slug
assert "table-top" in b80["community.dylan.rf.safe_white"]["tags"] and "container" in b80["community.dylan.rf.safe_black"]["tags"]
doc78 = json.load(open(r"c:\Users\josep\Kiro\zomboid\communitytilepack\deliverables\78_community_dylan_electronics.json", encoding="utf-8"))
assert next(b for b in doc78["buildables"] if b["id"] == "community.dylan.electronics.reel_recorder")["displayName"] == "Ham Radio Transceiver"
print("OK note 107")
# --- note 113: printers / microscope merged, Field Radios mirrored + working, desk rack overlays have their own cells
b80 = {b["id"]: b for b in json.load(open(r"c:\Users\josep\Kiro\zomboid\communitytilepack\deliverables\80_community_dylan_random_furniture.json", encoding="utf-8"))["buildables"]}
for gone in ("beige_printer", "microscope_white2"):
    assert "community.dylan.rf." + gone not in b80, gone
for keep in ("green_screen_pc", "microscope_black"):
    assert sorted(b80["community.dylan.rf." + keep]["stages"][0]["geometry"]["faces"]) == ["E", "N", "S", "W"], keep
assert b80["community.dylan.rf.line_printer"]["displayName"] == "Beige Computer (Rear View)"
for col in ("grey", "yellow", "blue", "orange"):
    fr = b80["community.dylan.rf.field_radio_" + col]["stages"][0]
    assert fr["nativeObject"] == {"type": "radio"} and len(fr["geometry"]["faces"]) == 2, col
# facing of the merged pieces' tiles follows the pack (green PC: 40 E, 41 S, 42 N, 43 W)
fac = {(e["src"]): _p["Facing"] for e in D.COPIES if e["slug"] == "green_screen_pc"
       for _p in [{a.decode(): b.decode() for a, b in k._dylan_more_props(e)}]}
assert fac == {41: "S", 40: "E", 42: "N", 43: "W"}, fac
mic = {(e["src"]): _p["Facing"] for e in D.COPIES if e["slug"] == "microscope_black"
       for _p in [{a.decode(): b.decode() for a, b in k._dylan_more_props(e)}]}
assert mic == {4: "S", 5: "E", 6: "N", 7: "W"}, mic
fm = [e for e in D.COPIES if e["slug"].startswith("field_radio") and e["src"] >= 1000]
assert len(fm) == 4 and all(e["func"] == "radio" for e in fm)
assert D.BASE + len(D.COPIES) <= 640        # still inside IceShell + IceShellB (each tileset <= 512)
print("OK note 113")
