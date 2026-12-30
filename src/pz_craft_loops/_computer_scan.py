# Read-only: every buildable in our WE work copy (Community, TikiTown, Expansion) whose name looks like a computer, with its sprites, and whether the
# sprites are in the Server Economy suggestion's list (suggested/server-economy-computers).
import glob, json, os, re
D = r"c:\Users\josep\Kiro\zomboid\WE_submods\work"
LUA = r"c:\Users\josep\Kiro\pz-buildworks\suggested\server-economy-computers\42\media\lua\shared\HZEconomyComputerAccess.lua"
listed = set(re.findall(r'"([A-Za-z0-9_]+_\d+)"', open(LUA, encoding="utf-8").read()))
rx = re.compile(r"computer|laptop|\bpc\b|terminal|workstation|kiosk|mainframe|console|monitor", re.I)
rows = []
for f in sorted(glob.glob(os.path.join(D, "*", "42", "media", "KnoxBuildworks", "definitions", "*.json"))):
    d = json.load(open(f, encoding="utf-8-sig"))
    for b in d.get("buildables", []) if isinstance(d, dict) else []:
        nm = b.get("displayName", "")
        if not rx.search(nm):
            continue
        spr = sorted({c for st in b.get("stages", []) for fc in (st.get("geometry") or {}).get("faces", {}).values()
                      for L in fc.get("layers", []) for r in L.get("rows", []) for c in r if c})
        rows.append((os.path.basename(f), nm, spr, all(s in listed for s in spr)))
for fn, nm, spr, ok in rows:
    print("%-4s %-34s %-52s %s" % ("LIST" if ok else "----", nm[:34], fn[:52], ",".join(spr)[:110]))
