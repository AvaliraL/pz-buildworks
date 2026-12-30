require "HZEconomyShared"
HZEconomyComputerAccess = HZEconomyComputerAccess or {}
local A = HZEconomyComputerAccess
A.message = "Use a public hub or a nearby powered computer inside a claimed safehouse in a non-PvP zone."

-- ===== SUGGESTED CHANGE (untested in game): extra computer sprites =================
-- Besides vanilla appliances_com_01_72..79, any sprite name in this registry counts as a
-- computer. The registry is a plain global table, so a mod may also fill it directly
-- (HZEconomyExtraComputerSprites["my_sprite_01_3"] = true) regardless of load order, or call
-- the functions below. The client menu check uses A.isComputerSpriteName too, so client and
-- server always agree. All other rules (power, safehouse, non-PvP) stay in the callers.
HZEconomyExtraComputerSprites = HZEconomyExtraComputerSprites or {}
function A.registerComputerSprite(name)
    if type(name) == "string" and name ~= "" then HZEconomyExtraComputerSprites[name] = true end
end
function A.registerComputerSprites(list)
    if type(list) ~= "table" then return end
    for _, name in ipairs(list) do A.registerComputerSprite(name) end
end
function A.isComputerSpriteName(name)
    name = tostring(name or "")
    if HZEconomyExtraComputerSprites[name] == true then return true end
    local index = tonumber(name:match("^appliances_com_01_(%d+)$"))
    return index ~= nil and index >= 72 and index <= 79
end

-- Built-in list: computers from the Knox Buildworks / World Essentials building packs
-- (decoration pieces that carry no computer flag). Trim as you like. One block per piece.
A.registerComputerSprites({
    -- TikiTown Wall-Mounted Computer (2 facings)
    "industry_tterika_01_32", "industry_tterika_01_33",
    -- Dylan Beige PC with Green Screen (4 facings)
    "KBWCommunityIceShellB_0", "KBWCommunityIceShellB_1", "KBWCommunityIceShellB_2", "KBWCommunityIceShellB_3",
    -- Dylan Compact All-in-One Computer
    "KBWCommunityIceShell_390", "KBWCommunityIceShell_391",
    -- Dylan Beige Retro Computer
    "KBWCommunityIceShell_380", "KBWCommunityIceShell_381",
    -- Dylan Beige Desktop Computer
    "KBWCommunityIceShell_494", "KBWCommunityIceShell_495",
    -- Dylan White Compact Computer
    "KBWCommunityIceShell_492", "KBWCommunityIceShell_493",
    -- Dylan Gray Computer Unit
    "KBWCommunityIceShell_504", "KBWCommunityIceShell_505",
    -- Dylan Beige Computer (Rear View)
    "KBWCommunityIceShell_506", "KBWCommunityIceShell_507",
    -- Left out on purpose: game consoles, printers, scanner, fax, keyboard, server rack, control console, monitoring
    -- stations and the Dylan "Sci-Fi Laptop Table" (WECommunity_DylansFutureRoom01_16..19, a plain table with no laptop on it).
})
-- ===================================================================================

-- Called on opening/actions only. Never register a tick or proximity provider here.
function A.validComputer(obj)
    local sprite = obj and obj.getSprite and obj:getSprite()
    local name = sprite and sprite:getName() or ""
    if not A.isComputerSpriteName(name) then return false end
    local square = obj.getSquare and obj:getSquare()
    if not square or not HZEconomyShared.isPointInNonPvpZone(square:getX(), square:getY()) then return false end
    if not ((square.hasGridPower and square:hasGridPower()) or (square.haveElectricity and square:haveElectricity())) then return false end
    return SafeHouse ~= nil and type(SafeHouse.getSafeHouse) == "function" and SafeHouse.getSafeHouse(square) ~= nil
end

function A.at(player, x, y, z)
    if not player or type(getCell) ~= "function" or not HZEconomyShared.isInNonPvpZone(player) then return false end
    for _,n in ipairs({x,y,z}) do if type(n) ~= "number" or n ~= n or math.abs(n) == math.huge or n ~= math.floor(n) then return false end end
    if type(x) ~= "number" or type(y) ~= "number" or type(z) ~= "number" then return false end
    if math.floor(player:getZ()) ~= z or math.abs(math.floor(player:getX())-x)>3 or math.abs(math.floor(player:getY())-y)>3 then return false end
    local cell=getCell();local square=cell and cell:getGridSquare(x,y,z)
    local objects=square and square:getObjects()
    for i=0,(objects and objects:size() or 0)-1 do if A.validComputer(objects:get(i)) then return true end end
    return false
end

function A.nearby(player)
    if not player or not HZEconomyShared.isInNonPvpZone(player) then return false end
    local px,py,z=math.floor(player:getX()),math.floor(player:getY()),math.floor(player:getZ())
    for x=px-3,px+3 do for y=py-3,py+3 do if A.at(player,x,y,z) then return true end end end
    return false
end

function A.publicHub(player, sandbox)
    return player ~= nil and sandbox ~= nil and sandbox.useHubLocation == true
        and HZEconomyShared.isNearPoint(player,{x=sandbox.hubX,y=sandbox.hubY,z=sandbox.hubZ},sandbox.hubRange)
end

function A.hasAccess(player, sandbox)
    sandbox=sandbox or HZEconomyShared.getSandbox()
    return sandbox.enabled~=false and (A.publicHub(player,sandbox) or A.nearby(player))
end
