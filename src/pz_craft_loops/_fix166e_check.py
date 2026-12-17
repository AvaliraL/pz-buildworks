# Note 166e (read-only, built bundle): LED floor light colours = the matching bulb, recipes take that bulb; statuses.
import glob, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kbw_tilepatch as k
import led_floor_lights as lfl

M = r"c:\Users\josep\Kiro\zomboid\tikitown\merged_test_upload\Contents\mods\TikiTownCommunityTest\42\media"
fails = []


def check(ok, msg):
    print(("ok   " if ok else "FAIL ") + msg)
    if not ok:
        fails.append(msg)


_v, ts, _o = k._parse(open(os.path.join(M, "kbwcommunity_store.tiles"), "rb").read())
for j, (_t, slug, _n, rgb) in enumerate(lfl.COPIES):
    p = dict((a.decode(), b.decode()) for a, b in ts[lfl.TILESET.encode()][6][j])
    got = (int(p["lightR"]), int(p["lightG"]), int(p["lightB"]))
    check(got == rgb, "%s: light %s" % (slug, got))
defs = {}
for f in glob.glob(os.path.join(M, "KnoxBuildworks", "definitions", "*.json")):
    d = json.load(open(f, encoding="utf-8-sig"))
    for b in d.get("buildables", []) if isinstance(d, dict) else []:
        defs[b["id"]] = b
for _t, slug, _n, _c in lfl.COPIES:
    b = defs["community.vanilla.led_bar_floor_light_" + slug]
    items = [i for x in b["stages"][0]["requirements"]["inputs"] for i in x.get("items", [])]
    check(lfl.BULBS[slug] in items, "%s recipe takes %s" % (slug, lfl.BULBS[slug]))
want = (["worldessentials.tikitown.props05_fish_tank"]
        + ["worldessentials.tikitown.trim01_%s_%s" % (s, r) for s in ("tan_stone", "gray_stone", "black") for r in ("run", "corner", "end")]
        + ["worldessentials.kbw.recreational_01_%d" % i for i in range(88, 95)]
        + ["community.vanilla.led_bar_floor_light_" + c[1] for c in lfl.COPIES])
bad = [(i, defs[i].get("category")) for i in want if "In Progress" in defs[i].get("category", "")]
check(not bad, "%d pieces Completed %s" % (len(want), bad[:4]))
print("FAILURES: %d" % len(fails))
sys.exit(1 if fails else 0)
