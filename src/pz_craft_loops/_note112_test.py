"""Mock tests for note 112 (lupa; next removed): multi-part destroy across levels, Restore Window states."""
import os
import sys
import lupa

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import container_caps as cc
import window_restore as wr

# ---- 1. sledgehammer takes the head one storey up ------------------------------------------
lua = lupa.LuaRuntime(unpack_returned_tuples=True)
lua.execute("next = nil")
lua.execute(r'''
Events = { OnGameStart = { Add = function() end } }
function copyTable(t) return t end
local removed = {}
function newObj(id, idx, count, z)
    local o = { z = z, md = { KBW = { groupId = id, partIndex = idx, partCount = count } }, removed = false }
    function o:hasModData() return true end
    function o:getModData() return self.md end
    function o:getSquare() return self.sq end
    function o:getObjectIndex() return self.removed and -1 or 0 end
    function o:dumpContentsInSquare() end
    return o
end
local squares = {}
function newSq(x, y, z, obj)
    local s = { x = x, y = y, z = z, objs = { obj } }
    function s:getX() return self.x end
    function s:getY() return self.y end
    function s:getZ() return self.z end
    function s:getObjects() local l = self.objs; return { size = function() return #l end, get = function(_, i) return l[i + 1] end } end
    function s:transmitRemoveItemFromSquare(o) o.removed = true end
    obj.sq = s
    squares[x .. "," .. y .. "," .. z] = s
    return s
end
function getCell() return { getGridSquare = function(_, x, y, z) return squares[x .. "," .. y .. "," .. z] end } end
function isClient() return false end
ISDestroyStuffAction = {}
function ISDestroyStuffAction.complete(self) self.item.removed = true; return true end
ISMoveableSpriteProps = { canPickUpMoveable = function() end, pickUpMoveable = function() end,
  pickUpMoveableInternal = function() end, placeMoveable = function() end, findInInventory = function() end }
local gid = "worldessentials.tikitown.light_street_single:5:5:0:1"
pole = newObj(gid, 1, 2, 0); head = newObj(gid, 2, 2, 1)
newSq(5, 5, 0, pole); newSq(5, 5, 1, head)
''')
lua.execute(cc._MULTIPART_LUA)
lua.execute(r'''
ISDestroyStuffAction.complete({ item = pole })
assert(head.removed, "head one storey up must be destroyed with the pole")
head.removed = false; pole.removed = false
ISDestroyStuffAction.complete({ item = head })
assert(pole.removed, "pole destroyed when clicking the head")
''')
print("OK destroy across levels")

# ---- 2. Restore Window ----------------------------------------------------------------------
shared, _client = wr.render({"tikitown_newburbs_windows_01_11"}, {"tikitown_walls_commercial_01_52"})
lua = lupa.LuaRuntime(unpack_returned_tuples=True)
lua.execute("next = nil")
lua.execute(r'''
function instanceof(o, c) return o.class == c end
package.preload["TimedActions/ISBaseTimedAction"] = function() return true end
ISBaseTimedAction = { derive = function(self) return {} end, new = function() return {} end }
''')
lua.execute(shared)
lua.execute(r'''
local M = KBWWindowRestore
local function win(sprite, smashed, removed, buildable, knox)
    local w = { class = "IsoWindow", md = {} }
    if knox then w.md.KBW = { buildableId = buildable } end
    function w:getModData() return self.md end
    function w:isBarricaded() return false end
    function w:isSmashed() return smashed end
    function w:isGlassRemoved() return removed end
    function w:getSprite() return { getName = function() return sprite end } end
    return w
end
-- broken, glass still in the frame, ours: NOT offered (user, 2026-12: only once the glass is removed)
assert(not M.canRestore(win("tikitown_whatever_9", true, false, "worldessentials.tikitown.window_x", true)))
-- glass removed, ours, current sprite NOT in the table (the case that failed in game): offered by id
assert(M.canRestore(win("tikitown_whatever_9", false, true, "worldessentials.tikitown.window_x", true)))
-- glass removed: offered
assert(M.canRestore(win("tikitown_whatever_9", true, true, "tikitown.window_x", true)))
-- intact: not offered
assert(not M.canRestore(win("tikitown_whatever_9", false, false, "tikitown.window_x", true)))
-- map placed (no Knox data): never
assert(not M.canRestore(win("tikitown_newburbs_windows_01_11", true, true, nil, false)))
-- Knox-built but another pack, not in the tables: not offered
assert(not M.canRestore(win("vanilla_window_1", true, false, "community.window_y", true)))
-- no buildable id but sprite in the table, glass removed: offered
assert(M.canRestore(win("tikitown_newburbs_windows_01_11", true, true, nil, true)))
''')
print("OK restore window states")

# ---- 3. note 116: complete() refreshes the render cache (SP) / tells clients (server) ----------
def _complete(server):
    lua.execute("calls = {}; cmds = {}; SERVER = %s" % ("true" if server else "false"))
    lua.execute(r'''
    function isServer() return SERVER end
    function sendRemoveItemFromContainer() end
    function sendServerCommand(m, c, a) cmds[#cmds + 1] = m .. ":" .. c .. ":" .. a.x .. "," .. a.y .. "," .. a.z end
    Perks = { Glassmaking = 1 }
    local sq = { getX = function() return 3 end, getY = function() return 4 end, getZ = function() return 0 end,
                 RecalcAllWithNeighbours = function(_, b) calls[#calls + 1] = "recalc" end }
    local spr = { getName = function() return "x_1" end }
    local w = { class = "IsoWindow", md = { KBW = { buildableId = "tikitown.window_x" } } }
    function w:getModData() return self.md end
    function w:isBarricaded() return false end
    function w:isGlassRemoved() return true end
    function w:getSprite() return spr end
    function w:getSquare() return sq end
    function w:setSmashed(b) calls[#calls + 1] = "setSmashed" end
    function w:sync() calls[#calls + 1] = "sync" end
    function w:setSprite(s) assert(s == spr); calls[#calls + 1] = "setSprite" end
    function w:invalidateRenderChunkLevel(f) assert(f == 18688); calls[#calls + 1] = "invalidate" end
    local item = { getContainer = function() return { Remove = function() end } end }
    local ch = { getPerkLevel = function() return 5 end,
        getInventory = function() return { getFirstTypeRecurse = function() return item end } end }
    ISRestoreWindowGlass.complete({ window = w, character = ch })
    ''')
    return list(lua.eval("calls").values()), list(lua.eval("cmds").values())

calls, cmds = _complete(False)
assert calls == ["setSmashed", "setSprite", "recalc", "invalidate"], calls
assert cmds == []
calls, cmds = _complete(True)
assert calls == ["setSmashed", "sync"], calls
assert cmds == ["KBWWindowRestore:refresh:3,4,0"], cmds
print("OK restore window refresh (note 116)")
