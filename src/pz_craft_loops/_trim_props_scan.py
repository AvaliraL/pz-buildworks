# Newburbs / TikiTown trim (file 35): per piece, its placement kind and the pack props of its tiles, to see which kind:wall pieces
# are really overlay art (WallOverlay / attached*, no Wall flags) and so replace the wall they are built on. Read-only.
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kbw_tilepatch as k
import newburbs_trim as nt

_v, ts, _o = k._parse(open(k._TIKITOWN_TILES, "rb").read())
for sheet in ("tikitown_trim_02_yellow", "tt_newburbs_trim_01_white"):
    print("==", sheet)
    t = ts.get(sheet.encode())
    for slug, faces, suffix, pc, _fam in nt.PIECES:
        kind = nt._placement(pc)["kind"]
        row = []
        for e, i in faces.items():
            p = sorted(a.decode() for a, _b in t[6][i]) if t and i < len(t[6]) else None
            row.append("%s%d:%s" % (e, i, ",".join(p) if p else "-"))
        print("  %-20s %-8s %-8s %s" % (slug, pc, kind, " | ".join(row)))
