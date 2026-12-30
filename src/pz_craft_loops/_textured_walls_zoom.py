# Zoom crops of _textured_walls_preview.png (the debug test structure, ground level, on the debug floor with its grid lines): a stretch of
# plain W walls and a stretch of plain N walls near the NW corner, x4, so every square join is where a floor grid line meets the wall.
import os
from PIL import Image
here = os.path.dirname(os.path.abspath(__file__))
im = Image.open(os.path.join(here, "_textured_walls_preview.png"))
# preview geometry (debug_test_structure.preview): n = 20, ox = 21 * 64, tile of square (x, y) at (ox + (x - y) * 64 - 64, (x + y) * 32)
ox = 21 * 64
w = im.crop((ox - 64 - 4 * 64, 0, ox - 64 + 128, 3 * 32 + 256)).resize((4 * (6 * 64), 4 * (3 * 32 + 256)), Image.NEAREST)
n = im.crop((ox - 64, 0, ox - 64 + 6 * 64, 3 * 32 + 256)).resize((4 * (6 * 64), 4 * (3 * 32 + 256)), Image.NEAREST)
out = Image.new("RGBA", (w.width + n.width + 20, w.height), (20, 20, 20, 255))
out.paste(w, (0, 0))
out.paste(n, (w.width + 20, 0))
out.save(os.path.join(here, "_textured_walls_zoom.png"))
