-- One event, one object traversal, fixed sprite scope. No timers or network calls.
local Health = require "WorldEssentialsPatchHealth"
local G = { bySprite = {}, failures = 0 }
local slots = {}
local hooked=false
local communityLoad
-- Restrict registration to the exact scope certified by Java LoadGridGate.
local allowed = { tv = {}, tabletop = {}, heat = {} }
for _,name in ipairs({"edit_ddd_RUS_decor_house_01_12","edit_ddd_RUS_decor_house_01_13","edit_ddd_RUS_decor_house_01_14","edit_ddd_RUS_decor_house_01_15","edit_ddd_RUS_decor_house_01_4","edit_ddd_RUS_decor_house_01_5","edit_ddd_RUS_decor_house_01_6","edit_ddd_RUS_decor_house_01_7","industry_tterika_01_0","industry_tterika_01_1","industry_tterika_01_2","industry_tterika_01_3","industry_tterika_01_4","industry_tterika_01_5","industry_tterika_01_6","industry_tterika_01_7"}) do allowed.heat[name] = true end
for _,name in ipairs({"DylansRandomFurniture02_36","DylansRandomFurniture02_37","DylansRandomFurniture02_38","DylansRandomFurniture02_39","KBWCommunityIceShell_176","KBWCommunityIceShell_177","KBWCommunityIceShell_178","KBWCommunityIceShell_179","KBWCommunityIceShell_180","KBWCommunityIceShell_181","KBWCommunityIceShell_205","KBWCommunityIceShell_206","KBWCommunityIceShell_264","KBWCommunityIceShell_265","KBWCommunityIceShell_266","KBWCommunityIceShell_267","KBWCommunityIceShell_268","KBWCommunityIceShell_269","KBWCommunityTVScreens_32","KBWCommunityTVScreens_33","KBWCommunityTVScreens_34","KBWCommunityTVScreens_35","WECommunity_DylansRandomFurniture02_36","WECommunity_DylansRandomFurniture02_37","WECommunity_DylansRandomFurniture02_38","WECommunity_DylansRandomFurniture02_39"}) do allowed.tv[name] = true end
for _,name in ipairs({"KBWCommunityIceShellB_0","KBWCommunityIceShellB_1","KBWCommunityIceShellB_10","KBWCommunityIceShellB_11","KBWCommunityIceShellB_12","KBWCommunityIceShellB_13","KBWCommunityIceShellB_18","KBWCommunityIceShellB_19","KBWCommunityIceShellB_2","KBWCommunityIceShellB_20","KBWCommunityIceShellB_21","KBWCommunityIceShellB_3","KBWCommunityIceShellB_4","KBWCommunityIceShellB_5","KBWCommunityIceShellB_6","KBWCommunityIceShellB_64","KBWCommunityIceShellB_65","KBWCommunityIceShellB_7","KBWCommunityIceShellB_72","KBWCommunityIceShellB_73","KBWCommunityIceShellB_74","KBWCommunityIceShellB_75","KBWCommunityIceShellB_8","KBWCommunityIceShellB_9","KBWCommunityIceShell_336","KBWCommunityIceShell_337","KBWCommunityIceShell_338","KBWCommunityIceShell_339","KBWCommunityIceShell_340","KBWCommunityIceShell_341","KBWCommunityIceShell_342","KBWCommunityIceShell_343","KBWCommunityIceShell_344","KBWCommunityIceShell_345","KBWCommunityIceShell_346","KBWCommunityIceShell_347","KBWCommunityIceShell_348","KBWCommunityIceShell_349","KBWCommunityIceShell_350","KBWCommunityIceShell_351","KBWCommunityIceShell_352","KBWCommunityIceShell_353","KBWCommunityIceShell_354","KBWCommunityIceShell_355","KBWCommunityIceShell_356","KBWCommunityIceShell_357","KBWCommunityIceShell_358","KBWCommunityIceShell_359","KBWCommunityIceShell_360","KBWCommunityIceShell_361","KBWCommunityIceShell_362","KBWCommunityIceShell_363","KBWCommunityIceShell_364","KBWCommunityIceShell_365","KBWCommunityIceShell_366","KBWCommunityIceShell_367","KBWCommunityIceShell_368","KBWCommunityIceShell_369","KBWCommunityIceShell_370","KBWCommunityIceShell_371","KBWCommunityIceShell_380","KBWCommunityIceShell_381","KBWCommunityIceShell_382","KBWCommunityIceShell_383","KBWCommunityIceShell_384","KBWCommunityIceShell_385","KBWCommunityIceShell_386","KBWCommunityIceShell_387","KBWCommunityIceShell_390","KBWCommunityIceShell_391","KBWCommunityIceShell_394","KBWCommunityIceShell_395","KBWCommunityIceShell_396","KBWCommunityIceShell_397","KBWCommunityIceShell_398","KBWCommunityIceShell_399","KBWCommunityIceShell_400","KBWCommunityIceShell_401","KBWCommunityIceShell_402","KBWCommunityIceShell_403","KBWCommunityIceShell_404","KBWCommunityIceShell_405","KBWCommunityIceShell_408","KBWCommunityIceShell_409","KBWCommunityIceShell_410","KBWCommunityIceShell_411","KBWCommunityIceShell_412","KBWCommunityIceShell_413","KBWCommunityIceShell_414","KBWCommunityIceShell_415","KBWCommunityIceShell_416","KBWCommunityIceShell_417","KBWCommunityIceShell_418","KBWCommunityIceShell_419","KBWCommunityIceShell_420","KBWCommunityIceShell_421","KBWCommunityIceShell_430","KBWCommunityIceShell_431","KBWCommunityIceShell_432","KBWCommunityIceShell_433","KBWCommunityIceShell_434","KBWCommunityIceShell_435","KBWCommunityIceShell_436","KBWCommunityIceShell_437","KBWCommunityIceShell_442","KBWCommunityIceShell_470","KBWCommunityIceShell_471","KBWCommunityIceShell_472","KBWCommunityIceShell_473","KBWCommunityIceShell_474","KBWCommunityIceShell_475","KBWCommunityIceShell_476","KBWCommunityIceShell_477","KBWCommunityIceShell_478","KBWCommunityIceShell_479","KBWCommunityIceShell_480","KBWCommunityIceShell_481","KBWCommunityIceShell_482","KBWCommunityIceShell_492","KBWCommunityIceShell_493","KBWCommunityIceShell_494","KBWCommunityIceShell_495","KBWCommunityIceShell_500","KBWCommunityIceShell_501","KBWCommunityIceShell_502","KBWCommunityIceShell_503","KBWCommunityIceShell_504","KBWCommunityIceShell_505","KBWCommunityIceShell_506","KBWCommunityIceShell_507","KBWCommunityStore_111","KBWCommunityStore_112","KBWCommunityStore_113","KBWCommunityStore_114","KBWCommunityStore_115","KBWCommunityStore_116","KBWCommunityStore_117","KBWCommunityStore_118","KBWCommunityStore_119","KBWCommunityStore_120","KBWCommunityStore_125","KBWCommunityStore_126","KBWCommunityStore_127","KBWCommunityStore_128","KBWCommunityStore_153","KBWCommunityStore_154","KBWCommunityStore_155","KBWCommunityStore_156","KBWCommunityStore_179","KBWCommunityStore_22","KBWCommunityStore_23","KBWCommunityStore_38","KBWCommunityStore_39","KBWCommunityTVScreens_32","KBWCommunityTVScreens_33","KBWCommunityTVScreens_34","KBWCommunityTVScreens_35","KBWTikiTownPolish_36","KBWTikiTownPolish_37","blackwood5_40","blackwood5_44","blackwood5_45","blackwood5_47","blackwood6_60","blackwood7_24","blackwood7_25","blackwood7_26","blackwood7_61","kitchen_misc_tk_01_0","kitchen_misc_tk_01_1","kitchen_misc_tk_01_2","kitchen_misc_tk_01_24","kitchen_misc_tk_01_25","kitchen_misc_tk_01_26","kitchen_misc_tk_01_27","kitchen_misc_tk_01_28","kitchen_misc_tk_01_29","kitchen_misc_tk_01_3","kitchen_misc_tk_01_30","kitchen_misc_tk_01_31","tikitown-props-14_0","tikitown-props-14_1","tikitown-props-14_104","tikitown-props-14_105","tikitown-props-14_12","tikitown-props-14_13","tikitown-props-14_14","tikitown-props-14_15","tikitown-props-14_2","tikitown-props-14_23","tikitown-props-14_27","tikitown-props-14_28","tikitown-props-14_29","tikitown-props-14_3","tikitown-props-14_30","tikitown-props-14_31","tikitown-props-14_4","tikitown-props-14_5","tikitown-props-14_6","tikitown-props-14_7","tikitown-props-14_90","tikitown-props-14_91","tikitown-props-14_92","tikitown-props-14_93"}) do allowed.tabletop[name] = true end
function G.register(key, names, fn)
    if type(fn) ~= "function" or not allowed[key] then return false end
    for name in pairs(names) do if not allowed[key][name] then return false end end
    -- Replace this slot rather than append: repeated loading cannot duplicate work.
    slots[key] = fn
    if not hooked and Events.LoadGridsquare then Events.LoadGridsquare.Add(communityLoad);hooked=true end
    for name in pairs(names) do
        local routes = G.bySprite[name]
        if not routes then routes = {}; G.bySprite[name] = routes end
        routes[key] = true
    end
    return true
end
communityLoad=function(sq)
    local objects = sq and sq:getObjects()
    if not objects then return end
    for i = 0, objects:size()-1 do
        local object = objects:get(i)
        local sprite = object and object:getSprite()
        local routes = sprite and G.bySprite[sprite:getName()]
        if routes then
            for key in pairs(routes) do
                local fn = key and slots[key]
                if fn then
                    local ok = pcall(fn, object, "LoadGridsquare")
                    if not ok then
                        G.failures = G.failures + 1
                        Health.counter("Community square repair", "failures", 1)
                        if G.failures == 1 then
                            print("[WorldEssentials][Community] square repair failed; further failures counted in health report")
                        end
                    end
                end
            end
        end
    end
end
G.onSquare = communityLoad
if isClient and isClient() then WEGridCommunityCallback=communityLoad;WEGridCommunityNames=G.bySprite end
-- Registration is demand-driven by G.register.
Health.set("Community square repair", "OK", "Single load callback; Fixed sprite allowlist; isolated failures; event-driven dispatch")
return G
