"""File 24 "Bookshelf - In-Wall" (tikitown_furniture_03_40 / 41) blocked movement (user, 2026-11-26: "solid and
blocks movement"). The tile is MoveType=WallObject: vanilla hangs it on the wall edge and you walk past it.
Knox builds a non-prop object as an IsoThumpable, and without canPassThrough / blockAllSquare=False that
thumpable fills the square. Same object flags as our Raven Creek in-wall shelves (file 06). Re-runnable:
the reinforced sibling is a copy in the same file and is fixed too."""
import json

F = r"c:\Users\josep\Kiro\zomboid\tikitown\24_tikitown_bookshelves.json"
SPRITES = {"tikitown_furniture_03_40", "tikitown_furniture_03_41"}

raw = open(F, encoding="utf-8-sig").read()
doc = json.loads(raw)
fixed = []
for b in doc["buildables"]:
    for st in b.get("stages", []):
        if SPRITES & set(json.dumps(st.get("geometry", {})).replace('"', " ").split()):
            obj = st.setdefault("object", {})
            before = dict(obj)
            obj["canPassThrough"] = True
            obj["blockAllSquare"] = False
            if obj != before:
                fixed.append(b["id"])
indent = 1 if raw.startswith("{\n \"") else 2
json.dump(doc, open(F, "w", encoding="utf-8"), indent=indent, ensure_ascii=False)
print("fixed", len(fixed), fixed)
