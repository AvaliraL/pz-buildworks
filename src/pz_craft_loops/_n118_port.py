"""Note 118: port the radio / TV text-lift into WE's work copy of KBWCommunity_TableTop.lua (idempotent).
RETIRED by note 124 (the lift broke depth and did not move the text in game). _n124_port.py takes it back out."""
import sys
sys.exit("retired by note 124: do not re-apply the note 118 text lift (see _n124_port.py)")
import kbw_tilepatch as k

WE = (r"c:\Users\josep\Kiro\zomboid\WE_submods\work\World Essentials (base, our files only)"
      r"\42\media\lua\shared\KBWCommunity_TableTop.lua")
raw = open(WE, "rb").read().decode("utf-8")
crlf = "\r\n" in raw
t = raw.replace("\r\n", "\n")
lift = "\n".join('    ["%s"] = true,' % s for s in k.text_lift_sprites())
tbl = ('-- Note 118: working radios / TVs whose broadcast text must follow the lowered art on the floor\n'
       'local TEXT_LIFT = {\n' + lift + '\n}\n'
       'local BASE_OFFSET_Y = 192     -- IsoObject default offsetY (javap, IsoObject.<init>)\n\n')
anchor = "local function tableHeightUnder(obj)"
assert t.count(anchor) == 1
if "local TEXT_LIFT = {" in t:
    import re
    t = re.sub(r"local TEXT_LIFT = \{\n.*?\n\}\n", "local TEXT_LIFT = {\n" + lift + "\n}\n", t, count=1, flags=re.S)
else:
    t = t.replace(anchor, tbl + anchor)

old = '''    local have = obj:getRenderYOffset()
    if math.abs(have - want) > 0.5 then
        obj:setRenderYOffset(want)
        Health.counter("Community tabletop repair","adjusted",1)
        if isServer() and obj.transmitUpdatedSpriteToClients then obj:transmitUpdatedSpriteToClients() end

    end
end
'''
new = '''    -- Note 118: a radio / TV on the FLOOR (nothing under it, lowered by -Surface). IsoWaveSignal.renderlast puts the
    -- broadcast text at screenY(x, y, z) - offsetY, ignoring renderYOffset, while the art is drawn at
    -- offsetY + 2 * renderYOffset. So the text stayed at table height when the art was lowered. offsetY and renderYOffset
    -- trade places: offsetY = 192 + 2 * want, renderYOffset = 0 draws the art in the same place and takes the text down
    -- with it. Client / single player only (the server renders nothing; it keeps -Surface, which is what it saves and sends).
    local wantRender, wantOffY = want, BASE_OFFSET_Y
    if TEXT_LIFT[name] and not isServer() and want < 0 and tableHeightUnder(obj) == 0
       and obj.getOffsetY and obj.setOffsetY then
        wantRender = 0
        wantOffY = BASE_OFFSET_Y + 2 * want
    end
    local have = obj:getRenderYOffset()
    if math.abs(have - wantRender) > 0.5 then
        obj:setRenderYOffset(wantRender)
        Health.counter("Community tabletop repair","adjusted",1)
        if isServer() and obj.transmitUpdatedSpriteToClients then obj:transmitUpdatedSpriteToClients() end

    end
    if TEXT_LIFT[name] and obj.getOffsetY and obj.setOffsetY and math.abs(obj:getOffsetY() - wantOffY) > 0.5 then
        obj:setOffsetY(wantOffY)
    end
end

-- Note 118: WE's load dispatcher (WorldEssentialsCommunityGrid) only knows a fixed sprite list, so the
-- radios / TVs get their own light LoadGridsquare / OnObjectAdded handlers (client and single player only).
if not isServer() then
    if Events.LoadGridsquare then
        Events.LoadGridsquare.Add(function(sq)
            local objs = sq and sq:getObjects()
            if not objs then return end
            for i = 0, objs:size() - 1 do
                local o = objs:get(i)
                local s = o and o:getSprite()
                if s and TEXT_LIFT[s:getName()] then pcall(fixHeight, o, "load") end
            end
        end)
    end
    if Events.OnObjectAdded then
        Events.OnObjectAdded.Add(function(o)
            local s = o and o.getSprite and o:getSprite()
            if s and TEXT_LIFT[s:getName()] then pcall(fixHeight, o, "added") end
        end)
    end
end
'''
if "wantRender" not in t:
    assert t.count(old) == 1
    t = t.replace(old, new)
open(WE, "wb").write((t.replace("\n", "\r\n") if crlf else t).encode("utf-8"))
print("ported, crlf =", crlf)
