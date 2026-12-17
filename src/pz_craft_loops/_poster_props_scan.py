# Wall art pick-up (user, 2026-12-14: Pick Up does not work on Sunset Wall Art (Tall)): the pack props of every file-57 poster tile and
# what our patch adds, plus which Knox build branch they take (attached* = wall-decoration sprite -> attached sprite, no object). Read-only.
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kbw_tilepatch as k

_v, ts, _o = k._parse(open(k._TIKITOWN_TILES, "rb").read())
groups = k._tt_poster_groups(ts)
add = {}
for g in groups:
    for i in g[1]:
        add.setdefault((g[0], i), []).extend(a for a, _b in g[2])
doc = json.load(open(r"c:\Users\josep\Kiro\zomboid\tikitown\57_tikitown_decor_batch.json", encoding="utf-8"))
ATT = {b"attachedN", b"attachedW", b"attachedE", b"attachedS"}
for b in doc["buildables"]:
    if b["subcategory"] != "Posters":
        continue
    for f, face in b["stages"][0]["geometry"]["faces"].items():
        for row in face["layers"][0]["rows"]:
            for s in row:
                sh, i = s.rsplit("_", 1)
                p = dict(ts[sh.encode()][6][int(i)])
                tsn = sh.encode() if isinstance(groups[0][0], bytes) else sh
                print("%-46s %s %-36s %s | patch adds %s | attached %s | WallOverlay %s" % (
                    b["id"].split(".")[-1], f, s, sorted(x.decode() for x in p), add.get((tsn, int(i)), []),
                    bool(ATT & set(p)), b"WallOverlay" in p))
