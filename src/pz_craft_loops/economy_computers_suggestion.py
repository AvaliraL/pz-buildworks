# -*- coding: utf-8 -*-
"""Suggested change for Server Economy (Workshop 3728629828): computers built by our packs count as an economy terminal.
Re-applied (2026-12-?? update of Server Economy, manifest 6131401069819299032; first written against 127542718296118314, 2026-11-28) onto
the INSTALLED files, so the patched copies in pz-buildworks/suggested/server-economy-computers always sit on the current version:
  * shared HZEconomyComputerAccess.lua: registry table HZEconomyExtraComputerSprites + isComputerSpriteName + registerComputerSprite(s),
    built-in list of our computers, validComputer calls isComputerSpriteName.
  * client HZEconomyClient.lua: isPoweredComputerObject calls the same function.
Writes the two patched files under suggested/.../42/media/lua, computers.diff (git diff of installed -> patched), and runs the lupa mock test
(next removed). Nothing under Steam is touched. Usage: python economy_computers_suggestion.py
"""
import os
import re
import subprocess
import sys

ECO = r"C:\Program Files (x86)\Steam\steamapps\workshop\content\108600\3728629828\mods\Server Economy\42\media\lua"
OUT = r"c:\Users\josep\Kiro\pz-buildworks\suggested\server-economy-computers"
GIT = os.path.join(sorted(os.path.join(os.environ["LOCALAPPDATA"], "GitHubDesktop", d) for d in os.listdir(os.path.join(os.environ["LOCALAPPDATA"], "GitHubDesktop")) if d.startswith("app-"))[-1],
                   "resources", "app", "git", "cmd", "git.exe")

# Our computers (sprite names as World Essentials ships them; checked against the work copy by _computer_scan.py). One entry per piece.
COMPUTERS = [
    ("TikiTown Wall-Mounted Computer (2 facings)", ["industry_tterika_01_32", "industry_tterika_01_33"]),
    ("Dylan Beige PC with Green Screen (4 facings)", ["KBWCommunityIceShellB_%d" % i for i in range(4)]),
    ("Dylan Compact All-in-One Computer", ["KBWCommunityIceShell_390", "KBWCommunityIceShell_391"]),
    ("Dylan Beige Retro Computer", ["KBWCommunityIceShell_380", "KBWCommunityIceShell_381"]),
    ("Dylan Beige Desktop Computer", ["KBWCommunityIceShell_494", "KBWCommunityIceShell_495"]),
    ("Dylan White Compact Computer", ["KBWCommunityIceShell_492", "KBWCommunityIceShell_493"]),
    ("Dylan Gray Computer Unit", ["KBWCommunityIceShell_504", "KBWCommunityIceShell_505"]),
    ("Dylan Beige Computer (Rear View)", ["KBWCommunityIceShell_506", "KBWCommunityIceShell_507"]),
]


def block():
    lines = [
        "-- ===== SUGGESTED CHANGE (untested in game): extra computer sprites =================",
        "-- Besides vanilla appliances_com_01_72..79, any sprite name in this registry counts as a",
        "-- computer. The registry is a plain global table, so a mod may also fill it directly",
        "-- (HZEconomyExtraComputerSprites[\"my_sprite_01_3\"] = true) regardless of load order, or call",
        "-- the functions below. The client menu check uses A.isComputerSpriteName too, so client and",
        "-- server always agree. All other rules (power, safehouse, non-PvP) stay in the callers.",
        "HZEconomyExtraComputerSprites = HZEconomyExtraComputerSprites or {}",
        "function A.registerComputerSprite(name)",
        "    if type(name) == \"string\" and name ~= \"\" then HZEconomyExtraComputerSprites[name] = true end",
        "end",
        "function A.registerComputerSprites(list)",
        "    if type(list) ~= \"table\" then return end",
        "    for _, name in ipairs(list) do A.registerComputerSprite(name) end",
        "end",
        "function A.isComputerSpriteName(name)",
        "    name = tostring(name or \"\")",
        "    if HZEconomyExtraComputerSprites[name] == true then return true end",
        "    local index = tonumber(name:match(\"^appliances_com_01_(%d+)$\"))",
        "    return index ~= nil and index >= 72 and index <= 79",
        "end",
        "",
        "-- Built-in list: computers from the Knox Buildworks / World Essentials building packs",
        "-- (decoration pieces that carry no computer flag). Trim as you like. One block per piece.",
        "A.registerComputerSprites({",
    ]
    for name, sprites in COMPUTERS:
        lines.append("    -- " + name)
        lines.append("    " + ", ".join('"%s"' % s for s in sprites) + ",")
    lines += [
        "    -- Left out on purpose: game consoles, printers, scanner, fax, keyboard, server rack, control console, monitoring",
        "    -- stations and the Dylan \"Sci-Fi Laptop Table\" (WECommunity_DylansFutureRoom01_16..19, a plain table with no laptop on it).",
        "})",
        "-- ===================================================================================",
        "",
    ]
    return "\n".join(lines)


def read(p):
    raw = open(p, "rb").read().decode("utf-8")
    nl = "\r\n" if "\r\n" in raw else "\n"
    return raw.replace("\r\n", "\n"), nl


def patch_shared(txt):
    anchor = "A.message = "
    i = txt.index(anchor)
    j = txt.index("\n", i) + 1
    txt = txt[:j] + "\n" + block() + txt[j:]
    old = ('    local index = tonumber(tostring(name):match("^appliances_com_01_(%d+)$"))\n'
           '    if not index or index < 72 or index > 79 then return false end\n')
    assert txt.count(old) == 1, "validComputer sprite check not found / not unique"
    return txt.replace(old, "    if not A.isComputerSpriteName(name) then return false end\n")


def patch_client(txt):
    old = ('    local index = tonumber(tostring(spriteName or ""):match("^appliances_com_01_(%d+)$"))\n'
           '    if not index or index < 72 or index > 79 then\n')
    assert txt.count(old) == 1, "isPoweredComputerObject sprite check not found / not unique"
    new = ('    -- Suggested change: same sprite list as the server (HZEconomyComputerAccess), incl. registered sprites.\n'
           '    if not HZEconomyComputerAccess.isComputerSpriteName(spriteName) then\n')
    return txt.replace(old, new)


def write(p, txt, nl):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, "wb").write(txt.replace("\n", nl).encode("utf-8"))


FILES = (("shared/HZEconomyComputerAccess.lua", patch_shared), ("client/HZEconomyClient.lua", patch_client))


def build():
    diff = []
    for rel, fn in FILES:
        txt, nl = read(os.path.join(ECO, rel.replace("/", os.sep)))
        out = fn(txt)
        write(os.path.join(OUT, "42", "media", "lua", rel.replace("/", os.sep)), out, nl)
    # computers.diff: installed -> patched, paths a/42/media/lua/... as before
    for rel, _fn in FILES:
        a = os.path.join(ECO, rel.replace("/", os.sep))
        b = os.path.join(OUT, "42", "media", "lua", rel.replace("/", os.sep))
        r = subprocess.run([GIT, "diff", "--no-index", "--ignore-cr-at-eol", "-U3", "--", a, b], capture_output=True, text=True, encoding="utf-8")
        t = r.stdout.replace("\r\n", "\n")
        t = re.sub(r"^diff --git .*\n(?:index .*\n)?", "", t, flags=re.M)
        t = re.sub(r"^--- .*$", "--- a/42/media/lua/" + rel, t, count=1, flags=re.M)
        t = re.sub(r"^\+\+\+ .*$", "+++ b/42/media/lua/" + rel, t, count=1, flags=re.M)
        diff.append(t)
    open(os.path.join(OUT, "computers.diff"), "w", encoding="utf-8", newline="\n").write("".join(diff))


TEST_LUA = r'''
next = nil
local results = {}
local function check(ok, msg) results[#results + 1] = (ok and "ok   " or "FAIL ") .. msg end
-- mocks
local nonPvp, sandbox = true, { enabled = true }
HZEconomyShared = {
    isPointInNonPvpZone = function() return nonPvp end,
    isInNonPvpZone = function() return nonPvp end,
    isNearPoint = function() return false end,
    getSandbox = function() return sandbox end,
}
local powered, safehouse = true, true
SafeHouse = { getSafeHouse = function() if safehouse then return {} end return nil end }
function require() end
local function obj(name)
    local sq = { getX = function() return 10 end, getY = function() return 10 end, getZ = function() return 0 end,
                 hasGridPower = function() return powered end, haveElectricity = function() return false end }
    return { getSprite = function() return { getName = function() return name end } end, getSquare = function() return sq end }
end
dofile_shared()
local A = HZEconomyComputerAccess
check(A.validComputer(obj("appliances_com_01_72")) and A.validComputer(obj("appliances_com_01_79")), "vanilla 72 and 79 are computers")
check(not A.validComputer(obj("appliances_com_01_71")) and not A.validComputer(obj("appliances_com_01_80")), "vanilla 71 and 80 are not")
for _, n in ipairs(EXPECTED) do check(A.validComputer(obj(n)), n .. " is a computer") end
for _, n in ipairs(NOT_COMPUTERS) do check(not A.validComputer(obj(n)), n .. " is NOT a computer") end
check(not A.validComputer(obj("some_other_01_5")), "unknown sprite is not")
powered = false
check(not A.validComputer(obj("industry_tterika_01_32")), "no power: not valid")
powered = true; nonPvp = false
check(not A.validComputer(obj("industry_tterika_01_32")), "PvP zone: not valid")
nonPvp = true; safehouse = false
check(not A.validComputer(obj("industry_tterika_01_32")), "no safehouse: not valid (server side)")
safehouse = true
A.registerComputerSprite("mymod_01_3"); check(A.validComputer(obj("mymod_01_3")), "registerComputerSprite")
A.registerComputerSprites({ "mymod_01_4", 5, "" , "mymod_01_6" })
check(A.validComputer(obj("mymod_01_4")) and A.validComputer(obj("mymod_01_6")), "registerComputerSprites (bad entries ignored)")
A.registerComputerSprites(nil); A.registerComputerSprite(nil); A.registerComputerSprites("x")
HZEconomyExtraComputerSprites["table_form_01_1"] = true
check(A.validComputer(obj("table_form_01_1")), "filling the table directly works")
-- client function, extracted from the patched client file, run against the same mocks
instanceof = function() return false end
HZ = HZEconomyShared
local chunk = assert(load(CLIENT_FN .. "\nreturn isPoweredComputerObject"))
local isPowered = chunk()
check(isPowered(obj("appliances_com_01_75")), "client: vanilla 75")
check(isPowered(obj("KBWCommunityIceShell_494")), "client: our Beige Desktop")
check(not isPowered(obj("KBWCommunityIceShell_386")), "client: game console is not")
powered = false
check(not isPowered(obj("KBWCommunityIceShell_494")), "client: no power")
return table.concat(results, "\n")
'''


def mock_test():
    import lupa
    L = lupa.LuaRuntime(unpack_returned_tuples=True)
    shared = open(os.path.join(OUT, "42", "media", "lua", "shared", "HZEconomyComputerAccess.lua"), encoding="utf-8").read()
    client = open(os.path.join(OUT, "42", "media", "lua", "client", "HZEconomyClient.lua"), encoding="utf-8").read()
    i = client.index("local function isPoweredComputerObject(obj)")
    j = client.index("\nend\n", i) + 5
    L.globals().SHARED_SRC = shared
    L.globals().CLIENT_FN = client[i:j]
    L.globals().EXPECTED = L.table_from([s for _n, ss in COMPUTERS for s in ss])
    L.globals().NOT_COMPUTERS = L.table_from(["KBWCommunityIceShell_386", "KBWCommunityIceShell_387", "KBWCommunityIceShell_382",
                                              "WECommunity_DylansFutureRoom01_16", "WECommunity_DylansFutureRoom01_19",
                                              "KBWCommunityIceShell_422", "KBWCommunityIceShell_496"])
    L.execute("function dofile_shared() assert(load(SHARED_SRC))() end")
    return L.execute(TEST_LUA)


if __name__ == "__main__":
    build()
    res = mock_test()
    print(res)
    print("FAILURES:", res.count("FAIL"))
    sys.exit(1 if "FAIL" in res else 0)
