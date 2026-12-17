# Prints the exact single-tile wall-hung decoration sprites whose art touches the neighbour-overlap columns (the list tt_centre_copies freezes).
# Same measure as _wallart_overlap_scan.py, limited to the decoration-type pieces (posters, window planters, the window air conditioner). Read-only.
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tt_centre_copies as C

rows = C.candidates()
for r in rows:
    print(r)
print(len(rows), "sprites;", len({r[0] for r in rows}), "distinct")
print("frozen list matches:", [r[0] for r in rows] == list(C.COPY_KEYS))
