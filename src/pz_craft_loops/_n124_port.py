"""Note 124: take note 118's text-lift code back out of the WE work copy of KBWCommunity_TableTop.lua (WE-owned file).
Restores fixHeight to WE's upstream body (renderYOffset = table - Surface, offsetY untouched) and drops the TEXT_LIFT
table, BASE_OFFSET_Y and the note 118 LoadGridsquare / OnObjectAdded block. The SPRITES list is left as it is.
Idempotent. Run: python -W ignore _n124_port.py"""
import os, re

WORK = os.path.join(os.path.dirname(__file__), "..", "zomboid", "WE_submods", "work",
                    "World Essentials (base, our files only)", "42", "media", "lua", "shared", "KBWCommunity_TableTop.lua")

FIX_BODY = '''local function fixHeight(obj, source)
    local spr = obj and obj.getSprite and obj:getSprite()
    local name = spr and spr:getName()
    if not name or not SPRITES[name] then return end
    local p = spr:getProperties()
    if not p:has("IsTableTop") then return end
    local want = tableHeightUnder(obj)
    if p:has("IsSurfaceOffset") and p:has("Surface") and tonumber(p:get("Surface")) then
        want = want - tonumber(p:get("Surface"))
    end
    local have = obj:getRenderYOffset()
    if math.abs(have - want) > 0.5 then
        obj:setRenderYOffset(want)
        Health.counter("Community tabletop repair","adjusted",1)
        if isServer() and obj.transmitUpdatedSpriteToClients then obj:transmitUpdatedSpriteToClients() end
    end
end
'''


def main():
    raw = open(WORK, "rb").read().decode("utf-8")
    crlf = "\r\n" in raw
    t = raw.replace("\r\n", "\n")
    t = re.sub(r"-- Note 118: working radios[^\n]*\nlocal TEXT_LIFT = \{\n.*?\n\}\n", "", t, count=1, flags=re.S)
    t = re.sub(r"local BASE_OFFSET_Y = 192[^\n]*\n\n?", "", t, count=1)
    start = t.index("local function fixHeight(obj, source)")
    end = t.index("local function install()")
    t = t[:start] + FIX_BODY + t[end:]
    for bad in ("TEXT_LIFT", "BASE_OFFSET_Y", "setOffsetY", "Note 118"):
        assert bad not in t, bad
    out = t.replace("\n", "\r\n") if crlf else t
    if out != raw:
        open(WORK, "wb").write(out.encode("utf-8"))
        print("reverted note 118 in", os.path.normpath(WORK))
    else:
        print("already reverted")


if __name__ == "__main__":
    main()
