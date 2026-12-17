# Hand-off 2026-12-16 scope (read-only): files in work/ that differ from upstream/ (new / changed / removed) per submod, and the .tiles files
# in work/ that WE's mod.info (upstream) has no tiledef line for.
import hashlib, os, re
D = r"c:\Users\josep\Kiro\zomboid\WE_submods"


def files(root):
    out = {}
    for dp, _dn, fn in os.walk(root):
        for f in fn:
            p = os.path.join(dp, f)
            out[os.path.relpath(p, root)] = hashlib.sha1(open(p, "rb").read()).hexdigest()
    return out


lines = []
for sm in sorted(os.listdir(os.path.join(D, "work"))):
    w, u = files(os.path.join(D, "work", sm)), files(os.path.join(D, "upstream", sm))
    new = sorted(set(w) - set(u))
    gone = sorted(set(u) - set(w))
    chg = sorted(r for r in set(w) & set(u) if w[r] != u[r])
    lines.append("== %s: %d new, %d changed, %d removed" % (sm, len(new), len(chg), len(gone)))
    for tag, lst in (("NEW", new), ("CHG", chg), ("DEL", gone)):
        for r in lst:
            lines.append("   %s %s" % (tag, r))
    mi = os.path.join(D, "upstream", sm, "42", "mod.info")
    if os.path.isfile(mi):
        have = set(re.findall(r"tiledef=(\S+)", open(mi, encoding="utf-8", errors="replace").read()))
        tiles = {os.path.splitext(os.path.basename(r))[0] for r in w if r.endswith(".tiles") and r.startswith("42")}
        lines.append("   tiles without a mod.info tiledef line: %s" % sorted(t for t in tiles if t not in have))
open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "_handoff166_scope.txt"), "w", encoding="utf-8").write("\n".join(lines))
print("\n".join(l for l in lines if l.startswith("==") or "tiledef" in l))
