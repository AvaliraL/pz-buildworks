# Which vanilla neon sign / strip sprites does Knox Vanilla Expanded (or any other workshop mod) already build? Greps every text file under the
# workshop folder for the sprite names and the buildable ids kbw.vanillaexpanded.tiles.<sheet>_<i>. Read-only.
import os, re
from collections import defaultdict

W108 = r"C:\Program Files (x86)\Steam\steamapps\workshop\content\108600"
SHEETS = ("lighting_outdoor_01", "location_restaurant_diner_01", "signs_one-off_lights_01", "location_entertainment_theatre_01")
pat = re.compile(r"(?:kbw\.vanillaexpanded\.tiles\.)?(%s)_(\d+)" % "|".join(re.escape(s) for s in SHEETS))
want = {("lighting_outdoor_01", i) for i in (42, 43, 46, 47)} | {("location_restaurant_diner_01", i) for i in range(48, 56)} | \
    {("signs_one-off_lights_01", i) for i in range(32)} | {("location_entertainment_theatre_01", i) for i in range(136, 280)}
found = defaultdict(set)
for dp, dns, fns in os.walk(W108):
    for fn in fns:
        if not fn.endswith((".json", ".lua", ".txt")):
            continue
        p = os.path.join(dp, fn)
        try:
            if os.path.getsize(p) > 60_000_000:
                continue
            txt = open(p, encoding="utf-8", errors="replace").read()
        except OSError:
            continue
        for sh, i in pat.findall(txt):
            if (sh, int(i)) in want:
                mod = os.path.relpath(p, W108).split(os.sep)
                found[(sh, int(i))].add("/".join(mod[:1] + mod[2:3]) + " .. " + fn)
by = defaultdict(list)
for (sh, i), where in sorted(found.items()):
    for w in where:
        by[(sh, w)].append(i)
for (sh, w), idx in sorted(by.items()):
    print("%-34s %-90s %s" % (sh, w[:90], idx if len(idx) < 20 else "%d tiles %d-%d" % (len(idx), min(idx), max(idx))))
