"""Which sprites in the TikiTown glass / window definitions have NO depth assignment anywhere
(our work copy, Drazion's pack, vanilla). 2026-11-24, windows drawing over objects in front."""
import json, re, collections

WORK = r"c:\Users\josep\Kiro\zomboid\WE_submods\work\World Essentials - TikiTown Buildworks"
DEFS = ["26_tikitown_glass.json", "51_tikitown_commercial_glass_walls.json", "34_tikitown_newburbs_windows.json"]
dep = open(WORK + r"\common\media\tileDepthTextureAssignments.txt", encoding="utf-8").read()
dz = open(r"C:\Program Files (x86)\Steam\steamapps\workshop\content\108600\3046728955\mods\Drazions Tile Pack"
          r"\common\media\tileDepthTextureAssignments.txt", encoding="utf-8", errors="replace").read()
van = open(r"C:\Program Files (x86)\Steam\steamapps\common\ProjectZomboid\media\tileDepthTextureAssignments.txt",
           encoding="utf-8", errors="replace").read()
for f in DEFS:
    d = json.load(open(WORK + r"\42\media\KnoxBuildworks\definitions" + "\\" + f, encoding="utf-8-sig"))
    sp = set(re.findall(r'"([A-Za-z][A-Za-z0-9_]*_\d+)"', json.dumps([b["stages"] for b in d["buildables"]])))
    sheets = collections.Counter(x.rsplit("_", 1)[0] for x in sp)
    miss = sorted(x for x in sp if (x + " =") not in dep and (x + " =") not in dz and (x + " =") not in van)
    print("== %s: %d buildables, %d sprites, sheets %s" % (f, len(d["buildables"]), len(sp), dict(sheets)))
    print("   kinds", collections.Counter(b["placement"]["kind"] for b in d["buildables"]))
    print("   no depth anywhere: %d %s" % (len(miss), miss[:24]))
