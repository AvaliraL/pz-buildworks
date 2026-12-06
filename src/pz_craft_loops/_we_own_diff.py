"""Diff the installed WE copy against our work/ copy for each WE-own-change file (2026-11-24 update).
Writes _we_own_diff.txt."""
import difflib, json, os

WE = r"C:\Program Files (x86)\Steam\steamapps\workshop\content\108600\3733324672\mods"
D = r"c:\Users\josep\Kiro\zomboid\WE_submods"
MAP = {"World Essentials (base, our files only)": "World Essentials",
       "World Essentials - Knox Buildworks Expansion (our files only)": "World Essentials - Knox Buildworks Expansion"}
FILES = [
    ("World Essentials - Community Buildworks", r"42\media\KnoxBuildworks\manifest.json"),
    ("World Essentials - Community Buildworks", r"42\media\lua\client\KBWCommunity_IceMachineMenu.lua"),
    ("World Essentials - Community Buildworks", r"42\media\lua\shared\KBWCommunity_StageProperties.lua"),
    ("World Essentials - Community Buildworks", r"42\media\lua\shared\KBWCommunity_WallScreenPlacement.lua"),
    ("World Essentials - Community Buildworks", r"42\media\lua\shared\TimedActions\KBWCommunityMakeIceAction.lua"),
    ("World Essentials - TikiTown Buildworks", r"42\media\KnoxBuildworks\definitions\39_tikitown_wall_overlays.json"),
    ("World Essentials (base, our files only)", r"42\media\lua\shared\WorldEssentialsBuildworksPickup.lua"),
    ("World Essentials - Knox Buildworks Expansion (our files only)", r"42\media\KnoxBuildworks\manifest.json"),
    ("World Essentials - Knox Buildworks Expansion (our files only)", r"42\media\lua\shared\Translate\EN\IG_UI.json"),
]


def lines(p):
    return open(p, encoding="utf-8-sig", errors="replace").read().replace("\r\n", "\n").split("\n")


def json_summary(a, b):
    ja, jb = json.load(open(a, encoding="utf-8-sig")), json.load(open(b, encoding="utf-8-sig"))
    out = []
    if isinstance(ja, dict) and isinstance(jb, dict):
        for k in sorted(set(ja) | set(jb)):
            if ja.get(k) != jb.get(k):
                out.append("  key %r: work=%s  WE=%s" % (k, str(ja.get(k))[:160], str(jb.get(k))[:160]))
        return out
    # lists of buildables: compare by id
    def idx(j):
        items = j if isinstance(j, list) else j.get("buildables", [])
        return {(x.get("id") if isinstance(x, dict) else str(x)): x for x in items}
    ia, ib = idx(ja), idx(jb)
    only_w = [k for k in ia if k not in ib]
    only_we = [k for k in ib if k not in ia]
    diff = [k for k in ia if k in ib and ia[k] != ib[k]]
    out.append("  ids: work %d, WE %d; only in work %d, only in WE %d, differing %d"
               % (len(ia), len(ib), len(only_w), len(only_we), len(diff)))
    for k in (only_w[:5]):
        out.append("    only work: %s" % k)
    for k in (only_we[:5]):
        out.append("    only WE: %s" % k)
    for k in diff[:5]:
        a1, b1 = ia[k], ib[k]
        ks = [kk for kk in set(a1) | set(b1) if a1.get(kk) != b1.get(kk)]
        out.append("    differs %s: %s" % (k, ", ".join("%s work=%s WE=%s" % (kk, str(a1.get(kk))[:80], str(b1.get(kk))[:80]) for kk in ks[:3])))
    return out


out = []
for ours, rel in FILES:
    w = os.path.join(D, "work", ours, rel)
    i = os.path.join(WE, MAP.get(ours, ours), rel)
    u = os.path.join(D, "upstream", ours, rel)
    out.append("=" * 100)
    out.append("%s / %s   (work exists %s, upstream exists %s)" % (ours, rel, os.path.isfile(w), os.path.isfile(u)))
    if rel.endswith(".json"):
        try:
            out += json_summary(w, i)
        except Exception as e:
            out.append("  json compare failed: %s" % e)
        d = list(difflib.unified_diff(lines(w), lines(i), "work", "WE", n=1, lineterm=""))
        out.append("  text diff lines: %d" % len(d))
        out += d[:40]
    else:
        out += list(difflib.unified_diff(lines(w), lines(i), "work", "WE", n=2, lineterm=""))
open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "_we_own_diff.txt"), "w", encoding="utf-8").write("\n".join(out))
print(len(out))
