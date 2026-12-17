# Side-by-side render of the Door Trim tiles (6 W, 7 N) of the orange sheet next to black and white, to confirm the orange art is the same
# door trim (only its tile properties are missing). Writes _door_trim_view.png. Read-only otherwise.
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image
import kbw_tilepatch as k
import tikitown_wall_overlays as two

CACHE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "_cache_walloverlays")
sheets = ["tt_newburbs_trim_08_black", "tt_newburbs_trim_add_01_orange", "tt_newburbs_trim_01_white"]
names = {"%s_%d" % (s, i) for s in sheets for i in (6, 7)}
k._extract_from_pack(two._TIKITOWN_PACK, names, CACHE)
out = Image.new("RGBA", (128 * 2 * len(sheets), 256), (60, 60, 60, 255))
for c, s in enumerate(sheets):
    for j, i in enumerate((6, 7)):
        p = os.path.join(CACHE, "%s_%d.png" % (s, i))
        if os.path.isfile(p):
            im = Image.open(p).convert("RGBA")
            out.alpha_composite(im, ((2 * c + j) * 128, 0))
            print(s, i, "bbox", im.getbbox())
        else:
            print(s, i, "NO ART")
out.save(os.path.join(os.path.dirname(os.path.abspath(__file__)), "_door_trim_view.png"))
