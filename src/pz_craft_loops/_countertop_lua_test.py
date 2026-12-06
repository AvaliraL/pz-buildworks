"""Mock test (lupa, `next` removed) of KBWRavenCreek_CounterTops.lua: set choice per counter sprite (plain / B / C3 / C4),
fallback to the plain set when the tops tileset is missing, topIndex for both tilesets. Mocks only."""
import os
import sys
import tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lupa import LuaRuntime
import simonmd_countertops as sct

d = tempfile.mkdtemp()
p = os.path.join(d, "t.lua")
sct.write_lua(p)
src = open(p, encoding="utf-8").read()
L = LuaRuntime(unpack_returned_tuples=True)
L.execute("next = nil")
L.execute(r'''
ArrayList = {}
function ArrayList.new() local t = {items = {}}
  function t:add(x) self.items[#self.items + 1] = x end
  function t:size() return #self.items end
  function t:get(i) return self.items[i + 1] end
  return t end
known = {}
have_tops = true
function getSprite(name)
  if string.sub(name, 1, 18) == "KBWRavenCreekTops_" and not have_tops then return nil end
  return { getName = function() return name end, newInstance = function() return { name = name, getParentSprite = function(s) return { getName = function() return name end } end } end }
end
function isServer() return false end
function mkCounter(name, facing, group)
  local props = { Facing = facing, GroupName = group, container = "counter" }
  local sprite = { getName = function() return name end,
    getProperties = function() return { has = function(_, k) return props[k] ~= nil end, get = function(_, k) return props[k] end } end }
  local c = { attached = nil, md = {} }
  function c:getSprite() return sprite end
  function c:getAttachedAnimSprite() return self.attached end
  function c:setAttachedAnimSprite(l) self.attached = l end
  function c:getModData() return self.md end
  function c:transmitUpdatedSpriteToClients() end
  function c:transmitModData() end
  return c
end
function build(counter, placeholder)
  local objs = { counter }
  local square = { getObjects = function() return { size = function() return 1 end, get = function(_, i) return objs[i + 1] end } end,
                   RemoveTileObject = function(self, o) removed = o end }
  local part = { getSquare = function() return square end, getSprite = function() return { getName = function() return placeholder end } end }
  return G.OnCreate({ thumpable = part, facing = "w", buildableId = "x" }), square
end
''')
L.execute(src)
L.execute("G = KBWRavenCreekCounterTop")
run = L.eval("function(name, facing, group, ph) local c = mkCounter(name, facing, group); local r = build(c, ph); return c.attached and c.attached:get(0).name or 'NONE', c.md.KBWAttachedSprites[1].sprite end")
# placeholder KBWRavenCreek_28 = dark, W-face shape (set A index 28 + 0)
cases = [
    ("fixtures_counters_01_3", "E", "Modern", "KBWRavenCreek_28", "KBWRavenCreek_28"),            # vanilla: plain, E straight 0
    ("fixtures_counters_tterika_01_17", "E", "Modern", "KBWRavenCreek_28", "KBWRavenCreekTops_0"),  # B set 0, colour 0, shape 0
    ("fixtures_counters_tterika_01_16", "N", "Modern Corner", "KBWRavenCreek_36", "KBWRavenCreekTops_12"),  # white (+8), N corner 4 -> 0*32+8+4
    ("d_furniture_kitchen_01_105", "N", "Modern", "KBWRavenCreek_28", "KBWRavenCreekTops_35"),     # C3 = set 1: 32 + 0 + shape 3
    ("d_furniture_kitchen_01_57", "E", "Modern", "KBWRavenCreek_44", "KBWRavenCreekTops_80"),      # C4 = set 2: 64 + gold(16) + 0
    ("d_furniture_kitchen_01_30", "E", "Modern Corner", "KBWRavenCreek_28", "KBWRavenCreek_34"),    # unlisted Dirkie: plain, E corner 6
]
for name, f, g, ph, want in cases:
    got, tracked = run(name, f, g, ph)
    assert got == want and tracked == want, (name, got, tracked, want)
L.execute("have_tops = false")
got, tracked = run("d_furniture_kitchen_01_105", "N", "Modern", "KBWRavenCreek_28")
assert got == "KBWRavenCreek_31", got                    # tileset missing: the plain set
ti = L.eval("G.topIndex")
assert ti("KBWRavenCreekTops_35") == 28 + 3 and ti("KBWRavenCreekTops_95") == 28 + 31 and ti("KBWRavenCreekTops_96") is None
assert ti("KBWRavenCreek_59") == 59 and ti("KBWRavenCreek_60") is None and ti("fixtures_counters_01_3") is None
print("counter-top Lua mock test OK (%d cases)" % (len(cases) + 2))
