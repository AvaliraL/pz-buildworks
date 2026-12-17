# Note 164 test-bundle addition: WE's 24 neon strips + 7 LED bar floors are in the bundle with the hand-off names, In Progress, translated, sprites
# resolvable (vanilla tiles), and NOT in any hand-off folder. Read-only.
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kbw_tilepatch as k
import vanilla_neon as V

B = r"C:\Users\josep\Zomboid\Workshop\TikiTownCommunityTest\Contents\mods\TikiTownCommunityTest\42\media"
fails = []


def check(ok, msg):
    print(("ok   " if ok else "FAIL ") + msg)
    if not ok:
        fails.append(msg)


m = {b["id"]: b for b in json.load(open(os.path.join(B, "KnoxBuildworks", "definitions", "90_merged_test_all.json"), encoding="utf-8"))["buildables"]}
names = V.we_names()
have = [i for i in names if i in m]
check(len(have) == 31, "bundle: %d of 31 WE pieces present" % len(have))
ig = {}
for fn in ("IG_UI.json",):
    p = os.path.join(B, "lua", "shared", "Translate", "EN", fn)
    if os.path.isfile(p):
        ig.update(json.load(open(p, encoding="utf-8-sig")))
bad = [i for i in have if ig.get(m[i]["translationKey"]) != names[i][0]]
check(not bad, "bundle IG_UI: the 31 names %s" % [(i, ig.get(m[i]["translationKey"])) for i in bad[:3]])
check(all(m[i]["category"].endswith("In Progress") for i in have), "bundle: all In Progress")
cards = {(m[i].get("group") or {}).get("name") for i in have}
check(cards == {"Red Theatre Neon Strips", "Orange Theatre Neon Strips", "Blue Theatre Neon Strips", "Green Theatre Neon Strips", "Pink Theatre Neon Strips", "White Theatre Neon Strips",
                "LED Bar Floors"}, "bundle: 7 cards %s" % sorted(c for c in cards if c))
_v, vt, _o = k._parse(open(k._VANILLA_TILES, "rb").read())
miss = []
for i in have:
    for f in m[i]["stages"][0]["geometry"]["faces"].values():
        for L in f["layers"]:
            for r in L["rows"]:
                for s in r:
                    sh, _, n = s.rpartition("_")
                    if sh.encode() not in vt:
                        miss.append(s)
check(not miss, "bundle: every sprite is a vanilla tile %s" % miss[:3])
caps = [b for b in m.values() if b["id"].startswith(V.NS + "neon_cap_")]
check(all((b.get("group") or {}).get("name", "").endswith("Neon Strips") for b in caps) and len(caps) == 12,
      "bundle: the 12 Community end caps share the colour cards with the strips")
for root in (r"c:\Users\josep\Kiro\zomboid\WE_submods\work", r"c:\Users\josep\Kiro\zomboid\knox_expansion", r"c:\Users\josep\Kiro\pz-buildworks\we"):
    found = [os.path.join(dp, f) for dp, _d, fs in os.walk(root) for f in fs if "99b_we_neon_floors_test" in f]
    check(not found, "no test-only file under %s" % root)
print("FAILURES: %d" % len(fails))
