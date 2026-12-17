"""Where do the TikiTown bin pieces (and their Reinforced siblings) land in the test bundle?"""
import json

P = (r"C:\Users\josep\Zomboid\Workshop\TikiTownCommunityTest\Contents\mods\TikiTownCommunityTest"
     r"\42\media\KnoxBuildworks\definitions\90_merged_test_all.json")
data = json.load(open(P, encoding="utf-8"))
items = data if isinstance(data, list) else data.get("buildables", data.get("items", []))
for b in items:
    i = b.get("id") or ""
    n = (b.get("name") or "").lower()
    if i.startswith("worldessentials.tikitown.") and ("bin" in i or "trash" in n or "garbage" in n or "dumpster" in n):
        print(i, "|", b.get("name"), "|", b.get("category"), "|", b.get("subcategory"))
