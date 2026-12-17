"""Mock test of KBWCommunity_VariantDefaultLabel.lua (note 136 item 7). The two Knox methods are copied from
Knox Buildworks (Catalog.lua refreshVariantMaterialControls, PlanningCatalog.lua refreshOptionChoices / optionName /
defaultOption); ISComboBox addOption / addOptionWithData / clear / getOptionText are vanilla B42's. Run: python -W ignore _variant_default_label_test.py"""
import os, sys, tempfile
import lupa
import variant_default_label as V

L = lupa.LuaRuntime(unpack_returned_tuples=True)
tmp = tempfile.mkdtemp()
if not V.ENABLED:                     # switched off (user, 2026-12-14): check it writes nothing and removes a stale copy
    stale = os.path.join(tmp, "lua", "client", V.LUA_NAME)
    os.makedirs(os.path.dirname(stale)); open(stale, "w").write("-- stale")
    assert V.write_lua(tmp) is None and not os.path.exists(stale)
    print("OK disabled: no Lua written, stale copy removed")
    sys.exit(0)
path = V.write_lua(tmp)

MOCK = r'''
next = nil
TEXTS = { IGUI_KBW_DefaultVariant = "Default", IGUI_KBW_DefaultMaterial = "Base",
          IGUI_KBW_Variant_PunchingBag_Red = "Red", IGUI_KBW_Variant_ExerciseBall_Pink = "Pink" }
function getText(k) return TEXTS[k] or k end
local handlers = {}
Events = { OnGameStart = { Add = function(f) handlers[#handlers + 1] = f end } }
function fireGameStart() for i = 1, #handlers do handlers[i]() end end
function handlerCount() return #handlers end

-- vanilla ISComboBox (B42)
ISComboBox = {}
ISComboBox.__index = ISComboBox
function ISComboBox:new() local o = setmetatable({}, self); o.options = {}; o.selected = 0; return o end
function ISComboBox:addOption(option)
    table.insert(self.options, option)
    if self.selected == 0 then
        for i, k in ipairs(self.options) do self.selected = i; return end
    end
end
function ISComboBox:addOptionWithData(option, data, tooltip)
    local item = {}
    item.text = option; item.data = data; item.tooltip = tooltip
    table.insert(self.options, item)
    if self.selected == 0 then self.selected = 1 end
end
function ISComboBox:getOptionText(index)
    local option = self.options[index]
    if option then
        if type(option) == "table" then return option.text else return option end
    end
    return nil
end
function ISComboBox:clear() self.options = {}; self.tooltip = {} end
function ISComboBox:setEnabled(e) self.disabled = not e end

-- Knox pieces
local I18n = { optionName = function(entry, fallback) return getText(entry.labelKey or "") ~= (entry.labelKey or "") and getText(entry.labelKey) or (entry.label or fallback) end }
local Groups = { resolveDefinition = function(def, stage) return def and (def.__base or def) end }
package.preload["KnoxBuildworks/Definitions/Groups"] = function() return Groups end
package.preload["KnoxBuildworks/UI/Catalog"] = function() return KBWCatalog end
package.preload["KnoxBuildworks/UI/PlanningCatalog"] = function() return KBWPlanningCatalog end

function defineKnox()
    KBWCatalog = {}
    KBWCatalog.__index = KBWCatalog
    function KBWCatalog:rawSelectedStage() return self.stage end
    -- verbatim from Catalog.lua
    function KBWCatalog:refreshVariantMaterialControls()
        self.variant:clear()
        self.material:clear()
        local baseDefinition = Groups.resolveDefinition(self.selected, self:rawSelectedStage()) or self.selected
        self.variant:addOption(getText("IGUI_KBW_DefaultVariant"))
        local variants = baseDefinition and baseDefinition.variants or {}
        for entryIndex = 1, #variants do
            local entry = variants[entryIndex]
            self.variant:addOption(I18n.optionName(entry, entry.id))
        end
        self.variant.selected = 1
        local materialOptions = baseDefinition and baseDefinition.materialOptions or {}
        local materialRequired = baseDefinition ~= nil and baseDefinition.materialRequired == true and #materialOptions > 0
        self.materialValues = {}
        if not materialRequired then
            self.material:addOption(getText("IGUI_KBW_BaseMaterial"))
            self.materialValues[1] = ""
        end
        for entryIndex = 1, #materialOptions do
            local entry = materialOptions[entryIndex]
            self.material:addOption(I18n.optionName(entry, entry.id))
            self.materialValues[#self.materialValues + 1] = entry.id
        end
        self.material.selected = 1
        self.variant:setEnabled(#variants > 0)
        self.material:setEnabled(#materialOptions > 0)
    end
    function KBWCatalog:new(selected, base)
        local o = setmetatable({}, self)
        o.variant = ISComboBox:new(); o.material = ISComboBox:new()
        o.selected = selected; if base then selected.__base = base end
        return o
    end

    KBWPlanningCatalog = {}
    KBWPlanningCatalog.__index = KBWPlanningCatalog
    local function optionName(option, fallback)
        if not option then return fallback or "" end
        if option.__kbwDefaultLabel then return option.__kbwDefaultLabel end
        return I18n.optionName(option, fallback or option.id or "")
    end
    local function append(target, source)
        source = source or {}
        for index = 1, #source do target[#target + 1] = source[index] end
    end
    local function defaultOption(label) return { id = "", __kbwDefaultLabel = label } end
    local function restoreIndex(options, wantedId, fallback) return 1 end
    function KBWPlanningCatalog:rawSelectedStage() return nil end
    function KBWPlanningCatalog:selectedVariant() return "" end
    function KBWPlanningCatalog:selectedMaterial() return "" end
    function KBWPlanningCatalog:refreshFinishChoices() end
    function KBWPlanningCatalog:label(i) return optionName(self.variantOptions[i], tostring(i)) end
    -- verbatim from PlanningCatalog.lua
    function KBWPlanningCatalog:refreshOptionChoices(keepOptions)
        local definition = self.owner and self.owner.selectedBuildable
        local rawStage = self:rawSelectedStage()
        local base = Groups.resolveDefinition(definition, rawStage)
        local previousVariant = keepOptions and self:selectedVariant() or ""
        local previousMaterial = keepOptions and self:selectedMaterial() or ""
        self.variantOptions = { defaultOption(getText("IGUI_KBW_DefaultVariant")) }
        append(self.variantOptions, base and base.variants or {})
        self.materialOptions = {}
        if not (base and base.materialRequired == true) then
            self.materialOptions[1] = defaultOption(getText("IGUI_KBW_DefaultMaterial"))
        end
        append(self.materialOptions, base and base.materialOptions or {})
        if #self.materialOptions == 0 then
            self.materialOptions[1] = defaultOption(getText("IGUI_KBW_DefaultMaterial"))
        end
        self.variantIndex = restoreIndex(self.variantOptions, previousVariant, 1)
        self.materialIndex = restoreIndex(self.materialOptions, previousMaterial, 1)
        self:refreshFinishChoices()
    end
    function KBWPlanningCatalog:new(sel)
        local o = setmetatable({}, self); o.owner = { selectedBuildable = sel }; return o
    end
end

function mkdef(id, names) local v = {} for i = 1, #names do v[i] = { id = names[i], label = names[i] } end return { id = id, variants = v } end
function catalogTexts(sel, base)
    local c = KBWCatalog:new(sel, base)
    c:refreshVariantMaterialControls()
    local out = {}
    for i = 1, #c.variant.options do out[#out + 1] = c.variant:getOptionText(i) end
    return table.concat(out, ",")
end
function planningTexts(sel)
    local c = KBWPlanningCatalog:new(sel)
    c:refreshOptionChoices(false)
    local out = {}
    for i = 1, #c.variantOptions do out[#out + 1] = c:label(i) end
    return table.concat(out, ",")
end
'''
L.execute(MOCK)
g = L.globals()
fails = []
def check(name, got, want):
    ok = got == want
    print("%s %-44s %r" % ("PASS" if ok else "FAIL", name, got))
    if not ok: fails.append(name)

def run(code): return L.execute(code)

def load_ours():
    src = open(path, encoding="utf-8").read()
    L.execute("local f = assert(load(...)); f()", src) if False else g.load(src)()

# load order 1: Knox already defined when our file loads
run("defineKnox()")
load_ours()
PB, EB, OTHER = "community.dylan.rf02.punching_bag", "community.dylan.rf02.exercise_ball", "community.other.thing"
run('pb = mkdef("%s", {"black"}); eb = mkdef("%s", {"blue","yellow"}); ot = mkdef("%s", {"x","y"})' % (PB, EB, OTHER))
check("catalog punching bag", run("return catalogTexts(pb)"), "Red,black")
check("catalog exercise ball", run("return catalogTexts(eb)"), "Pink,blue,yellow")
check("catalog other piece", run("return catalogTexts(ot)"), "Default,x,y")
check("planning punching bag", run("return planningTexts(pb)"), "Red,black")
check("planning exercise ball", run("return planningTexts(eb)"), "Pink,blue,yellow")
check("planning other piece", run("return planningTexts(ot)"), "Default,x,y")
# grouped card: selected is a group, resolved base is the piece
run('grp = { id = "group.x", __base = pb }')
check("catalog grouped card (resolved base)", run("return catalogTexts(grp, pb)"), "Red,black")
# idempotence: second install + OnGameStart must not double-wrap
load_ours(); run("fireGameStart()")
run("n = 0; local orig = KBWCatalog.refreshVariantMaterialControls")
check("catalog after reinstall", run("return catalogTexts(pb)"), "Red,black")
check("planning after reinstall", run("return planningTexts(eb)"), "Pink,blue,yellow")
check("flag on both classes", run("return KBWCatalog.__kbwcVariantDefaultLabel == true and KBWPlanningCatalog.__kbwcVariantDefaultLabel == true"), True)
# wrapped exactly once: count calls of the original
run('''
defineKnox()
calls = 0
local o1 = KBWCatalog.refreshVariantMaterialControls
KBWCatalog.refreshVariantMaterialControls = function(self) calls = calls + 1; return o1(self) end
''')
for _ in range(3): load_ours()
run("fireGameStart(); fireGameStart()")
run('local c = KBWCatalog:new(pb); c:refreshVariantMaterialControls()')
check("original called once after 3 loads + 2 starts", run("return calls"), 1)

# load order 2: Knox class not yet defined at load (loaded later by require at OnGameStart)
run("KBWCatalog = nil; KBWPlanningCatalog = nil; local pending = defineKnox")
run("package.loaded['KnoxBuildworks/UI/Catalog'] = nil")
run('''
package.preload["KnoxBuildworks/UI/Catalog"] = function() defineKnox(); return KBWCatalog end
package.preload["KnoxBuildworks/UI/PlanningCatalog"] = function() return KBWPlanningCatalog end
''')
load_ours(); run("fireGameStart()")
check("late Knox load: catalog", run("return catalogTexts(eb)"), "Pink,blue,yellow")
check("late Knox load: planning", run("return planningTexts(pb)"), "Red,black")

# robustness: Knox changed (options not a table, no selected, getText missing key) must not raise
run("defineKnox()"); load_ours()
ok = run('''
local c = KBWCatalog:new(pb); c.variant = {clear=function() end, addOption=function() end}; c.material = c.variant
c.variant.setEnabled = function() end
local ok1 = pcall(function() c:refreshVariantMaterialControls() end)
local p = KBWPlanningCatalog:new(pb); p.refreshFinishChoices = function() error("boom") end
local ok2 = not pcall(function() p:refreshOptionChoices(false) end)  -- original's own error still propagates
local c2 = KBWCatalog:new(nil); local ok3 = pcall(function() c2.selected = nil; c2:refreshVariantMaterialControls() end)
return ok1 and ok2 and ok3
''')
check("robust against missing pieces", ok, True)
TEXTS_OFF = run('TEXTS.IGUI_KBW_Variant_PunchingBag_Red = nil; return catalogTexts(pb)')
check("missing translation keeps Default", TEXTS_OFF, "Default,black")

# IG_UI texts still written
import name_tooltip_pass as N
t = N.variant_label_texts([{"id": PB, "variants": [{"labelKey": "IGUI_KBW_Variant_PunchingBag_Black"}]},
                           {"id": EB, "variants": [{"labelKey": "IGUI_KBW_Variant_ExerciseBall_Blue"}, {"labelKey": "IGUI_KBW_Variant_ExerciseBall_Yellow"}]}])
check("IG_UI texts", sorted(t.items()), sorted({"IGUI_KBW_Variant_PunchingBag_Red": "Red", "IGUI_KBW_Variant_PunchingBag_Black": "Black",
      "IGUI_KBW_Variant_ExerciseBall_Pink": "Pink", "IGUI_KBW_Variant_ExerciseBall_Blue": "Blue", "IGUI_KBW_Variant_ExerciseBall_Yellow": "Yellow"}.items()))
print("\n%d failure(s)" % len(fails))
print("lua file:", path)
sys.exit(1 if fails else 0)
