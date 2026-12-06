import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image
import kbw_tilepatch as k
import dylan_more_data as D
HERE = os.path.dirname(os.path.abspath(__file__))
C = os.path.join(HERE, "_cache_dylan")
V = os.path.join(HERE, "_cache_vanilla101")


def bb(im):
    return im.split()[3].point(lambda v: 255 if v > 40 else 0).getbbox()


def van(sheet, i):
    n = "%s_%d" % (sheet, i)
    if not os.path.isfile(os.path.join(V, n + ".png")):
        k._extract_from_pack(k._VANILLA_TILES2X_PACK, {n}, V)
    return Image.open(os.path.join(V, n + ".png")).convert("RGBA")


def dyl(sheet, i):
    n = "%s_%d" % (sheet, i % 1000)
    if not os.path.isfile(os.path.join(C, n + ".png")):
        k._extract_from_pack(k._GUN_PACK, {n}, C)
    im = Image.open(os.path.join(C, n + ".png")).convert("RGBA")
    if i >= 1000:
        from PIL import ImageOps
        im = ImageOps.mirror(im)
    return im


if __name__ == "__main__":
    for sh, i in [("appliances_radio_01", n) for n in (0, 1, 8, 9, 16, 17)]:
        im = van(sh, i)
        print("vanilla", sh, i, bb(im))
    for sl in sys.argv[1:]:
        sheet, idx = sl.rsplit(":", 1)
        for i in map(int, idx.split(",")):
            im = dyl(sheet, i)
            print("dylan", sheet, i, bb(im))
