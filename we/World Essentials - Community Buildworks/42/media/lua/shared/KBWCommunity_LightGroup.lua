-- One Life adaptation of AvaliraL's grouped neon lights. Use actual build cells
-- instead of scanning a 19 x 19 x 3 volume on each switch operation.
if isClient() then return end
require "TimedActions/ISToggleLightAction"
local Policy = require "Patches/WorldEssentialsGuestActions"
local original = ISToggleLightAction.complete
if not original or ISToggleLightAction.__kbwCommunityLightGroup then return end
ISToggleLightAction.__kbwCommunityLightGroup = true

function ISToggleLightAction:complete()
    local part = self.object
    if not part or not instanceof(part,"IsoLightSwitch") or not part:hasModData() then
        return original(self)
    end
    local k = part:getModData().KBW
    if type(k)~="table" or type(k.buildableId)~="string"
        or not k.buildableId:find("community.vanilla.neon_sign_",1,true)
        or not k.groupId or (tonumber(k.partCount) or 1)<2 then
        return original(self)
    end
    local group = WorldEssentialsBuildworksMultiPart
    local actor = self.character
    if not group or not actor or actor:isDead() or not group.allowed(actor,part) then return false end
    local parts = group.members(part)
    if not parts then return false end
    for _,other in ipairs(parts) do
        if not Policy.objectAllowed(other,actor) then return false end
    end
    local result=original(self)
    if result then
        local on=part:isActivated()
        for _,other in ipairs(parts) do
            if other~=part and instanceof(other,"IsoLightSwitch") and other:isActivated()~=on then other:toggle() end
        end
    end
    return result
end
