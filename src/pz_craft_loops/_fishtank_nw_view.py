# Note 166c preview: both fish tank copies over the debug green with the NW-square boundary line, and the count of glass px made opaque.
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image, ImageDraw
import tt_polish_copies as P

out = Image.new("RGBA", (256, 256), (0, 200, 0, 255))
for n, s in enumerate(("tikitown-props-05_8", "tikitown-props-05_9")):
    im = [t for t in P.tiles() if t[0] == P.copy_name(s)][1 - 1 if False else 0][1] if False else [t for t in P.tiles() if t[0] == P.copy_name(s)][0][1]
    a = np.asarray(im)[:, :, 3]
    print(s, "glass px left", int(((a >= 41) & (a < 200)).sum()), "opaque", int((a >= 200).sum()))
    out.alpha_composite(im, (n * 128, 0))
d = ImageDraw.Draw(out)
lift = 2 * (34 - 18)
for n in range(2):
    d.line([(n * 128, 156 + lift), (n * 128 + 64, 124 + lift)], fill=(255, 0, 255, 255))
out.crop((0, 60, 256, 220)).resize((1024, 640), Image.NEAREST).save(os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fishtank_nw.png"))
