# Reconcile zomboid/WE_submods/work with WE's 2026-12-30 update (upstream/ already refreshed). Run once.
#  * every file that differs from upstream/ in Community / TikiTown / Expansion / base: WE's version replaces ours (everything we sent was taken
#    by WE, the differences are WE's rewrites, moves and formatting; verified by _we_pulled_check.py before this run);
#  * files WE moved into main World Essentials (KBWNeonPlacement, KBWElectricHeat, KBWCommunity_ContainerEnforce, KBWCommunity_PumpSinkWater,
#    and StageProperties, which was already WE's) are removed from the submod work copies;
#  * WorldEssentialsYogaAids.lua (not in WE) moves to held_back/ (user: it may be intentional that WE did not take it);
#  * the one-line MultiPart level test (note 80) is re-applied on WE's current file: this is what the hand-off sends.
# The Raven Creek submod (held) is not touched. A backup of work/ is made first.
import hashlib, os, shutil, sys

D = r"c:\Users\josep\Kiro\zomboid\WE_submods"
SUBS = ["World Essentials (base, our files only)", "World Essentials - Community Buildworks",
        "World Essentials - Knox Buildworks Expansion (our files only)", "World Essentials - TikiTown Buildworks"]
MOVED = {"kbwneonplacement.lua", "kbwelectricheat.lua", "kbwcommunity_containerenforce.lua", "kbwcommunity_pumpsinkwater.lua",
         "kbwcommunity_stageproperties.lua"}
YOGA = (SUBS[0], os.path.join("42", "media", "lua", "client", "WorldEssentialsYogaAids.lua"))
MP = (SUBS[0], os.path.join("42", "media", "lua", "shared", "WorldEssentialsBuildworksMultiPart.lua"))
OLD = "or character:getZ()~=sq:getZ() then return false end"
NEW = ("or math.abs(character:getZ()-sq:getZ())>1 then return false end -- a member may sit one storey up (two-storey street lights); "
       "any member of a build is checked, the clicked one included")


def files(root):
    out = {}
    for dp, _dn, fn in os.walk(root):
        for f in fn:
            p = os.path.join(dp, f)
            out[os.path.relpath(p, root)] = p
    return out


def sha(p):
    return hashlib.sha1(open(p, "rb").read()).hexdigest()


backup = os.path.join(D, "work_backup_2026-12-30")
if os.path.isdir(backup):
    sys.exit("refusing: %s exists (already reconciled?)" % backup)
shutil.copytree(os.path.join(D, "work"), backup)
log = ["backup -> %s" % backup]
for sm in SUBS:
    w, u = files(os.path.join(D, "work", sm)), files(os.path.join(D, "upstream", sm))
    for rel in sorted(set(w) & set(u)):
        if sha(w[rel]) != sha(u[rel]):
            shutil.copy2(u[rel], w[rel])
            log.append("took WE's   %s / %s" % (sm.split(" - ")[-1][:20], rel))
    for rel in sorted(set(w) - set(u)):
        name = os.path.basename(rel).lower()
        if (sm, rel) == YOGA:
            dst = os.path.join(D, "held_back", sm, rel)
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            shutil.move(w[rel], dst)
            log.append("held back   %s" % rel)
        elif name in MOVED:
            os.remove(w[rel])
            log.append("removed     %s / %s (WE moved it to main World Essentials)" % (sm.split(" - ")[-1][:20], rel))
        else:
            log.append("UNEXPECTED work-only file kept: %s / %s" % (sm, rel))
mp = os.path.join(D, "work", MP[0], MP[1])
raw = open(mp, "rb").read().decode("utf-8")
assert raw.count(OLD) == 1, "MultiPart level test not found / not unique in WE's file"
open(mp, "wb").write(raw.replace(OLD, NEW).encode("utf-8"))
log.append("re-applied the note-80 level test on WE's MultiPart")
print("\n".join(log))
