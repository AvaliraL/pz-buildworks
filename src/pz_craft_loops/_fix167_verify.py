# Note 167 (read-only, built files): the Knox VE "Security Spotlight" pieces get our names through patches in the Community work copy and the
# test bundle; the ids exist in the installed Knox VE; our IG_UI carries the keys; no Knox VE key is shipped by us; Knox's merge gives the result.
import glob, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kbwve_name_fixes as F

W = r"c:\Users\josep\Kiro\zomboid\WE_submods\work\World Essentials - Community Buildworks\42\media"
B = r"c:\Users\josep\Kiro\zomboid\tikitown\merged_test_upload\Contents\mods\TikiTownCommunityTest\42\media"
KVE = r"C:\Program Files (x86)\Steam\steamapps\workshop\content\108600\3772269882\mods\KnoxBuildworks_Vanilla_Expanded\42\media\KnoxBuildworks\definitions"
fails = []


def check(ok, msg):
    print(("ok   " if ok else "FAIL ") + msg)
    if not ok:
        fails.append(msg)


kve = {}
for p in glob.glob(os.path.join(KVE, "**", "*.json"), recursive=True):
    d = json.load(open(p, encoding="utf-8-sig"))
    for b in d.get("buildables", []) if isinstance(d, dict) else []:
        kve[b["id"]] = b
check(all(i in kve for i in F.RENAMES), "both ids are in the installed Knox VE")


def merge(base, over):                      # Knox TableUtil.merge
    out = json.loads(json.dumps(base))
    for k, v in over.items():
        if isinstance(v, dict) and isinstance(out.get(k), dict) and not isinstance(v, list):
            out[k] = merge(out[k], v)
        else:
            out[k] = v
    return out


for root, lab, doc_name in ((W, "work Community", F.PATCH_FILE), (B, "bundle", "90_merged_test_all.json")):
    man = json.load(open(os.path.join(root, "KnoxBuildworks", "manifest.json"), encoding="utf-8"))
    check("media/KnoxBuildworks/definitions/%s" % doc_name in man["definitions"], "%s manifest lists %s" % (lab, doc_name))
    doc = json.load(open(os.path.join(root, "KnoxBuildworks", "definitions", doc_name), encoding="utf-8-sig"))
    pt = doc.get("patches", {})
    ig = json.load(open(os.path.join(root, "lua", "shared", "Translate", "EN", "IG_UI.json"), encoding="utf-8-sig"))
    for bid, (tk, name) in F.RENAMES.items():
        m = merge(kve[bid], pt.get(bid, {}))
        check(m["translationKey"] == tk and ig.get(tk) == name and m["stages"] == kve[bid]["stages"],
              "%s: %s -> %r (key %s), stages unchanged" % (lab, bid.rsplit(".", 1)[1], ig.get(tk), tk))
    check(not [k for k in ig if k.startswith("IGUI_KBWVE_")], "%s IG_UI ships no Knox VE key" % lab)
print("FAILURES: %d" % len(fails))
sys.exit(1 if fails else 0)
