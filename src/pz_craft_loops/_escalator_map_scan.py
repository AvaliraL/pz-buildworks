"""Find vanilla map placements of fixtures_escalators_01 tiles (lotpack reader after cff29546/pzmap2dzi)."""
import os, glob, struct, re

MAPS = r"C:\Program Files (x86)\Steam\steamapps\common\ProjectZomboid\media\maps"
HERE = os.path.dirname(os.path.abspath(__file__))
SHEET = "fixtures_escalators_01_"


def u32(d, p):
    return struct.unpack_from("<I", d, p)[0], p + 4


def i32(d, p):
    return struct.unpack_from("<i", d, p)[0], p + 4


def header(path):
    d = open(path, "rb").read()
    assert d[:4] == b"LOTH"
    p = 4
    ver, p = u32(d, p)
    n, p = u32(d, p)
    tiles = []
    for _ in range(n):
        e = d.index(b"\n", p)
        tiles.append(d[p:e].decode("utf-8", "replace").strip())
        p = e + 1
    _w, p = u32(d, p)
    _h, p = u32(d, p)
    mn, p = i32(d, p)
    mx, p = i32(d, p)
    return ver, tiles, mn, mx + 1


def scan_cell(lp, tiles, mn, mx, want):
    d = open(lp, "rb").read()
    p = 8 if d[:4] == b"LOTP" else 0
    nblk, p = u32(d, p)
    table = p
    hits = []
    BS, BPC = 8, 32
    for b in range(nblk):
        pos = struct.unpack_from("<I", d, table + b * 8)[0]
        bx, by = divmod(b, BPC)
        skip = 0
        for z in range(mn, mx):
            if skip >= BS * BS:
                skip -= BS * BS
                continue
            for x in range(BS):
                if skip >= BS:
                    skip -= BS
                    continue
                for y in range(BS):
                    if skip > 0:
                        skip -= 1
                        continue
                    cnt, pos = i32(d, pos)
                    if cnt == -1:
                        skip, pos = i32(d, pos)
                        if skip > 0:
                            skip -= 1
                            continue
                    if cnt > 1:
                        pos += 4  # room id
                        ids = struct.unpack_from("<%di" % (cnt - 1), d, pos)
                        pos += 4 * (cnt - 1)
                        names = [tiles[t] for t in ids]
                        if any(n.startswith(SHEET) for n in names):
                            hits.append((bx * BS + x, by * BS + y, z, names))
    return hits


def main():
    out = []
    for m in sorted(glob.glob(os.path.join(MAPS, "*"))):
        for h in glob.glob(os.path.join(m, "*.lotheader")):
            raw = open(h, "rb").read()
            if (SHEET + "1").encode() not in raw and (SHEET + "2").encode() not in raw:
                continue
            ver, tiles, mn, mx = header(h)
            if not any(t.startswith(SHEET) for t in tiles):
                continue
            cx, cy = re.match(r"(\d+)_(\d+)", os.path.basename(h)).groups()
            lp = os.path.join(m, "world_%s_%s.lotpack" % (cx, cy))
            if not os.path.isfile(lp):
                continue
            hits = scan_cell(lp, tiles, mn, mx, SHEET)
            out.append("== %s cell %s_%s  hits=%d" % (os.path.basename(m), cx, cy, len(hits)))
            for x, y, z, names in sorted(hits, key=lambda t: (t[2], t[1], t[0])):
                out.append("  %d,%d z%d  %s" % (int(cx) * 256 + x, int(cy) * 256 + y, z,
                                                 " | ".join(n.replace(SHEET, "E") for n in names)))
    open(os.path.join(HERE, "_escalator_map_scan.txt"), "w").write("\n".join(out))
    print(len(out))


main()
