# Note 156: the Newburbs / TikiTown window trim and garage door trim (file 35) are overlays, so they no longer replace the wall.
# Checks the TikiTown work copy and the test bundle. Read-only.
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

WT = (r"c:\Users\josep\Kiro\zomboid\WE_submods\work\World Essentials - TikiTown Buildworks\42\media\KnoxBuildworks\definitions"
      r"\35_tikitown_newburbs_trim.json")
B = (r"C:\Users\josep\Zomboid\Workshop\TikiTownCommunityTest\Contents\mods\TikiTownCommunityTest\42\media\KnoxBuildworks"
     r"\definitions\90_merged_test_all.json")
fails = []


def check(ok, msg):
    print(("ok   " if ok else "FAIL ") + msg)
    if not ok:
        fails.append(msg)


for label, path in (("work 35", WT), ("bundle", B)):
    doc = json.load(open(path, encoding="utf-8-sig"))
    trim = [b for b in doc["buildables"] if b["id"].startswith("tikitown.newburbs_trim.")]
    win = [b for b in trim if "_window_" in b["id"]]
    gar = [b for b in trim if "_garage_trim_" in b["id"]]
    door = [b for b in trim if "_door_casing_" in b["id"]]
    walls = [b["id"] for b in trim if b["placement"].get("kind") == "wall" and "_door_casing_" not in b["id"]]
    check(len(win) == 100 and len(gar) == 30, "%s: 100 window trim + 30 garage trim pieces (%d / %d)" % (label, len(win), len(gar)))
    check(all(b["placement"] == {"kind": "overlay", "needToBeAgainstWall": True} for b in win + gar),
          "%s: window + garage trim are overlay + needToBeAgainstWall" % label)
    check(all("health" not in b["stages"][0] and b["stages"][0]["object"].get("canPassThrough") is True for b in win + gar),
          "%s: no wall health, pass-through" % label)
    check(not walls, "%s: no trim piece except Door Trim is kind wall %s" % (label, walls[:3]))
    check(len(door) == 10 and all(b["placement"]["kind"] == "wall" for b in door), "%s: the 10 Door Trims stay wall pieces" % label)
    y = [b for b in trim if b["id"].endswith(("tikitown_trim_02_yellow_window_corner_02", "tikitown_trim_02_yellow_garage_trim_03"))]
    check(len(y) == 2 and all(b["placement"]["kind"] == "overlay" for b in y), "%s: the two reported yellow pieces are overlays" % label)
print("FAILURES: %d" % len(fails))
