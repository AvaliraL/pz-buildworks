# Toilet roll holder copies on the debug W / N walls, and the blue LED N / W copies side by side. _fix152_view.png (x3).
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image
import kbw_tilepatch as k
import tikitown_decor_batch as tdb
import debug_test_walls as D

cache = os.path.join(os.path.dirname(os.path.abspath(__file__)), "_cache_walloverlays")
_v, tts, _o = k._parse(open(k._TIKITOWN_TILES, "rb").read())
dbg = {j: im for j, im, _p in D.tiles()[0]}
tr = {n: im for n, im, _p in tdb.toilet_roll_tiles(tts, cache)}
leds = {n: im for n, im, _p, _s in tdb.led_tiles(tts, cache)}
out = Image.new("RGBA", (128 * 4, 256), (40, 40, 40, 255))
out.alpha_composite(dbg[0], (0, 0)); out.alpha_composite(tr[tdb.toilet_roll_sprite("W")], (0, 0))
out.alpha_composite(dbg[1], (128, 0)); out.alpha_composite(tr[tdb.toilet_roll_sprite("N")], (128, 0))
ci = [s for s, _c, _n, _w in tdb.LEDS].index("blue")
out.alpha_composite(dbg[1], (256, 0)); out.alpha_composite(leds[tdb.led_sprite(ci, "N")], (256, 0))
out.alpha_composite(dbg[0], (384, 0)); out.alpha_composite(leds[tdb.led_sprite(ci, "W")], (384, 0))
out.resize((out.width * 3, out.height * 3), Image.NEAREST).save(
    os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fix152_view.png"))
print("ok")
