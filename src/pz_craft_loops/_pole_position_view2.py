# Pole Position: hypothesis A = tiles 0-7 on the upper storey and 8-15 one storey below on the same 8 squares (a storey is 192 px at 2x);
# hypothesis B = the reverse. Writes _pole_position_A.png / _B.png (lit art). Read-only otherwise.
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image

CACHE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "_cache_vanilla_neon")
S = "signs_one-off_lights_01"


def tile(i):
    p = os.path.join(CACHE, "%s_on_%d.png" % (S, i))
    return Image.open(p if os.path.isfile(p) else os.path.join(CACHE, "%s_%d.png" % (S, i))).convert("RGBA")


for name, upper, lower in (("A", range(0, 8), range(8, 16)), ("B", range(8, 16), range(0, 8))):
    out = Image.new("RGBA", (128 + 64 * 7, 256 + 32 * 7 + 192), (25, 25, 25, 255))
    for kk, i in enumerate(lower):
        out.alpha_composite(tile(i), (64 * kk, 32 * kk + 192))
    for kk, i in enumerate(upper):
        out.alpha_composite(tile(i), (64 * kk, 32 * kk))
    out.save(os.path.join(os.path.dirname(os.path.abspath(__file__)), "_pole_position_%s.png" % name))
