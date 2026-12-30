# Suggested fix (UNTESTED): Server Economy accepts building-mod computers

**Status: not run in game.** Syntax-checked and tested against a Lua mock only (see "Test" below).
Re-applied onto Server Economy (Workshop 3728629828) as installed after its latest update: Steam `timeupdated` 1797740890,
manifest 6131401069819299032. First written against manifest 127542718296118314 (2026-11-28); the two checks it changes are unchanged
in structure (`HZEconomyClient.lua` grew by 142 bytes elsewhere). Files touched: `HZEconomyComputerAccess.lua`
(shared) and `HZEconomyClient.lua` (client). Diff: `computers.diff`. Patched files are under `42/`.

## Problem
A computer is recognised by sprite name only: `appliances_com_01_72` to `79`. This check exists twice:
`HZEconomyComputerAccess.validComputer` (shared, used by the server through `at` / `nearby` / `hasAccess`)
and `isPoweredComputerObject` (local function in `HZEconomyClient.lua`, used by the context menu).
Computers added by building mods use other sprite names and have no computer flag, so they never count.

## What the change does
- Adds one shared registry, the global table `HZEconomyExtraComputerSprites` (sprite name -> true), and
  `HZEconomyComputerAccess.isComputerSpriteName(name)`: true for the registry or the vanilla 72..79 range.
- `validComputer` (server and shared) and `isPoweredComputerObject` (client) both call
  `isComputerSpriteName`, so they cannot disagree.
- Public functions: `HZEconomyComputerAccess.registerComputerSprite(name)` and
  `registerComputerSprites(list)`. Bad input (non-string, nil, not a table) is ignored.
- The file registers a built-in list (below) at load. Delete lines to trim it.
- Unchanged: non-PvP zone, powered (grid or generator), safehouse (server side). The client check still
  does not test the safehouse, as before; the server does.

## How World Essentials can register its own
The registry is a plain table, so load order does not matter and no guard against a missing economy
mod is needed beyond creating the table:

```lua
-- any WE shared Lua file
HZEconomyExtraComputerSprites = HZEconomyExtraComputerSprites or {}
HZEconomyExtraComputerSprites["industry_tterika_01_32"] = true
```

or, when the function exists (guarded):

```lua
if HZEconomyComputerAccess and HZEconomyComputerAccess.registerComputerSprites then
    HZEconomyComputerAccess.registerComputerSprites({ "industry_tterika_01_32", "industry_tterika_01_33" })
end
```
(The function form only works if the economy file has loaded first; the table form always works.)

## Sprite list
Names are the ones the game places, as shipped in World Essentials (checked in our WE work copy and
the Community test bundle; they match).

| Piece | Sprites |
|---|---|
| TikiTown Wall-Mounted Computer | `industry_tterika_01_32`, `_33` |
| Dylan Beige PC with Green Screen | `KBWCommunityIceShellB_0` to `_3` |
| Dylan Compact All-in-One Computer | `KBWCommunityIceShell_390`, `_391` |
| Dylan Beige Retro Computer | `KBWCommunityIceShell_380`, `_381` |
| Dylan Beige Desktop Computer | `KBWCommunityIceShell_494`, `_495` |
| Dylan White Compact Computer | `KBWCommunityIceShell_492`, `_493` |
| Dylan Gray Computer Unit | `KBWCommunityIceShell_504`, `_505` |
| Dylan Beige Computer (Rear View) | `KBWCommunityIceShell_506`, `_507` |

Left out (dev can add):
- Sci-Fi Laptop Table (`WECommunity_DylansFutureRoom01_16` to `19`): a plain table, there is no laptop on it (the name is misleading).
- Server Rack (`KBWCommunityIceShell_422`, `_423`), Control Console (`_496`, `_497`), Monitoring Station
  (`_264` to `_267`), Monitoring Bank (`_268`, `_269`): equipment or panels, not a user terminal.
- Black Game Console (`_386`, `_387`), Game Console (Orange Cartridge) (`_384`, `_385`): game consoles.
- Printer (`_382`, `_383`), Flatbed Scanner (`_432`, `_433`), Black Fax Machine (`_408`, `_409`),
  Electronic Keyboard (`_410`, `_411`), MRI Scanner: peripherals or other devices.

## Why no tile-property check
Not added. A property such as `CustomName = Computer` would also match other pieces and mods' decoration
(and I could not confirm the properties of vanilla `appliances_com_01_72..79` and ours from the tile
definitions here). An explicit list is predictable and the dev can review it. A property check can be
layered on later through the same `isComputerSpriteName`.

## Test (mock only)
Patched shared file loaded under lupa with `next = nil`; the client function was extracted from the patched
file and run against the same mock objects. 36 cases, all as expected: vanilla 72/79 true, 71/80 false;
our wall computer and IceShell / IceShellB computers true; game console and unknown sprite false; no power
false; PvP zone false; no safehouse false on the server (client does not check it, as before); sprites
registered through the table or either function true. Not tested: real game objects, multiplayer, load order
inside the game, the sandbox `enabled` flag.
