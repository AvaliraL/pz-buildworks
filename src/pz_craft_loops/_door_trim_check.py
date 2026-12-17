# Door Trim (file 35 door_casing_01) per colour: definition (placement / object / stage keys) and the pack props of its tiles (6 W, 7 N),
# plus the same tiles in our shipped patch files. Read-only.
import glob, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kbw_tilepatch as k
import newburbs_trim as nt

B = r"C:\Users\josep\Zomboid\Workshop\TikiTownCommunityTest\Contents\mods\TikiTownCommunityTest\42"
m = {b["id"]: b for b in json.load(open(os.path.join(B, "media", "KnoxBuildworks", "definitions", "90_merged_test_all.json"),
                                       encoding="utf-8"))["buildables"]}
_v, tt, _o = k._parse(open(k._TIKITOWN_TILES, "rb").read())
patch = {}
for p in glob.glob(os.path.join(B, "media", "*.patch.tiles")):
    patch[os.path.basename(p)] = k._parse(open(p, "rb").read())[1]
for sheet, word in nt.SHEETS:
    i = "tikitown.newburbs_trim.%s_door_casing_01" % sheet
    b = m.get(i)
    t = tt.get(sheet.encode())
    pr = {n: [a.decode() for a, _b in t[6][n]] if t and n < len(t[6]) else None for n in (6, 7)}
    st = b["stages"][0] if b else {}
    pp = {}
    for pn, ts in patch.items():
        tp = ts.get(sheet.encode())
        if tp:
            pp[pn] = {n: [a.decode() for a, _b in tp[6][n]] for n in (6, 7)}
    print("%-14s %-34s object %s | health %s | tiles %s | patched %s" % (
        word, b["placement"] if b else None, st.get("object"), st.get("health"), pr, pp or "-"))
