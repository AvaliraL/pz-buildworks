# Read-only: buildables still In Progress in the test bundle, grouped by category / subcategory.
import collections, glob, json, os
M = r"c:\Users\josep\Kiro\zomboid\tikitown\merged_test_upload\Contents\mods\TikiTownCommunityTest\42\media\KnoxBuildworks\definitions"
c = collections.defaultdict(list)
for p in glob.glob(os.path.join(M, "*.json")):
    d = json.load(open(p, encoding="utf-8-sig"))
    for b in d.get("buildables", []) if isinstance(d, dict) else []:
        if "In Progress" in b.get("category", ""):
            c[(b["category"], b.get("subcategory", ""))].append(b.get("displayName") or b["id"])
for k, v in sorted(c.items()):
    print("%-40s %-28s %3d  e.g. %s" % (k[0], k[1], len(v), v[:3]))
print("total", sum(len(v) for v in c.values()))
