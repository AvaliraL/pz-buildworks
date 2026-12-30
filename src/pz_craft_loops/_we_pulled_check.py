# Read-only: after a WE update, which of OUR files (work/ vs upstream/ differences) did WE take? For every file in work/ that differs from
# upstream/ (new or changed by us): compare the installed WE copy. JSON compared as data (formatting / order ignored; buildables by id).
#   identical     installed == work (WE took exactly our version)
#   same-content  JSON-equal after normalising
#   differs       installed exists but differs from work (WE changed it, or took part of it)
#   missing       not in the installed WE at all (WE did not take it, or removed it)
import hashlib, json, os, sys
D = r"c:\Users\josep\Kiro\zomboid\WE_submods"
WE = r"C:\Program Files (x86)\Steam\steamapps\workshop\content\108600\3733324672\mods"
PAIRS = [("World Essentials - Community Buildworks", "World Essentials - Community Buildworks"),
         ("World Essentials - TikiTown Buildworks", "World Essentials - TikiTown Buildworks"),
         ("World Essentials (base, our files only)", "World Essentials"),
         ("World Essentials - Knox Buildworks Expansion (our files only)", "World Essentials - Knox Buildworks Expansion")]


def sha(p):
    return hashlib.sha1(open(p, "rb").read()).hexdigest()


def norm(p):
    raw = open(p, "rb").read()
    if p.lower().endswith(".json"):
        try:
            d = json.loads(raw.decode("utf-8-sig"))
        except Exception:
            return raw
        if isinstance(d, dict) and isinstance(d.get("buildables"), list):
            d = dict(d, buildables=sorted(d["buildables"], key=lambda b: b.get("id", "")))
        return json.dumps(d, sort_keys=True).encode()
    return raw.replace(b"\r\n", b"\n")


def files(root):
    out = {}
    for dp, _dn, fn in os.walk(root):
        for f in fn:
            p = os.path.join(dp, f)
            out[os.path.relpath(p, root)] = p
    return out


res = {}
lines = []
for ours, inst in PAIRS:
    w, u = files(os.path.join(D, "work", ours)), files(os.path.join(D, "upstream", ours))
    ours_changed = sorted(r for r in w if r not in u or sha(w[r]) != sha(u[r]))
    for r in ours_changed:
        ip = os.path.join(WE, inst, r)
        if not os.path.isfile(ip):
            cat = "missing"
        elif sha(ip) == sha(w[r]):
            cat = "identical"
        elif norm(ip) == norm(w[r]):
            cat = "same-content"
        else:
            cat = "differs"
        res.setdefault((ours, cat), []).append(r)
for (ours, cat), rs in sorted(res.items()):
    lines.append("== %s: %s %d" % (ours, cat, len(rs)))
    if cat in ("differs", "missing"):
        lines += ["     " + r for r in rs]
open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "_we_pulled_check.txt"), "w", encoding="utf-8").write("\n".join(lines))
print("\n".join(lines))
