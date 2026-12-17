# Where did we work on the vanilla theatre neon strips before (user: "we had looked at this before but i reverted it")? Greps our project trees and the
# hand-off repo for the strip tiles / their WE ids / names. Read-only.
import os, re

ROOTS = [r"c:\Users\josep\Kiro\pz_craft_loops", r"c:\Users\josep\Kiro\zomboid", r"c:\Users\josep\Kiro\pz-buildworks", r"c:\Users\josep\Kiro\.kiro"]
PAT = re.compile(r"location_entertainment_theatre_01_(1[3-9]\d|2[0-7]\d)|Neon Light - Style|theatre_01_136|neon strip", re.I)
SKIP = ("upstream", "_cache", "node_modules", ".git")
hits = []
for root in ROOTS:
    for dp, dns, fns in os.walk(root):
        dns[:] = [d for d in dns if not any(s in d for s in SKIP)]
        for fn in fns:
            if not fn.endswith((".py", ".md", ".json", ".lua", ".txt")):
                continue
            p = os.path.join(dp, fn)
            try:
                if os.path.getsize(p) > 40_000_000:
                    continue
                with open(p, encoding="utf-8", errors="replace") as fh:
                    for n, line in enumerate(fh, 1):
                        if PAT.search(line):
                            hits.append((p, n, line.strip()[:160]))
                            break
            except OSError:
                pass
for h in hits:
    print("%s:%d  %s" % h)
print(len(hits), "files")
