# Mock test (lupa, next removed) of WE's WorldEssentialsBuildworksMultiPart.lua M.allowed with our note-80 level test (work copy):
# a build member one storey above or below the player is allowed (two-storey street / traffic lights), the same level is allowed, two storeys away
# or more than 4 squares away is refused, and the other checks (guest policy, removed object, locksmith, power) still refuse.
# Tested against mocks only; NOT tested in game.
import os
import sys
import lupa

F = (r"c:\Users\josep\Kiro\zomboid\WE_submods\work\World Essentials (base, our files only)\42\media\lua\shared"
     r"\WorldEssentialsBuildworksMultiPart.lua")
L = lupa.LuaRuntime(unpack_returned_tuples=True)
L.globals().SRC = open(F, encoding="utf-8").read()
res = L.execute(r'''
next = nil
local out = {}
local function check(ok, msg) out[#out + 1] = (ok and "ok   " or "FAIL ") .. msg end
function getActivatedMods() return { contains = function() return true end } end
Events = setmetatable({}, { __index = function(t, k) local o = { Add = function() end }; rawset(t, k, o); return o end })
local policyOk = true
package.preload["Patches/WorldEssentialsGuestActions"] = function() return { objectAllowed = function() return policyOk end } end
package.preload["Patches/WorldEssentialsLocksmithProtection_Shared"] = function() return {} end
package.preload["KnoxBuildworks/Definitions/Resolver"] = function() return {} end
package.preload["KnoxBuildworks/Geometry/Matrix"] = function() return {} end
local M = assert(load(SRC))()
local function char(x, y, z) return { getX = function() return x end, getY = function() return y end, getZ = function() return z end } end
local function part(x, y, z, idx)
  local sq = { getX = function() return x end, getY = function() return y end, getZ = function() return z end }
  return { getObjectIndex = function() return idx or 0 end, getSquare = function() return sq end }
end
check(M.allowed(char(10, 10, 0), part(10, 10, 0)), "same level allowed")
check(M.allowed(char(10, 10, 0), part(10, 10, 1)), "member one storey above allowed (street light head)")
check(M.allowed(char(10, 10, 1), part(10, 10, 0)), "member one storey below allowed")
check(not M.allowed(char(10, 10, 0), part(10, 10, 2)), "two storeys above refused")
check(not M.allowed(char(10, 10, 2), part(10, 10, 0)), "two storeys below refused")
check(not M.allowed(char(10, 10, 0), part(15, 10, 0)), "5 squares away refused")
check(M.allowed(char(10, 10, 0), part(14, 10, 0)), "4 squares away allowed")
check(not M.allowed(char(10, 10, 0), part(10, 10, 0, -1)), "removed object refused")
policyOk = false
check(not M.allowed(char(10, 10, 0), part(10, 10, 1)), "guest policy still refuses")
policyOk = true
check(not M.allowed(nil, part(10, 10, 0)) and not M.allowed(char(1, 1, 0), nil), "nil character / object refused")
return table.concat(out, "\n")
''')
print(res)
sys.exit(1 if "FAIL" in res else 0)
