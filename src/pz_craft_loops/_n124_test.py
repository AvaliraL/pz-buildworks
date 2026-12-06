"""Note 124 mock test: KBWCommunity_TableTop.lua no longer touches offsetY (note 118 reverted). Radios / TVs on the
floor get renderYOffset = -Surface again on client and server, objects saved by a note 118 session (renderYOffset 0)
are put back, tables unchanged. Runs the generated Community copy (own dispatcher) and the WE work copy (fixHeight
reached through its placeMoveableInternal hook). lupa, `next` removed. Run: python -W ignore _n124_test.py"""
import os, sys
from lupa import LuaRuntime

HERE = os.path.dirname(os.path.abspath(__file__))
GEN = os.path.join(HERE, "..", "zomboid", "communitytilepack", "mod", "KnoxCommunityTilepack", "42", "media", "lua",
                   "shared", "KBWCommunity_TableTop.lua")
WE = os.path.join(HERE, "..", "zomboid", "WE_submods", "work", "World Essentials (base, our files only)", "42", "media",
                  "lua", "shared", "KBWCommunity_TableTop.lua")

PRELUDE = r"""
next = nil
function isServer() return %s end
function print() end
Health = {counter = function() end}
Events = setmetatable({}, {__index = function(t, k) return {Add = function() end} end})
ISMoveableSpriteProps = {placeMoveableInternal = function(self, character, square, item, spriteName) return nil end}
KBWCommunityLoadGrid = nil
function getActivatedMods() return {contains = function() return true end} end
local HealthMod = {counter = function() end, set = function() end}
local GridMod = {register = function() end}
function require(name)
  if name == "WorldEssentialsPatchHealth" then return HealthMod end
  if name == "WorldEssentialsCommunityGrid" then return GridMod end
  return nil
end
function mkprops(t) return {has=function(self,k) return t[k] ~= nil end, get=function(self,k) return t[k] end} end
local function obj(spriteName, props, rYO)
  local o = {rYO=rYO or 0, offY=192, offSets=0}
  o.getSprite = function(self) return {getName=function() return spriteName end, getProperties=function() return props end} end
  o.getRenderYOffset = function(self) return self.rYO end
  o.setRenderYOffset = function(self, v) self.rYO = v end
  o.getOffsetY = function(self) return self.offY end
  o.setOffsetY = function(self, v) self.offY = v; self.offSets = self.offSets + 1 end
  o.getSquare = function(self) return self.sq end
  return o
end
function mk(spriteName, surface, tableH, startR)
  local o = obj(spriteName, mkprops({IsTableTop=true, IsSurfaceOffset=true, Surface=tostring(surface)}), startR)
  local list = {o}
  if tableH > 0 then list = {o, obj("tbl", mkprops({IsTable=true, Surface=tostring(tableH)}))} end
  o.sq = {getObjects=function() return {size=function() return #list end, get=function(self,i) return list[i+1] end} end}
  return o
end
"""


def run_case(path, server, sprite, surface, table_h, start_r):
    lua = LuaRuntime(unpack_returned_tuples=True)
    lua.execute(PRELUDE % ("true" if server else "false"))
    lua.execute(open(path, encoding="utf-8").read())
    lua.execute("o = mk('%s', %d, %d, %d)" % (sprite, surface, table_h, start_r))
    if "WE_submods" in path:
        # WE's copy: fixHeight runs from the wrapped placeMoveableInternal ("placed")
        lua.execute("ISMoveableSpriteProps.__kbwCommunityTableTop = nil")
        lua.execute("ISMoveableSpriteProps:placeMoveableInternal(nil, o.sq, nil, '%s')" % sprite)
    else:
        lua.execute("KBWCommunityLoadGrid.onSquare({getObjects=function() return {size=function() return 1 end, "
                    "get=function() return o end} end})")
    return lua.eval("o.rYO"), lua.eval("o.offY"), lua.eval("o.offSets")


CASES = [
    # label, server, sprite, Surface, table height, saved renderYOffset, expected renderYOffset
    ("field radio, floor, client", False, "KBWCommunityIceShellB_18", 34, 0, -34, -34),
    ("field radio, floor, saved by note 118", False, "KBWCommunityIceShellB_18", 34, 0, 0, -34),
    ("CRT TV, floor, saved by note 118", False, "KBWCommunityTVScreens_32", 15, 0, 0, -15),
    ("orange radio, 30-high table", False, "KBWCommunityIceShell_400", 34, 30, 0, -4),
    ("radio, floor, server", True, "KBWCommunityIceShell_400", 34, 0, 0, -34),
    ("other table-top piece, floor", False, "KBWCommunityIceShell_336", 34, 0, 0, -34),
]

ok_all = True
for path in (GEN, WE):
    src = open(path, encoding="utf-8").read()
    for bad in ("setOffsetY", "TEXT_LIFT", "next(", "goto ", "//"):
        if bad in src.replace("-- AUTO-GENERATED", ""):
            print("FAIL %s contains %r" % (os.path.basename(os.path.dirname(os.path.dirname(path))), bad))
            ok_all = False
    tag = "generated" if "WE_submods" not in path else "WE work"
    for label, server, sprite, surface, table_h, start_r, exp_r in CASES:
        if sprite == "KBWCommunityIceShell_336" and tag == "WE work":
            continue
        r, o, sets = run_case(path, server, sprite, surface, table_h, start_r)
        ok = abs(r - exp_r) < 0.01 and abs(o - 192) < 0.01 and sets == 0
        ok_all = ok_all and ok
        print("%-9s %-40s rYO %6.1f offsetY %6.1f  %s" % (tag, label, r, o, "OK" if ok else "FAIL (want %s / 192)" % exp_r))
print("ALL OK" if ok_all else "FAILURES")
sys.exit(0 if ok_all else 1)
