"""List the TikiTown In Progress ids in the test bundle, grouped by subcategory."""
import json
from collections import defaultdict

P = (r"C:\Users\josep\Zomboid\Workshop\TikiTownCommunityTest\Contents\mods\TikiTownCommunityTest"
     r"\42\media\KnoxBuildworks\definitions\90_merged_test_all.json")
data = json.load(open(P, encoding="utf-8"))
items = data if isinstance(data, list) else data.get("buildables", data.get("items", []))
groups = defaultdict(list)
for b in items:
    cat = b.get("category") or ""
    if "TikiTown" in cat and cat.endswith("In Progress"):
        groups[b.get("subcategory") or cat].append(b.get("id"))
for k in sorted(groups):
    print("==", k, len(groups[k]))
    for i in sorted(groups[k]):
        print("  ", i)
