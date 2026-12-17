# Note 157: the shipped TikiTown tile patches give the Orange Door Trim tiles (tt_newburbs_trim_add_01_orange 6 / 7) the same door-frame
# props as the other trim sheets, and nothing else on that sheet changes. Read-only.
import glob, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kbw_tilepatch as k

ROOTS = {"work": r"c:\Users\josep\Kiro\zomboid\WE_submods\work\World Essentials - TikiTown Buildworks\42\media",
         "bundle": r"C:\Users\josep\Zomboid\Workshop\TikiTownCommunityTest\Contents\mods\TikiTownCommunityTest\42\media"}
S = b"tt_newburbs_trim_add_01_orange"
_v, pack, _o = k._parse(open(k._TIKITOWN_TILES, "rb").read())
want = {6: {(b"attachedW", b""), (b"doorFrW", b"")}, 7: {(b"attachedN", b""), (b"doorFrN", b"")}}
ref = pack[b"tt_newburbs_trim_08_black"][6]
fails = []


def check(ok, msg):
    print(("ok   " if ok else "FAIL ") + msg)
    if not ok:
        fails.append(msg)


check(all(set(ref[i]) == want[i] for i in want), "black sheet 6 / 7 carry exactly those props (the model)")
for label, media in ROOTS.items():
    found = False
    for p in glob.glob(os.path.join(media, "*.patch.tiles")):
        ts = k._parse(open(p, "rb").read())[1]
        t = ts.get(S)
        if not t:
            continue
        found = True
        check(all(set(t[6][i]) == want[i] for i in want), "%s %s: orange 6 / 7 = door frame props" % (label, os.path.basename(p)))
        other = [i for i in range(len(t[6])) if i not in want and set(t[6][i]) != set(pack[S][6][i])]
        check(not other, "%s %s: no other orange tile changed %s" % (label, os.path.basename(p), other[:5]))
    check(found, "%s: a shipped patch holds the orange trim sheet" % label)
print("FAILURES: %d" % len(fails))
