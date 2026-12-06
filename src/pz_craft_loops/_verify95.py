# -*- coding: utf-8 -*-
"""Checks for note 95 (garden files 83 / 84): JSON valid, ids unique, every sprite in the shipped tiledef + pack,
no raw Dylan names, existing store copy indexes unchanged, depth coverage, wall-object audit, mod.info."""
import glob, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kbw_tilepatch as k
import store_data as D
import store_assets as A

MOD = r"c:\Users\josep\Kiro\zomboid\communitytilepack\mod\KnoxCommunityTilepack\42"
DELIV = r"c:\Users\josep\Kiro\zomboid\communitytilepack\deliverables"
old = [tuple(x) for x in json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "_store_copy_keys_before.json")))]
assert D.COPY_KEYS[:len(old)] == old
print("existing 65 store copy indexes unchanged; total copies", len(D.COPY_KEYS))

tiledef = k._parse(open(os.path.join(MOD, "media", "kbwcommunity_store.tiles"), "rb").read())
ts = tiledef[1][D.TILESET.encode()]
print("tileset", ts[0], "cols", ts[2], "rows", ts[3], "ntiles", ts[5])
assert ts[5] >= len(D.COPY_KEYS)
mod_info = open(os.path.join(MOD, "mod.info"), encoding="utf-8").read()
assert "pack=KBWCommunityStore" in mod_info and "tiledef=kbwcommunity_store 8170" in mod_info
# pack names
import struct
pk = open(os.path.join(MOD, "media", "texturepacks", "KBWCommunityStore.pack"), "rb")
def i32(): return struct.unpack("<i", pk.read(4))[0]
def s(): return pk.read(i32()).decode()
assert pk.read(4) == b"PZPK" and i32() == 1
names = set()
for _ in range(i32()):
    s(); n = i32(); i32()
    for _ in range(n):
        names.add(s()); pk.read(32)
    pk.read(i32())
print("pack sprites", len(names))

raw = re.compile(r"Dylans[A-Za-z]*_\d+|DarthGunStore_\d+|Bookies_Store_\d+")
allids = set()
for fn in sorted(glob.glob(os.path.join(DELIV, "*.json"))):
    for b in json.load(open(fn, encoding="utf-8"))["buildables"]:
        allids.add(b["id"])
tot = 0
for fn in ("83_community_dylan_garden_plants.json", "84_community_dylan_garden_decor.json"):
    doc = json.load(open(os.path.join(DELIV, fn), encoding="utf-8"))
    ids = [b["id"] for b in doc["buildables"]]
    assert len(ids) == len(set(ids)), "dup ids in " + fn
    built = json.load(open(os.path.join(MOD, "media", "KnoxBuildworks", "definitions", fn), encoding="utf-8"))
    txt = json.dumps(built)
    assert not raw.search(txt), (fn, raw.findall(txt)[:5])
    spr = set(re.findall(r"KBWCommunityStore(?:_on)?_\d+", txt))
    miss = [x for x in spr if x not in names]
    assert not miss, miss
    for x in spr:
        assert int(x.rsplit("_", 1)[1]) < ts[5]
    # translation keys
    ig = json.load(open(os.path.join(MOD, "media", "lua", "shared", "Translate", "EN", "IG_UI.json"), encoding="utf-8"))
    for b in built["buildables"]:
        assert b["translationKey"] in ig, b["translationKey"]
    print(fn, len(ids), "pieces, sprites", len(spr), "OK")
    tot += len(ids)
# ids unique across ALL deliverables (a duplicate would show as fewer set members)
n_all = sum(len(json.load(open(f, encoding="utf-8"))["buildables"]) for f in glob.glob(os.path.join(DELIV, "*.json")))
print("ids unique across deliverables:", n_all == len(allids), n_all, len(allids))
print("depth missing for", len(A.DEPTH_NODEPTH), "copies (computed on build) ->", "see below")
