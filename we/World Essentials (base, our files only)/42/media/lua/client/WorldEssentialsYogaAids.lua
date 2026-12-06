-- WorldEssentialsYogaAids (KBW hand-off 2026-11-30, note 83; from our LS_YogaAids prototype)
-- Makes extra objects count as a yoga mat for Lifestyle: Hobbies, with the same bonus a bath mat gives.
-- Does nothing unless Lifestyle: Hobbies (LifestyleHobbies) is enabled. Client-side only.
--
-- How Lifestyle does it (LSYogaAction.lua, ZenWellnessContextMenu.lua, read 2026-11, Lifestyle 0.4.0.3):
--   * LSYogaAction:waitToStart looks for a bath mat under the player (sprite names floors_rugs_01_48..59).
--     If it finds one it sets self.matObj, and boostVars[1] = 1 when SandboxVars.Yoga.AidObjects is on.
--   * LSYogaAction:start computes bonus = min(efficiency + sum(boostVars), 6). That bonus scales the XP per
--     pose, the end-of-session bonus XP, and the stiffness / pain / stress effects.
--   * With SandboxVars.Yoga.RequiresMat, start stops the action when matObj is nil, and the context menu
--     option (ZenWellnessContextMenu.Options.Yoga.canPerform) is greyed out without a mat.
-- The mat table in both files is a local function, so it cannot be extended. This file wraps the two entry
-- points instead. It never edits Lifestyle files.
--
-- What counts: an object whose sprite is in AID_SPRITES on the player's square or any of the 8 squares
-- around it (same floor). One aid counts once. It adds +1 to the bonus through boostVars[3], so it equals a
-- bath mat and also stacks with one. When RequiresMat is on it counts as the mat.
--
-- Load order: World Essentials can load before Lifestyle, so the wraps are installed now if Lifestyle's
-- tables exist, and again at OnGameStart (each wrap only once, flagged on the wrapped table).

local mods = getActivatedMods and getActivatedMods()
if mods and mods.contains and not mods:contains("LifestyleHobbies") then return end

local AID_SPRITES = {}

-- Vanilla Gym Mat (moveable Base.Mov_GymnMat, 2 tiles).
AID_SPRITES["recreational_sports_01_34"] = true
AID_SPRITES["recreational_sports_01_35"] = true

-- Community Buildworks 2-tile floor mats (file 52, PitStop2): pink, blue, black, green, teal, tan.
-- Each colour owns 4 sprites (W/E pair and N/S pair), starting at these numbers.
local PITSTOP2_FIRST = { 12, 16, 20, 24, 28, 32 }
-- WE builds them on its isolated WECommunity_PitStop2 copies; the Community pack's own PitStop2 sheet (the same mats,
-- used by our test bundle and by maps placing the pack tiles) counts too (2026-12-06: the test bundle's pink mat is
-- PitStop2_12.., so it never counted there).
for _, first in ipairs(PITSTOP2_FIRST) do
    for n = first, first + 3 do
        AID_SPRITES["WECommunity_PitStop2_" .. n] = true
        AID_SPRITES["PitStop2_" .. n] = true
    end
end

local M = { sprites = AID_SPRITES }
WorldEssentialsYogaAids = M

local warned = false
local function warnOnce(where, err)
    if warned then return end
    warned = true
    print("[WorldEssentialsYogaAids] error in " .. where .. ": " .. tostring(err))
end

-- Same sprite lookup Lifestyle uses for its own mats.
local function spriteNameOf(obj)
    return obj:getSpriteName() or obj:getTextureName()
end

-- Returns the first aid object on the player's square or the 8 squares around it, or nil.
function M.findAid(character)
    if not character then return nil end
    local square = character:getSquare()
    if not square then return nil end
    local cell = getCell()
    local px, py, pz = square:getX(), square:getY(), square:getZ()
    for dx = -1, 1 do
        for dy = -1, 1 do
            local sq = square
            if dx ~= 0 or dy ~= 0 then
                sq = cell and cell:getGridSquare(px + dx, py + dy, pz) or nil
            end
            if sq then
                local objects = sq:getObjects()
                for i = 0, objects:size() - 1 do
                    local obj = objects:get(i)
                    if obj then
                        local name = spriteNameOf(obj)
                        if name and AID_SPRITES[name] then return obj end
                    end
                end
            end
        end
    end
    return nil
end

-- Per action: look once, then keep applying (Lifestyle resets matObj on every waitToStart call).
local function applyAid(action)
    if not action._yaChecked then
        action._yaChecked = true
        action._yaAid = M.findAid(action.character)
        -- one line per yoga session, so a test can be read from console.txt
        local aid = action._yaAid
        local yoga = SandboxVars and SandboxVars.Yoga
        print("[WorldEssentialsYogaAids] yoga session: " .. (aid and ("aid " .. tostring(spriteNameOf(aid)) .. " counts as a mat"
            .. ((yoga and yoga.AidObjects) and ", +1 bonus" or ", AidObjects off: no bonus")) or "no aid nearby"))
    end
    local aid = action._yaAid
    if not aid then return end
    if not action.matObj then action.matObj = aid end
    local yoga = SandboxVars and SandboxVars.Yoga
    if yoga and yoga.AidObjects and type(action.boostVars) == "table" then
        action.boostVars[3] = 1 -- slot 1 = bath mat, slot 2 = incense (unused); 3 stacks with both
    end
end

local function wrapWaitToStart()
    if type(LSYogaAction) ~= "table" or type(LSYogaAction.waitToStart) ~= "function" then return false end
    if LSYogaAction._weYogaAidsWrapped then return true end
    local originalWaitToStart = LSYogaAction.waitToStart
    function LSYogaAction:waitToStart()
        local result = originalWaitToStart(self)
        local ok, err = pcall(applyAid, self)
        if not ok then warnOnce("waitToStart", err) end
        return result
    end
    LSYogaAction._weYogaAidsWrapped = true
    return true
end

-- Context menu: with RequiresMat the Yoga option is greyed out unless a bath mat is underfoot.
local function wrapCanPerform()
    local zen = ZenWellnessContextMenu
    local option = zen and zen.Options and zen.Options.Yoga
    if not option or type(option.canPerform) ~= "function" or option._yaWrapped then return end
    local original = option.canPerform
    option.canPerform = function(thisPlayer, tooltipText, tex)
        local yoga = SandboxVars and SandboxVars.Yoga
        if yoga and yoga.RequiresMat and thisPlayer then
            local okFind, aid = pcall(M.findAid, thisPlayer)
            if okFind and aid then
                local was = yoga.RequiresMat
                yoga.RequiresMat = false
                local ok, a, b, c = pcall(original, thisPlayer, tooltipText, tex)
                yoga.RequiresMat = was
                if ok then return a, b, c end
                warnOnce("canPerform", a)
            end
        end
        return original(thisPlayer, tooltipText, tex)
    end
    option._yaWrapped = true
end

local function install()
    local ok = wrapWaitToStart()
    wrapCanPerform()
    return ok
end
install()
if Events and Events.OnGameStart and Events.OnGameStart.Add then
    Events.OnGameStart.Add(function()
        if not install() then
            print("[WorldEssentialsYogaAids] LSYogaAction not found at game start; Lifestyle changed? Doing nothing.")
        end
    end)
end

return M
