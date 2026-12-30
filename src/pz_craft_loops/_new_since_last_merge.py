# Read-only: buildables WE's 2026-12-30 version has that its 2026-11-25 version (the last merge of ours before this update) did not, per
# submod / category / subcategory / card, read from the two baseline tags of the pz-buildworks repo. Also renamed pieces and pieces whose card changed.
# Writes _new_since_last_merge.json (the full list) and prints a summary.
import collections, glob, json, os, subprocess, sys

REPO = r"c:\Users\josep\Kiro\pz-buildworks"
GIT = os.path.join(sorted(glob.glob(os.path.join(os.environ["LOCALAPPDATA"], "GitHubDesktop", "app-*")))[-1], "resources", "app", "git", "cmd", "git.exe")
OLD, NEW = "we-baseline-2026-11-25", "we-baseline-2026-12-30"
SUBS = ["World Essentials - Community Buildworks", "World Essentials - TikiTown Buildworks", "World Essentials - Knox Buildworks Expansion (our files only)"]


def git(*a):
    return subprocess.run([GIT] + list(a), cwd=REPO, capture_output=True).stdout


def defs(tag, sub):
    out = {}
    names = git("ls-tree", "-r", "--name-only", tag, "--", "we/" + sub).decode("utf-8").splitlines()
    for n in names:
        if "/KnoxBuildworks/definitions/" in n and n.endswith(".json"):
            try:
                d = json.loads(git("show", "%s:%s" % (tag, n)).decode("utf-8-sig"))
            except Exception:
                continue
            for b in d.get("buildables", []) if isinstance(d, dict) else []:
                out[b["id"]] = {"name": b.get("displayName"), "cat": b.get("category"), "sub": b.get("subcategory"),
                                "card": (b.get("group") or {}).get("name"), "file": os.path.basename(n)}
    return out


res = {"new": [], "renamed": [], "recard": []}
for sub in SUBS:
    o, n = defs(OLD, sub), defs(NEW, sub)
    for i, b in n.items():
        if i not in o:
            res["new"].append(dict(b, id=i, submod=sub.split(" - ")[1].split(" (")[0]))
        elif o[i]["name"] != b["name"]:
            res["renamed"].append({"id": i, "old": o[i]["name"], "new": b["name"], "submod": sub.split(" - ")[1].split(" (")[0]})
        elif o[i]["card"] != b["card"] or o[i]["sub"] != b["sub"]:
            res["recard"].append({"id": i, "name": b["name"], "old": (o[i]["cat"], o[i]["sub"], o[i]["card"]), "new": (b["cat"], b["sub"], b["card"])})
    print("%s: old %d buildables, new %d" % (sub.split(" - ")[1], len(o), len(n)))
json.dump(res, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "_new_since_last_merge.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
print("new: %d | renamed: %d | moved card / subcategory: %d" % (len(res["new"]), len(res["renamed"]), len(res["recard"])))
by = collections.defaultdict(list)
for b in res["new"]:
    by[(b["submod"], b["cat"], b["sub"])].append(b)
for k in sorted(by):
    cards = sorted({b["card"] for b in by[k] if b["card"]})
    print("%-10s %-30s %-26s %4d  %s" % (k[0][:10], str(k[1])[:30], str(k[2])[:26], len(by[k]), ", ".join(sorted({b["name"] for b in by[k]})[:3])[:90]))
