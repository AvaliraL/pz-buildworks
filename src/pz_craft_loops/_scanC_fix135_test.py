"""Note 135 mocks (lupa, next = nil): WE grid allowlist (C-1), Expansion corner-trim validator (C-2), Expansion rotation (C-3).
Generates C-2 / C-3 files into a TEMP dir only (never the work copy)."""
import json, os, re, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lupa
import we_grid_allowlist as G
import corner_trim, rotation_fix

W = r"C:\Users\josep\Kiro\zomboid\WE_submods"
UP_BASE = W + r"\upstream\World Essentials (base, our files only)\42\media\lua\shared"
fails = []
def check(label, ok):
    print(("PASS " if ok else "FAIL ") + label)
    if not ok: fails.append(label)

# ---- C-1 ----------------------------------------------------------------------------------------------------------
check("C-1 work Grid + our work TableTop + TVScreens: both register, one LoadGridsquare subscription", G.verify())
tmp = tempfile.mkdtemp()
for f in (G.GRID, G.TABLETOP, G.TV, "WorldEssentialsCommunitySprites.lua"):
    src = (UP_BASE if f == G.GRID else G.WORK_BASE) + "\\" + f
    open(os.path.join(tmp, f), "wb").write(open(src, "rb").read())
try:
    G.verify(tmp); old_ok = True
except RuntimeError:
    old_ok = False
check("C-1 control: UPSTREAM Grid + our work files does NOT register (the bug)", not old_ok)
txt = open(G.WORK_BASE + "\\" + G.GRID, "rb").read().decode()
up = open(UP_BASE + "\\" + G.GRID, "rb").read()
check("C-1 rest of the Grid file byte-identical to WE's", G.strip_block(txt.replace("\r\n", "\n")).replace("\n", "\r\n").encode() == up)
need = G.registered_names()
L = lupa.LuaRuntime(unpack_returned_tuples=True)
names = L.execute(r"""
next = nil
local dir = ...
Events = setmetatable({}, { __index = function(t,k) local o = { Add = function() end }; rawset(t,k,o); return o end })
package.path = dir .. "/?.lua;" .. package.path
package.preload["WorldEssentialsPatchHealth"] = function() return { set = function() end, counter = function() end } end
getActivatedMods = function() return { contains = function() return true end } end
isServer = function() return false end
instanceof = function() return false end
local g = require("WorldEssentialsCommunityGrid")
assert(loadfile(dir .. "/KBWCommunity_TableTop.lua"))()
assert(loadfile(dir .. "/KBWCommunity_TVScreens.lua"))()
local r = {}
for k, v in pairs(g.bySprite) do r[k] = v end
return r
""", G.WORK_BASE)
both = set(need["tv"]) & set(need["tabletop"])
check("C-1 every name our two files register is mapped in G.bySprite (tabletop %d, tv %d)" % (len(need["tabletop"]), len(need["tv"])),
      all(names[n] == "tabletop" for n in need["tabletop"] if n not in both) and all(names[n] == "tv" for n in need["tv"] if n not in both)
      and all(names[n] in ("tv", "tabletop") for n in both))
print("INFO C-1 names in BOTH lists (WE maps one key per sprite, last register wins; here TableTop then TVScreens -> %s): %s"
      % ({names[n] for n in both}, sorted(both)))
# a lists-based cross check: the build lists are inside what is allowed
import kbw_tilepatch as k
tt = set(k.TT_TABLETOP_SPRITES + k._TABLETOP_SPRITES)
check("C-1 kbw_tilepatch table-top lists (%d) are all registered" % len(tt), tt <= set(need["tabletop"]))
check("C-1 TV_SCREEN_MAP keys (%d) are all registered" % len(k.TV_SCREEN_MAP), set(k.TV_SCREEN_MAP) <= set(need["tv"]))

# ---- C-2 ----------------------------------------------------------------------------------------------------------
lua = corner_trim.lua()
tdir = tempfile.mkdtemp()
open(os.path.join(tdir, "KBWCommunityCornerTrim.lua"), "w", encoding="utf-8").write(lua)
guard = open(G.WORK_BASE + "\\WorldEssentialsBuildworksOverlayGuard.lua", encoding="utf-8").read()
SQ = r"""
local function mkprops(flags) return { has = function(self, f) return flags[f] == true end } end
function mkSquare(sqFlags, objFlagsList)
    local objs = {}
    for _, fl in ipairs(objFlagsList or {}) do objs[#objs + 1] = { getProperties = function() return mkprops(fl) end } end
    return { getProperties = function() return mkprops(sqFlags or {}) end,
             getObjects = function() return { size = function() return #objs end, get = function(self, i) return objs[i + 1] end } end }
end
"""
def lua_env(*chunks, mods=("TikiTownKBW",)):
    L = lupa.LuaRuntime(unpack_returned_tuples=True)
    L.execute("next = nil\nEvents = setmetatable({}, { __index = function(t,k) local o = { Add = function() end }; rawset(t,k,o); return o end })")
    L.execute('function getActivatedMods() return { contains = function(self, id) return %s end } end'
              % ("id == " + " or id == ".join('"%s"' % m for m in mods) if mods else "false"))
    L.execute(SQ)
    for c in chunks:
        L.execute(c)
    return L
def trim_cases(L, label):
    r = L.eval('''(function()
        local f = KBWCommunityCornerTrim.OnIsValid
        return f({ square = mkSquare({}, { { WallN = true }, { WallW = true } }) }),
               f({ square = mkSquare({}, { { WallN = true } }) }),
               f({ square = mkSquare({ WallNW = true }, {}) }),
               f({ square = mkSquare({}, { { WindowN = true }, { DoorWallW = true } }) }),
               f({}), f(nil)
    end)()''')
    got = list(r) if hasattr(r, "__iter__") else r
    check("C-2 %s: both edges / one edge / WallNW / window+door / no square / nil -> T F T T F F" % label,
          got == [True, False, True, True, False, False])
# Expansion + RavenCreek_B42 only (no TikiTownKBW / KnoxCommunityTilepack): OverlayGuard returns on line 1
L1 = lua_env(guard, mods=("RavenCreek_B42",))
check("C-2 control: WE OverlayGuard alone, neither submod -> KBWCommunityCornerTrim undefined (the bug)",
      L1.eval("KBWCommunityCornerTrim == nil") is True)
L2 = lua_env(lua, guard, mods=("RavenCreek_B42",)); trim_cases(L2, "Expansion file only (+ gated guard)")
L3 = lua_env(lua, guard, mods=("TikiTownKBW",)); trim_cases(L3, "Expansion file, then OverlayGuard active")
L4 = lua_env(guard, lua, mods=("TikiTownKBW",)); trim_cases(L4, "OverlayGuard active, then Expansion file")
L5 = lua_env("KBWCommunityCornerTrim = { OnIsValid = function() return 'orig' end }", lua)
check("C-2 defined once: an existing global is not replaced", L5.eval("KBWCommunityCornerTrim.OnIsValid()") == "orig")
exp = W + r"\work\World Essentials - Knox Buildworks Expansion (our files only)\42\media\KnoxBuildworks\definitions"
n = 0
for f in os.listdir(exp):
    if f.endswith(".json"):
        n += json.load(open(os.path.join(exp, f), encoding="utf-8-sig")).__repr__().count("KBWCommunityCornerTrim.OnIsValid")
check("C-2 Expansion definitions reference the callback %d times (20 stages expected)" % n, n == 20)
code = "\n".join(l.split("--", 1)[0] for l in lua.splitlines())
check("C-2 Kahlua scan (next( goto // bitwise load debug)", not re.search(r"\bnext\s*\(|\bgoto\b|//|<<|>>|\bload\s*\(|debug\.", code))

# ---- C-3 ----------------------------------------------------------------------------------------------------------
offsets, rep = rotation_fix.expansion_offsets()
rdir = tempfile.mkdtemp(); rpath = os.path.join(rdir, rotation_fix.EXP_LUA_NAME)
rotation_fix.write_rotation_lua(rpath, offsets, placement_wrap=False)
rlua = open(rpath, encoding="utf-8").read()
check("C-3 100 Raven Creek entries, none with a MoveType override", len(offsets) == 100 and not any("MoveType" in v for v in offsets.values()))
check("C-3 no placement wrap in the Expansion file", "wrapMoveableProps" not in rlua and "ISMoveableSpriteProps" not in rlua)
bundle = open(r"C:\Users\josep\Zomboid\Workshop\TikiTownCommunityTest\Contents\mods\TikiTownCommunityTest\42\media\lua\shared\KBWCommunity_Rotation.lua", encoding="utf-8").read()
ent = {m.group(1): dict((a, int(b)) for a, b in re.findall(r'(\w+) = (-?\d+)', m.group(2)))
       for m in re.finditer(r'\["(KBWRavenCreek_[^"]+)"\]\s*=\s*\{([^}]*)\}', bundle)}
check("C-3 the 100 entries equal the bundle's entries for the same sprites", all(ent.get(s) == v for s, v in offsets.items()))
L = lupa.LuaRuntime(unpack_returned_tuples=True)
res = L.execute(r"""
next = nil
local code, probe = ...
local starts = { game = {}, server = {}, tile = {} }
Events = { OnGameStart = { Add = function(f) starts.game[#starts.game + 1] = f end },
           OnServerStarted = { Add = function(f) starts.server[#starts.server + 1] = f end },
           OnLoadedTileDefinitions = { Add = function(f) starts.tile[#starts.tile + 1] = f end } }
local set = {}
function getSprite(name)
    return { getProperties = function() return {
        has = function(self, k) return false end, unset = function() end,
        set = function(self, k, v) set[name] = set[name] or {}; set[name][k] = v end, CreateKeySet = function() end } end }
end
assert(load(code))()
for _, f in ipairs(starts.tile) do f() end
for _, f in ipairs(starts.game) do f() end
for _, f in ipairs(starts.server) do f() end
local n, e = 0, nil
for name, kv in pairs(set) do n = n + 1; if name == probe then e = kv.Eoffset end end
return n, e, #starts.game, #starts.server, #starts.tile
""", rlua, sorted(offsets)[0])
n, e, g_, s_, t_ = res
check("C-3 mock: apply() sets properties on %s sprites (first sprite probe offset value %s), events game/server/tile = %s/%s/%s"
      % (n, e, g_, s_, t_), n == 100 and e == [v for k_, v in sorted(offsets.items())][0].get("Eoffset") and (g_, s_, t_) == (1, 1, 1))
code = "\n".join(l.split("--", 1)[0] for l in rlua.splitlines())
check("C-3 Kahlua scan", not re.search(r"\bnext\s*\(|\bgoto\b|//|<<|>>|\bload\s*\(|debug\.", code))
print("\nFAILED: %s" % fails if fails else "\nALL PASSED")
sys.exit(1 if fails else 0)
