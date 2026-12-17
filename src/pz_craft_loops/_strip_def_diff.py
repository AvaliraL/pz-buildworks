# Note 166e (read-only): a bundle theatre strip definition vs WE's own (what 166d's stages patch changed), and NativeObjectFactory.resolve.
import glob, json, os
M = r"c:\Users\josep\Kiro\zomboid\tikitown\merged_test_upload\Contents\mods\TikiTownCommunityTest\42\media\KnoxBuildworks\definitions"
WE = r"C:\Program Files (x86)\Steam\steamapps\workshop\content\108600\3733324672\mods\World Essentials - Knox Buildworks Expansion\42\media\KnoxBuildworks\definitions"
bid = "worldessentials.kbw.location_entertainment_theatre_01_136"
we = [b for b in json.load(open(os.path.join(WE, "06_furniture.json"), encoding="utf-8-sig"))["buildables"] if b["id"] == bid][0]
bun = None
for p in glob.glob(os.path.join(M, "*.json")):
    d = json.load(open(p, encoding="utf-8-sig"))
    for b in d.get("buildables", []) if isinstance(d, dict) else []:
        if b["id"] == bid:
            bun = (os.path.basename(p), b)


def flat(x, pre=""):
    if isinstance(x, dict):
        for k2, v in x.items():
            yield from flat(v, pre + "." + k2)
    elif isinstance(x, list):
        for i, v in enumerate(x):
            yield from flat(v, pre + "[%d]" % i)
    else:
        yield pre, x


a, b = dict(flat(we)), dict(flat(bun[1]))
print("bundle file", bun[0])
for k2 in sorted(set(a) | set(b)):
    if a.get(k2) != b.get(k2):
        print("  %-60s WE=%r  bundle=%r" % (k2, a.get(k2), b.get(k2)))
