require "HZEconomyComputerClient"

require "ISUI/ISCollapsableWindow"
require "ISUI/ISButton"
require "ISUI/ISLabel"
require "ISUI/ISTextEntryBox"
require "ISUI/ISScrollingListBox"
require "ISUI/ISTickBox"
require "ISUI/ISComboBox"
require "ISUI/ISModalDialog"
require "Vehicles/ISUI/ISUI3DScene"
require "HZWalletShared"
require "HZWalletClient"
require "HZMarketHubClient"
require "HZEconomyUILayout"
require "HZVehiclePinkSlipInspectUI"
require "HZPlayerShopTheme"
require "HZEconomyQuantityStepper"
require "HZEconomyProximityActions"
require "HZCatalogGrid"
require "HZPlayerShopShared"

local HZ = HZEconomyShared
if not HZ then
    return
end

local MODULE = HZ.Module
local Theme = HZPlayerShopTheme
local ShopShared = HZPlayerShopShared
local getTextManagerFn = rawget(_G, "getTextManager")
local hasVehiclePreviewScene = type(ISUI3DScene) == "table"

local PALETTE = Theme.PALETTE
local ISModalDialogClass = rawget(_G, "ISModalDialog")

HZEconomyClient = HZEconomyClient or {}

local function getPlayerObject(playerNum)
    if playerNum == nil then
        playerNum = 0
    end
    return getSpecificPlayer(playerNum)
end

-- Per-command client throttle. Mirrors the server cooldowns so spam clicks
-- are dropped silently before they ever hit the wire.
local SEND_COMMAND_COOLDOWN_MS = {
    buyItem = 1500,
    sellItem = 1500,
    sellAllSellables = 4000,
    withdrawCurrency = 1500,
}
local lastSendAt = {}

local function nowMs()
    if type(getTimestampMs) == "function" then
        return getTimestampMs()
    end
    return 0
end

local function sendCommand(command, args)
    local cooldown = SEND_COMMAND_COOLDOWN_MS[command]
    if cooldown and cooldown > 0 then
        local now = nowMs()
        local last = tonumber(lastSendAt[command]) or 0
        if now > 0 and last > 0 and (now - last) < cooldown then
            return false
        end
        lastSendAt[command] = now
    end
    sendClientCommand(MODULE, command, args or {})
    return true
end

local function toNumber(value, fallback)
    local num = tonumber(value)
    if num == nil then
        return fallback
    end
    return num
end

local function formatNumber(value)
    local num = math.floor(tonumber(value) or 0)
    local sign = ""
    if num < 0 then
        sign = "-"
        num = math.abs(num)
    end

    local s = tostring(num)
    local parts = {}
    while #s > 3 do
        table.insert(parts, 1, string.sub(s, -3))
        s = string.sub(s, 1, #s - 3)
    end
    if s ~= "" then
        table.insert(parts, 1, s)
    end

    return sign .. table.concat(parts, ",")
end

local function getVendingQuantity(entry)
    local rawValue = entry and entry:getInternalText() or "1"
    return math.min(HZ.MaxVendingPurchaseQuantity, math.max(1, math.floor(toNumber(rawValue, 1) or 1)))
end

local function copyColor(color)
    return {
        r = color.r,
        g = color.g,
        b = color.b,
        a = color.a
    }
end

local function brightenColor(color, amount)
    return {
        r = math.min(color.r + amount, 1.0),
        g = math.min(color.g + amount, 1.0),
        b = math.min(color.b + amount, 1.0),
        a = color.a
    }
end

local function getStatusColor(text)
    local lower = string.lower(tostring(text or ""))
    if string.find(lower, "error", 1, true) or string.find(lower, "fail", 1, true) then
        return PALETTE.danger
    end
    if string.find(lower, "success", 1, true)
        or string.find(lower, "sold", 1, true)
        or string.find(lower, "bought", 1, true)
        or string.find(lower, "purchased", 1, true)
        or string.find(lower, "withdrew", 1, true)
        or string.find(lower, "converted", 1, true) then
        return PALETTE.success
    end
    return PALETTE.warn
end

local function setStatus(label, message)
    if not label then
        return
    end

    local text = tostring(message or "")
    local resolved = text ~= "" and text or "Select an item to view available actions."
    local color = getStatusColor(resolved)
    label:setName(resolved)
    label:setColor(color.r, color.g, color.b, color.a)
end

local function setWidgetTooltip(widget, text)
    if widget then
        widget.tooltip = text
    end
end

local function drawListTooltip(listBox, text)
    if type(listBox.drawTooltip) == "function" then
        listBox:drawTooltip(text, listBox.mouseX or 0, listBox.mouseY or 0)
    end
end

local function applyWindowStyle(window, title)
    if not window then
        return
    end

    window.backgroundColor = copyColor(PALETTE.window)
    window.borderColor = copyColor(PALETTE.border)
    window.title = title or window.title
end

local function applyButtonStyle(button, variant)
    if not button then
        return
    end
    Theme.applyButtonStyle(button, variant)
    if button.setEnable then
        button:setEnable(true)
    end
end

local function applyFieldStyle(field)
    if not field then
        return
    end

    field.backgroundColor = copyColor(PALETTE.field)
    field.borderColor = copyColor(PALETTE.fieldBorder)
end

local function applyListStyle(listBox, rowHeight, rowHeightIsScaled)
    if not listBox then
        return
    end

    Theme.applyListStyle(listBox, rowHeight, true, rowHeightIsScaled)
end

local function safeSetEnable(widget, enabled)
    if Theme and Theme.safeSetEnable then
        Theme.safeSetEnable(widget, enabled)
    elseif widget and type(widget.setEnable) == "function" then
        widget:setEnable(enabled == true)
    end
end

local function drawPanel(self, x, y, width, height, fill, border)
    self:drawRect(x, y, width, height, fill.a, fill.r, fill.g, fill.b)
    self:drawRectBorder(x, y, width, height, border.a, border.r, border.g, border.b)
end

local function drawMutedLine(self, text, x, y, font)
    self:drawText(text, x, y, PALETTE.textMuted.r, PALETTE.textMuted.g, PALETTE.textMuted.b, PALETTE.textMuted.a, font or UIFont.Small)
end

local function drawColumnHeaders(self, x, y, width, headers)
    Theme.drawHeaderRow(self, x, y, width, headers)
end

local function drawEmptyListState(self, listBox, title, subtitle)
    if not listBox or not listBox.items or #listBox.items > 0 then
        return
    end

    Theme.drawEmptyState(self, listBox.x, listBox.y, listBox.width, listBox.height,
        "search", title, subtitle)
end

local function getWalletDisplayData(snapshot)
    local source = snapshot or {}
    local wallet = source.wallet or {}
    local account = wallet.account or {}
    local denominations = account.denominations or {}
    local money = denominations.money or {}
    local baseType = money.fullType or source.baseCoinType or "Base.Money"
    local baseValue = tonumber(money.count)
    if baseValue == nil then
        baseValue = tonumber(source.walletBase) or tonumber(account.totalValue) or tonumber(wallet.totalValue) or 0
    end
    local moneyName = HZ.getItemDisplayName(baseType)
    local totalValue = tonumber(account.totalValue) or tonumber(wallet.totalValue) or baseValue
    return {
        baseName = moneyName,
        baseValue = baseValue,
        moneyName = moneyName,
        moneyCount = baseValue,
        tier1Name = "",
        tier1Count = 0,
        tier2Name = "",
        tier2Count = 0,
        tier3Name = "",
        tier3Count = 0,
        totalValue = totalValue
    }
end

local function measureTextWidth(font, text)
    if type(getTextManagerFn) ~= "function" then
        return 0
    end
    local manager = getTextManagerFn()
    if not manager or type(manager.MeasureStringX) ~= "function" then
        return 0
    end
    return manager:MeasureStringX(font or UIFont.Small, tostring(text or ""))
end

local function fitTextToWidth(font, text, maxWidth)
    local value = tostring(text or "")
    local width = math.max(0, tonumber(maxWidth) or 0)
    if value == "" or width <= 0 then
        return ""
    end

    if measureTextWidth(font, value) <= width then
        return value
    end

    local ellipsis = "..."
    if measureTextWidth(font, ellipsis) > width then
        return ""
    end

    local trimmed = value
    while #trimmed > 0 do
        trimmed = string.sub(trimmed, 1, #trimmed - 1)
        local candidate = trimmed .. ellipsis
        if measureTextWidth(font, candidate) <= width then
            return candidate
        end
    end

    return ellipsis
end

local function drawWalletCard(self, x, y, width, height, label, value, labelColor, valueColor, valueFont)
    local padX = 10
    local labelFont = UIFont.Small
    local resolvedValueFont = valueFont or UIFont.Small
    local labelText = fitTextToWidth(labelFont, label, math.max(40, width - 20))
    local valueText = fitTextToWidth(resolvedValueFont, value, math.max(40, width - 20))

    drawPanel(self, x, y, width, height, PALETTE.field, PALETTE.fieldBorder)
    self:drawText(labelText, x + padX, y + 6, labelColor.r, labelColor.g, labelColor.b, labelColor.a, labelFont)
    self:drawTextRight(valueText, x + width - padX, y + 6, valueColor.r, valueColor.g, valueColor.b, valueColor.a, resolvedValueFont)
end

local function installKeyboardNavigation(window)
    local previousOnKeyPress = window.onKeyPress

    function window:onKeyPress(key)
        if (key == 9 or key == 15) and type(self.focusNext) == "function" then
            self:focusNext(key == 15)
            return true
        end

        if key == 28 and type(self.getFocus) == "function" then
            local focused = self:getFocus()
            if focused and type(focused.onCommand) == "function" then
                focused:onCommand()
                return true
            end
        end

        if previousOnKeyPress then
            return previousOnKeyPress(self, key)
        end
    end
end

local function containsText(haystack, needle)
    local h = string.lower(tostring(haystack or ""))
    local n = string.lower(tostring(needle or ""))
    if n == "" then
        return true
    end
    return string.find(h, n, 1, true) ~= nil
end

local textureCache = {}

local function getItemTexture(fullType)
    local key = tostring(fullType or "")
    if key == "" then
        return nil
    end

    if textureCache[key] ~= nil then
        return textureCache[key]
    end

    local tex = HZ.getItemTexture and HZ.getItemTexture(key) or nil
    textureCache[key] = tex or false
    return tex
end

local function getResolvedDisplayName(fullType, currentName)
    local itemType = tostring(fullType or "")
    local name = tostring(currentName or "")
    local shortType = itemType:match("^[^.]+%.(.+)$") or itemType
    if name ~= "" and name ~= itemType and name ~= shortType then
        return name
    end

    if HZ.getItemDisplayName then
        local resolved = tostring(HZ.getItemDisplayName(itemType) or "")
        if resolved ~= "" and resolved ~= itemType and resolved ~= shortType then
            return resolved
        end
        if name == "" and resolved ~= "" then
            name = resolved
        end
    end

    if type(getItemNameFromFullType) == "function" then
        local ok, resolved = pcall(getItemNameFromFullType, itemType)
        resolved = ok and tostring(resolved or "") or ""
        if resolved ~= "" and resolved ~= itemType and resolved ~= shortType then
            return resolved
        end
    end

    return name ~= "" and name or itemType
end

local function countInventoryItem(inventory, fullType)
    if not inventory or not fullType then
        return 0
    end

    local shortType = tostring(fullType):match("^[^.]+%.(.+)$") or tostring(fullType)

    if type(inventory.getItemCountRecurse) == "function" then
        local recurseCount = tonumber(inventory:getItemCountRecurse(fullType)) or 0
        if recurseCount <= 0 and shortType ~= fullType then
            recurseCount = tonumber(inventory:getItemCountRecurse(shortType)) or 0
        end
        if recurseCount > 0 then
            return math.floor(recurseCount)
        end
    end

    local items = inventory:getItems()
    local count = 0
    for i = 0, items:size() - 1 do
        local item = items:get(i)
        if item and (item:getFullType() == fullType or item:getType() == shortType) then
            count = count + 1
        end
    end

    return count
end

local function isItemProtectedFromSale(player, item)
    if not item then
        return false
    end
    if type(item.isFavorite) == "function" and item:isFavorite() then
        return true
    end
    if not player then
        return false
    end
    if type(player.getPrimaryHandItem) == "function" and player:getPrimaryHandItem() == item then
        return true
    end
    if type(player.getSecondaryHandItem) == "function" and player:getSecondaryHandItem() == item then
        return true
    end
    if type(player.getAttachedItems) == "function" then
        local ok, attachedItems = pcall(player.getAttachedItems, player)
        local count = ok and attachedItems and type(attachedItems.size) == "function" and attachedItems:size() or 0
        for index = 0, count - 1 do
            local attached = attachedItems:get(index)
            if attached and type(attached.getItem) == "function" and attached:getItem() == item then
                return true
            end
        end
    end
    if type(player.isEquipped) == "function" then
        local ok, equipped = pcall(player.isEquipped, player, item)
        if ok and equipped then
            return true
        end
    end
    if type(player.isEquippedClothing) == "function" then
        local ok, worn = pcall(player.isEquippedClothing, player, item)
        if ok and worn then
            return true
        end
    end
    if type(player.getWornItems) == "function" then
        local worn = player:getWornItems()
        if worn and type(worn.size) == "function" then
            for i = 0, worn:size() - 1 do
                local entry = worn:get(i)
                if entry and type(entry.getItem) == "function" and entry:getItem() == item then
                    return true
                end
            end
        end
    end
    return false
end

local function iterateMatchingItems(inventory, fullType, shortType, visit, seen)
    if not inventory then return false end
    seen = seen or {}
    if seen[inventory] then return false end
    seen[inventory] = true

    local items = inventory:getItems()
    if not items then return false end
    for i = 0, items:size() - 1 do
        local item = items:get(i)
        if item then
            if item:getFullType() == fullType or item:getType() == shortType then
                if visit(item) then return true end
            end
            local subInv = nil
            if type(item.getInventory) == "function" then
                local ok, inv = pcall(item.getInventory, item)
                if ok then subInv = inv end
            end
            if subInv and not seen[subInv] then
                if iterateMatchingItems(subInv, fullType, shortType, visit, seen) then return true end
            end
        end
    end
    return false
end

local function countSellableInventoryItem(player, inventory, fullType)
    if not inventory or not fullType then
        return 0
    end
    local shortType = tostring(fullType):match("^[^.]+%.(.+)$") or tostring(fullType)
    local count = 0
    iterateMatchingItems(inventory, fullType, shortType, function(item)
        local eligible = not HZ.isItemEligibleForSale or HZ.isItemEligibleForSale(item)
        if eligible and not isItemProtectedFromSale(player, item) then
            count = count + 1
        end
        return false
    end)
    return count
end

local function buildSellableInventorySummaries(player, inventory, sandbox)
    local summaries = {}
    if not inventory or not HZ or type(HZ.Sellables) ~= "table" then
        return summaries
    end

    local seen = {}
    local function visitContainer(container)
        if not container or seen[container] then return end
        seen[container] = true
        local items = container:getItems()
        if not items then return end
        for index = 0, items:size() - 1 do
            local item = items:get(index)
            if item then
                local fullType = tostring(item:getFullType() or "")
                local sellData = HZ.Sellables[fullType]
                if type(sellData) == "table" then
                    local eligible = not HZ.isItemEligibleForSale or HZ.isItemEligibleForSale(item)
                    if eligible and not isItemProtectedFromSale(player, item) then
                        local summary = summaries[fullType]
                        if not summary then
                            summary = { count = 0, rawValue = 0, itemValues = {}, itemConditions = {} }
                            summaries[fullType] = summary
                        end
                        local rawValue = HZ.getAtmSellRawValue
                            and HZ.getAtmSellRawValue(sellData, item, sandbox) or 0
                        summary.count = summary.count + 1
                        summary.rawValue = summary.rawValue + rawValue
                        summary.itemValues[#summary.itemValues + 1] = rawValue
                        local condition = false
                        if type(item.getCondition) == "function" and type(item.getConditionMax) == "function" then
                            local okCondition, current = pcall(item.getCondition, item)
                            local okMaximum, maximum = pcall(item.getConditionMax, item)
                            if okCondition and okMaximum and (tonumber(maximum) or 0) > 0 then
                                condition = math.max(0, math.min(100,
                                    math.floor(((tonumber(current) or 0) / tonumber(maximum)) * 100 + 0.5)))
                            end
                        end
                        summary.itemConditions[#summary.itemConditions + 1] = condition
                    end
                end

                local subInventory = nil
                if type(item.getInventory) == "function" then
                    local okInventory, value = pcall(item.getInventory, item)
                    if okInventory then subInventory = value end
                end
                if subInventory then visitContainer(subInventory) end
            end
        end
    end

    visitContainer(inventory)
    return summaries
end

local function safeGetContainer(item)
    if item and type(item.getContainer) == "function" then
        local ok, result = pcall(item.getContainer, item)
        if ok then
            return result
        end
    end
    return nil
end

local function markInventoryDirtyLocal(player, inventory)
    if inventory and type(inventory.setDirty) == "function" then
        inventory:setDirty(true)
    end
    if inventory and type(inventory.setDrawDirty) == "function" then
        inventory:setDrawDirty(true)
    end
    if inventory and type(inventory.requestSync) == "function" then
        inventory:requestSync()
    end
    if player and type(player.setDirtyRecalcGridStackTime) == "function" then
        player:setDirtyRecalcGridStackTime(0.0)
    end
end

local function removeSellableItemsLocal(player, inventory, fullType, amount)
    if not inventory or not fullType then
        return 0
    end
    local toRemove = math.max(0, math.floor(tonumber(amount) or 0))
    if toRemove <= 0 then
        return 0
    end
    local shortType = tostring(fullType):match("^[^.]+%.(.+)$") or tostring(fullType)
    local removed = 0
    local pending = {}
    iterateMatchingItems(inventory, fullType, shortType, function(item)
        local eligible = not HZ.isItemEligibleForSale or HZ.isItemEligibleForSale(item)
        if eligible and not isItemProtectedFromSale(player, item) then
            table.insert(pending, item)
            if #pending >= toRemove then return true end
        end
        return false
    end)
    for i = 1, #pending do
        local item = pending[i]
        local container = safeGetContainer(item) or inventory
        if container then
            if type(container.DoRemoveItem) == "function" then
                pcall(container.DoRemoveItem, container, item)
            else
                pcall(container.Remove, container, item)
            end
            local currentContainer = safeGetContainer(item)
            if currentContainer and currentContainer ~= container and type(currentContainer.Remove) == "function" then
                pcall(currentContainer.Remove, currentContainer, item)
            end
            if safeGetContainer(item) == inventory then
                if type(inventory.DoRemoveItem) == "function" then
                    pcall(inventory.DoRemoveItem, inventory, item)
                elseif type(inventory.Remove) == "function" then
                    pcall(inventory.Remove, inventory, item)
                end
            end
            if not safeGetContainer(item) then
                removed = removed + 1
            else
                break
            end
        end
    end
    markInventoryDirtyLocal(player, inventory)
    return removed
end

local function removeInventoryItemsLocal(inventory, fullType, amount)
    if not inventory or not fullType then
        return 0
    end

    local shortType = tostring(fullType):match("^[^.]+%.(.+)$") or tostring(fullType)
    local toRemove = math.max(0, math.floor(tonumber(amount) or 0))
    local removed = 0

    while toRemove > 0 do
        local item = inventory:FindAndReturn(fullType)
        if not item and shortType ~= fullType then
            item = inventory:FindAndReturn(shortType)
        end
        if not item and type(inventory.getFirstTypeRecurse) == "function" then
            item = inventory:getFirstTypeRecurse(fullType)
            if not item and shortType ~= fullType then
                item = inventory:getFirstTypeRecurse(shortType)
            end
        end
        if not item then
            break
        end

        if type(inventory.DoRemoveItem) == "function" then
            pcall(inventory.DoRemoveItem, inventory, item)
        else
            pcall(inventory.Remove, inventory, item)
        end

        if not safeGetContainer(item) then
            removed = removed + 1
            toRemove = toRemove - 1
        else
            break
        end
    end

    return removed
end

local function buildLocalSellableCounts(player, inventory)
    local result = {}
    if not inventory or not HZ or type(HZ.Sellables) ~= "table" then
        return result
    end

    local sandbox = HZ.getSandbox and HZ.getSandbox() or {}
    local summaries = buildSellableInventorySummaries(player, inventory, sandbox)
    for fullType, sellData in pairs(HZ.Sellables) do
        if not HZ.isProtectedCombatSellData or not HZ.isProtectedCombatSellData(sellData) then
            local summary = summaries[fullType]
            if summary and summary.count > 0 and summary.rawValue > 0 then
                result[fullType] = summary.count
            end
        end
    end

    return result
end

local function applyInventoryDelta(args)
    local player = getSpecificPlayer(0)
    if not player then
        return
    end

    local inventory = player:getInventory()
    if not inventory then
        return
    end

    local action = tostring(args and args.action or "")
    local itemType = tostring(args and args.itemType or "")
    local amount = math.max(0, math.floor(tonumber(args and args.amount) or 0))
    if itemType == "" or amount <= 0 then
        return
    end

    if type(inventory.setDirty) == "function" then
        inventory:setDirty(true)
    end
    if type(inventory.setDrawDirty) == "function" then
        inventory:setDrawDirty(true)
    end
end

local function getAvailableStations(player, resolvedSandbox)
    local sandbox = resolvedSandbox or HZ.getSandbox()
    local result = {
        nearATM = false,
        nearHub = false
    }

    if not sandbox.enabled then
        return result
    end

    if not sandbox.useATMLocations then
        result.nearATM = true
    else
        for i = 1, #sandbox.atmLocations do
            if HZ.isNearPoint(player, sandbox.atmLocations[i], sandbox.atmRange) then
                result.nearATM = true
                break
            end
        end
    end

    if not sandbox.useHubLocation then
        result.nearHub = false
    else
        result.nearHub = HZ.isNearPoint(player, {
            x = sandbox.hubX,
            y = sandbox.hubY,
            z = sandbox.hubZ
        }, sandbox.hubRange)
    end

    return result
end

HZEconomyATMUI = ISCollapsableWindow:derive("HZEconomyATMUI")
HZEconomyVendingUI = ISCollapsableWindow:derive("HZEconomyVendingUI")

local function onVendingProductMouseDown(list, x, y)
    ISScrollingListBox.onMouseDown(list, x, y)
    local row = list.selected and list.items and list.items[list.selected] or nil
    local product = row and row.item or nil
    if product and HZVehiclePinkSlipInspectUI and HZVehiclePinkSlipInspectUI.open then
        HZVehiclePinkSlipInspectUI.open(product, "Vending Hub", "vending:" .. tostring(product.id or product.itemType or ""))
    end
end

HZEconomyUIState = HZEconomyUIState or {
    snapshot = nil
}

local productRowsReady = false

local function buildLocalSnapshot()
    local sandbox = HZ.getSandbox and HZ.getSandbox() or {}
    local snapshot = {
        sandbox = sandbox,
        wallet = HZWalletUI and HZWalletUI.getSnapshot and HZWalletUI.getSnapshot() or nil,
        sellables = HZ.Sellables or {},
        categories = {},
        products = {},
        message = "",
    }
    productRowsReady = false

    for _, categoryId in ipairs(HZ.CategoryOrder or {}) do
        snapshot.categories[#snapshot.categories + 1] = {
            id = categoryId,
            name = HZ.CategoryDisplayNames and HZ.CategoryDisplayNames[categoryId] or categoryId,
        }
        snapshot.products[categoryId] = {}
        local products = HZ.Products and HZ.Products[categoryId] or {}
        for index = 1, #products do
            local product = products[index]
            if not HZ.isItemTypeAvailable or HZ.isItemTypeAvailable(product.itemType) then
                local row = {
                    id = product.id,
                    itemType = product.itemType,
                    itemName = getResolvedDisplayName(product.itemType, ""),
                    description = product.description,
                    basePrice = math.max(1, math.floor(tonumber(product.basePrice) or 1)),
                    price = HZ.getVendingPrice(product, categoryId, sandbox),
                }
                snapshot.products[categoryId][#snapshot.products[categoryId] + 1] = row
            end
        end
    end
    productRowsReady = true
    return snapshot
end

local function ensureLocalSnapshot()
    if not HZEconomyUIState.snapshot or not HZEconomyUIState.snapshot.products or productRowsReady ~= true then
        local previousWallet = HZEconomyUIState.snapshot and HZEconomyUIState.snapshot.wallet or nil
        HZEconomyUIState.snapshot = buildLocalSnapshot()
        HZEconomyUIState.snapshot.wallet = HZEconomyUIState.snapshot.wallet or previousWallet
    end
    return HZEconomyUIState.snapshot
end

local function refreshLocalVendingPrices(snapshot)
    if not snapshot or not snapshot.products then
        return
    end

    local sandbox = HZ.getSandbox and HZ.getSandbox() or snapshot.sandbox or {}
    snapshot.sandbox = sandbox
    for _, categoryId in ipairs(HZ.CategoryOrder or {}) do
        local products = snapshot.products[categoryId] or {}
        for index = 1, #products do
            local product = products[index]
            product.price = HZ.getVendingPrice(product, categoryId, sandbox)
        end
    end
end

function HZEconomyATMUI:new(player, readOnly)
    local fitted = HZEconomyUILayout.fitWindowForRows(980, 700, 620, 520, 20, 48, 8, 5)

    local o = ISCollapsableWindow:new(fitted.x, fitted.y, fitted.width, fitted.height)
    setmetatable(o, self)
    self.__index = self

    o.player = player
    o.readOnly = readOnly == true
    applyWindowStyle(o, o.readOnly and "Server Economy | ATM Browser" or "Server Economy | ATM")
    o.resizable = true
    o.pin = true
    o.noBackground = false
    o.moveWithMouse = true
    o.compactLayout = fitted.compact
    o.ownedOnly = true
    o.combatSalesEnabled = false
    HZEconomyUILayout.bindResponsiveWindow(o, fitted, true)

    return o
end

local function calculateATMLayout(self)
    local metrics, S = HZEconomyUILayout.metrics(), HZEconomyUILayout.scale
    local densityScale = HZEconomyUILayout.getDensityScale()
    local function D(value)
        return math.max(1, math.floor((tonumber(value) or 0) * densityScale + 0.5))
    end
    local titleBottom = self:titleBarHeight()
    local outerX = metrics.padding
    local outerWidth = math.max(1, self.width - metrics.padding * 2)
    local innerX = outerX + metrics.gap
    local innerWidth = math.max(1, outerWidth - metrics.gap * 2)
    local topY = titleBottom + metrics.gap
    local headerHeight = math.max(S(80), metrics.medium + metrics.small + S(26))
    local panelY = topY + headerHeight + metrics.gap
    local sectionHeight = math.max(S(24), metrics.small + S(8))
    local sectionY = panelY + metrics.gap
    local filterLabelY = sectionY + sectionHeight + metrics.gap
    local filterY = filterLabelY + metrics.small + S(4)

    local sortLabel = self.sellSortBtn and self.sellSortBtn.title or "Sort: Name"
    local sortWidth = HZEconomyUILayout.controlWidth(sortLabel, S(innerWidth < S(700) and 112 or 124), S(14))
    local categoryWidth = math.min(S(170), math.max(S(132), math.floor(innerWidth * 0.18)))
    local ownedWidth = HZEconomyUILayout.controlWidth("Owned only", S(112))
    local combatWidth = HZEconomyUILayout.controlWidth("Allow combat gear", S(154))
    local desiredFilterWidth = math.min(S(304), math.floor(innerWidth * 0.42))
    local filterWidth = desiredFilterWidth
    local filterRows = 1
    local sortX
    local sortY = filterY
    local ownedX
    local ownedY
    local combatX
    local combatY
    local categoryX
    local categoryY = filterY
    local inlineFilterWidth = math.min(desiredFilterWidth,
        innerWidth - categoryWidth - sortWidth - ownedWidth - combatWidth - metrics.gap * 4)
    local pairedFilterWidth = math.min(desiredFilterWidth,
        innerWidth - categoryWidth - sortWidth - metrics.gap * 2)
    if inlineFilterWidth >= S(180) then
        filterWidth = inlineFilterWidth
        categoryX = innerX + filterWidth + metrics.gap
        sortX = categoryX + categoryWidth + metrics.gap
        ownedX = sortX + sortWidth + metrics.gap
        ownedY = filterY
        combatX = ownedX + ownedWidth + metrics.gap
        combatY = filterY
    elseif pairedFilterWidth >= S(180) then
        filterWidth = pairedFilterWidth
        categoryX = innerX + filterWidth + metrics.gap
        sortX = categoryX + categoryWidth + metrics.gap
        ownedX = innerX
        ownedY = filterY + math.max(metrics.field, metrics.button) + metrics.gap
        combatX = ownedX + ownedWidth + metrics.gap
        combatY = ownedY
        filterRows = 2
    else
        filterWidth = innerWidth
        categoryX = innerX
        categoryY = filterY + math.max(metrics.field, metrics.button) + metrics.gap
        sortX = categoryX + categoryWidth + metrics.gap
        sortY = categoryY
        ownedX = innerX
        if categoryWidth + sortWidth + ownedWidth + combatWidth + metrics.gap * 3 <= innerWidth then
            ownedX = sortX + sortWidth + metrics.gap
            ownedY = sortY
            combatX = ownedX + ownedWidth + metrics.gap
            combatY = sortY
            filterRows = 2
        else
            ownedY = sortY + math.max(metrics.field, metrics.button) + metrics.gap
            combatX = ownedX + ownedWidth + metrics.gap
            combatY = ownedY
            filterRows = 3
        end
    end

    local filterBlockHeight = filterRows * math.max(metrics.field, metrics.button) + (filterRows - 1) * metrics.gap
    local summaryY = filterY + filterBlockHeight + metrics.gap
    local tableHeaderY = summaryY + metrics.small + metrics.gap
    local listY = tableHeaderY

    local refreshWidth = HZEconomyUILayout.controlWidth("Refresh", S(120), S(14))
    local qtyLabelWidth = S(26)
    local qtyWidth = math.max(S(72), metrics.field * 2)
    local sellQtyLabel = self.sellQtyBtn and self.sellQtyBtn.title or "Sell Amount"
    local sellQtyWidth = HZEconomyUILayout.controlWidth(sellQtyLabel, S(98), S(14))
    local sellOneWidth = HZEconomyUILayout.controlWidth("Sell One", S(106), S(14))
    local sellAllWidth = HZEconomyUILayout.controlWidth("Sell All Selected", S(136), S(14))
    local sellOwnedWidth = HZEconomyUILayout.controlWidth("Sell All Owned", S(184), S(14))
    local selectionWidth = refreshWidth + qtyLabelWidth + qtyWidth + sellQtyWidth + sellOneWidth + metrics.gap * 4
    local bulkWidth = sellAllWidth + sellOwnedWidth + metrics.gap
    local compact = selectionWidth + bulkWidth + metrics.gap * 2 > innerWidth
    local buttonRows = compact and 2 or 1
    local statusRows = compact and 2 or 1
    local footerHeight = buttonRows * metrics.button + statusRows * metrics.small
        + metrics.gap * (buttonRows + statusRows + 1)
    local footerY = self.height - metrics.padding - footerHeight
    local firstButtonY = footerY + metrics.gap
    local secondButtonY = compact and (firstButtonY + metrics.button + metrics.gap) or firstButtonY
    local statusY = secondButtonY + metrics.button + metrics.gap
    local hintY = compact and (statusY + metrics.small + metrics.gap) or statusY
    local listAvailable = math.max(1, footerY - metrics.gap - listY)
    local rowHeight = metrics.tallRow
    local listHeight = math.floor(listAvailable / rowHeight) * rowHeight
    if listHeight < rowHeight then listHeight = listAvailable end

    local refreshX = innerX
    local qtyLabelX = refreshX + refreshWidth + metrics.gap
    local qtyX = qtyLabelX + qtyLabelWidth
    local sellQtyX = qtyX + qtyWidth + metrics.gap
    local sellOneX = sellQtyX + sellQtyWidth + metrics.gap
    local sellOwnedX = compact and (innerX + sellAllWidth + metrics.gap) or (innerX + innerWidth - sellOwnedWidth)
    local sellAllX = compact and innerX or (sellOwnedX - metrics.gap - sellAllWidth)

    return {
        metrics = metrics,
        topY = topY,
        headerHeight = headerHeight,
        panelY = panelY,
        panelHeight = math.max(1, self.height - panelY - metrics.gap),
        outerX = outerX,
        outerWidth = outerWidth,
        innerX = innerX,
        innerWidth = innerWidth,
        sectionY = sectionY,
        sectionHeight = sectionHeight,
        filterLabelY = filterLabelY,
        filterY = filterY,
        filterWidth = filterWidth,
        categoryX = categoryX,
        categoryY = categoryY,
        categoryWidth = categoryWidth,
        sortX = sortX,
        sortY = sortY,
        sortWidth = math.min(sortWidth, innerWidth),
        ownedX = ownedX,
        ownedY = ownedY,
        ownedWidth = math.min(ownedWidth, innerWidth),
        combatX = combatX,
        combatY = combatY,
        combatWidth = math.min(combatWidth, math.max(S(100), innerX + innerWidth - combatX)),
        summaryY = summaryY,
        tableHeaderY = tableHeaderY,
        listY = listY,
        listHeight = listHeight,
        rowHeight = rowHeight,
        footerY = footerY,
        footerHeight = footerHeight,
        firstButtonY = firstButtonY,
        secondButtonY = secondButtonY,
        statusY = statusY,
        hintY = hintY,
        refreshX = refreshX,
        refreshWidth = refreshWidth,
        qtyLabelX = qtyLabelX,
        qtyLabelWidth = qtyLabelWidth,
        qtyX = qtyX,
        qtyWidth = qtyWidth,
        sellQtyX = sellQtyX,
        sellQtyWidth = sellQtyWidth,
        sellOneX = sellOneX,
        sellOneWidth = sellOneWidth,
        sellAllX = sellAllX,
        sellAllWidth = sellAllWidth,
        sellOwnedX = sellOwnedX,
        sellOwnedWidth = sellOwnedWidth,
        compact = compact,
    }
end

function HZEconomyATMUI:applyResponsiveLayout()
    local layout = calculateATMLayout(self)
    local metrics = layout.metrics
    self.atmLayout = layout
    self.compactLayout = layout.compact

    HZEconomyUILayout.apply(self.sellablesHeader, layout.innerX, layout.sectionY, layout.innerWidth, metrics.medium)
    HZEconomyUILayout.apply(self.sellFilterLabel, layout.innerX, layout.filterLabelY, layout.filterWidth, metrics.small)
    HZEconomyUILayout.apply(self.sellFilterEntry, layout.innerX, layout.filterY, layout.filterWidth, metrics.field)
    HZEconomyUILayout.apply(self.sellCategoryCombo, layout.categoryX, layout.categoryY, layout.categoryWidth, metrics.field)
    HZEconomyUILayout.apply(self.sellSortBtn, layout.sortX, layout.sortY, layout.sortWidth, metrics.button)
    HZEconomyUILayout.apply(self.ownedOnlyTick, layout.ownedX, layout.ownedY, layout.ownedWidth, metrics.field)
    HZEconomyUILayout.apply(self.combatSalesTick, layout.combatX, layout.combatY, layout.combatWidth, metrics.field)
    self.combatSalesTick:setVisible(self.readOnly ~= true)
    HZEconomyUILayout.apply(self.sellSummaryLabel, layout.innerX, layout.summaryY, layout.innerWidth, metrics.small)
    HZEconomyUILayout.apply(self.sellList, layout.innerX, layout.listY, layout.innerWidth, layout.listHeight)
    if self.sellList.reflow then self.sellList:reflow() end

    HZEconomyUILayout.apply(self.refreshBtn, layout.refreshX, layout.firstButtonY, layout.refreshWidth, metrics.button)
    HZEconomyUILayout.apply(self.sellQtyLabel, layout.qtyLabelX, layout.firstButtonY + math.floor((metrics.button - metrics.small) / 2), layout.qtyLabelWidth, metrics.small)
    HZEconomyUILayout.apply(self.sellQtyEntry, layout.qtyX, layout.firstButtonY, layout.qtyWidth, metrics.button)
    HZEconomyUILayout.apply(self.sellQtyBtn, layout.sellQtyX, layout.firstButtonY, layout.sellQtyWidth, metrics.button)
    HZEconomyUILayout.apply(self.sellOneBtn, layout.sellOneX, layout.firstButtonY, layout.sellOneWidth, metrics.button)
    HZEconomyUILayout.apply(self.sellAllBtn, layout.sellAllX, layout.secondButtonY, layout.sellAllWidth, metrics.button)
    HZEconomyUILayout.apply(self.sellAllSellablesBtn, layout.sellOwnedX, layout.secondButtonY, layout.sellOwnedWidth, metrics.button)
    HZEconomyUILayout.apply(self.statusLabel, layout.innerX, layout.statusY, math.floor(layout.innerWidth * 0.52), metrics.small)
    HZEconomyUILayout.apply(self.selectionHintLabel,
        layout.compact and layout.innerX or (layout.innerX + math.floor(layout.innerWidth * 0.55)),
        layout.hintY,
        layout.compact and layout.innerWidth or math.floor(layout.innerWidth * 0.45),
        metrics.small)
end

function HZEconomyATMUI:createChildren()
    installKeyboardNavigation(self)
    ISCollapsableWindow.createChildren(self)

    local metrics, S = HZEconomyUILayout.metrics(), HZEconomyUILayout.scale
    local titleBottom = self:titleBarHeight()
    local bannerY = titleBottom + metrics.gap
    local sellPanelY = bannerY + S(110)
    local compact = self.width / metrics.scale < 980
    self.compactLayout = compact
    local footerRows = compact and 2 or 1
    local footerHeight = footerRows * metrics.button + (footerRows - 1) * metrics.gap + metrics.small + metrics.gap * 2
    local buttonY = self.height - metrics.padding - footerHeight
    local y = sellPanelY + metrics.padding
    local line = metrics.small

    local statusY = buttonY + footerRows * metrics.button + footerRows * metrics.gap
    self.statusLabel = ISLabel:new(metrics.padding, statusY, line, "Ready.", PALETTE.warn.r, PALETTE.warn.g, PALETTE.warn.b, PALETTE.warn.a, UIFont.Small, true)
    self:addChild(self.statusLabel)

    self.sellablesHeader = ISLabel:new(20, y - 4, line, "", 0.95, 0.75, 0.88, 1, UIFont.Medium, true)
    self:addChild(self.sellablesHeader)
    y = y + metrics.medium + metrics.gap

    self.sellFilterLabel = ISLabel:new(20, y - 10, line, "Search inventory", PALETTE.textSoft.r, PALETTE.textSoft.g, PALETTE.textSoft.b, PALETTE.textSoft.a, UIFont.Small, true)
    self:addChild(self.sellFilterLabel)

    local sortWidth = S(compact and 112 or 124)
    local filterWidth = math.max(S(180), math.min(S(304), self.width - metrics.padding * 3 - sortWidth))
    local filterY = y + metrics.gap
    self.sellFilterEntry = ISTextEntryBox:new("", metrics.padding, filterY, filterWidth, metrics.field)
    self.sellFilterEntry:initialise()
    self.sellFilterEntry:instantiate()
    self.sellFilterEntry:setText("")
    self:addChild(self.sellFilterEntry)
    applyFieldStyle(self.sellFilterEntry)

    self.sellCategoryCombo = ISComboBox:new(0, 0, S(160), metrics.field, self,
        HZEconomyATMUI.onCategoryChanged)
    self.sellCategoryCombo:initialise()
    self.sellCategoryCombo:instantiate()
    self.sellCategoryCombo.categoryIds = {}
    local sellCategories = ShopShared.getMarketCategoryDefinitions(true)
    for index = 1, #sellCategories do
        self.sellCategoryCombo:addOption(sellCategories[index].label)
        self.sellCategoryCombo.categoryIds[index] = sellCategories[index].id
    end
    self.sellCategoryCombo.selected = 1
    Theme.applyComboStyle(self.sellCategoryCombo)
    self:addChild(self.sellCategoryCombo)

    self.sellSortMode = "NAME"
    self.sellSortBtn = ISButton:new(self.sellFilterEntry:getRight() + metrics.gap, filterY, sortWidth, metrics.button, "Sort: Name", self, HZEconomyATMUI.onClick)
    self.sellSortBtn.internal = "SELL_SORT"
    self.sellSortBtn:initialise()
    self.sellSortBtn:instantiate()
    self:addChild(self.sellSortBtn)
    applyButtonStyle(self.sellSortBtn, "secondary")
    Theme.applyButtonIcon(self.sellSortBtn, "sort", 14)

    local ownedOnlyX = self.sellSortBtn:getRight() + metrics.gap
    self.ownedOnlyTick = ISTickBox:new(ownedOnlyX, filterY, math.max(S(112), self.width - ownedOnlyX - metrics.padding), metrics.field, "", self, HZEconomyATMUI.onOwnedOnlyChanged)
    self.ownedOnlyTick:initialise()
    self.ownedOnlyTick:instantiate()
    self.ownedOnlyTick:addOption("Owned only")
    self.ownedOnlyTick:setSelected(1, true)
    self.ownedOnlyTick.choicesColor = copyColor(PALETTE.textMuted)
    self:addChild(self.ownedOnlyTick)

    self.combatSalesTick = ISTickBox:new(self.ownedOnlyTick:getRight() + metrics.gap, filterY,
        S(154), metrics.field, "", self, HZEconomyATMUI.onCombatSalesChanged)
    self.combatSalesTick:initialise()
    self.combatSalesTick:instantiate()
    self.combatSalesTick:addOption("Combat sales")
    self.combatSalesTick:setSelected(1, false)
    self.combatSalesTick.choicesColor = copyColor(PALETTE.warn)
    self:addChild(self.combatSalesTick)

    self.sellSummaryLabel = ISLabel:new(metrics.padding, filterY + math.max(metrics.field, metrics.button) + metrics.gap, line, "Scanning inventory...", PALETTE.textSoft.r, PALETTE.textSoft.g, PALETTE.textSoft.b, PALETTE.textSoft.a, UIFont.Small, true)
    self:addChild(self.sellSummaryLabel)
    y = self.sellSummaryLabel:getBottom() + metrics.gap

    local rowHeight = metrics.tallRow
    local sellListHeight = buttonY - y - metrics.gap
    local sellListRemainder = sellListHeight % rowHeight
    if sellListRemainder > 0 and (rowHeight - sellListRemainder) <= metrics.button then
        sellListHeight = sellListHeight + (rowHeight - sellListRemainder)
    end
    self.sellList = HZCatalogGrid:new(metrics.padding, y, self.width - metrics.padding * 2, sellListHeight, {
        target = self,
        minimumCardWidth = 250,
        maximumColumns = 3,
        cardHeight = 70,
        showCategoryHeaders = true,
        getKey = function(row) return row and row.itemType end,
        getCategory = function(row)
            return ShopShared.getMarketCategory(row and row.itemType, row and row.itemName)
        end,
        getName = function(row) return row and row.itemName end,
        getTexture = function(row) return row and row.texture end,
        getPriceText = function(row)
            return "$" .. formatNumber(row and row.unitValue or 0) .. " each"
        end,
        getQuantity = function(row) return row and row.quantity end,
        getDetail = function(row)
            local quantity = math.max(0, math.floor(tonumber(row and row.quantity) or 0))
            if quantity > 0 then
                return "Owned " .. formatNumber(quantity) .. "  |  Total $" .. formatNumber(row.rawTotalValue or 0)
            end
            return "Not currently owned"
        end,
        getTooltip = function(row)
            if not row then return nil end
            local name=ShopShared.resolveItemDisplayName(row)
            local text=name.."\nATM pays $"..formatNumber(row.unitValue or 0).." each"
                .."\nOwned: "..formatNumber(row.quantity or 0)
            if row.protectedCombat then
                text=text..(self.combatSalesEnabled and "\nCombat sales enabled for this session." or "\nEnable Combat sales to sell this item.")
            end
            return text
        end,
        getBadge = function(row)
            if row and row.protectedCombat == true then return self.combatSalesEnabled and "Combat" or "Locked" end
            return ""
        end,
        onSelect = function(window) window:updateActionState() end,
    })
    self.sellList:initialise()
    self.sellList:instantiate()
    self.sellList.parentWindow = self
    self:addChild(self.sellList)

    self.refreshBtn = ISButton:new(metrics.padding, buttonY, S(120), metrics.button, "Refresh", self, HZEconomyATMUI.onClick)
    self.refreshBtn.internal = "REFRESH"
    self.refreshBtn:initialise()
    self.refreshBtn:instantiate()
    self:addChild(self.refreshBtn)
    applyButtonStyle(self.refreshBtn, "secondary")
    Theme.applyButtonIcon(self.refreshBtn, "refresh", 14)

    self.sellQtyLabel = ISLabel:new(self.refreshBtn:getRight() + metrics.gap, buttonY + math.floor((metrics.button - metrics.small) / 2), line, "Qty", PALETTE.textMuted.r, PALETTE.textMuted.g, PALETTE.textMuted.b, PALETTE.textMuted.a, UIFont.Small, true)
    self:addChild(self.sellQtyLabel)

    self.sellQtyEntry = HZEconomyQuantityStepper:new(self.sellQtyLabel:getRight() + metrics.gap, buttonY, S(72), metrics.button, 1, 1)
    self.sellQtyEntry:initialise()
    self.sellQtyEntry:instantiate()
    self:addChild(self.sellQtyEntry)

    self.sellQtyBtn = ISButton:new(self.sellQtyEntry:getRight() + metrics.gap, buttonY, S(98), metrics.button, "Sell Amount", self, HZEconomyATMUI.onClick)
    self.sellQtyBtn.internal = "SELL_QTY"
    self.sellQtyBtn:initialise()
    self.sellQtyBtn:instantiate()
    self:addChild(self.sellQtyBtn)
    applyButtonStyle(self.sellQtyBtn, "primary")
    Theme.applyButtonIcon(self.sellQtyBtn, "sell", 14)

    self.sellOneBtn = ISButton:new(self.sellQtyBtn:getRight() + metrics.gap, buttonY, S(106), metrics.button, "Sell One", self, HZEconomyATMUI.onClick)
    self.sellOneBtn.internal = "SELL_ONE"
    self.sellOneBtn:initialise()
    self.sellOneBtn:instantiate()
    self:addChild(self.sellOneBtn)
    applyButtonStyle(self.sellOneBtn, "secondary")
    Theme.applyButtonIcon(self.sellOneBtn, "sell", 14)

    local secondRowY = compact and (buttonY + metrics.button + metrics.gap) or buttonY
    local sellAllX = compact and metrics.padding or (self.sellOneBtn:getRight() + metrics.gap)
    self.sellAllBtn = ISButton:new(sellAllX, secondRowY, S(compact and 140 or 136), metrics.button, "Sell All Selected", self, HZEconomyATMUI.onClick)
    self.sellAllBtn.internal = "SELL_ALL"
    self.sellAllBtn:initialise()
    self.sellAllBtn:instantiate()
    self:addChild(self.sellAllBtn)
    applyButtonStyle(self.sellAllBtn, "success")
    Theme.applyButtonIcon(self.sellAllBtn, "sell", 14)

    local sellEverythingX = self.sellAllBtn:getRight() + metrics.gap
    self.sellAllSellablesBtn = ISButton:new(sellEverythingX, secondRowY, S(compact and 200 or 184), metrics.button, "Sell All Owned", self, HZEconomyATMUI.onClick)
    self.sellAllSellablesBtn.internal = "SELL_ALL_SELLABLES"
    self.sellAllSellablesBtn:initialise()
    self.sellAllSellablesBtn:instantiate()
    self:addChild(self.sellAllSellablesBtn)
    applyButtonStyle(self.sellAllSellablesBtn, "danger")
    Theme.applyButtonIcon(self.sellAllSellablesBtn, "warning", 14)

    local hintX = self.sellAllSellablesBtn:getRight() + metrics.gap
    local hintY = secondRowY + math.floor((metrics.button - metrics.small) / 2)
    self.selectionHintLabel = ISLabel:new(hintX, hintY, line, "Select owned item.", PALETTE.textSoft.r, PALETTE.textSoft.g, PALETTE.textSoft.b, PALETTE.textSoft.a, UIFont.Small, true)
    self:addChild(self.selectionHintLabel)

    if self.sellAllSellablesBtn and self.sellFilterEntry then self.sellAllSellablesBtn.next = self.sellFilterEntry end
    if self.sellFilterEntry and self.sellCategoryCombo then self.sellFilterEntry.next = self.sellCategoryCombo end
    if self.sellCategoryCombo and self.sellSortBtn then self.sellCategoryCombo.next = self.sellSortBtn end
    if self.sellSortBtn and self.ownedOnlyTick then self.sellSortBtn.next = self.ownedOnlyTick end
    if self.ownedOnlyTick and self.combatSalesTick then self.ownedOnlyTick.next = self.combatSalesTick end
    if self.combatSalesTick and self.sellList then self.combatSalesTick.next = self.sellList end
    if self.sellList and self.refreshBtn then self.sellList.next = self.refreshBtn end
    if self.refreshBtn and self.sellQtyEntry then self.refreshBtn.next = self.sellQtyEntry end
    if self.sellQtyEntry and self.sellQtyBtn then self.sellQtyEntry.next = self.sellQtyBtn end
    if self.sellQtyBtn and self.sellOneBtn then self.sellQtyBtn.next = self.sellOneBtn end
    if self.sellOneBtn and self.sellAllBtn then self.sellOneBtn.next = self.sellAllBtn end
    if self.sellAllBtn and self.sellAllSellablesBtn then self.sellAllBtn.next = self.sellAllSellablesBtn end

    setWidgetTooltip(self.sellFilterEntry, "Filter sellable items by name.")
    setWidgetTooltip(self.sellCategoryCombo, "Show sellables from one category or the full accepted catalog.")
    setWidgetTooltip(self.sellSortBtn, "Sort sellable items by name, quantity, or value.")
    setWidgetTooltip(self.ownedOnlyTick, "Show only sellable items currently found in your inventory.")
    setWidgetTooltip(self.combatSalesTick, "Unlock firearm, ammunition, weapon magazine, and attachment sales for this ATM session.")
    setWidgetTooltip(self.refreshBtn, "Refresh your wallet and inventory info.")
    setWidgetTooltip(self.sellQtyEntry, "Enter quantity to sell.")
    setWidgetTooltip(self.sellQtyBtn, "Sell the specified quantity of the selected item.")
    setWidgetTooltip(self.sellOneBtn, "Sell one of the selected item.")
    setWidgetTooltip(self.sellAllBtn, "Sell all of the selected item.")
    setWidgetTooltip(self.sellAllSellablesBtn, "Sell all ordinary sellable items. Combat gear is always excluded.")

    self:applyResponsiveLayout()
    self:refreshFromSnapshot(HZEconomyUIState.snapshot)
    self:updateActionState()
end

function HZEconomyATMUI:drawSellItem(y, item, alt)
    local metrics, S = HZEconomyUILayout.metrics(), HZEconomyUILayout.scale
    local densityScale = HZEconomyUILayout.getDensityScale()
    local function D(value)
        return math.max(1, math.floor((tonumber(value) or 0) * densityScale + 0.5))
    end
    local row = item and item.item or nil
    local qty = tonumber(row and row.quantity) or 0
    local tex = row and row.texture or nil
    local hasItem = qty and qty > 0
    local protectedCombat = row and row.protectedCombat == true
    local combatUnlocked = self.parentWindow and self.parentWindow.combatSalesEnabled == true
    local combatLocked = protectedCombat and not combatUnlocked
    local rowWidth = self:getWidth()
    local selected = item and type(item) == "table" and self.selected == item.index
    local hovered = self.mouseY and self.mouseY >= y and self.mouseY < y + self.itemheight
    Theme.drawListRow(self, 0, y, rowWidth, self.itemheight, item and item.index and item.index % 2 == 0, selected, hovered)
    local iconSize = S(30)
    Theme.drawIconFrame(self, metrics.gap, y + math.floor((self.itemheight - iconSize) / 2), 30, tex)
    local name = row and row.itemName or (item and item.text) or "Unknown"
    local nameColor = combatLocked and PALETTE.warn or (hasItem and PALETTE.text or PALETTE.textSoft)
    local nameWidth = math.max(D(80), rowWidth - D(310))
    local textY = y + math.floor((self.itemheight - metrics.small) / 2)
    self:drawText(fitTextToWidth(UIFont.NewSmall, name, nameWidth), metrics.gap * 2 + iconSize, textY, nameColor.r, nameColor.g, nameColor.b, nameColor.a, UIFont.NewSmall)
    if protectedCombat then
        Theme.drawInlineIcon(self, combatLocked and "lock" or "check", rowWidth - D(258),
            textY - S(1), 14, combatLocked and PALETTE.warn or PALETTE.success)
    end
    self:drawTextRight(formatNumber(row and row.quantity or 0), rowWidth - D(214), textY, PALETTE.text.r, PALETTE.text.g, PALETTE.text.b, hasItem and 1 or 0.70, UIFont.NewSmall)
    self:drawTextRight("$" .. formatNumber(row and row.unitValue or 0), rowWidth - D(116), textY, PALETTE.text.r, PALETTE.text.g, PALETTE.text.b, 0.95, UIFont.NewSmall)
    Theme.drawValueChip(self, rowWidth - metrics.gap, textY - S(3), "$" .. formatNumber(row and row.totalValue or 0), hasItem and "success" or "secondary")
    if hovered then
        if row and type(row) == "table" then
            local tip = string.format("%s\nQty: %s\nEach: %s\nTotal: %s", row.itemName or "", formatNumber(row.quantity or 0), formatNumber(row.unitValue or 0), formatNumber(row.totalValue or 0))
            if row.itemType then tip = tip .. "\nType: " .. row.itemType end
            if protectedCombat then
                tip = tip .. (combatLocked
                    and "\nCombat gear sale locked. Enable Combat sales to sell this item."
                    or "\nCombat gear sale enabled. Confirmation is required.")
            end
            drawListTooltip(self, tip)
        end
    end
    return y + self.itemheight
end

function HZEconomyATMUI:close()
    if self.combatSafetyModal and type(self.combatSafetyModal.destroy) == "function" then
        pcall(self.combatSafetyModal.destroy, self.combatSafetyModal)
        self.combatSafetyModal = nil
    end
    ISCollapsableWindow.close(self)
    HZEconomyATMUI.instance = nil
end

function HZEconomyATMUI:prerender()
    ISCollapsableWindow.prerender(self)
    local layout = self.atmLayout or calculateATMLayout(self)
    local metrics, S = layout.metrics, HZEconomyUILayout.scale
    local densityScale = HZEconomyUILayout.getDensityScale()
    local function D(value)
        return math.max(1, math.floor((tonumber(value) or 0) * densityScale + 0.5))
    end
    local snapshot = HZEconomyUIState.snapshot or {}
    local wallet = getWalletDisplayData(snapshot)
    local walletKnown = snapshot.wallet and ((snapshot.wallet.account and snapshot.wallet.account.totalValue ~= nil) or snapshot.wallet.totalValue ~= nil)

    Theme.drawWindowFrame(self, 8, 30, self.width - 16, self.height - 38)
    Theme.drawCommandHeader(self, layout.outerX, layout.topY, layout.outerWidth, layout.headerHeight, "ATM TERMINAL", "ACCOUNT AND INVENTORY LIQUIDATION", "AVAILABLE BALANCE", walletKnown and ("$" .. formatNumber(wallet.totalValue)) or "Loading...", self.readOnly and "BROWSE ONLY" or (walletKnown and "READY" or "SYNCING"), walletKnown and "success" or "warn")
    Theme.drawRaisedPanel(self, layout.outerX, layout.panelY, layout.outerWidth, layout.panelHeight)
    Theme.drawSectionHeader(self, layout.innerX, layout.sectionY, layout.innerWidth, "INVENTORY LIQUIDATION", "")
    Theme.drawActionBar(self, layout.outerX, layout.footerY, layout.outerWidth, layout.footerHeight, "", "warn")

    if self.ownedOnly == true then
        drawEmptyListState(self, self.sellList, "No owned sellable items", "Disable Owned only to browse the accepted catalog.")
    else
        drawEmptyListState(self, self.sellList, "No sellable items found", "Adjust the filter or refresh inventory state.")
    end
end

function HZEconomyATMUI:getSelectedSellItem()
    if not self.sellList then return nil end
    local selected = self.sellList.getSelectedData and self.sellList:getSelectedData() or nil
    return selected and { item = selected } or nil
end

function HZEconomyATMUI:getAmountFromBox(box, fallback)
    local amount = math.floor(toNumber(box:getInternalText(), fallback) or fallback)
    if amount < 1 then
        amount = fallback
    end
    return amount
end

local function showAtmConfirmation(target, message, callback, requestData)
    if not ISModalDialogClass then
        return false
    end
    local width = HZEconomyUILayout.scale(470)
    local height = HZEconomyUILayout.scale(190)
    local core = getCore()
    local x = math.floor((core:getScreenWidth() - width) / 2)
    local y = math.floor((core:getScreenHeight() - height) / 2)
    local modal = ISModalDialogClass:new(x, y, width, height, message, true,
        target, callback, nil, requestData)
    modal:initialise()
    modal:addToUIManager()
    modal:setAlwaysOnTop(true)
    target.combatSafetyModal = modal
    return modal
end

function HZEconomyATMUI:onCombatSalesChanged(_, selected)
    if selected ~= true then
        self.combatSalesEnabled = false
        self.combatSalesTick.choicesColor = copyColor(PALETTE.warn)
        self:updateActionState()
        return
    end

    self.combatSalesTick:setSelected(1, false)
    if self.readOnly == true then
        return
    end
    if self.combatSafetyModal then
        setStatus(self.statusLabel, "Finish the current combat-sale confirmation first.")
        return
    end

    local message = "Enable combat gear sales for this ATM session?\n\n"
        .. "Firearms, ammunition, weapon magazines, and attachments will become sellable.\n"
        .. "Favorited, equipped, attached, and loaded items remain protected."
    if not showAtmConfirmation(self, message, HZEconomyATMUI.onCombatSalesUnlockConfirmed, nil) then
        setStatus(self.statusLabel, "Combat sales could not be unlocked.")
    end
end

function HZEconomyATMUI:onCombatSalesUnlockConfirmed(button)
    self.combatSafetyModal = nil
    if HZEconomyATMUI.instance ~= self then
        return
    end
    if not button or button.internal ~= "YES" then
        self.combatSalesEnabled = false
        self.combatSalesTick:setSelected(1, false)
        self.combatSalesTick.choicesColor = copyColor(PALETTE.warn)
        self:updateActionState()
        return
    end

    self.combatSalesEnabled = true
    self.combatSalesTick:setSelected(1, true)
    self.combatSalesTick.choicesColor = copyColor(PALETTE.success)
    setStatus(self.statusLabel, "Combat gear sales enabled for this ATM session.")
    self:updateActionState()
end

function HZEconomyATMUI:onCombatSaleConfirmed(button, requestData)
    self.combatSafetyModal = nil
    if HZEconomyATMUI.instance ~= self then
        return
    end
    if not button or button.internal ~= "YES" or type(requestData) ~= "table" then
        return
    end
    if self.combatSalesEnabled ~= true then
        setStatus(self.statusLabel, "Enable combat sales before selling this item.")
        return
    end

    sendCommand("sellItem", {
        itemType = tostring(requestData.itemType or ""),
        quantity = math.max(1, math.floor(tonumber(requestData.quantity) or 1)),
        availableCount = math.max(0, math.floor(tonumber(requestData.availableCount) or 0)),
        combatSaleConfirmed = true,
    })
end

local function compareATMSellRows(a, b, sortMode)
    local aName = string.lower(tostring(a and a.itemName or a and a.itemType or ""))
    local bName = string.lower(tostring(b and b.itemName or b and b.itemType or ""))
    local aType = tostring(a and a.itemType or "")
    local bType = tostring(b and b.itemType or "")
    local aQuantity = math.max(0, tonumber(a and a.quantity) or 0)
    local bQuantity = math.max(0, tonumber(b and b.quantity) or 0)
    local aUnitValue = math.max(0, tonumber(a and a.unitValue) or 0)
    local bUnitValue = math.max(0, tonumber(b and b.unitValue) or 0)
    local aTotalValue = math.max(0, tonumber(a and a.totalValue) or 0)
    local bTotalValue = math.max(0, tonumber(b and b.totalValue) or 0)

    if sortMode == "QTY" then
        if aQuantity ~= bQuantity then
            return aQuantity > bQuantity
        end
        if aTotalValue ~= bTotalValue then
            return aTotalValue > bTotalValue
        end
        if aUnitValue ~= bUnitValue then
            return aUnitValue > bUnitValue
        end
    elseif sortMode == "VALUE" then
        if aTotalValue ~= bTotalValue then
            return aTotalValue > bTotalValue
        end
        if aUnitValue ~= bUnitValue then
            return aUnitValue > bUnitValue
        end
        if aQuantity ~= bQuantity then
            return aQuantity > bQuantity
        end
    end

    if aName ~= bName then
        return aName < bName
    end
    return aType < bType
end

function HZEconomyATMUI:rebuildSellList(rescanInventory)
    local selected = self:getSelectedSellItem()
    local selectedItemType = selected and selected.item and selected.item.itemType or nil
    local snapshot = ensureLocalSnapshot()
    local player = self.player
    local inv = player and player:getInventory() or nil
    local sandbox = HZ.getSandbox and HZ.getSandbox() or snapshot.sandbox or {}
    local sellValuePercent = tonumber(sandbox.sellValuePercent) or 25
    local sellableTypes = {}
    if HZ and HZ.Sellables and type(HZ.Sellables) == "table" then
        for fullType, _ in pairs(HZ.Sellables) do
            table.insert(sellableTypes, fullType)
        end
    else
        print("[HZEconomyATMUI][ERROR] HZ.Sellables is not a table")
    end
    local filterText = self.sellFilterEntry and self.sellFilterEntry:getInternalText() or ""
    local sortMode = tostring(self.sellSortMode or "NAME")
    local rows = {}
    local ownedMatches = 0
    local totalVisibleRawValue = 0
    local inventorySummaries = self.inventorySummaries
    if type(inventorySummaries) ~= "table" or rescanInventory == true then
        inventorySummaries = buildSellableInventorySummaries(player, inv, sandbox)
        self.inventorySummaries = inventorySummaries
    end
    for i = 1, #sellableTypes do
        local fullType = sellableTypes[i]
        local sellData = HZ.Sellables and HZ.Sellables[fullType] or nil
        if sellData and type(sellData) == "table" then
            -- Client-authoritative count: favorites and worn items are excluded.
            -- Do NOT fall back to the server count here; the server is unaware of
            -- favorited/worn protection and would re-include those items.
            local summary = inventorySummaries[fullType]
                or { count = 0, rawValue = 0, itemValues = {}, itemConditions = {} }
            local qty = math.max(0, math.floor(tonumber(summary.count) or 0))
            local catalogRawValue = HZ.getAtmSellRawValue and HZ.getAtmSellRawValue(sellData, nil, sandbox)
                or ((tonumber(sellData.baseValue) or 0) * (sellValuePercent / 100))
            local averageRawValue = qty > 0 and (summary.rawValue / qty) or catalogRawValue
            local unit = math.max(0, math.floor(averageRawValue))
            local total = qty > 0 and math.max(0, math.floor(summary.rawValue)) or 0
            local itemName = HZ.getItemDisplayName and HZ.getItemDisplayName(fullType) or tostring(fullType)
            if (containsText(itemName, filterText) or containsText(fullType, filterText))
                and (self.ownedOnly ~= true or qty > 0) then
                if qty > 0 then
                    ownedMatches = ownedMatches + 1
                    totalVisibleRawValue = totalVisibleRawValue + summary.rawValue
                end
                table.insert(rows, {
                    itemType = fullType,
                    itemName = itemName,
                    texture = getItemTexture(fullType),
                    quantity = qty,
                    unitValue = unit,
                    totalValue = total,
                    rawTotalValue = summary.rawValue,
                    itemValues = summary.itemValues,
                    itemConditions = summary.itemConditions,
                    protectedCombat = HZ.isProtectedCombatSellData
                        and HZ.isProtectedCombatSellData(sellData) or false,
                    combatCategory = tostring(sellData.sellCategory or sellData.buybackCategory or ""),
                })
            end
        else
            print("[HZEconomyATMUI][ERROR] sellData not table for", fullType)
        end
    end

    table.sort(rows, function(a, b)
        return compareATMSellRows(a, b, sortMode)
    end)

    self.sellList:setCatalogRows(rows, ShopShared.getMarketCategoryDefinitions(false), selectedItemType)

    if self.sellSummaryLabel then
        self.sellSummaryLabel:setName(string.format("Shown %s | Owned %s | Value $%s | Sort %s", formatNumber(#rows), formatNumber(ownedMatches), formatNumber(math.floor(totalVisibleRawValue)), string.lower(sortMode)))
    end

    self:updateActionState()
end

function HZEconomyATMUI:refreshWallet(snapshot)
    local walletData = getWalletDisplayData(snapshot)
    if self.walletLabel then
        self.walletLabel:setName(string.format(
            "Wallet  %s %s | Total %s",
            walletData.moneyName,
            formatNumber(walletData.moneyCount),
            formatNumber(walletData.totalValue)
        ))
    end
end

function HZEconomyATMUI:refreshFromSnapshot(snapshot)
    if not snapshot or type(snapshot) ~= "table" then
        return
    end

    local function safeGet(tbl, key, default, expectedType)
        local v = tbl and tbl[key] or nil
        if v == nil then
            return default
        end
        if expectedType and type(v) ~= expectedType then
            return default
        end
        return v or default
    end
    self:refreshWallet(snapshot)
    setStatus(self.statusLabel, safeGet(snapshot, "message", "", "string"))
    self:rebuildSellList(true)
    self:updateActionState()
end

function HZEconomyATMUI:updateActionState()
    local selected = self:getSelectedSellItem()
    local quantityAvailable = math.max(0, math.floor(tonumber(selected and selected.item and selected.item.quantity) or 0))
    local requestedQuantity = math.max(1, math.floor(toNumber(self.sellQtyEntry and self.sellQtyEntry:getInternalText() or "1", 1) or 1))
    local selectedItem = selected and selected.item or nil
    local selectedCombat = selectedItem and selectedItem.protectedCombat == true
    local combatAllowed = not selectedCombat or self.combatSalesEnabled == true
    local itemValues = selectedItem and selectedItem.itemValues or {}
    local function payoutForQuantity(quantity)
        local rawValue = 0
        local limit = math.min(math.max(0, quantity), #itemValues)
        for i = 1, limit do
            rawValue = rawValue + (tonumber(itemValues[i]) or 0)
        end
        return math.max(0, math.floor(rawValue))
    end
    local requestedPayout = payoutForQuantity(requestedQuantity)
    local onePayout = payoutForQuantity(1)
    local allSelectedPayout = math.max(0, math.floor(tonumber(selectedItem and selectedItem.rawTotalValue) or 0))
    local hasAnySellables = false
    local allOwnedRawValue = 0

    if self.sellList and self.sellList.sourceRows then
        for i = 1, #self.sellList.sourceRows do
            local row = self.sellList.sourceRows[i]
            if row and row.protectedCombat ~= true
                and (tonumber(row.quantity) or 0) > 0 then
                allOwnedRawValue = allOwnedRawValue + (tonumber(row.rawTotalValue) or 0)
            end
        end
    end

    hasAnySellables = math.floor(allOwnedRawValue) > 0

    local canTransact = self.readOnly ~= true
    safeSetEnable(self.sellQtyBtn, canTransact and combatAllowed and quantityAvailable > 0 and requestedQuantity > 0 and requestedPayout > 0)
    safeSetEnable(self.sellOneBtn, canTransact and combatAllowed and quantityAvailable > 0 and onePayout > 0)
    safeSetEnable(self.sellAllBtn, canTransact and combatAllowed and quantityAvailable > 0 and allSelectedPayout > 0)
    safeSetEnable(self.sellAllSellablesBtn, canTransact and hasAnySellables)
    if self.sellQtyBtn then
        local sellTitle
        if selectedCombat and self.combatSalesEnabled ~= true then
            sellTitle = "Combat Locked"
        elseif quantityAvailable > 0 then
            sellTitle = string.format("Sell $%s", formatNumber(requestedPayout))
        else
            sellTitle = "Sell Amount"
        end
        if self.sellQtyBtn.title ~= sellTitle then
            self.sellQtyBtn:setTitle(sellTitle)
            self:applyResponsiveLayout()
        end
    end

    if self.selectionHintLabel then
        if selectedCombat and self.combatSalesEnabled ~= true then
            self.selectionHintLabel:setName("Combat gear locked.")
            self.selectionHintLabel:setColor(PALETTE.warn.r, PALETTE.warn.g, PALETTE.warn.b, PALETTE.warn.a)
        elseif quantityAvailable > 0 then
            self.selectionHintLabel:setName(string.format("Qty %s | Value $%s", formatNumber(quantityAvailable), formatNumber(selectedItem and selectedItem.totalValue or 0)))
            self.selectionHintLabel:setColor(PALETTE.textMuted.r, PALETTE.textMuted.g, PALETTE.textMuted.b, PALETTE.textMuted.a)
        else
            self.selectionHintLabel:setName("Select owned item.")
            self.selectionHintLabel:setColor(PALETTE.textSoft.r, PALETTE.textSoft.g, PALETTE.textSoft.b, PALETTE.textSoft.a)
        end
    end
end

function HZEconomyATMUI:onOwnedOnlyChanged(index, selected)
    self.ownedOnly = selected == true
    self:rebuildSellList(false)
end

function HZEconomyATMUI:onCategoryChanged()
    local combo = self.sellCategoryCombo
    local categoryId = combo and combo.categoryIds and combo.categoryIds[combo.selected or 1] or "all"
    if self.sellList then self.sellList:setCategoryFilter(categoryId) end
    self:updateActionState()
end

function HZEconomyATMUI:onClick(button)
    if not button or not button.internal then
        return
    end

    if button.internal == "REFRESH" then
        local snapshot = ensureLocalSnapshot()
        snapshot.message = ""
        self:rebuildSellList(true)
        self:updateActionState()
        if self.readOnly ~= true and HZWalletUI and HZWalletUI.requestState then
            HZWalletUI.requestState()
        end
        return
    end

    if button.internal == "SELL_SORT" then
        if self.sellSortMode == "NAME" then
            self.sellSortMode = "QTY"
            self.sellSortBtn:setTitle("Sort: Qty")
        elseif self.sellSortMode == "QTY" then
            self.sellSortMode = "VALUE"
            self.sellSortBtn:setTitle("Sort: Value")
        else
            self.sellSortMode = "NAME"
            self.sellSortBtn:setTitle("Sort: Name")
        end
        self:rebuildSellList(false)
        return
    end

    if self.readOnly == true then return end

    if button.internal == "SELL_ALL_SELLABLES" then
        sendCommand("sellAllSellables", {
            sellableCounts = buildLocalSellableCounts(self.player, self.player and self.player:getInventory() or nil)
        })
        return
    end

    local selected = self:getSelectedSellItem()
    if not selected or not selected.item or not selected.item.itemType then
        setStatus(self.statusLabel, "Select an item first.")
        return
    end

    local quantity = 1
    if button.internal == "SELL_QTY" then
        quantity = self:getAmountFromBox(self.sellQtyEntry, 1)
    elseif button.internal == "SELL_ONE" then
        quantity = 1
    elseif button.internal == "SELL_ALL" then
        quantity = math.max(1, math.floor(tonumber(selected.item.quantity) or 1))
    else
        return
    end

    if selected.item.protectedCombat == true then
        if self.combatSalesEnabled ~= true then
            setStatus(self.statusLabel, "Enable Combat sales before selling this item.")
            return
        end
        if self.combatSafetyModal then
            setStatus(self.statusLabel, "Finish the current combat-sale confirmation first.")
            return
        end
        local payout = 0
        local values = selected.item.itemValues or {}
        for index = 1, math.min(quantity, #values) do
            payout = payout + (tonumber(values[index]) or 0)
        end
        local conditionLine = ""
        if tostring(selected.item.combatCategory or "") == "weapons_firearms" then
            local minimumCondition = nil
            local maximumCondition = nil
            local conditions = selected.item.itemConditions or {}
            for index = 1, math.min(quantity, #conditions) do
                local condition = tonumber(conditions[index])
                if condition then
                    minimumCondition = minimumCondition and math.min(minimumCondition, condition) or condition
                    maximumCondition = maximumCondition and math.max(maximumCondition, condition) or condition
                end
            end
            if minimumCondition then
                conditionLine = minimumCondition == maximumCondition
                    and string.format("\nCondition: %d%%", minimumCondition)
                    or string.format("\nCondition range: %d%%-%d%%", minimumCondition, maximumCondition)
            end
        end
        local requestData = {
            itemType = selected.item.itemType,
            quantity = quantity,
            availableCount = math.max(0, math.floor(tonumber(selected.item.quantity) or 0)),
        }
        local message = string.format(
            "Sell %s x %s for $%s?%s\n\nThis combat gear sale cannot be reversed.",
            formatNumber(quantity), tostring(selected.item.itemName or selected.item.itemType),
            formatNumber(math.max(0, math.floor(payout))), conditionLine)
        if not showAtmConfirmation(self, message, HZEconomyATMUI.onCombatSaleConfirmed, requestData) then
            setStatus(self.statusLabel, "Combat sale confirmation could not be opened.")
        end
        return
    end

    sendCommand("sellItem", {
        itemType = selected.item.itemType,
        quantity = quantity,
        availableCount = math.max(0, math.floor(tonumber(selected.item.quantity) or 0))
    })
end

function HZEconomyATMUI:update()
    ISCollapsableWindow.update(self)
    if HZEconomyUILayout.updateResponsiveWindow(self) then
        self:applyResponsiveLayout()
    end

    local filterText = self.sellFilterEntry and self.sellFilterEntry:getInternalText() or ""
    if filterText ~= self.lastSellFilterText then
        self.lastSellFilterText = filterText
        self:rebuildSellList(false)
    end

    local selected = self.sellList and self.sellList.getSelectedKey and self.sellList:getSelectedKey() or ""
    local qtyText = self.sellQtyEntry and self.sellQtyEntry:getInternalText() or ""
    if selected ~= self.lastSelectedSellItem or qtyText ~= self.lastSellQtyText then
        self.lastSelectedSellItem = selected
        self.lastSellQtyText = qtyText
        self:updateActionState()
    end
end

function HZEconomyVendingUI:new(player, readOnly)
    local fitted = HZEconomyUILayout.fitWindowForRows(980, 660, 660, 520, 20, 42, 10, 6)

    local o = ISCollapsableWindow:new(fitted.x, fitted.y, fitted.width, fitted.height)
    setmetatable(o, self)
    self.__index = self

    o.player = player
    o.readOnly = readOnly == true
    applyWindowStyle(o, o.readOnly and "Server Economy | Vending Catalog" or "Server Economy | Vending Hub")
    o.resizable = true
    o.pin = true
    o.noBackground = false
    o.moveWithMouse = true
    o.compactLayout = fitted.compact
    HZEconomyUILayout.bindResponsiveWindow(o, fitted, true)

    return o
end

local function calculateVendingLayout(self)
    local metrics, S = HZEconomyUILayout.metrics(), HZEconomyUILayout.scale
    local outerX = metrics.padding
    local outerW = math.max(1, self.width - metrics.padding * 2)
    local innerX = outerX + metrics.gap
    local innerW = math.max(1, outerW - metrics.gap * 2)
    local topY = self:titleBarHeight() + metrics.gap
    local headerH = math.max(S(84), metrics.medium + metrics.small + metrics.gap * 3,
        metrics.small * 3 + metrics.gap * 3)
    local hasPreview = self.vehiclePreview ~= nil and self.previewVehicleScript ~= nil and self.previewVehicleScript ~= ""
    local previewMinimum = math.max(S(210), HZEconomyUILayout.textWidth(UIFont.Small,
        "Select a vehicle pink slip") + metrics.gap * 2)
    local commandMinimum = math.max(S(340),
        HZEconomyUILayout.textWidth(UIFont.Small, "AVAILABLE BALANCE") + S(150))
    local previewStacked = hasPreview and HZEconomyUILayout.requiresStack(outerW,
        commandMinimum, previewMinimum, metrics.gap)
    local previewW = hasPreview and math.min(math.max(previewMinimum, math.floor(outerW * 0.28)), S(320)) or 0
    local commandW = previewStacked and outerW or (outerW - previewW - metrics.gap)
    if not hasPreview then commandW = outerW end
    local previewX = previewStacked and outerX or (outerX + commandW + metrics.gap)
    local previewY = previewStacked and (topY + headerH + metrics.gap) or topY
    local previewH = previewStacked and math.max(S(64), metrics.small * 2 + metrics.gap * 3) or headerH
    local contentY = previewStacked and (previewY + previewH + metrics.gap) or (topY + headerH + metrics.gap)
    local sectionH = metrics.headerRow

    local footerH = metrics.button + metrics.small * 2 + metrics.gap * 4
    local footerY = self.height - metrics.padding - footerH
    local buttonY = footerY + metrics.gap
    local totalY = buttonY + metrics.button + metrics.gap
    local statusY = totalY + metrics.small + metrics.gap

    local categoryMinimum = math.max(S(170),
        HZEconomyUILayout.textWidth(UIFont.Small, "Clothing") + S(18) + metrics.gap * 3)
    local sortMinimum = HZEconomyUILayout.controlWidth("Sort: Name", S(112), S(14))
    local productMinimum = math.max(S(410), S(180) + sortMinimum + metrics.gap)
    local workspaceStacked = HZEconomyUILayout.requiresStack(innerW,
        categoryMinimum, productMinimum, metrics.gap)
    local compact = previewStacked or workspaceStacked
    local categoryW = workspaceStacked and innerW or math.max(categoryMinimum,
        math.min(S(250), math.floor(innerW * 0.27)))
    local productX = workspaceStacked and innerX or (innerX + categoryW + metrics.gap)
    local productW = workspaceStacked and innerW or (innerW - categoryW - metrics.gap)
    local categorySectionY = contentY + metrics.gap
    local categoryLabelY = categorySectionY + sectionH + metrics.gap
    local categoryListY = categoryLabelY
    local categoryListH
    local productSectionY
    if workspaceStacked then
        categoryListH = math.min(S(104), metrics.row * 2)
        productSectionY = categoryListY + categoryListH + metrics.gap
    else
        productSectionY = categorySectionY
    end

    local productLabelY = productSectionY + sectionH + metrics.gap
    local filterY = productLabelY + metrics.small + math.max(2, math.floor(metrics.gap / 2))
    local sortW = HZEconomyUILayout.controlWidth("Sort: Name", S(productW < S(430) and 112 or 128), S(14))
    local filterW = math.max(S(140), productW - sortW - metrics.gap)
    local summaryY = filterY + math.max(metrics.field, metrics.button) + metrics.gap
    local tableHeaderY = summaryY + metrics.small + metrics.gap
    local productListY = tableHeaderY
    local productListH = math.max(metrics.row, footerY - metrics.gap - productListY)
    if not workspaceStacked then
        categoryListH = math.max(metrics.row, footerY - metrics.gap - categoryListY)
    end

    local qtyW = math.max(S(96), metrics.field * 2)
    local buyLabel = self.buyBtn and self.buyBtn.title or "Buy Selected"
    local buyW = HZEconomyUILayout.controlWidth(buyLabel, S(132), S(14))
    local refreshW = HZEconomyUILayout.controlWidth("Refresh", S(100), S(14))
    local qtyX = innerX
    local buyX = qtyX + qtyW + metrics.gap
    local refreshX = buyX + buyW + metrics.gap

    return {
        metrics = metrics, outerX = outerX, outerW = outerW, innerX = innerX, innerW = innerW,
        topY = topY, headerH = headerH, commandW = commandW,
        previewX = previewX, previewY = previewY, previewW = compact and outerW or previewW, previewH = previewH,
        contentY = contentY, contentH = math.max(1, self.height - contentY - metrics.gap),
        sectionH = sectionH, compact = compact, previewStacked = previewStacked,
        workspaceStacked = workspaceStacked,
        categoryX = innerX, categoryW = categoryW, categorySectionY = categorySectionY,
        categoryLabelY = categoryLabelY, categoryListY = categoryListY, categoryListH = categoryListH,
        productX = productX, productW = productW, productSectionY = productSectionY,
        productLabelY = productLabelY, filterY = filterY, filterW = filterW,
        sortX = productX + filterW + metrics.gap, sortW = sortW,
        summaryY = summaryY, tableHeaderY = tableHeaderY,
        productListY = productListY, productListH = productListH,
        footerY = footerY, footerH = footerH, buttonY = buttonY, totalY = totalY, statusY = statusY,
        qtyX = qtyX, qtyW = qtyW, buyX = buyX, buyW = buyW, refreshX = refreshX, refreshW = refreshW,
    }
end

function HZEconomyVendingUI:applyResponsiveLayout()
    local layout = calculateVendingLayout(self)
    local metrics = layout.metrics
    self.vendingLayout = layout
    self.compactLayout = layout.compact

    HZEconomyUILayout.apply(self.catalogHeader, layout.categoryX, layout.categorySectionY, layout.categoryW, metrics.medium)
    HZEconomyUILayout.apply(self.productHeader, layout.productX, layout.productSectionY, layout.productW, metrics.medium)
    HZEconomyUILayout.apply(self.categoryLabel, layout.categoryX, layout.categoryLabelY, layout.categoryW, metrics.small)
    HZEconomyUILayout.apply(self.productFilterLabel, layout.productX, layout.productLabelY, layout.productW, metrics.small)
    HZEconomyUILayout.apply(self.productFilterEntry, layout.productX, layout.filterY, layout.filterW, metrics.field)
    HZEconomyUILayout.apply(self.productSortBtn, layout.sortX, layout.filterY, layout.sortW, metrics.button)
    HZEconomyUILayout.apply(self.productSummaryLabel, layout.productX, layout.summaryY, layout.productW, metrics.small)
    HZEconomyUILayout.apply(self.categoryList, layout.categoryX, layout.categoryListY, layout.categoryW, layout.categoryListH)
    HZEconomyUILayout.apply(self.productList, layout.productX, layout.productListY, layout.productW, layout.productListH)
    HZEconomyUILayout.applyListDensity(self.categoryList, 32)
    if self.productList and self.productList.reflow then self.productList:reflow() end
    HZEconomyUILayout.syncScrollbars(self.categoryList)
    HZEconomyUILayout.syncScrollbars(self.productList)

    HZEconomyUILayout.apply(self.qtyEntry, layout.qtyX, layout.buttonY, layout.qtyW, metrics.button)
    HZEconomyUILayout.apply(self.buyBtn, layout.buyX, layout.buttonY, layout.buyW, metrics.button)
    HZEconomyUILayout.apply(self.refreshBtn, layout.refreshX, layout.buttonY, layout.refreshW, metrics.button)
    HZEconomyUILayout.apply(self.totalPriceLabel, layout.innerX, layout.totalY, math.floor(layout.innerW * 0.48), metrics.small)
    HZEconomyUILayout.apply(self.purchaseHintLabel, layout.innerX + math.floor(layout.innerW * 0.50), layout.totalY, math.floor(layout.innerW * 0.50), metrics.small)
    HZEconomyUILayout.apply(self.statusLabel, layout.innerX, layout.statusY, layout.innerW, metrics.small)

    if self.vehiclePreview then
        local previewTitleH = metrics.small + metrics.gap
        HZEconomyUILayout.apply(self.previewTitleLabel, layout.previewX + metrics.gap, layout.previewY + metrics.gap, layout.previewW - metrics.gap * 2, metrics.small)
        HZEconomyUILayout.apply(self.vehiclePreview, layout.previewX + metrics.gap, layout.previewY + previewTitleH,
            layout.previewW - metrics.gap * 2, math.max(1, layout.previewH - previewTitleH - metrics.gap))
        HZEconomyUILayout.apply(self.previewEmptyLabel, layout.previewX + metrics.gap * 2, layout.previewY + previewTitleH + metrics.gap,
            layout.previewW - metrics.gap * 4, metrics.small)
        HZEconomyUILayout.apply(self.previewEmptyHintLabel, layout.previewX + metrics.gap * 2,
            layout.previewY + previewTitleH + metrics.small + metrics.gap * 2, layout.previewW - metrics.gap * 4, metrics.small)
    end
end

local function getSelectedVendingProduct(window)
    if not window or not window.productList then return nil end
    if window.productList.getSelectedData then return window.productList:getSelectedData() end
    local selected = window.productList.selected or 0
    local wrapper = selected > 0 and window.productList.items and window.productList.items[selected] or nil
    return wrapper and wrapper.item or nil
end

local function onVendingGridSelected(window)
    window:updateTotalPriceDisplay()
    window:updateActionState()
    window:updateVehiclePreview()
end

local function onVendingGridActivated(window, product)
    if not product then return end
    local scriptName = HZ.getPinkSlipVehicleScript(product.itemType)
    if scriptName and HZVehiclePinkSlipInspectUI and HZVehiclePinkSlipInspectUI.open then
        HZVehiclePinkSlipInspectUI.open(product, "Vending Hub", "vending:" .. tostring(product.id or product.itemType or ""))
    end
end

function HZEconomyVendingUI:createChildren()
    installKeyboardNavigation(self)
    ISCollapsableWindow.createChildren(self)

    local metrics = HZEconomyUILayout.metrics()
    local S = HZEconomyUILayout.scale
    local titleBottom = self:titleBarHeight()
    local bannerY = titleBottom + metrics.gap
    local headerHeight = math.max(S(94), metrics.medium + metrics.small + S(30))
    local contentPanelY = bannerY + headerHeight + metrics.gap
    local footerHeight = math.max(S(70), metrics.button + metrics.small + metrics.gap * 3)
    local buttonY = self.height - footerHeight
    local y = contentPanelY + metrics.padding
    local line = metrics.small
    local compact = self.width / metrics.scale < 900
    local previewWidth = S(compact and 176 or 220)
    local previewHeight = S(64)
    local previewX = self.width - previewWidth - metrics.padding
    local previewY = bannerY + metrics.small + metrics.gap
    local previewDragY = S(6)

    self.statusLabel = ISLabel:new(metrics.padding, buttonY + metrics.button + metrics.gap, line, "Ready.", PALETTE.warn.r, PALETTE.warn.g, PALETTE.warn.b, PALETTE.warn.a, UIFont.Small, true)
    self:addChild(self.statusLabel)

    self.catalogHeader = ISLabel:new(metrics.padding, y, line, "", 0.95, 0.75, 0.88, 1, UIFont.Medium, true)
    self:addChild(self.catalogHeader)

    local categoryWidth = math.max(S(170), math.min(S(260), math.floor(self.width * 0.27)))
    local productX = metrics.padding + categoryWidth + metrics.padding
    local productWidth = self.width - productX - metrics.padding
    self.productHeader = ISLabel:new(productX, y, line, "", 0.75, 0.95, 0.78, 1, UIFont.Medium, true)
    self:addChild(self.productHeader)
    local sectionY = y
    y = y + metrics.medium + metrics.gap

    self.categoryLabel = ISLabel:new(metrics.padding, y, line, "", PALETTE.textSoft.r, PALETTE.textSoft.g, PALETTE.textSoft.b, PALETTE.textSoft.a, UIFont.Small, true)
    self:addChild(self.categoryLabel)

    self.productFilterLabel = ISLabel:new(productX, y, line, "Search products", PALETTE.textSoft.r, PALETTE.textSoft.g, PALETTE.textSoft.b, PALETTE.textSoft.a, UIFont.Small, true)
    self:addChild(self.productFilterLabel)

    local sortWidth = S(compact and 112 or 128)
    local filterWidth = math.max(S(140), productWidth - sortWidth - metrics.gap)
    local filterY = y + metrics.small + math.max(2, math.floor(metrics.gap / 2))
    self.productFilterEntry = ISTextEntryBox:new("", productX, filterY, filterWidth, metrics.field)
    self.productFilterEntry:initialise()
    self.productFilterEntry:instantiate()
    self.productFilterEntry:setText("")
    self:addChild(self.productFilterEntry)
    applyFieldStyle(self.productFilterEntry)

    self.productSortMode = "NAME"
    self.productSortBtn = ISButton:new(productX + filterWidth + metrics.gap, filterY, sortWidth, metrics.button, "Sort: Name", self, HZEconomyVendingUI.onClick)
    self.productSortBtn.internal = "PRODUCT_SORT"
    self.productSortBtn:initialise()
    self.productSortBtn:instantiate()
    self:addChild(self.productSortBtn)
    applyButtonStyle(self.productSortBtn, "secondary")
    Theme.applyButtonIcon(self.productSortBtn, "sort", 14)

    self.productSummaryLabel = ISLabel:new(productX, filterY + metrics.field + metrics.gap, line, "Loading product data...", PALETTE.textSoft.r, PALETTE.textSoft.g, PALETTE.textSoft.b, PALETTE.textSoft.a, UIFont.Small, true)
    self:addChild(self.productSummaryLabel)
    local categoryListY = filterY
    local productHeaderHeight = metrics.small + metrics.gap
    local productListY = self.productSummaryLabel:getY() + metrics.small + metrics.gap + productHeaderHeight

    self.categoryList = ISScrollingListBox:new(metrics.padding, categoryListY, categoryWidth, buttonY - metrics.gap - categoryListY)
    self.categoryList:initialise()
    self.categoryList:instantiate()
    applyListStyle(self.categoryList, 32)
    self.categoryList.doDrawItem = self.drawCategoryItem
    self.categoryList.selected = 0
    self:addChild(self.categoryList)

    self.productList = HZCatalogGrid:new(productX, productListY, productWidth,
        buttonY - metrics.gap - productListY, {
            target = self,
            minimumCardWidth = 210,
            maximumColumns = 4,
            cardHeight = 72,
            showCategoryHeaders = false,
            getKey = function(row) return row and (row.id or row.itemType) end,
            getCategory = function(row) return row and row.hzVendingCategory or "products" end,
            getName = function(row) return row and (row.itemName or row.itemType) end,
            getTexture = function(row) return row and row.texture end,
            getPrice = function(row) return row and row.price end,
            getDetail = function(row) return row and row.description or "" end,
            getTooltip = function(row)
                if not row then return nil end
                return tostring(row.itemName or row.itemType) .. "\nPrice: $" .. formatNumber(row.price or 0)
                    .. (row.description and ("\n" .. row.description) or "")
            end,
            onSelect = onVendingGridSelected,
            onActivate = onVendingGridActivated,
        })
    self.productList:initialise()
    self.productList:instantiate()
    self.productList.parentWindow = self
    self:addChild(self.productList)

    self.qtyEntry = HZEconomyQuantityStepper:new(productX, buttonY, S(96), metrics.button, 1, 1)
    self.qtyEntry:initialise()
    self.qtyEntry:instantiate()
    self:addChild(self.qtyEntry)

    self.buyBtn = ISButton:new(productX + S(96) + metrics.gap, buttonY, S(132), metrics.button, "Buy Selected", self, HZEconomyVendingUI.onClick)
    self.buyBtn.internal = "BUY"
    self.buyBtn:initialise()
    self.buyBtn:instantiate()
    self:addChild(self.buyBtn)
    applyButtonStyle(self.buyBtn, "primary")
    Theme.applyButtonIcon(self.buyBtn, "cart", 14)

    self.refreshBtn = ISButton:new(self.buyBtn:getRight() + metrics.gap, buttonY, S(120), metrics.button, "Refresh", self, HZEconomyVendingUI.onClick)
    self.refreshBtn.internal = "REFRESH"
    self.refreshBtn:initialise()
    self.refreshBtn:instantiate()
    self:addChild(self.refreshBtn)
    applyButtonStyle(self.refreshBtn, "secondary")
    Theme.applyButtonIcon(self.refreshBtn, "refresh", 14)

    self.totalPriceLabel = ISLabel:new(productX, buttonY + metrics.button + metrics.gap, line, "Total Price: --", PALETTE.textMuted.r, PALETTE.textMuted.g, PALETTE.textMuted.b, PALETTE.textMuted.a, UIFont.Small, true)
    self:addChild(self.totalPriceLabel)

    self.purchaseHintLabel = ISLabel:new(math.min(self.width - S(180), self.refreshBtn:getRight() + metrics.gap), buttonY + metrics.button + metrics.gap, line, "Select an item.", PALETTE.textSoft.r, PALETTE.textSoft.g, PALETTE.textSoft.b, PALETTE.textSoft.a, UIFont.Small, true)
    self:addChild(self.purchaseHintLabel)

    self.previewVehicleScript = ""
    if hasVehiclePreviewScene then
        self.previewTitleLabel = ISLabel:new(previewX + 8, bannerY + 8, line, "Vehicle Preview", PALETTE.textMuted.r, PALETTE.textMuted.g, PALETTE.textMuted.b, PALETTE.textMuted.a, UIFont.Small, true)
        self:addChild(self.previewTitleLabel)

        self.vehiclePreview = ISUI3DScene:new(previewX, previewY, previewWidth, previewHeight)
        self.vehiclePreview:initialise()
        self.vehiclePreview:instantiate()
        self.vehiclePreview:setAnchorTop(true)
        self.vehiclePreview:setAnchorRight(true)
        self.vehiclePreview:setAnchorBottom(false)
        self.vehiclePreview:setView("Right")
        self.vehiclePreview.backgroundColor = copyColor(PALETTE.field)
        self.vehiclePreview.borderColor = { r = PALETTE.field.r, g = PALETTE.field.g, b = PALETTE.field.b, a = 0 }
        self.vehiclePreview.javaObject:fromLua1("setZoom", 4)
        self.vehiclePreview.javaObject:fromLua1("setDrawGrid", false)
        self.vehiclePreview.javaObject:fromLua1("createVehicle", "previewVeh")
        self.vehiclePreview.javaObject:fromLua2("setVehicleScript", "previewVeh", "")
        self.vehiclePreview.javaObject:fromLua2("setObjectVisible", "previewVeh", false)
        self.vehiclePreview.javaObject:fromLua2("dragView", 0, previewDragY)
        self.vehiclePreview:setVisible(false)
        self:addChild(self.vehiclePreview)

        self.previewEmptyLabel = ISLabel:new(previewX + 16, previewY + 14, line, "Select a vehicle pink slip", PALETTE.textMuted.r, PALETTE.textMuted.g, PALETTE.textMuted.b, PALETTE.textMuted.a, UIFont.Small, true)
        self:addChild(self.previewEmptyLabel)

        self.previewEmptyHintLabel = ISLabel:new(previewX + 32, previewY + 36, line, "for an exact model preview", PALETTE.textSoft.r, PALETTE.textSoft.g, PALETTE.textSoft.b, PALETTE.textSoft.a, UIFont.Small, true)
        self:addChild(self.previewEmptyHintLabel)
    end

    if self.productFilterEntry and self.productSortBtn then self.productFilterEntry.next = self.productSortBtn end
    if self.productSortBtn and self.categoryList then self.productSortBtn.next = self.categoryList end
    if self.categoryList and self.productList then self.categoryList.next = self.productList end
    if self.productList and self.qtyEntry then self.productList.next = self.qtyEntry end
    if self.qtyEntry and self.buyBtn then self.qtyEntry.next = self.buyBtn end
    if self.buyBtn and self.refreshBtn then self.buyBtn.next = self.refreshBtn end
    if self.refreshBtn and self.productFilterEntry then self.refreshBtn.next = self.productFilterEntry end

    self:applyResponsiveLayout()
    self:refreshFromSnapshot(HZEconomyUIState.snapshot)
    self:updateActionState()
end

function HZEconomyVendingUI:drawCategoryItem(y, item, alt)
    local metrics = HZEconomyUILayout.metrics()
    local a = 0.9
    local hovered = self.mouseY and self.mouseY >= y and self.mouseY < y + self.itemheight
    local selected = item and self.selected == item.index
    Theme.drawListRow(self, 0, y, self:getWidth(), self.itemheight, item and item.index and item.index % 2 == 0, selected, hovered)
    local categoryId = item and item.item and tostring(item.item.id or "") or ""
    local iconName = HZ.CategoryIcons and HZ.CategoryIcons[categoryId] or ""
    local iconSize = HZEconomyUILayout.scale(24)
    Theme.drawCategoryIcon(self, categoryId, iconName, metrics.gap,
        y + math.floor((self.itemheight - iconSize) / 2), iconSize, selected)
    self:drawText(item.text, metrics.gap * 2 + iconSize, y + math.floor((self.itemheight - metrics.small) / 2), PALETTE.text.r, PALETTE.text.g, PALETTE.text.b, a, UIFont.NewSmall)
    return y + self.itemheight
end

function HZEconomyVendingUI:drawProductItem(y, item, alt)
    local metrics = HZEconomyUILayout.metrics()
    local row = item and item.item or nil
    local tex = row and row.texture or nil
    local rowWidth = self:getWidth()
    local selected = item and type(item) == "table" and self.selected == item.index
    local hovered = self.mouseY and self.mouseY >= y and self.mouseY < y + self.itemheight
    Theme.drawListRow(self, 0, y, rowWidth, self.itemheight, item and item.index and item.index % 2 == 0, selected, hovered)
    local iconSize = HZEconomyUILayout.scale(30)
    Theme.drawIconFrame(self, metrics.gap, y + math.floor((self.itemheight - iconSize) / 2), 30, tex)
    local name = row and (row.itemName or row.itemType) or (item and item.text) or "Unknown"
    local textX = metrics.gap * 2 + iconSize
    local nameWidth = math.max(HZEconomyUILayout.scale(80), rowWidth - HZEconomyUILayout.scale(170))
    local textY = y + math.floor((self.itemheight - metrics.small) / 2)
    self:drawText(fitTextToWidth(UIFont.NewSmall, name, nameWidth), textX, textY, PALETTE.text.r, PALETTE.text.g, PALETTE.text.b, PALETTE.text.a, UIFont.NewSmall)
    Theme.drawValueChip(self, rowWidth - metrics.gap, textY - HZEconomyUILayout.scale(3), "$" .. formatNumber(row and row.price or 0), "primary")
    if hovered then
        if row and type(row) == "table" then
            local tip = string.format("%s\nPrice: $%s", row.itemName or row.itemType or "", formatNumber(row.price or 0))
            if row.itemType then tip = tip .. "\nType: " .. row.itemType end
            drawListTooltip(self, tip)
        end
    end
    return y + self.itemheight
end

function HZEconomyVendingUI:close()
    if self.vehiclePreview and self.vehiclePreview.javaObject then
        pcall(function()
            self.vehiclePreview.javaObject:fromLua2("setObjectVisible", "previewVeh", false)
            self.vehiclePreview.javaObject:fromLua2("setVehicleScript", "previewVeh", "")
            self.vehiclePreview:setVisible(false)
        end)
    end
    ISCollapsableWindow.close(self)
    HZEconomyVendingUI.instance = nil
end

function HZEconomyVendingUI:prerender()
    ISCollapsableWindow.prerender(self)
    local layout = self.vendingLayout or calculateVendingLayout(self)
    local metrics = layout.metrics
    local snapshot = HZEconomyUIState.snapshot or {}
    local wallet = getWalletDisplayData(snapshot)
    local walletKnown = snapshot.wallet and ((snapshot.wallet.account and snapshot.wallet.account.totalValue ~= nil) or snapshot.wallet.totalValue ~= nil)

    Theme.drawWindowFrame(self, 8, 30, self.width - 16, self.height - 38)
    Theme.drawCommandHeader(self, layout.outerX, layout.topY, layout.commandW, layout.headerH, "VENDING HUB", "PRODUCT CATALOG", "AVAILABLE BALANCE", walletKnown and ("$" .. formatNumber(wallet.totalValue)) or "Loading...", self.readOnly and "BROWSE ONLY" or (walletKnown and "READY" or "SYNCING"), walletKnown and "success" or "warn")
    if self.vehiclePreview and self.previewVehicleScript and self.previewVehicleScript ~= "" then
        Theme.drawRaisedPanel(self, layout.previewX, layout.previewY, layout.previewW, layout.previewH)
    end
    Theme.drawRaisedPanel(self, layout.outerX, layout.contentY, layout.outerW, layout.contentH)
    Theme.drawSectionHeader(self, layout.categoryX, layout.categorySectionY, layout.categoryW, "CATEGORIES", "")
    Theme.drawSectionHeader(self, layout.productX, layout.productSectionY, layout.productW, "PRODUCTS", "")
    Theme.drawActionBar(self, layout.outerX, layout.footerY, layout.outerW, layout.footerH, "", "warn")

    drawEmptyListState(self, self.productList, "No products available", "Select another category or adjust the search filter.")
end

function HZEconomyVendingUI:refreshCategories(snapshot)
    self.categoryList:clear()
    self.productList:setCatalogRows({}, {}, "")
    self.categoryList:setYScroll(0)
    self.productList:setYScroll(0)
    self.categoryList.smoothScrollY = nil
    self.categoryList.smoothScrollTargetY = nil
    self.productList.smoothScrollY = nil
    self.productList.smoothScrollTargetY = nil
    self.categoryList.selected = 0

    if not snapshot or not snapshot.categories then
        self:updateTotalPriceDisplay()
        self:updateActionState()
        self:updateVehiclePreview()
        return
    end

    for i = 1, #snapshot.categories do
        local category = snapshot.categories[i]
        self.categoryList:addItem(category.name, category)
    end

    if self.categoryList.items and #self.categoryList.items > 0 then
        self.categoryList.selected = 1
        self:refreshProducts(snapshot)
    end
end

function HZEconomyVendingUI:refreshProducts(snapshot)
    local previousSelected = getSelectedVendingProduct(self)
    local previousSelectedId = previousSelected and previousSelected.id or nil
    self.productList:setCatalogRows({}, {}, previousSelectedId)
    if not snapshot or not snapshot.products then
        self:updateVehiclePreview()
        return
    end

    local selectedIndex = self.categoryList.selected
    if selectedIndex <= 0 then
        self:updateVehiclePreview()
        return
    end

    local selected = self.categoryList.items[selectedIndex]
    if not selected or not selected.item or not selected.item.id then
        self:updateVehiclePreview()
        return
    end

    local categoryId = selected.item.id
    local products = snapshot.products[categoryId] or {}
    local filterText = self.productFilterEntry and self.productFilterEntry:getInternalText() or ""
    local sortMode = tostring(self.productSortMode or "NAME")
    local rows = {}
    local visibleCount = 0

    for i = 1, #products do
        local product = products[i]
        product.itemName = getResolvedDisplayName(product.itemType, product.itemName)
        local name = product.itemName or product.itemType
        if containsText(name, filterText) or containsText(product.itemType, filterText) then
            product.texture = product.texture or getItemTexture(product.itemType)
            table.insert(rows, product)
            visibleCount = visibleCount + 1
        end
    end

    table.sort(rows, function(a, b)
        if sortMode == "PRICE" then
            if (a.price or 0) == (b.price or 0) then
                return tostring(a.itemName or a.itemType) < tostring(b.itemName or b.itemType)
            end
            return (tonumber(a.price) or 0) < (tonumber(b.price) or 0)
        end

        return tostring(a.itemName or a.itemType) < tostring(b.itemName or b.itemType)
    end)

    for i = 1, #rows do
        local product = rows[i]
        product.hzVendingCategory = categoryId
    end
    self.productList:setCatalogRows(rows, {{
        id = categoryId,
        label = HZ.CategoryDisplayNames and HZ.CategoryDisplayNames[categoryId] or tostring(categoryId),
        icon = HZ.CategoryIcons and HZ.CategoryIcons[categoryId] or "",
    }}, previousSelectedId)

    if self.productSummaryLabel then
        self.productSummaryLabel:setName(string.format("Shown %s | Sort %s", formatNumber(visibleCount), string.lower(sortMode)))
    end

    self:updateTotalPriceDisplay()
    self:updateActionState()
    self:updateVehiclePreview()
end

function HZEconomyVendingUI:updateVehiclePreview()
    local selected = getSelectedVendingProduct(self)
    local scriptName = selected and HZ.getPinkSlipVehicleScript(selected.itemType) or nil
    local resolvedScript = tostring(scriptName or "")

    if self.previewTitleLabel then
        self.previewTitleLabel:setName("Vehicle Preview")
    end

    if self.vehiclePreview and resolvedScript ~= self.previewVehicleScript then
        self.previewVehicleScript = resolvedScript
        if resolvedScript ~= "" then
            self.vehiclePreview.javaObject:fromLua2("setVehicleScript", "previewVeh", resolvedScript)
            self.vehiclePreview.javaObject:fromLua2("setObjectVisible", "previewVeh", true)
        else
            self.vehiclePreview.javaObject:fromLua2("setObjectVisible", "previewVeh", false)
        end
    end

    if self.previewLayoutScript ~= resolvedScript then
        self.previewLayoutScript = resolvedScript
        self:applyResponsiveLayout()
    end
    local showEmptyState = resolvedScript == ""
    if self.previewTitleLabel then self.previewTitleLabel:setVisible(not showEmptyState) end
    if self.vehiclePreview then
        self.vehiclePreview:setVisible(not showEmptyState)
    end
    if self.previewEmptyLabel then
        self.previewEmptyLabel:setVisible(false)
    end
    if self.previewEmptyHintLabel then
        self.previewEmptyHintLabel:setVisible(false)
    end
end

function HZEconomyVendingUI:updateTotalPriceDisplay()
    if not self.totalPriceLabel then
        return
    end

    local selected = getSelectedVendingProduct(self)
    if not selected then
        self.totalPriceLabel:setName("Total Price: --")
        if self.buyBtn then self.buyBtn:setTitle("Buy Selected") end
        return
    end

    local qtyText = self.qtyEntry and self.qtyEntry:getInternalText() or "1"
    local qty = getVendingQuantity(self.qtyEntry)
    if self.qtyEntry and tostring(qty) ~= tostring(qtyText) then self.qtyEntry:setText(qty) end
    local unitPrice = math.max(0, math.floor(tonumber(selected.price) or 0))
    local total = unitPrice * qty
    self.totalPriceLabel:setName(string.format("Total Price: $%s  (%s x $%s)", formatNumber(total), formatNumber(qty), formatNumber(unitPrice)))
    if self.buyBtn then
        local buyTitle = string.format("Buy for $%s", formatNumber(total))
        if self.buyBtn.title ~= buyTitle then
            self.buyBtn:setTitle(buyTitle)
            self:applyResponsiveLayout()
        end
    end
end

function HZEconomyVendingUI:updateActionState()
    local selected = getSelectedVendingProduct(self)
    local qty = getVendingQuantity(self.qtyEntry)
    local canBuy = selected ~= nil and qty > 0
    safeSetEnable(self.buyBtn, self.readOnly ~= true and canBuy)

    if self.purchaseHintLabel then
        if self.readOnly == true then
            self.purchaseHintLabel:setName("Read-only catalog.")
            self.purchaseHintLabel:setColor(PALETTE.textSoft.r, PALETTE.textSoft.g, PALETTE.textSoft.b, PALETTE.textSoft.a)
        elseif canBuy then
            self.purchaseHintLabel:setName("Ready to purchase.")
            self.purchaseHintLabel:setColor(PALETTE.textMuted.r, PALETTE.textMuted.g, PALETTE.textMuted.b, PALETTE.textMuted.a)
        else
            self.purchaseHintLabel:setName("Select an item.")
            self.purchaseHintLabel:setColor(PALETTE.textSoft.r, PALETTE.textSoft.g, PALETTE.textSoft.b, PALETTE.textSoft.a)
        end
    end
end

function HZEconomyVendingUI:refreshWallet(snapshot)
    local walletData = getWalletDisplayData(snapshot)
    if self.walletLabel then
        self.walletLabel:setName(string.format(
            "Wallet  %s %s | Total %s",
            walletData.moneyName,
            formatNumber(walletData.moneyCount),
            formatNumber(walletData.totalValue)
        ))
    end
end

function HZEconomyVendingUI:refreshFromSnapshot(snapshot)
    if not snapshot then
        return
    end

    self:refreshWallet(snapshot)

    setStatus(self.statusLabel, snapshot.message or "")
    setWidgetTooltip(self.productFilterEntry, "Filter products by name.")
    setWidgetTooltip(self.productSortBtn, "Sort products by name or price.")
    setWidgetTooltip(self.qtyEntry, "Enter quantity to buy, up to 100 per purchase.")
    setWidgetTooltip(self.buyBtn, "Buy the selected product.")
    setWidgetTooltip(self.refreshBtn, "Refresh product and wallet info.")

    local hadSelection = self.categoryList.selected
    self:refreshCategories(snapshot)

    if hadSelection and hadSelection > 0 and hadSelection <= #self.categoryList.items then
        self.categoryList.selected = hadSelection
        self:refreshProducts(snapshot)
    end

    self:updateTotalPriceDisplay()
    self:updateActionState()
    self:updateVehiclePreview()
end

function HZEconomyVendingUI:onClick(button)
    if button.internal == "REFRESH" then
        if self.readOnly ~= true and HZWalletUI and HZWalletUI.requestState then
            HZWalletUI.requestState()
        end
        local snapshot = ensureLocalSnapshot()
        refreshLocalVendingPrices(snapshot)
        self:refreshFromSnapshot(snapshot)
        return
    end

    if button.internal == "BUY" then
        if self.readOnly == true then return end
        local selected = getSelectedVendingProduct(self)
        if not selected then
            setStatus(self.statusLabel, "Select a product first.")
            return
        end

        local quantity = getVendingQuantity(self.qtyEntry)
        self.qtyEntry:setText(quantity)
        sendCommand("buyItem", {
            productId = selected.id,
            quantity = quantity
        })
        return
    end

    if button.internal == "PRODUCT_SORT" then
        if self.productSortMode == "NAME" then
            self.productSortMode = "PRICE"
            self.productSortBtn:setTitle("Sort: Price")
        else
            self.productSortMode = "NAME"
            self.productSortBtn:setTitle("Sort: Name")
        end
        self:refreshProducts(HZEconomyUIState.snapshot)
    end
end

function HZEconomyVendingUI:update()
    ISCollapsableWindow.update(self)
    if HZEconomyUILayout.updateResponsiveWindow(self) then
        self:applyResponsiveLayout()
    end

    local selectedCategory = self.categoryList.selected
    if selectedCategory ~= self.lastSelectedCategory then
        self.lastSelectedCategory = selectedCategory
        self:refreshProducts(HZEconomyUIState.snapshot)
    end

    local productFilterText = self.productFilterEntry and self.productFilterEntry:getInternalText() or ""
    if productFilterText ~= self.lastProductFilterText then
        self.lastProductFilterText = productFilterText
        self:refreshProducts(HZEconomyUIState.snapshot)
    end

    local selectedProduct = self.productList and self.productList.getSelectedKey and self.productList:getSelectedKey() or ""
    local qtyText = self.qtyEntry and self.qtyEntry:getInternalText() or ""
    if selectedProduct ~= self.lastSelectedProduct or qtyText ~= self.lastQtyText then
        self.lastSelectedProduct = selectedProduct
        self.lastQtyText = qtyText
        self:updateTotalPriceDisplay()
        self:updateActionState()
        self:updateVehiclePreview()
    end
end

local function openATM(player, readOnly)
    if HZEconomyATMUI.instance then
        HZEconomyATMUI.instance:close()
    end

    local ui = HZEconomyATMUI:new(player, readOnly)
    HZEconomyATMUI.instance = ui
    ui:initialise()
    ui:addToUIManager()
    local snapshot = ensureLocalSnapshot()
    snapshot.message = readOnly == true and "Read-only view opened from the world map." or ""
    ui:refreshFromSnapshot(snapshot)
    if readOnly ~= true and HZWalletUI and HZWalletUI.requestState then
        HZWalletUI.requestState()
    end
end

local function openVending(player, readOnly)
    if readOnly ~= true and not HZEconomyComputerAccess.hasAccess(player) then
        if player and player.Say then player:Say(HZEconomyComputerAccess.message) end
        return
    end
    if HZEconomyVendingUI.instance then
        HZEconomyVendingUI.instance:close()
    end

    local ui = HZEconomyVendingUI:new(player, readOnly)
    HZEconomyVendingUI.instance = ui
    ui:initialise()
    ui:addToUIManager()
    local snapshot = ensureLocalSnapshot()
    refreshLocalVendingPrices(snapshot)
    snapshot.message = readOnly == true and "Read-only catalog opened from the world map." or ""
    ui:refreshFromSnapshot(snapshot)
    if readOnly ~= true and HZWalletUI and HZWalletUI.requestState then
        HZWalletUI.requestState()
    end
end

function HZEconomyClient.openATM(player, readOnly)
    openATM(player or getPlayer(), readOnly == true)
end

function HZEconomyClient.openVending(player, readOnly)
    openVending(player or getPlayer(), readOnly == true)
end

local function isPoweredComputerObject(obj)
    if not obj or instanceof(obj, "IsoGridSquare") then
        return false
    end
    local sprite = obj.getSprite and obj:getSprite() or nil
    local spriteName = sprite and sprite.getName and sprite:getName() or ""
    -- Suggested change: same sprite list as the server (HZEconomyComputerAccess), incl. registered sprites.
    if not HZEconomyComputerAccess.isComputerSpriteName(spriteName) then
        return false
    end
    local square = obj.getSquare and obj:getSquare() or nil
    if not square then
        return false
    end
    if not HZ.isPointInNonPvpZone(square:getX(), square:getY()) then
        return false
    end
    local hasGrid = square.hasGridPower and square:hasGridPower() or false
    local hasLocal = square.haveElectricity and square:haveElectricity() or false
    return hasGrid or hasLocal
end

local function hasPoweredComputer(worldObjects)
    for _, obj in ipairs(worldObjects or {}) do
        if isPoweredComputerObject(obj) then
            return obj
        end
    end
    return false
end

-- B42 does not consistently include tabletop objects in worldObjects for every
-- sprite rotation. Keep this lookup context-menu-only so right-click remains
-- reliable without putting computer scans back into the proximity OnTick path.
local function hasNearbyPoweredComputerForContext(player)
    if not player or type(getCell) ~= "function" then
        return false
    end

    local square = player.getSquare and player:getSquare() or nil
    local z = square and square.getZ and square:getZ() or math.floor(tonumber(player:getZ()) or 0)
    local px = math.floor(tonumber(player:getX()) or 0)
    local py = math.floor(tonumber(player:getY()) or 0)
    local cell = getCell()

    for x = px - 3, px + 3 do
        for y = py - 3, py + 3 do
            local nearbySquare = cell and cell:getGridSquare(x, y, z) or nil
            local objects = nearbySquare and nearbySquare.getObjects and nearbySquare:getObjects() or nil
            local count = objects and objects.size and objects:size() or 0
            for index = 0, count - 1 do
                if isPoweredComputerObject(objects:get(index)) then
                    return objects:get(index)
                end
            end
        end
    end

    return false
end

local proximityState = rawget(_G, "HZEconomyStationProximityState") or {
    lastScanAt = 0,
    lastTile = "",
    pollTicks = 0,
    fallbackTicks = 0,
    callback = nil,
}
_G.HZEconomyStationProximityState = proximityState

local STATION_SCAN_INTERVAL_MS = 2500
local STATION_POLL_TICKS = 30
local STATION_SCAN_FALLBACK_TICKS = 150

local function setStationAction(key, visible, label, iconPath, tooltip, callback)
    if visible then
        HZEconomyProximityActions.set(key, {
            label = label,
            iconPath = iconPath,
            tooltip = tooltip,
            callback = callback,
        })
    else
        HZEconomyProximityActions.clear(key)
    end
end

local function updateStationProximity()
    proximityState.pollTicks = (tonumber(proximityState.pollTicks) or 0) + 1
    if proximityState.pollTicks < STATION_POLL_TICKS then return end
    proximityState.pollTicks = 0

    local now = type(getTimestampMs) == "function" and getTimestampMs() or 0
    if now > 0 then
        if now - (tonumber(proximityState.lastScanAt) or 0) < STATION_SCAN_INTERVAL_MS then return end
        proximityState.lastScanAt = now
    else
        proximityState.fallbackTicks = (tonumber(proximityState.fallbackTicks) or 0) + STATION_POLL_TICKS
        if proximityState.fallbackTicks < STATION_SCAN_FALLBACK_TICKS then return end
        proximityState.fallbackTicks = 0
    end

    local player = getSpecificPlayer(0)
    if not player then
        HZEconomyProximityActions.clearEconomyStations()
        if HZEconomyProximityActions.refreshProviders then HZEconomyProximityActions.refreshProviders() end
        return
    end
    local tile = string.format("%d:%d:%d", math.floor(player:getX()), math.floor(player:getY()), math.floor(player:getZ()))
    if tile == tostring(proximityState.lastTile or "") then return end
    proximityState.lastTile = tile
    if HZEconomyProximityActions.refreshProviders then HZEconomyProximityActions.refreshProviders() end

    local sandbox = HZ.getSandbox()
    local stations = getAvailableStations(player, sandbox)
    local hasHubAccess = sandbox.enabled == true and stations.nearHub
    local traderShared = rawget(_G, "HZTraderShared")
    local traderConfig = traderShared and type(traderShared.getConfig) == "function" and traderShared.getConfig() or nil
    local trader = traderConfig and traderConfig.enabled ~= false and type(traderShared.getNearestTrader) == "function"
        and traderShared.getNearestTrader(player, traderConfig) or nil

    setStationAction("atm", stations.nearATM, "Use ATM",
        "media/ui/ServerEconomy/icon_bank.png", "Open the nearby ATM", function()
            HZEconomyClient.openATM(getSpecificPlayer(0), false)
        end)
    setStationAction("vending", hasHubAccess, "Browse Vending Hub",
        "media/ui/ServerEconomy/icon_cart.png", "Open the nearby vending catalog", function()
            HZEconomyClient.openVending(getSpecificPlayer(0), false)
        end)
    setStationAction("trading_hub", hasHubAccess, "Open Trading Hub",
        "media/ui/LootableMaps/hz_map_hub.png", "Open the nearby player trading hub", function()
            local marketClient = rawget(_G, "HZMarketHubClient")
            if marketClient and type(marketClient.openHubWindow) == "function" then
                marketClient.openHubWindow(getSpecificPlayer(0))
            end
        end)
    setStationAction("broker", trader ~= nil, trader and ("Open " .. tostring(trader.name or "Trade Exchange")) or "Open Trade Exchange",
        "media/ui/ServerEconomy/icon_broker.png", "Open the nearby broker exchange", function()
            local traderClient = rawget(_G, "HZTraderClient")
            if traderClient and type(traderClient.openTrader) == "function" then
                traderClient.openTrader(getSpecificPlayer(0), false)
            end
        end)
end

local function onFillWorldObjectContextMenu(playerNum, context, worldObjects, test)
    local player = getPlayerObject(playerNum)
    if not player then
        return
    end

    local stations = getAvailableStations(player)
    local computerAccess = HZ.isInNonPvpZone(player)
        and (hasPoweredComputer(worldObjects) or hasNearbyPoweredComputerForContext(player))

    if test then
        if stations.nearATM or stations.nearHub or computerAccess then
            return ISWorldObjectContextMenu.setTest()
        end
        return
    end

    if stations.nearATM then
        local option = context:addOption("Server Economy: Open ATM", player, function(obj)
            openATM(obj)
        end)
        option.iconTexture = getTexture("media/ui/ServerEconomy/icon_bank.png")
    end

    if stations.nearHub then
        local vendingOption = context:addOption("Server Economy: Open Vending Hub", player, function(obj)
            openVending(obj)
        end)
        vendingOption.iconTexture = getTexture("media/ui/ServerEconomy/icon_cart.png")
        local hubOption = context:addOption("Server Economy: Open Trading Hub", player, function(obj)
            if HZMarketHubClient and HZMarketHubClient.openHubWindow then
                HZMarketHubClient.openHubWindow(obj)
            end
        end)
        hubOption.iconTexture = getTexture("media/ui/LootableMaps/hz_map_hub.png")
    end

    if computerAccess and not stations.nearHub then
        local vendingOption = context:addOption("Server Economy: Open Vending Hub", player, function(obj)
            HZEconomyComputerClient.request(obj, computerAccess, "vending")
        end)
        vendingOption.iconTexture = getTexture("media/ui/ServerEconomy/icon_cart.png")
        local hubOption = context:addOption("Server Economy: Open Trading Hub", player, function(obj)
            if HZMarketHubClient and HZMarketHubClient.openHubWindow then
                HZEconomyComputerClient.request(obj, computerAccess, "trading")
            end
        end)
        hubOption.iconTexture = getTexture("media/ui/LootableMaps/hz_map_hub.png")
    end
end

local function onServerCommand(module, command, args)
    if module ~= MODULE then
        return
    end

    if command == "inventoryDelta" then
        -- Server has already applied the durable inventory change. For vending
        -- purchases we mirror the confirmed add locally so the item appears
        -- immediately; removals stay server-authoritative to avoid relog dupes.
        if tostring(args and args.action or "") == "add" and tostring(args and args.reason or "") == "buy_success" then
            applyInventoryDelta(args)
        end
        if HZEconomyATMUI.instance then
            HZEconomyATMUI.instance:rebuildSellList(true)
        end
        if HZEconomyVendingUI.instance then
            HZEconomyVendingUI.instance:refreshFromSnapshot(HZEconomyUIState.snapshot)
        end
        return
    end

    if command == "sellRemoveByType" then
        local player = getSpecificPlayer(0)
        local inventory = player and player:getInventory() or nil
        local removedCounts = {}
        local totalRemoved = 0
        if inventory and args and args.itemType then
            local itemCounts = type(args.itemCounts) == "table" and args.itemCounts or nil
            if itemCounts then
                for itemType, count in pairs(itemCounts) do
                    local requested = math.max(0, math.floor(tonumber(count) or 0))
                    local removed = math.min(requested, countSellableInventoryItem(player, inventory, tostring(itemType or "")))
                    if removed > 0 then
                        removedCounts[tostring(itemType or "")] = removed
                        totalRemoved = totalRemoved + removed
                    end
                end
            else
                local itemType = tostring(args.itemType)
                local requested = math.max(0, math.floor(tonumber(args.count) or 0))
                local removed = math.min(requested, countSellableInventoryItem(player, inventory, itemType))
                if removed > 0 then
                    removedCounts[itemType] = removed
                    totalRemoved = totalRemoved + removed
                end
            end
        end
        sendClientCommand(MODULE, "completeAtmSellRemoval", {
            opId = tostring(args and args.opId or ""),
            removed = totalRemoved,
            removedCounts = removedCounts,
            reason = totalRemoved > 0 and "" or "No eligible, unfavorited sellable items were found.",
        })
        if HZEconomyATMUI.instance then
            HZEconomyATMUI.instance:rebuildSellList(true)
        end
        return
    end

    if command ~= "syncState" then
        return
    end

    local snapshot = ensureLocalSnapshot()
    snapshot.station = tostring(args and args.station or snapshot.station or "")
    snapshot.message = tostring(args and args.message or "")
    snapshot.success = args and args.success == true
    snapshot.sandbox = HZ.getSandbox and HZ.getSandbox() or snapshot.sandbox or {}
    if HZWalletUI and HZWalletUI.getSnapshot then
        snapshot.wallet = HZWalletUI.getSnapshot() or snapshot.wallet
    end

    -- Handshake ack: server stamped a pendingAck on the reply, fire the
    -- ack back so the server releases the per-(player, module) lock
    -- immediately instead of waiting for the TTL.
    if args and args.pendingAck and tostring(args.pendingAck) ~= "" then
        sendClientCommand(MODULE, "acknowledgeEconomyAction", { action = tostring(args.pendingAck) })
    end

    if HZEconomyATMUI.instance then
        HZEconomyATMUI.instance:refreshFromSnapshot(HZEconomyUIState.snapshot)
    end

    if HZEconomyVendingUI.instance then
        HZEconomyVendingUI.instance:refreshFromSnapshot(HZEconomyUIState.snapshot)
    end
end

Events.OnFillWorldObjectContextMenu.Add(onFillWorldObjectContextMenu)
Events.OnServerCommand.Add(onServerCommand)
if proximityState.callback and Events.OnTick and type(Events.OnTick.Remove) == "function" then
    Events.OnTick.Remove(proximityState.callback)
end
proximityState.callback = updateStationProximity
Events.OnTick.Add(proximityState.callback)
