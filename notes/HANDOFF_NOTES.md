# Hand-off `handoff-2026-11-10-detailing-sinks`

Compare: `we-baseline-2026-11-10...handoff-2026-11-10-detailing-sinks`. The baseline is your merged
WE (installed 2026-11-10, Steam manifest 8104864525325359112), so the diff only shows what's new
since your merge. The previous notes are archived in `notes/HANDOFF_NOTES_2026-11-08.md`.

**Not in this hand-off (held for your MP review, as you asked):** the Electrical Cabinet Generator and
the workbench built-in tools. We stopped building them for WE: no definition, items, icons, Rotate
Lua, bench Lua or labels. Your merged file 38 / file 56 are unchanged apart from the md5 reorder.

**Your consolidation is respected.** Our builds no longer produce the per-submod OverlayGuard,
MultiPart, Pickup, StageInfo or TikiTown TableTop Lua. Your `WorldEssentialsBuildworks*.lua` and
`KBWCommunity_TableTop.lua` are untouched, and so are your `mod.info` files. The translation keys you
added (`Tooltip_KBWCB_WallCorner`, `Tooltip_KBWCB_WallWindow` in TikiTown) are kept.

**mod.info:** no new lines needed.

**Spray Paint matches your merge.** Loot distribution only; we dropped our item weight override
(follow-up tag `handoff-2026-11-10-spraypaint-match`).

## 1. TikiTown: wall paint, cladding and trim (NEW files 43 / 44)

- `43_tikitown_wall_paint_cladding.json` (860): the four tterika detailing sheets (interior paint /
  wallpaper, exterior brick / stone / wood / siding). Each colour row has 10 pieces in one card:
  - lower panel, its corner and end cap
  - top band, its corner and end cap
  - window and door-frame panels
  - the two door-frame edge halves

  Category "Wall Paint & Cladding". Names come from the art ("Teal Paint Lower Panel",
  "Red Brick Cladding ...").
- `44_tikitown_wall_trim.json` (231): the two tterika trim sheets (baseboards, chair rails, crown,
  wainscot panels, corner trim). Category "Wall Trim".
- Costs:
  - paint: paintbrush + the nearest vanilla paint
  - wallpaper: a wallpaper roll
  - cladding: the matching TikiTown wall recipe, scaled to the piece
  - trim: 1/4 of the wood wall recipe
- Tiles:
  - The paint/cladding sheets carry `WallOverlay` but mostly no `attached*` facing, so KBW would
    place them as loose objects. They use OUR copies with the facing added by position, in new
    tilesets `KBWTikiTownDetail1..3`.
  - Those tilesets go into the existing `kbwtikitown_walloverlays` tiles file and pack; existing
    sprite names are unchanged.
  - The trim sheets already carry facings, so the pack's own tiles are used.
- Confirmed in game (single player).

## 2. TikiTown: overlay corners are dismantlable thumpables (file 39, also used by 43 / 44)

- Corner pieces now build with `canPassThrough: false` (`isThumpable` stays false), so KBW makes
  them an IsoThumpable instead of a prop.
- Why: inside a PhunInteriors room the sledgehammer is blocked, and vanilla Dismantle only works on a
  thumpable, so corners couldn't be removed there.
- A corner only builds where both walls exist, so it blocks nothing new. End caps and pillars stay props.

## 3. TikiTown: depth for our copied tiles (NEW `common/media/` folder)

- `common/media/tileDepthTextureAssignments.txt` gives each copied tile vanilla's own wall preset
  for its role (W face `preset_depthmaps_01_4`, N `_5`, corner `_6`, end cap `_7`), the same
  presets vanilla uses for `walls_interior_detailing_01`. Without it the copies had no depth at all:
  Drazion's pack doesn't assign the lower-wall block we copy, and the copies have new names.
- `common/media/tileGeometry.txt` is the minimal VERSION 2 stub the engine needs before it reads a
  mod's `common/media`.

## 4. Community: hand-pump sinks (NEW file 71)

- The five Knox VE counter-top sinks (Beige, White, Industrial, Dark Industrial, Chrome) as
  "<Sink> (Hand Pump)". They give water like your Large Water Tank: no plumbing or mains.
  One card, "Hand Pump Sinks", under Appliances / Bathroom Fixtures.
- Stage `"well": true` (Knox's well system), so the server's Knox well settings apply. In the
  default mode the water is endless.
- Cost: your Large Water Tank recipe (`worldessentials.kbw.camping_01_64`).
- Tiles: our copies of `fixtures_sinks_01` 0-11 / 16-23 in the ice-shell tileset at fixed slots
  48-67 (water 999999, no `waterPiped`, vanilla's own depth). Vanilla sinks and map sinks are
  untouched.
- Confirmed in game (single player).

## 5. Reinforced bookshelves (capacity 100, military-crate cost; same rule as the counters)

- TikiTown (5): In-Wall Bookshelf, Tall Bookshelf (Walnut, Oak, Charcoal, White).
- Community (14):
  - In-Wall Bookshelf, two Bookstore Shelves, Store Bookshelf
  - five Bookcases and their five in-wall Wall Shelves

  The secret-entrance bookshelves are doors, so they're excluded.

## 6. Community: "Grey" -> "Gray" (vanilla spelling, names only)

## 7. All definition files are written in md5(id) order (big but data-neutral diff)

- KBW's `Registry:list()` uses Kahlua's recursive quicksort. With 43/44 added, the files as written
  would have reached depth 472 in the WE layout. That is the same "Stack overflow" in
  `partition_comp` that stopped KBW loading at 482 on 2026-11-08.
- With every file md5-ordered the depth is 20-85, about what KBW + VE produce alone (83). It stays low
  if any file is dropped (26), in random load orders (37) and at twice the content (27).
- Menu order is unchanged.

## For the KBW dev (FYI)

- `notes/DEV_BUG_REPORT_attached_sprite_redraw.md`:
  - Wall-overlay sprites attached by KBW don't appear, or draw in the wrong order, until the area
    reloads. `AttachedSprites.attach` / `remove` never call `invalidateRenderChunkLevel`.
  - This affects file 39 panels and 43/44. The pieces are built and saved; leaving the area and
    coming back shows them.

## Test status

- Confirmed in game (single player, test bundle):
  - files 43/44
  - corner thumpables
  - hand-pump sinks
  - Gray names
- Built and checked only:
  - the reinforced bookshelves, apart from the shared counter rule
  - the md5 reorder (simulated)
- Not tested: multiplayer.
- Known: the KBW redraw issue above.

---

# Hand-off 2026-11-12 (tag handoff-2026-11-12-ladders-tvs)

Compare: https://github.com/AvaliraL/pz-buildworks/compare/we-baseline-2026-11-10...handoff-2026-11-12-ladders-tvs

## 8. Climbable ladders (B42 ladder mechanic). NEW TikiTown file 45, NEW Community file 72

- **How the game does it:** everything runs off the tile flags `ladderN/S/E/W`. The Java code handles the menu option ("Climb Ladder" / "Climb Down Ladder"), the animation and the sounds, so there is no Lua.
- **TikiTown `45_tikitown_ladders.json`:** "Rusted Iron Ladder", faces W/N.
  - Drazion's tterika sewer ladder (`location_sewer_tterika_01_0/1`) uses the old sheet-rope flags (`climbSheetW/N`).
  - It is built from our copies `KBWTikiTownLadders_0/1`. These are in the existing `KBWTikiTownWallOverlays` pack and in `kbwtikitown_walloverlays.tiles`, appended last.
  - The copies swap the sheet-rope flags for `ladderW/ladderN` + `BlocksPlacement` + `forceFade`, and drop the moveable keys.
  - Depth = vanilla's sewer ladder (`location_sewer_01_32/33`) in `common/media/tileDepthTextureAssignments.txt`.
  - The pack tiles are unchanged.
- **Community `72_kbwcb_ladders.json`:** one "Ladders" card with Wooden Ladder, Rusted Metal Ladder and Steel Ladder.
  - Sprites: the vanilla `carpentry_02_84-87` and `industry_railroad_05_20/21/56/57` and `_36/37/58/59`. Nothing built these before.
  - These are vanilla tiles, so no tile work was needed.
- **Placement and cost:**
  - Stairs / Ladders. Object block = WE's Sewer Ladders.
  - `requiresFloor: false`, so a second ladder can stand over the open square above the first.
  - Metal cost = WE Sewer Ladders - Style 2 (read from WE). Wood = hammer + saw, 3 planks, 6 nails, Woodwork 3.
  - WE's landing-floor callback is not used.
- **New tooltip key:** `Tooltip_KBWCB_Ladder`.
- **Test status:** climbing CONFIRMED in game (single player, test bundle, 2026-11-12). All ladders work: TikiTown Rusted Iron Ladder plus the Wooden, Rusted Metal and Steel Ladders.
- **Wall requirement (added after that test; tested against mocks only, NOT yet in game):**
  - Every ladder in files 45 and 72 now needs a wall. Its stage `callbacks.onIsValid` is `KBWLadderGuard.OnIsValid`.
  - The check reads the ladder's wall edge from its tile (`ladderW/N/E/S`, `attached*` as fallback). That edge needs a wall, window wall or door wall. E/S edges = the next square's W/N wall.
  - Ladder tops use `KBWLadderGuard.OnIsValidTop`: a ladder must be on the square directly below.
  - KBW's own `needToBeAgainstWall` wasn't usable: for these non-WallObject tiles it only looks at the square's own W/N wall, so every E/S ladder would be refused.
- **NEW Lua, one per submod:** `media/lua/shared/KBWCommunity_LadderGuard.lua` and `KBWTikiTown_LadderGuard.lua`. They have the same code and define the global once. They are generated by `ladders.py` and are not WE-owned files.

## 9. Community: Dirkies decor-house pieces. NEW file 63, more in file 72

All tiles come from `edit_ddd_RUS_decor_house_01`.

- **Iron Ladder (file 72, "Ladders" card, level 4):** tiles 16-19 are one ladder shown in its 4 wall orientations.
  - The pack tiles use the sheet-rope flags (`climbSheet*`). Our copies use the ladder flags `ladderW/N/S/E`, plus attached, Facing and Steel.
- **Iron Ladder Top (file 72, level 5):** tiles 96-99, a decoration for the open square above a ladder.
  - The copies drop the pack's `climbSheetTop*` flags and `BlocksPlacement`. The piece is walk-through and not climbable.
  - Pack tile 99 is flagged W but drawn E, so the copy uses E.
- **Blue / Green Metal Drawer Cabinet (file 63):** pack tiles 0-3 / 8-11, used as they are.
  - KBW keeps the tile's container type, which is the pack's `postbox` (capacity 20).
- **Red Wall Cabinet (file 63):** tiles 100-103.
  - On the pack these are a free-standing solid block with no container.
  - Our copies are `MoveType=WallObject` on their wall edge and not solid, so the cabinet can hang over counters or fridges. Storage comes from the definition: counter, 20.
  - Placement uses `needToBeAgainstWall`.
- **Where the copies live:** `KBWCommunityIceShell_72..83`, after the pump sinks. That means no new pack, tiledef or mod.info line. Depth uses the Community pack's own depth cells for the source tiles.
- **Cost:** metal pieces cost the same as the Dirkies Blue Rolling Tool Cabinet. The ladder top is cheap (1 metal bar, MetalWelding 2).
- **Tooltip key:** new `Tooltip_KBWCB_LadderTop`.
- **Test status:** Iron Ladder + Iron Ladder Top CONFIRMED in game (2026-11-12). Drawer cabinets and Red Wall Cabinet: built and checked only.

## 10. Community: Caged Ladder (file 72, own "Caged Ladder" card)

- **Source:** Dirkies `edit_ddd_RUS_industry_crane_01` tiles 72-77. There are three pieces, each on the W and N walls (the pack has no S/E art):
  - bottom 72/77
  - middle 73/76
  - top 74/75
- **Bottom and Middle** are climbable.
  - The pack uses `climbSheetW/N` + `solidtrans`. Our copies use `ladderW/N` and are not solid, like vanilla ladders.
  - Stack Middle pieces for more floors.
- **Top** is the cage ring for the open square above the last ladder. It is a decoration: walk-through, not climbable.
- **Copies:** `KBWCommunityIceShell_84..89`, with depth from the pack's own `DEPTH_edit_ddd_RUS_industry_crane_01.png`.
  - `kbw_tilepatch.DECOR_COPIES` now lists every decor copy (decor house + crane) in index order.
- **Cost:** Bottom and Middle = WE Sewer Ladders cost. Top = ladder-top cost.
- **Test status:** CONFIRMED in game (single player, test bundle, 2026-11-12). Tested over several floors: climbing up and down, stacked Middles, and the Top ring.

## 11. Community: Dirkies window decor (NEW file 64, 26 pieces)

All pieces come from `fixtures_details_ddd_01`, tiles 0-47.

- **Exterior window trim (tiles 0-31):** 4 cards (Arched, Round-Top, Corniced, Ornate Header and Sill), each in White / Gray / Charcoal / Terracotta. W and N facings.
  - The pack tiles are `MoveType=WindowObject`, which KBW's native-type detection builds as a curtain.
  - Our copies `KBWCommunityIceShell_90..121` are plain wall overlays: `WallOverlay` + `attachedW/N`, no MoveType. They are placed with `kind: overlay` + `needToBeAgainstWall`, like files 43/44.
  - Which window each style matches is unknown, so check the fit in game.
- **Window Planters (tiles 32-39):** one card with Empty, Shrubs, Ivy and Potted Plants. These are pack tiles (`WallObject` + attached) placed against a wall. They are not solid.
  - `requiresFloor: false` so they can hang on upper floors.
- **Potted Plants (tiles 40-47):** one card.
  - Marigold Pot and Pink Flower Basket have W/N facings.
  - Tiles 42-45 are four different plants with one facing each. The pack pairs them as two items, but the art differs.
  - All are walk-through floor decorations.
- **Costs:**
  - Trim: hammer, 2 planks, 2 nails, Woodwork 2.
  - Planters: hammer, 2 planks, 4 nails (+2 dirt-bag uses when planted).
  - Pots: 1 clay pot + 1 dirt-bag use.
- **New tooltip keys:** `Tooltip_KBWCB_WindowTrim`, `_WindowPlanter`, `_PottedPlant`.
- **Known:** overlays are subject to the KBW attached-sprite redraw bug.
- **Duplicate sheet:** Drazion's `tikitown_walls_details_04` is the same art as `fixtures_details_ddd_01` (tiles 0-55 pixel-identical). Only the Community copy is built. The TikiTown twin is deliberately skipped to avoid duplicate menu entries.
- **Test status:** built and checked only.

## 12. Community: rest of the Dirkies medical sheet (NEW file 65) + reinforced default

**Source:** `location_community_medical_ddd_01`. File 40 already covered 8-13, 16-19 and 28-31.

**Pieces:**
- **Teal / Red Medical Locker (0-3 / 4-7):** one locker storage, 40 (Reinforced 100). The 4-slot idea was dropped by the user: it would need a new multi-container mechanism.
- **Hospital Push Cart (14-15):** shelves 20.
- **Lab Specimen Cabinet (36-37):** medicine 20.
- **Large Industrial Sinks card (20-23)**, four versions, all with counter storage underneath:
  - Plumbed: KBW VE Industrial Sink recipe, 20.
  - Reinforced: crate cost, 100.
  - Hand Pump: our water copies `KBWCommunityIceShell_122..125`, `well: true`, WE Large Water Tank cost, 20.
  - Hand Pump, Reinforced: crate + tank cost added together, 100.
- **Wheelchair (24-27):** our chair copies `KBWCommunityIceShell_126..129` (`bed` + `chair<dir>` + `BedType`, like vanilla chairs) so Rest sits you in it.
  - NEW `common/media/seating.txt` in the Community submod, with the pack's own seat positions re-keyed to the copies.
- **Lab Equipment card:**
  - Lab Centrifuge (32-33) and Lab Analyzer (34-35): walk-through decorations.
  - MRI Scanner (42-47): one 2x3 piece, single orientation. Layout read from the art: rows `[43,45] [42,46] [44,47]`.

**Reinforced by default (new rule):** every new container is tagged `reinforce`, so it also gets a "(Reinforced)" version (crate cost, 100).
- Applied here and to file 63 (both drawer cabinets, the red wall cabinet).

**New tooltip keys:** `Tooltip_KBWCB_StorageSink*`, `_PumpStorageSink*`, `_Chair`, `_MedicalEquipment`.

**Test status:** built and checked only.

## 13. TikiTown: rest of tikitown-props-14 (file 38, +4 pieces)

These tiles sit at the bottom of the sheet, past a large empty gap, and were missed the first time.

- **Floor Bird Cage (85/86 + 88/89):** 2 tiles, 2 facings.
  - E = 86 over 85 (runs N-S).
  - S = 88 beside 89 (runs E-W).
  - The pack has no SpriteGridPos, so the joins were composited from the art.
- **Reptile Terrarium (90-93):** 4 facings, table-top. The pack tile's `lightswitch` + `LightRadius` make it a switchable light.
- **Wire Pet Cage (pack "Possum Cage"):** 2 tiles, 1 facing (95 over 94).
- **Mahjong Game (104/105):** 2 facings, table-top.
- **Costs:** first pass.
- **Test bundle:** today's pieces are forced In Progress (`INPROGRESS_ID_PREFIXES`). This includes their reinforced variants, which the `.reinforced` = Completed rule would otherwise have marked done.
- **Test status:** built and checked only.

## 14. TikiTown: Barrel Planters (NEW file 46)

- **Source:** `vegetation_ornamental_tterika_01`, the whole sheet: 8 plants in small wooden barrels, all in one "Barrel Planters" card.
- **Pieces:** White / Pink / Red / Yellow Rose, plus four bushes named from the art: Purple, Yellow Flowering, Light Green, Dark Green.
- **Tiles:** pack tiles as they are. One sprite each, since the barrels are round and need no rotation. They are walk-through, matching the tile (no solid flags).
- **Cost:** hammer, 3 planks, 4 nails, 2 dirt-bag uses, Woodwork 2.
- **New tooltip key:** `Tooltip_KBWCB_BarrelPlanter`.
- **Test status:** built and checked only.

## 15. Fixes after the first in-game pass (2026-11-12)

- **Table-top height ("floats at counter height on the floor"):** the fix is the sprite list in WE's own `KBWCommunity_TableTop.lua`.
  - **WE-OWNED FILE CHANGED** in our work copy: `World Essentials (base, our files only)/42/media/lua/shared/KBWCommunity_TableTop.lua`. 12 new `SPRITES` lines; nothing else touched.
  - Added sprites:
    - `tikitown-props-14_90..93` (terrarium) and `_104/105` (Mahjong): these have the pack's table-top flags.
    - `KBWCommunityIceShell_130..135`: new copies of the medical centrifuge / analyzer / specimen cabinet (32-37). Their art is drawn at counter height but the pack gives no table-top flags, so the copies get the desk mic's `IsTableTop` + `IsSurfaceOffset` + `Surface=29`.
  - From now on, every new table-top piece goes on that list (`kbw_tilepatch.sync_we_tabletop_sprites`, run by the Community builder).
- **Blue / Green Metal Drawer Cabinets:** the pack draws them raised. They are now built on copies `KBWCommunityIceShell_136..143`:
  - art moved down 58 px to the floor (depth cells moved with it);
  - crate-style stacking: `IsStackable` + `IsTable` + `Surface=32`, so exactly 3 high under vanilla's 96 limit.
- **MRI Scanner:** rows corrected from the user's in-game screenshot (first and last rows swapped). North to south: `44 47 / 43 45 / 42 46`.
- **Test status:** built and checked only. To be re-checked in game.

## 16. File 64 fixes after the in-game check (2026-11-12)

- **Fit:** the window trim and the window planters both belong to the **Window Frame-Tall** window shape, in any colour. User-confirmed in game; the tooltips say so.
- **Window trim:** works in game.
- **Window Planters could not be placed.**
  - Cause: the pack tiles are movable `WallObject`s, which WE builds through its native wall-attachment path, and that path refuses window walls.
  - Fix: now built on overlay copies `KBWCommunityIceShell_144..151` (`WallOverlay` + attached flag; no MoveType / IsMoveAble), placed like the trim.
- **Potted Plants + Flower Basket looked raised.**
  - Cause: the pack draws them against the west / north wall edge.
  - Fix: now built on copies `KBWCommunityIceShell_152..159` with the art centred on the square, art bottom at y 228 (depth cells moved with it). They have no wall attachment, and the pack's stray pixel above every pot is removed.
- **Test bundle:** files 63-65 keep their KBW cards (`COMM_KEEP_GROUPS`), so "Potted Plants" reviews as the single card it ships as. In the WE build it always was one card.
- **TikiTown:** everything that was In Progress is confirmed by the user: props-14 bird cage / terrarium / pet cage / Mahjong, and the barrel planters (file 46).
- **Test status:** the planter and pot copies are built and checked only.

## 17. Community: Dylan pegboard gun racks (NEW file 66, second attempt)

- **Source:** `DarthGunStore` 8-15. Two racks, each 2 tiles wide, with N and W facings:
  - rack 1: N = 8+9, W = 11 over 10.
  - rack 2: N = 12+13, W = 15 over 14.
  - The joins were composited from the art.
- **Why the first attempt failed:** the pack tiles are `MoveType=WallObject` + `WallOverlay`. Vanilla types those as a "WallOverlay" moveable, so WE's ConstructionPlan builds them as a bare sprite attached to the wall, with no object and no storage.
- **Fix:** copies `KBWCommunityIceShell_160..167` without `WallOverlay`. They become plain wall objects with the pack's own `metal_shelves` container (10) on each tile.
- **Fill overlays:**
  - The pack's overlays (16-23) are copied as `KBWCommunityIceShell_168..175`. Using our own names keeps them clear of the dylanstiles tiledef clash.
  - They are registered for the copies in a NEW Lua, `media/lua/server/Items/KBWCommunity_GunRackOverlays.lua` (the vanilla `getContainerOverlays():addOverlays`, the same call the pack's `WorldFiller_dylan.lua` uses).
- **Card and cost:** one "Gun Racks" card, plus Reinforced versions by the default rule (100 per tile). Cost = the Dirkies Metal Wall Shelves.
- **Test status:** built and checked only.

## 18. Community: Dylan Future Room extras (NEW file 67)

**Source:** `DylansFutureRoom01`. The pack gives these tiles no properties at all, and WE's isolated `WECommunity_DylansFutureRoom01` only covers the viewscreens. So every piece is built on our copies `KBWCommunityIceShell_176..198`. The south-facing-only pieces also get a mirrored east-facing copy (whole-tile flip, depth cell flipped with it).

**Pieces:**
- **Wall Screen TV (22 west wall / 23 north wall):** vanilla TV flags (`IsoType=IsoTelevision`, `signal=tv`) like the Dylan wall TVs.
  - Generated screens `KBWCommunityTVScreens_12..17`, appended.
  - **WE-OWNED FILE CHANGED:** two new rows in our work copy of `KBWCommunity_TVScreens.lua` (`SCREENS` table), via `kbw_tilepatch.sync_we_tv_screens`.
- **Black / White Future Fridge (30 / 31 + mirrors):** vanilla 1-tile fridge flags (fridge + freezer). Built as the normal fridge TIER ladder in **file 70** (not 67), one card per colour:
  - tiers 60/30, 80/40, 100/50: shell + unit for the upper two, KBW VE White Refrigerator recipe ladder (`align_appliance_costs.FUTURE_FRIDGES`).
  - Shells are our inert copies `KBWCommunityIceShell_199..202`.
  - No Reinforced version: a reinforced version takes the crate cost and would drop the compressor.
- **Black / White Metal Cabinet (37 / 38 + mirrors):** counter storage 20.
- **Black / White Metal Upper Cabinet (35 / 36 + mirrors):** same flags as the Dirkie upper cabinets (`WallObject` + `IsHigh` + attached + `solidtrans` + container), so they can hang over counters and fridges.
- **Black Modern Couch (40-47):** 2 tiles, 4 facings (joins composited from the art). It uses the vanilla Red Comfy couch flags and seat positions per tile, and the seats are added to our `common/media/seating.txt`.
- **Future Planter (49).**

**Reinforced:** all cabinets get Reinforced versions by the default rule.

**Test status:** built and checked only.

## 19. Wall-mounted cabinets + log-spam fix (2026-11-12, after the in-game check)

- **Blue / Green Metal Drawer Cabinets (file 63):** they are wall-mounted mailbox banks at mid height. Moving them to the floor (section 15) still floated.
  - Copies `KBWCommunityIceShell_136..143` keep the pack art in place.
  - They are now `MoveType=WallObject` + `attached<edge>` (from the tile's Facing: S->N, E->W, N->S, W->E) + `solidtrans`, like the confirmed Dirkie upper cabinets.
  - Placement: `needToBeAgainstWall`. The stacking flags are gone.
- **Lab Specimen Cabinet (file 65):** also wall-mounted at mid height.
  - It was floating and showed texture trouble at the base as a table-top piece.
  - Same wall-mount treatment on its copies `_134/_135`.
  - Removed from WE's `KBWCommunity_TableTop.lua` list again (the sync now also drops our own stale entries).
- **Log spam ("couldn't find item medical_03"):** the pack's `CustomItem=medical_01/02/03` on 32-37 points at items that don't exist. All our 32-37 copies drop `CustomItem`.
- **Test status:** built and checked only.

## 20. TikiTown: entertainment pieces (NEW file 47)

- **Source:** `tikitown_entertainment_01`. Joins come from the pack's SpriteGridPos; composites were checked.
- **Stripper Poles (0 / 1):** one card, pack tiles.
- **Neon signs:** built on our copies, new tileset `KBWTikiTownEntertainment_0..10`, APPENDED to `kbwtikitown_walloverlays.tiles` / the `KBWTikiTownWallOverlays` pack (no new mod.info lines).
  - Why copies: the pack tiles are WallOverlay moveables, which WE builds as bare sprites attached to the wall, so their light could never work. The copies drop `WallOverlay` and keep the pack's `lightswitch` + light colour/radius, so they build as real light switches (on/off, need power).
  - The signs:
    - "Cheeky" (18+19, north wall)
    - "18+ XXX" (22, west wall)
    - Red Legs (23, north wall + mirrored west-wall copy)
    - Ladies Legs (29 over 28, west wall + mirrored north-wall pair)
    - "GIRLS" (31 over 30, west wall; no mirror because of the text)
  - Depth for the mirrors: the wall preset of their attach flag.
- **Hanging Bead Curtain (45 / 46):** pack tiles. The pack calls it a "Door" but gives it no door flags and no open art, so it stays the walk-through hanging decoration the pack defines. It does not block movement or sight.
- **New tooltip keys:** `Tooltip_KBWCB_NeonSign`, `_BeadCurtain`, `_StripperPole`.
- **Test status:** built and checked only.

## 21. File 65: Lab Centrifuge + Lab Analyzer removed (user, 2026-11-12)

- **Removed:** both pieces, because of texture issues in game. The "Lab Equipment" card now holds only the MRI Scanner.
- **Copies:** their copies `KBWCommunityIceShell_130..133` stay in the tileset unused, so that the fixed indices of every later copy don't shift.
- **Table-top list:** both are off WE's `KBWCommunity_TableTop.lua` list again.

## 22. File 67: Future upper cabinets no longer block the square below (2026-11-12)

- **Symptom (user, in game):** nothing could be built under a Future Metal Upper Cabinet. The couch and the low cabinets were refused.
- **Cause:** the copies carried `solidtrans`. KBW refuses any solid / BlocksPlacement piece on a square that is already solid (`Placement.lua`, solid-on-solid check).
- **Fix:** copies `KBWCommunityIceShell_182..185` are now like the vanilla overhead cabinets: movable high `WallObject` + attached + container, with no solid flags. They still go over counters and fridges (KBW's high-wall-object rule).
- **Known:** the Dirkie Upper Cabinets (file 35, pack tiles) carry `solidtrans` and have the same limit. Build the piece below first.
- **Test status:** tested in game (user, 2026-11-12). The Future floor cabinets now place against a wall, and the earlier "can't be placed against a wall" report was this blocking upper cabinet.

## 23. File 63: Red Wall Cabinet had no storage (2026-11-12)

- **Symptom (user, in game):** neither the cabinet nor its Reinforced version had storage.
- **Cause:** the copies `KBWCommunityIceShell_80..83` are attached, non-solid wall objects. KBW builds those through vanilla moveable placement, which only creates the containers the tile itself declares. The definition's `container` block alone does nothing on that path.
- **Fix:** the copies now carry `container=counter` + `ContainerCapacity=20` (+ `IsMoveAble`). The definition still sets the capacity: 20, Reinforced 100.
- **Audit:** no other copy with a definition container has this gap.
- **Test status:** built and checked only.

## 24. Cost rule: a metal base costs half its reinforced version (user, 2026-11-12)
Many metal base pieces cost more than their "(Reinforced)" sibling (e.g. kbwve.extended.metal =
3 sheet metal + 2 pipes + 4 screws vs the crate's 2 small sheets + 2 sheets + 1 scrap).
`counter_variants.halve_metal_bases` (run by `add_variants`) now gives every base whose cost is metal
and that has a `<id>.reinforced` sibling the sibling's actual cost at half: amounts and drainable uses
halved, rounded up, at least 1; tools unchanged. The base keeps its own skills and knowledge gate.
Result: SmallSheetMetal 1, SheetMetal 1, ScrapMetal 1, BlowTorch 2 uses, WeldingRods 2 uses + mask.
Wood bases are unchanged. 29 bases changed: Community 40 (1), 41 (2), 42 (1), 63 (3), 65 (4),
66 (2), 67 (4); TikiTown 36 (12). The Large Industrial Sink (Hand Pump) is set in dirkies_medical.py
to half of its reinforced version (crate + tank). The plain sink keeps its plumbing cost (no metal).
Built and checked: 159 pairs in the test bundle, no base costs more metal than its sibling.
NOT tested in game.

## 25. Future Room couch: depth fixed (2026-11-12)
In game the couch drew over a resting player (backrest hid the body). The copies (iceshell
190-197) used the pack's `DEPTH_DylansFutureRoom01` cells, but their seat positions are the vanilla
Red Comfy couch's (`furniture_seating_indoor_01` 0-7). Their depth cells are now the vanilla couch's
too (same tiles as `FR_COUCH_SRC`, from `DEPTH_furniture_seating_indoor_01.png`). Built and checked:
8/8 cells identical to vanilla. NOT tested in game.

## 26. Future Room fridge tiers: Completed in the test bundle (user confirmed in game, 2026-11-12)

## 27. File 47: Stripper Pole is one piece with two orientations (user, 2026-11-12)
Before, the two pack tiles were two styles: `entertainment_pole_1` / `_2`, grouped as "Stripper Poles".
Now they are one buildable `worldessentials.tikitown.entertainment_pole`, with faces W =
`tikitown_entertainment_01_0` and N = `_1`. The pack gives the tiles no `Facing`, so this mapping is
our choice. The group is removed. Built and checked. NOT tested in game.

## 28. File 65: MRI Scanner works as a bed; tiles 45 and 46 swapped (user, 2026-11-12)
- **Layout (3rd in-game correction):** rows north to south are now `44 47 / 43 46 / 42 45`.
- **Bed:** the patient table is the west column of the two south rows, medical 42 (foot, south) and
  43 (head, north). Those tiles are now our copies `KBWCommunityIceShell_203` / `_204`, appended to
  `DECOR_COPIES` as kind "bed" (`kbw_tilepatch.MED_MRI_BED`).
- **Copy flags:** the vanilla single bed tile with the same role (`furniture_bedding_01_0` foot /
  `_1` head): `bed`, `BedType=averageBed`, `Facing=S`, `SpriteGridPos` 0,1 / 0,0, GroupName "MRI",
  CustomName "MRI Scanner". The moveable / pick-up keys are removed. So Rest / Sleep should lie the
  player N/S.
- **Seating:** our seating.txt copies the vanilla bed's seat positions for these two tiles, keeping
  only the `E` position, so a seated player should face east.
- **Unchecked:** the vanilla seat heights are for a normal bed, and the MRI table may sit higher.
- **Test status:** built and checked. NOT tested in game.

## 29. File 47: gaps in the built "Cheeky" and "GIRLS" neon signs (user, in game 2026-11-12)
- **Symptom:** once built, part of the lettering was missing at the tile join (Cheeky: "Ch eeky").
  The placement ghost was fine, because it draws without depth.
- **Cause:** every neon copy used a vanilla wall depth preset (`preset_depthmaps_01_4` / `_5`), but
  the art overhangs the preset's wall slab. Cheeky tile 19 reaches 16 px into the x0 square, and
  GIRLS tile 30 reaches past its edge. Art pixels with no depth are hidden. The pack never hit this
  because a WallOverlay draws with its host wall's depth.
- **Fix:** tileset `KBWTikiTownEntertainment` now has its own
  `common/media/depthmaps/DEPTH_KBWTikiTownEntertainment.png`, written by
  `tikitown_wall_overlays.write_own_depth`. Each cell is the tile's wall preset (picked from its
  attach flag), with the preset's wall plane extended under every overhanging art pixel. The plane is
  a least-squares fit, about 0.5/255 mean error. The 11 tiles no longer appear in
  `tileDepthTextureAssignments.txt`.
- **Check:** 586 pixels filled, 0 art pixels left without depth.
- **Test status:** built and checked. NOT tested in game.

## 30. Future couch: gaps after the depth fix (user, in game 2026-11-12)
- **Symptom:** after note 25 the couch showed small texture gaps, like the neon signs (note 29).
- **Cause:** the Future art pokes 4-48 px per tile past the vanilla couch's depth shape (cushion and
  arm edges, some detached from the shape). Art pixels with no depth are hidden.
- **Fix:** `kbw_tilepatch._fill_depth_holes` gives each such pixel the depth of the nearest covered
  pixel. It grows through the whole cell, and only the art holes take the grown value. It runs on
  the couch cells (190-197) and on kinds in `FILL_DEPTH_KINDS` (now "bed": MRI 203/204, 7 px).
  Check: 0 art pixels without depth on those tiles. Built and checked, NOT tested in game.
- **Found, not changed (pieces already confirmed or pack-identical):** other iceshell copies whose
  depth (the pack's own cells) leaves art uncovered:
  - ladder tops 76-79: 530-1023 px
  - centred pots 152-159: about 1300-1800 px
  - drawer cabinets 136-139: 109-161 px
  - crane ladders 84-87: 9-184 px
  - pump sinks, wheelchair, trim, planters, gun racks: 1-94 px
  Most of these holes are the same on the pack's own map tiles. If any of them shows gaps in game,
  add its kind to `FILL_DEPTH_KINDS`.

## 31. MRI bed: Rest sat the player on the ground; menu said "MRI MRI Scanner" (user, in game 2026-11-12)
- **Rest:** vanilla `ISWorldObjectContextMenu.onRest` paths to a seat position. If none is reachable,
  `onRestPathFailed` sits the player on the ground beside the object. We kept only the vanilla bed's
  `E` position (for "seated facing east"), but its stand square is the solid pedestal column east of
  the table, so it could never be reached. Now both vanilla positions `W` + `E` are kept
  (`MRI_SEAT_SIDES`). The reachable W side seats the player facing west, since a seat faces away from
  the bed. Facing east would need the east squares walkable.
- **Name:** the menu shows "<GroupName> <CustomName>". CustomName is now "Scanner" (GroupName "MRI").
- **Test status:** built and checked. NOT tested in game.

## 32. Test bundle: all TikiTown is Completed (user, 2026-11-12)
`TT_COMPLETED` now includes 47 (entertainment). The bundle has no "TikiTown - In Progress" entries left.

## 33. File 65: Lab Specimen Cabinet removed for now (user, 2026-11-12)
Neither the table-top version nor the wall-mounted version looked right. The card and its reinforced
sibling are gone. Copies `KBWCommunityIceShell_134/135` stay in the tileset (fixed indices), unused.

## 34. Future fridges: the door screen is a working TV (user, 2026-11-12)
- **Copies:** fridge copies `KBWCommunityIceShell_178-181` (black / white + mirrors) also carry the
  vanilla TV flags: `IsoType=IsoTelevision`, `signal=tv`, `TV`, `CustomItem=Base.TvWideScreen`.
  `IsMoveAble` and the pick-up keys are removed.
- **How it builds:** KBW `NativeObjectTypes` maps the IsoType to "television", so the build makes an
  IsoTelevision. KBW's `initializeSpriteContainers` then calls
  `createContainersFromSpriteProperties`, so the fridge + freezer come from the same tile flags, as
  for map fridges.
- **Why CustomItem:** `IsoWaveSignal.init` clones its TV device data from `CustomItem` (checked in
  the bytecode). Without it the device is a blank `DeviceData`.
- **Why not movable:** a vanilla pick-up would return that TV item instead of the fridge, so the
  fridge is not movable, like our wall TVs.
- **Shells:** the shells (199-202) drop the TV keys (`_FRIDGE_TV_KEYS`).
- **Screens:** generated like the wall TVs, appended to `_PACK_TVS` (`FR_FRIDGE_TV_QUADS`): screen
  tiles `KBWCommunityTVScreens_18..29`. Black 30 uses the left face (vanilla S series), white 31 the
  right face (E). The mirrors flip.
- **WE-owned Lua:** `sync_we_tv_screens` added the 4 rows to WE's `KBWCommunity_TVScreens.lua` in
  our work copy. The WE dev must take those rows.
- **Collision:** that Lua clears `movedThumpable` (for the walk-through wall TVs). The fridge keeps
  `solidtrans`, so it stays solid.
- **Test bundle:** the Future fridges are back under "Community - In Progress".
- **Test status:** built and checked; the screen fit was checked on a composite. NOT tested in game.
  To check: the fridge/freezer still cool on power, the TV turns on and shows broadcasts, the tier
  capacities, and dismantling.

## 35. MRI seats placed on the table (user, in game 2026-11-12, round 2)
- **Symptom:** with the vanilla bed seats copied (note 31), the player sat floating west of the
  table, facing west, on both tiles.
- **Cause:** the MRI table is not bed-sized. Measured from the assembled art (pedestal base,
  table-top edges, with the vanilla mattress as height reference), it is about 0.58 tile wide,
  centred at x ≈ 0.84 of the west column (spans x 0.55-1.13). Its south end is at the piece's south
  edge, and its top is about 1.2x the mattress height.
- **New seats:** `kbw_tilepatch.MRI_SEATS`, written by `_seat_block`. seating.txt
  `translate = x height y` (x 10000), tile units from the tile centre, +x east, +y south;
  id = the direction the seated player faces. Front approach only, like vanilla's bed seats.
  - foot (203, medical 42): `S` 0.34 / 0.41 / 0.33, sits on the south end facing south.
  - middle (204, medical 43): `W` 0.21 / 0.42 / 0 and `E` 0.47 / 0.41 / 0. Rest picks the reachable
    seat nearest the player.
- **Why E never triggers:** E's stand square is the pedestal column. KBW sets
  `blockAllTheSquare` / `canPassThrough` per buildable, not per tile, so that square stays blocked
  and in practice the middle tile seats you facing west.
- **First seat id:** `SeatingManager.getFacingDirection` returns the first seat's id, so S is first on
  the foot tile and W first on the middle tile (as vanilla's head tile).
- **Fine-tuning:** heights and insets are estimates from the art. B42's debug Tile Geometry Editor
  can adjust seats live if needed.
- **Test status:** built and checked; the seats were projected on the art. NOT tested in game.

## 36. Future couch: dithered seam between the two tiles (user, in game 2026-11-12, after note 30)
- **Symptom:** a dithered strip, with the ground showing through, along the join of the two couch
  tiles.
- **Cause:** the vanilla couch depth cells also hold the floor and shadow under the vanilla couch,
  at ground depth. 141-317 px per tile of the Future art lie past the vanilla couch shape, on that
  floor-only depth, so they z-fought the ground.
- **Fix:** `_mask_depth` keeps vanilla depth only where the vanilla couch art
  (`furniture_seating_indoor_01_<n>`, extracted from Tiles2x.pack) is drawn. `_fill_depth_holes`
  then gives every other Future art pixel the depth of the nearest couch-body pixel.
- **Check:** 0 art px without depth. The few px that still equal the floor value are within 1-2 px
  of the couch body, at the base where body and floor meet.
- **Test status:** built and checked. NOT tested in game.

## 37. Future couch: the real seam cause; art re-cut like vanilla (user, in game 2026-11-12, after note 36)
- **Symptom:** a dithered strip at the join persisted after note 36. The ghost, drawn without depth,
  was fine.
- **Cause:** the pack's two tiles of each couch OVERLAP: about 1,480-1,740 px are drawn by BOTH tiles.
  They also split the art away from the square boundary (60-260 px of each tile lie on the other
  tile's vanilla area). Each tile is depth-sorted on its own square, so the shared pixels z-fought
  each other.
- **Fix:** `kbw_tilepatch.couch_recut_art`.
  1. Composite each pair as the ghost draws it (back tile first).
  2. Give every pixel to ONE tile: the one the vanilla Red Comfy couch
     (`furniture_seating_indoor_01_<n>`) draws there, else the nearest such tile, and always a tile
     whose frame contains it.
  The copies 190-197 ship that art. Their depth is the vanilla cell masked to the vanilla art
  (note 36), filled from the couch body.
- **Check (shipped pack):** 0 overlap px per pair. Each pair composites to exactly the original
  picture (max diff 0). 0 art px without depth. Test bundle and WE work pack + depth are identical.
- **Test status:** NOT tested in game.

## 38. Future TV fridges: confirmed in game; their cost now includes a TV's parts (user, 2026-11-12)
- **Status:** the door-screen TV works in game (note 34). The Future fridges are back under
  "Community - Completed" in the test bundle.
- **Cost:** every Future fridge working unit (black / white, 60 / 80 / 100) also costs the Wall
  Screen TV's parts: 6 Electronics Scrap, 1 Small Sheet Metal, 2 Electric Wire. These come from
  `align_appliance_costs._add_tv_cost`, read from `community.dylan.rf02.tv_crt_premium` so the two
  stay in sync, and are added as stage inputs next to the tier's material group.
- **Not repeated:** the TV's screwdriver, which the material group already lists. The TV's
  Electricity 2 is below every tier's Electricity (4-6).
- **Unchanged:** the shells, and all other fridges.
- **Test status:** built and checked. The cost change is NOT tested in game.

---

# Hand-off 2026-11-13: rugs, Ranger Station signs, neon light fix, clean pump-sink water
Tag `handoff-2026-11-13-rugs-signs-sinks`. Minor update. Everything was tested in game by the user:
- **39** TikiTown rugs (new file 48), **40** Ranger Station signs (new file 49).
- **41c** Hand-pump sinks give clean water (`waterPiped` restored on the 24 pump-sink tiles; still
  infinite).
- **43** Neon signs 18+, GIRLS and Ladies Legs now build as real lights (below).
- Card title `IGUI_WETiki_barrel_planters_group` added (it was missing for the barrel planters
  shipped on 2026-11-12).
NOT included: 41 / 41b furnace experiments (test bundle only), 42 StageInfo fix (user: not this
time), the Dirkies drawer-cabinet rotation offsets the rotation pass now finds (not tested).

## 39. TikiTown rugs (NEW file 48, tikitown_rugs_01) (user, 2026-11-12)
- **Floral rugs** (Light Green / Dark Red / Yellow and Black): each colour's 12 tiles are two 2x3
  rugs, one laid N/S and one laid E/W (read from the art, checked by compositing). They are built as
  a **Straight** and a **Corner** piece with 4 orientations each, one card per colour, so players
  lay out any shape.
  - Offsets inside a colour block (start tile 4 / 6 / 10, row step 8):
    - Straight: N +33, E +9, S +32, W +8 (the border side).
    - Corner, clockwise: N = NW +16, E = NE +17, S = SE +1, W = SW +0 (the N/S rug's corner set;
      its south corners carry the pineapple end motif).
  - All corner tiles share the same border, so they join straights on both axes. Checked: 2x4 N/S
    and 4x2 E/W rugs built from the pieces are seamless in all 3 colours.
  - **Corner (Alt)** (user, 2026-11-12): the E/W rug's own corners, clockwise N = NW +25,
    E = NE +41, S = SE +40, W = SW +24. Its pineapple motif sits on the west / east ends. Checked:
    the 2x4 and 4x2 rugs built with the alt corners are seamless in all 3 colours. Each colour card
    now has 3 pieces: Straight, Corner, Corner (Alt). Every rug tile of the sheet is used (10
    buildables).
- **Street Play Rug** (tiles 0-3): one 2x2 piece. North row `3 2`, south row `0 1`, west to east.
  This is the only one of the 24 arrangements whose pieces meet with no gap or overlap (the art
  covers less than each floor diamond). It matches the user's sketch, rotated.
- **Pack tiles:** used directly (FloorRug + solidfloor, no grid / facing).
- **Setup / cost:** like the confirmed Dylan floor mats (file 52): Decorations / Rugs, the same
  object flags, Tailoring 2, the Rugs & Carpets magazine. The cost is scaled per tile from the
  2-tile mat: a 1-tile piece = fabric 3 + thread 2 uses (100 time); the 2x2 = fabric 12 + thread 8
  (400).
- **Test bundle:** TikiTown - In Progress, keeps its cards (`TT_KEEP_GROUPS` 48).
- **Test status:** built and checked. NOT tested in game.

## 40. TikiTown Ranger Station signs (NEW file 49, tikitown_signs_02 46-48) (user, 2026-11-12)
- **Card:** one card, "Ranger Station Signs", category Decorations and Landscaping / Signs.
- **Ranger Station Sign:** 2 tiles, single orientation, built on the pack tiles. The board runs N/S:
  rows north to south = `47`, `46`. Checked by compositing: one continuous "RANGER STATION" board on
  two posts; the other order splits it. The pack tiles are BlocksPlacement + solidtrans, so it
  builds as a solid sign. Cost: hammer, 4 planks, 6 nails, Woodwork 2 (time 200).
- **Ranger Station Wall Sign:** tile `48`, a small green metal plate (pack: WallObject + WallOverlay
  + attachedW). Built like the confirmed TikiTown posters (23_tikitown_furniture: placement object +
  requiresFloor, not thumpable, dismantable), so WE hangs it on a west wall as an attached sprite.
  Single orientation, since the pack has no north-wall version. Cost: hammer, 1 small sheet metal,
  2 nails.
- **Test bundle:** TikiTown - In Progress, keeps its card (`TT_KEEP_GROUPS` 49).
- **Test status:** built and checked. NOT tested in game.

## 41c. Hand-pump sinks gave TAINTED water: `waterPiped` restored (2026-11-13)
- Cause (ours, not WE's): the pump-sink tiles had `waterPiped` removed. For infinite water, the
  engine's `IsoObject.getInfiniteWaterType` returns clean Water only for an unmoved `waterPiped` object
  or the hard-coded sprites `camping_01_16` and `camping_01_64`-`67` (map pump, Large Water Tank).
  Every other infinite source is TaintedWater. The list is a Java string match, so mods can't extend it.
- Fix: `kbw_tilepatch._pump_sink_props` adds `waterPiped` back, on all 20 counter-top pump sinks
  (KBWCommunityIceShell_48-67) and the medical Large Industrial Sink copies. They stay infinite:
  `isWaterInfinite` returns true for `waterAmount >= 9999` BEFORE the room, piping and shutoff
  checks.
- Side effect: vanilla's plumb option appears on them. Plumbing one to a barrel sets
  `canBeWaterPiped = false`, so it then draws from that barrel, the same as a vanilla sink.
- Built and synced to `work/`; NOT yet confirmed in game (clean water with the water shutoff active).

## 43. Neon signs 18+, GIRLS, Ladies Legs build as real lights (2026-11-13)
- Symptom (user): these three weren't lights, unlike Cheeky and Red Legs.
- Cause: the pack defines these three as hammer `MoveType = WallObject` moveables (Pick/PlaceTool,
  no `IsMoveAble`). The working signs are plain `IsMoveAble` tiles, and KBW only creates an
  IsoLightSwitch for those.
- Fix (`tikitown_entertainment.copy_props`, our KBWTikiTownEntertainment copies only):
  - the three get the working signs' layout (`MoveType` / tools dropped, `IsMoveAble` added)
  - 18+ and GIRLS: pink (255/20/147, vanilla LightBulbPink)
  - Ladies Legs: orange (255/128/0, vanilla LightBulbOrange) on ONE tile only (29); 28 is plain
    decoration (user)
- Signs placed before the fix stay plain objects; they must be rebuilt.

---

# Hand-off 2026-11-13 (2): Future Wall Screen TV fixes
Tag `handoff-2026-11-13-wall-screen-tv`. Minor update, on top of
`handoff-2026-11-13-rugs-signs-sinks` (not merged yet; this tag includes it). Tested in game by
the user.
- **44** Future Wall Screen TV: right screens after a reload, draws under the upper cabinet above it,
  walk-through, Pick up option. Needs the 2 SCREENS rows in WE's `KBWCommunity_TVScreens.lua`.
NOT included: 41 / 41b furnace experiments (test bundle only), 42 StageInfo fix, the Dirkies
drawer-cabinet rotation offsets (not tested).

## 44. Future Wall Screen TV: screens after a reload, draw order, walk-through (2026-11-13)
Buildable `community.dylan.future_room.wall_screen_tv` (file 67). The user reported three bugs.
- **Black screen and half a couch after leaving and coming back.**
  - Cause: `IsoTelevision.update()` runs `setupDefaultScreens` while the screen list is empty. It adds
    the sprites at the TV's own index +16 / +32 / +48 (vanilla's screen layout). For our TV
    `KBWCommunityIceShell_176` that is `_192`, a Black Modern Couch tile, and `_208` / `_224` don't
    exist. WE's `applyScreens` replaces the list later, but the overlay already shown stays until the
    next `setScreen` (turning the TV off and on).
  - Fix (tiles, no Lua): new TV copies at FIXED indices `KBWCommunityIceShell_205` (west wall) and
    `_206` (north wall). Their +16 / +32 / +48 slots (`_221`/`_222`, `_237`/`_238`, `_253`/`_254`)
    hold their own warped screens in vanilla order. Whichever code fills the list, it gets the right
    screens. The tileset grows to 32 rows (256 cells).
  - `_176` / `_177` stay as they were. TVs already placed keep them (and the bug) until rebuilt.
- **The TV drew over the upper cabinet hung above it.** Neither tile had a depth cell.
  - The new TVs and their screens use vanilla's wall preset (`preset_depthmaps_01_4` W / `_5` N, as
    for wall detailing), extended along the wall plane under the art, 2 steps nearer than the wall.
    Each screen uses its TV's cell, as vanilla's TV screens do.
  - Future upper cabinets (`_182`-`_185`) use vanilla's floating-cabinet box
    (`fixtures_counters_01` cell 16), filled under the Future art.
- **Solid.** The placement is now `{"kind":"object","needToBeAgainstWall":true}`, and the object gets
  `isThumpable:false, canPassThrough:true`, like the viewscreens (file 50).
- **No Pick up option.** The TV tiles had no `IsMoveAble`. All four (`_176`/`_177`, `_205`/`_206`) now
  get vanilla's TV pick-up flags (`IsMoveAble`, `PickUpWeight 100`, `Material Electric`,
  `MaterialType Glass_Light`) plus face offsets for rotation (W copy `Soffset 1`, N copy `Eoffset -1`).
  The pick-up item is the `CustomItem` (`Base.TvWideScreen`). `Radio` extends `Moveable` (checked in
  the jar), and `ReadFromWorldSprite` keeps our sprite on the item, so it places back as the Wall
  Screen. No `CanScrap`, so a built TV can't be scrapped for free parts. Tile properties apply to
  TVs already placed, so the old ones get the option too.
- **WE-owned Lua (flag to the dev):** `KBWCommunity_TVScreens.lua` SCREENS gets 2 rows (work copy of
  `World Essentials (base, our files only)`): `_205` -> `_221, _237, _253`, `_206` -> `_222, _238, _254`.
  - Optional dev note, not done: calling `setScreen` once right after `applyScreens` would also fix
    TVs that are already placed. That is WE's code, so it is only a suggestion.
- Built and synced to `work/` (collision check total 0).
- **Confirmed in game (user, 2026-11-13), all of it:** the new TV keeps the right screen after leaving
  and coming back (no couch), the upper cabinet draws over the TV, the TV square is walk-through,
  and Pick up / place / rotate work.

---

# Hand-off 2026-11-16 (tag handoff-2026-11-16-shelves-bushmaster)
Compare: https://github.com/AvaliraL/pz-buildworks/compare/we-baseline-2026-11-16...handoff-2026-11-16-shelves-bushmaster

New baseline `we-baseline-2026-11-16` = your 2026-11-16 update (Steam manifest 4476907045485774239).
Thanks for merging all of 11-14b, plus the fridge tiers and seating. Your server-side ramp removal
(RampRemove / RampRemoveServer / RampRecovery) is adopted as-is; we no longer generate that file.

Small update, two fixes:
- **Reinforced containers on servers (note 58 below).** Players saw the tile's capacity (e.g. Gray
  Bookcase (Reinforced): 40, not 100). Knox places prop pieces with vanilla `placeMoveableInternal`,
  which sends them to clients before Knox sets the capacity on the server, and the new capacity is
  never sent. `KBWCommunity_StageProperties.lua` now sends the containers
  (`IsoObjectChange.CONTAINERS`) one tick after such a build. Affects every reinforced container and
  the fridge / freezer tiers. Already-built pieces are right on the server; players see it after the
  area reloads. Tested against mocks; NOT tested on a server yet.
- **Bushmaster Auto Manual in loot (NEW base-folder patch).**
  `World Essentials/42/media/lua/server/Patches/WorldEssentialsBushmasterManualDistribution_Server.lua`.
  The manual (teaches the 17 Bushmaster part recipes) only spawned in a Bushmaster's glovebox. The
  patch adds it to 5 ProceduralDistributions lists with the M998 mod's own weights (BookstoreMisc 0.3,
  CrateMagazines 0.3, MagazineRackMixed 0.3, MechanicShelfBooks 0.5, PostOfficeMagazines 0.2). Needs
  only `97bushmaster`, additive and idempotent, no vehicle tables. Details:
  `notes/HANDOFF_BushmasterManualDistribution.md`. CONFIRMED in game.

NOT in this hand-off (still pending below): note 56 (Wall Screen TV over light switches) and note 57
(Raven Creek Buildworks submod, the gated home for the Simon MD fencing).

---

# Hand-off 2026-11-18 (tag handoff-2026-11-18-ravencreek): major release
Compare: https://github.com/AvaliraL/pz-buildworks/compare/we-baseline-2026-11-17...handoff-2026-11-18-ravencreek

New baseline `we-baseline-2026-11-17` = your 2026-11-17 update (Steam manifest 3980620932794181319). In
the files we track it equals 2026-11-16, so **handoff-2026-11-16-shelves-bushmaster is not merged yet**
(reinforced capacity sync, note 58; Bushmaster Auto Manual loot patch). It is included again here.

What is in it (details in the notes below):
1. **NEW submod `World Essentials - Raven Creek Buildworks`** (mod id `RavenCreekKBW`, requires
   `RavenCreek_B42`; notes 57, 59, 61-64). 239 buildables on Raven Creek's copy of Simon MD's tiles: scrap
   fences and heavy barriers, doors and garage doors, lockers, display counter / cabinet, gun rack, marble
   counter tops, glass low tables, barrel table, in-wall and wine shelves, bar corner shelves, sloped-wall
   shelves, honeywood wardrobes / wall benches / clothes racks, speakers, disco ball, posters, statues,
   table-top figures, chalkboard, floor wedges, neon strips in 10 colours + 2 neon signs, planter boxes,
   potted rose, flower buckets. Own tileset `KBWRavenCreek` (+ `_on` lit art) with depth maps, tiledef
   `kbwravencreek 8174`. **Please also remove `35_simonmd_fencing.json` from Knox Buildworks Expansion**
   (note 57): the same 12 fences now live in this gated submod, same ids.
   - **Why a submod that requires Raven Creek:** Raven Creek bundles its own cut-down copy of Simon MD's
     tiles (`LCB42_SimonMDsTiles`, 36 sheets). Every buildable points at those sheets or at our copies made
     from that pack's art and properties. Without Raven Creek the items don't work (missing sprites, blank
     previews, the server refuses the build); `require=RavenCreek_B42` keeps the submod off instead.
   - **Not covered: Simon MD's standalone B42 pack** "Simon MDs Tiles" (Workshop 2852704777,
     `simonMDsTiles`, 205 sheets; Raven Creek's 36 use the same sheet names and both declare tiledef file
     number 3333). Not required, not supported, not tested in place of Raven Creek; its other 169 sheets
     are untouched (a possible later submod). Art Raven Creek lacks (glass cabinet + container fill
     overlays) is copied from it into `KBWRavenCreek.pack`, so there is no runtime dependency on it.
2. **Knox Buildworks Expansion: Vegetation** (note 65): 188 BuildingCraft trees / shrubs on vanilla tiles in
   your empty `10_vegetation.json`, + NEW `WorldEssentialsKnoxVegetation.lua`.
3. **Ice machines make ice with Sapph's Cooking** (note 60, Community submod, 2 NEW Lua).
4. **Wall Screen TV no longer drawn over by a light switch** (note 56, depth sheet only).
5. **World Essentials base, WE-owned file edited by hand: reinforced pieces never break on pick-up**
   (note 66, `WorldEssentialsBuildworksPickup.lua`; please merge).
6. Again from 11-16: reinforced capacities reach clients on servers (note 58), Bushmaster manual in loot.

Test status: every Raven Creek buildable shipped here was confirmed in game by the user in the test bundle
(single player, 2026-11-14 to 11-18; the last rounds: neon strips and corner joins, bar corner shelves,
sloped shelves, planter boxes, potted rose). Vegetation confirmed in game (test bundle). TV / light switch
confirmed in game. NOT tested in game: the ice machines (mocks only), the reinforced no-break (mocks only),
the Raven Creek gate when Raven Creek is off, and multiplayer for all of it.

Held back (not in this hand-off, revisit later, user 2026-11-18): the raised / ground planter beds and the
indoor plants that go in them (note 64 rounds 17-18; `simonmd_doors_furniture.PLANTERS_ON = False`).

## Follow-up 2026-11-18b (tag handoff-2026-11-18b-veg-keys-ice), sent together with 11-18
**One compare for the whole release (11-18 + 11-18b):**
https://github.com/AvaliraL/pz-buildworks/compare/we-baseline-2026-11-17-full..handoff-2026-11-18b-veg-keys-ice
(a direct two-dot comparison; `we-baseline-2026-11-17-full` = your 2026-11-17 files plus your Expansion
`IG_UI.json` exactly as shipped, so that file shows only our added lines.)
Follow-up alone: https://github.com/AvaliraL/pz-buildworks/compare/we-baseline-2026-11-17b...handoff-2026-11-18b-veg-keys-ice

### 67. Vegetation translation keys (Knox Buildworks Expansion) (2026-11-18)
- **Why:** Knox logged 564 `Missing translation 'IGUI_KBW_Buildable_worldessentials_kbw_veg_…'` warnings
  (each of the 188 vegetation pieces, 3 times per load). The names showed (Knox falls back to
  `displayName`), but the log is noisy.
- **Change:** in your own scheme for this submod: every vegetation buildable and group in
  `10_vegetation.json` now has a `translationKey` (`IGUI_WEKBW_veg_<id after "worldessentials.kbw.">`,
  groups `..._group`), and the 233 texts (188 pieces + 45 groups) are appended to the end of
  `Translate/EN/IG_UI.json` (WE-owned; your file as shipped, CRLF, 2-space indent; no existing line changed
  except the comma after the last one). No key collides with yours. The key list alone is
  `src/knox_expansion/IG_UI_vegetation_EN.json` if merging by hand is easier.
- **Test status:** built and checked (valid JSON, 233 added lines, every key in the definitions has a text);
  the test bundle carries the same keys. NOT yet re-checked in game for the warnings being gone.

### 68. Ice machines: the sound plays (Community) (2026-11-18)
- **Symptom (user, in game, with Sapph's Cooking):** Make Ice worked but was silent. The character's
  emitter returned 0 for Sapph's `IceBreaking` (logged), so nothing played.
- **Fix (`KBWCommunityMakeIceAction.lua`, generated by `ice_machine_ice.py`):** when the character's emitter
  gives no handle, the machine's square plays the sound. The 3 s clip is no longer cut when the action
  finishes (only a cancel stops it). **Confirmed in game** (user, 2026-11-18). The ice machines as a whole
  are now confirmed in game with Sapph's Cooking (single player).

## Hand-off 2026-12-30 (tag `handoff-2026-12-30-multipart-economy`)
Base: your 2026-12-30 update (Steam manifest 5017996382004322592), tag `we-baseline-2026-12-30`. Compare (only what this hand-off changes):
`https://github.com/AvaliraL/pz-buildworks/compare/we-baseline-2026-12-30...handoff-2026-12-30-multipart-economy`.

### 168. After your 2026-12-30 update: one line again, the economy computers, and what we left alone (2026-12-30)
- **Your update took our hand-offs of 2026-12-06 and 2026-12-16 (notes 78-167).** Checked file by file against the installed copy
  (`_we_pulled_check.py`, `_we_pulled_detail.py`): 143 of the 164 files we had changed are yours byte for byte or data for data (every
  definition, tile file, texture pack and depth map; both sprite allowlists; the `mod.info` lines for `kbwcommunity_store 8170`,
  `kbwravencreekelevator 8173`, `kbwravencreektops 8172`). The rest are your own moves and rewrites, which we adopted as they are
  (work/ now holds your copies; `we_sync.py` treats them as WE-owned from now on):
  - moved into main World Essentials with your mod-activation guard: `KBWNeonPlacement`, `KBWElectricHeat`, `KBWCommunity_ContainerEnforce`,
    `KBWCommunity_PumpSinkWater` (one copy each, no more copies per submod);
  - rewritten in your form: `KBWCommunity_LightGroup` (neon signs only), `WorldEssentialsTakePinned`, `WorldEssentialsCommunityGrid` (your
    fixed allowlist holds every sprite of ours: checked), `KBWTikiTown_WindowRestore` and the two Raven Creek elevator Lua files (your guards);
  - `kbwcommunity_tvpatch.patch.tiles`: you swapped the `firstId` of two tilesets (same properties).
  Our hand-off of 2026-12-16 shipped `11_escalator_railings.json` without its manifest line (our omission); you added it.
- **1. Sent again: the level test in `WorldEssentialsBuildworksMultiPart.lua` (note 80).** Your file still has
  `character:getZ() ~= sq:getZ()` in `M.allowed`, and `M.allowed` is called for EVERY member of a build (lines 95, 113 and 133), so the head of a
  two-storey street / traffic light (one storey above the player) always refuses, so the whole light can't be sledgehammered (note 80);
  the same check also guards the pick-up path (line 95), which we have not tried on those lights.
  One line, in your file: `math.abs(character:getZ()-sq:getZ())>1` instead of `character:getZ()~=sq:getZ()` (a member may sit one storey up
  or down; the x / y limit of 4, the guest policy, the locksmith and power checks are unchanged). `_multipart_level_test.py` (lupa, `next`
  removed, your file with the line): same level, one storey above / below, 4 squares allowed; two storeys, 5 squares, removed object, guest
  policy, nil refused. Mocks only, NOT tested in game (the test bundle has its own MultiPart without a level check).
- **2. Not sent: Yoga Aids.** `WorldEssentialsYogaAids.lua` (note 83: gym mats and our floor mats count as a yoga mat for Lifestyle) is not in
  your update. That may be intentional, so we did not send it again; our copy is set aside (`zomboid/WE_submods/held_back/`) and it is in
  the 2026-12-06 tag if you want it.
- **3. Server Economy: our computers as economy terminals** (`suggested/server-economy-computers/`, re-applied onto the CURRENT Server Economy,
  Workshop 3728629828, Steam manifest 6131401069819299032; it was written against 127542718296118314). Server Economy counts a computer by sprite name
  only, `appliances_com_01_72`-`79`, in two places (`HZEconomyComputerAccess.validComputer`, shared / server, and `isPoweredComputerObject`,
  client). Both now call one `HZEconomyComputerAccess.isComputerSpriteName`, which is the vanilla range plus a plain global table
  `HZEconomyExtraComputerSprites` (fill it from any mod, load order does not matter; `registerComputerSprite(s)` for the function form). The
  built-in list is our 8 computers, 18 sprites, as you ship them: TikiTown Wall-Mounted Computer (`industry_tterika_01_32`, `_33`); Dylan Beige PC
  with Green Screen (`KBWCommunityIceShellB_0`-`3`), Compact All-in-One (`KBWCommunityIceShell_390`, `391`), Beige Retro (`380`, `381`), Beige Desktop
  (`494`, `495`), White Compact (`492`, `493`), Gray Computer Unit (`504`, `505`), Beige Computer (Rear View) (`506`, `507`). Checked against your
  installed definitions: the same 18 sprites, none missing, none extra. Power, safehouse and non-PvP checks are unchanged.
  Left out on purpose: game consoles, printers, scanner, fax, keyboard, server rack, control console, monitoring stations, and the Dylan
  "Sci-Fi Laptop Table" (`WECommunity_DylansFutureRoom01_16`-`19`), which is a plain table with no laptop on it (the name is misleading; we can rename it).
  If you would rather register from World Essentials, one line per sprite in any shared Lua of yours does it:
  `HZEconomyExtraComputerSprites = HZEconomyExtraComputerSprites or {}; HZEconomyExtraComputerSprites["industry_tterika_01_32"] = true`.
  `economy_computers_suggestion.py` rebuilds the two patched files and `computers.diff` from the installed Server Economy and runs 36 mock cases
  (vanilla range, every sprite of the list, sprites that must not count, no power, PvP zone, no safehouse, registration, the client function).
  Mocks only, NOT tested in game.
- **Questions for you (nothing changed by us):**
  - `KBWElectricHeat.REACH` went from 10 to 3. If that is the distance at which a radiator or wall vent heats a player, they now heat only the
    squares within 3. Intended?
  - `WorldEssentialsTakePinned.lua` is your own form. We could not tell from the code whether a big pile is still taken as one merged
    animation (note 82); we have not tested it.
  - With your installed tiles our rotation generator now also knows the `KBWCommunityIceShellB_*` and `KBWTikiTownPolish` sprites and would
    write 206 more face offsets (rotating those pieces from the inventory). Untested, so not in this hand-off; tell us if you want them.
- Player-facing list of everything new since the last merge: `PLAYER_LIST_2026-12-30.md` (not in the repo, like the Discord texts).

## Hand-off 2026-12-16 (tag `handoff-2026-12-16-decor-dirkies-lights`)
Everything since `handoff-2026-12-06c-poster-xp`: notes 134-166. Compare (this round only):
`https://github.com/AvaliraL/pz-buildworks/compare/handoff-2026-12-06c-poster-xp...handoff-2026-12-16-decor-dirkies-lights`.
Against your shipped files (also holds the 2026-12-06 hand-off, notes 78-133, which your 2026-12-16 update did not take):
`https://github.com/AvaliraL/pz-buildworks/compare/we-baseline-2026-12-06b...handoff-2026-12-16-decor-dirkies-lights`.
Your 2026-12-16 update (Steam manifest 8115914374083483276) changed none of the files we track, so the 2026-12-06 baseline still holds.
**Addendum (tag `handoff-2026-12-16b-crossing-signals`, note 167):** Community file 89 renames Knox VE's two "Security Spotlight" pieces to
Pedestrian Crossing Signal. Compare: `https://github.com/AvaliraL/pz-buildworks/compare/handoff-2026-12-16-decor-dirkies-lights...handoff-2026-12-16b-crossing-signals`.

### Summary by submod
**Community**
- NEW files 85 (Dirkies furniture_more + outdoor seating, notes 140, 145, 148), 86 (Dirkies interior walls and windows, 141, 148), 87 (rest of
  Dylan's Block_Trasher, 142, 146, 149), 88 (Pole Position and Show Girls / Live Show neon signs, 164; LED Bar Floor Lights, 166), 89 (patches
  only: Knox VE's "Security Spotlight" pieces named Pedestrian Crossing Signal, 167).
- Reinforced TK trash cans and dumpsters (134: files 42 / 49, bases unchanged). Bug scan data fixes (136) across existing files.
- NEW Lua `KBWCommunity_LightGroup.lua` (165: multi-tile lights switch as one), `KBWCommunity_ContainerEnforce.lua` (134, 139: bin capacity).
  (Note 136's `KBWCommunity_VariantDefaultLabel.lua` was withdrawn and is not shipped.) `KBWCommunityStore` grew (Block_Trasher copies, 142) and holds the 2 LED floor tilesets (166). NEW `DEPTH_furniture_more_ddd_01.png` (145),
  `DEPTH_KBWCommunityLEDFloor(_on).png` (166).

**TikiTown**
- NEW files 57 (decor batch: posters, wall art, trims, LED wall lights, black half walls, windows, fish tank, planters, trellises, OneLife
  graffiti; 138, 143, 147, 151-163, 166), 58 (bins and dumpsters, raised floors, well spigot; 139), 59 (tterika mirrors, low tables, outdoor
  seating, office blinds, window frame trim, windows; 144).
- Newburbs trim (file 35): window / garage trim no longer replace the wall (156), End pieces on both walls (160), Orange Door Trim walk-through
  (157, tile patch). NEW tilesets inside `kbwtikitown_walloverlays.tiles` (no mod.info change): `KBWTikiTownGlowWalls`, `KBWTikiTownExtras`,
  `KBWTikiTownPolish` and `KBWTikiTownTrim` (the last two with their own `DEPTH_*.png`).
- NEW Lua (139): `KBWCommunity_ContainerEnforce.lua` (bin capacity, same file as in Community) and `server/KBWCommunity_PumpSinkWater.lua`
  (well spigot water).

**Knox Buildworks Expansion (your files, work copy)**
- NEW `11_escalator_railings.json` (137, 146, 147) + `DEPTH_WEKBWEscalatorRails.png`, IG_UI keys added.
- NEW `99b_neon_strip_names.json` (patch, manifest line after `99_catalogue_finish.json`): your 7 LED bar floors renamed, one card, coloured
  icons (164, 166). Your theatre neon strips are NOT touched (166).
- NEW `KBWCommunityCornerTrim.lua` (135, corner-trim validator).

**World Essentials base (WE-owned)**
- `WorldEssentialsCommunityGrid.lua` (135: grid allowlist, so TableTop / TVScreens subscribe to `LoadGridsquare` again).

### mod.info lines you need to add
- Still from 2026-12-06 (not in your current mod.info): Community `pack=KBWCommunityStore` + `tiledef=kbwcommunity_store 8170`; Expansion
  `pack=KBWRavenCreekElevator` + `tiledef=kbwravencreekelevator 8173`, `pack=KBWRavenCreekTops` + `tiledef=kbwravencreektops 8172`.
- New in this hand-off: none (every new tileset lives in a tiles file that already has, or is listed above with, a tiledef line).

### Superseded or withdrawn
- Note 164's strip names / cards and the 12 Community theatre end caps: withdrawn (166).
- Note 151's wall-art `MoveType WallObject` patch: withdrawn (155); wall art is an overlay with Remove.
- Notes 158 / 162 (fish tank glass depth) are replaced by 166.

### Test status
All pieces of notes 134-166 confirmed in game by the user in single player (test bundle, 2026-12-16). Note 167 (names only): built and
checked, not yet seen in game. Not testable there: note 135's Lua
fixes (the bundle uses its own loader; they need your real World Essentials). Not tested on a server: electric heaters, elevator ride, street
light bulbs, and the light group (165) for a second client.

### 135. Bug scan fixes (Lua): WE grid allowlist, corner-trim validator in the Expansion, Raven Creek rotation (2026-12-12)
Source: `BUG_SCAN_2026-12-12_C_lua.md` (C-1, C-2, C-3). Built and checked with lupa mocks (`next = nil`); NOT tested in game. Needs a full restart.

**WE-owned file changed (flag to the WE dev): `World Essentials/42/media/lua/shared/WorldEssentialsCommunityGrid.lua`** (work copy only).

- **C-1 (blocker): our extra sprites kept `KBWCommunity_TableTop.lua` and `KBWCommunity_TVScreens.lua` from subscribing to `LoadGridsquare`.**
  - **Cause:** `G.register(key, names, fn)` returns false if ONE name is not in the fixed `allowed.tv` / `allowed.tabletop` lists
    (lines 8-13) and then never subscribes. Our TableTop `SPRITES` has 157 names that are not on the list (IceShell, IceShellB,
    Store, TVScreens 32-35), our TVScreens `SCREENS` has 4 (`KBWCommunityTVScreens_32..35`). In WE the load-time table-top height repair
    and the TV screen restore therefore never ran, for the old pieces too. The test bundle has its own dispatcher, so it never showed.
    The 12-06 text "only our SPRITES list grows" missed this coupling.
  - **Fix (list approach, WE logic untouched):** one generated block is added in the Grid file, directly before `function G.register`,
    between `-- BEGIN KBW additions` and `-- END KBW additions`: two more `for _,name in ipairs({...}) do allowed.<key>[name] = true end`
    loops, one name per line (4 for `tv`, 157 for `tabletop`). WE's own two list lines and every other line are byte-identical to
    upstream (checked: stripping the block gives WE's file exactly, CRLF kept).
  - **Repeatable step:** `we_grid_allowlist.sync_grid_allowlist()`, called from `build_community_mod.py` right after
    `sync_we_tabletop_sprites` and `sync_we_tv_screens` (it must run after them). It runs the two work-copy Lua files under lupa with a
    recording stand-in for the Grid, so it takes the exact names `register()` receives (including the `WECommunity_*` aliases the TV file
    adds at load), adds those WE's lists lack, rewrites the block on every run (idempotent), and then loads WE's real Grid with both files
    and fails the build step if either `register` returns false. Future additions to `_TABLETOP_SPRITES` / `TT_TABLETOP_SPRITES` /
    `TV_SCREEN_MAP` land in the allowlist on the next build.
  - **Tracking:** the Grid file was already tracked (`upstream/World Essentials (base, our files only)/...WorldEssentialsCommunityGrid.lua`
    is WE's file, same SHA1 as the installed one). Nothing new to track.
  - **Mock result:** upstream Grid + our work files: no registration (the bug reproduced). Work Grid + our TableTop + TVScreens: both
    register (tabletop 202 names, tv 26), exactly one `LoadGridsquare` subscription.
  - **Open limit in WE's Grid logic (propose, not done):** `G.bySprite[name]` holds ONE key per sprite, and `KBWCommunityTVScreens_32..35`
    are in BOTH lists (Dylan TVs: table-top height and screens). The last `register` wins (TableTop then TVScreens loads gives `tv`), so at
    load only one of the two repairs runs for those 4 sprites. Build and pick-up hooks still handle both. Suggested change for the WE dev:
    make `bySprite[name]` a list of keys (or run both slots), and optionally ignore unknown names in `register` instead of rejecting the
    whole call, which would have made this bug impossible.
- **C-2: 20 `raven_07` stages call `KBWCommunityCornerTrim.OnIsValid`, defined only in `WorldEssentialsBuildworksOverlayGuard.lua`, which
  returns on line 1 unless `TikiTownKBW` or `KnoxCommunityTilepack` is active.** With the Expansion + `RavenCreek_B42` and neither submod
  the callback did not exist (mock control: global is nil).
  - **Fix:** new Expansion file `42/media/lua/shared/KBWCommunityCornerTrim.lua` (ours, new, not in upstream). Same code as the OverlayGuard
    section (sliced out of `kbw_tilepatch._OVERLAY_GUARD_LUA`, the single source), plus a first line that returns when the global already
    exists, so it is defined once. Same approach as `KBWNeonPlacement.lua` (note 96). WE's OverlayGuard is unchanged (it redefines the
    same function when its submods are active; mocked in both load orders).
  - **Repeatable step:** `corner_trim.export_to_expansion(out)` in `build_simonmd_mod.py`, next to the neon export.
- **C-3: the 120 `KBWRavenCreek_*` rotation entries exist only in the bundle's `KBWCommunity_Rotation.lua`. They ARE needed in the Expansion.**
  - **Evidence:** `rotation_fix.build_offsets` run over the Expansion work-copy definitions (319 buildables) with the Expansion's own
    `kbwravencreek*.tiles` gives 100 sprites that need face offsets (50 pieces fixed; 17 more already rotate through the engine's own grouping;
    17 are not moveable). WE's installed `kbwravencreek.tiles` has a native `N/E/S/Woffset` on 0 of those 100 sprites. All 100 equal the
    bundle's entries (the other 20 of the 120 belong to pieces only the held Raven Creek submod builds). So without them those pieces cannot be
    rotated when placed from the inventory. Not changing Facing / definitions.
  - **Fix:** new Expansion file `42/media/lua/shared/KBWRavenCreek_Rotation.lua` (ours, new), 100 entries, same apply logic as the Community
    Rotation file but without the `ISMoveableSpriteProps.new` wrap (only used for MoveType overrides, none here). Different file name on
    purpose: the same path in two mods loads only once.
  - **Repeatable step:** `rotation_fix.export_to_expansion(out)` in `build_simonmd_mod.py`, after the neon exports (it reads the Expansion
    work copy's definitions and tiles, so it follows any change to them).
- **Files the build / export must carry (work/ to `we/`):**
  - `work/World Essentials (base, our files only)/42/media/lua/shared/WorldEssentialsCommunityGrid.lua` (WE-OWNED, modified, via `build_community_mod.py`)
  - `work/World Essentials - Knox Buildworks Expansion (our files only)/42/media/lua/shared/KBWCommunityCornerTrim.lua` (new)
  - `work/World Essentials - Knox Buildworks Expansion (our files only)/42/media/lua/shared/KBWRavenCreek_Rotation.lua` (new)
  - Nothing newly tracked in `upstream/`.
- **Generators / tests:** `we_grid_allowlist.py`, `corner_trim.py` (new); `rotation_fix.py` (`export_to_expansion`, `placement_wrap` option, default output
  unchanged); `build_community_mod.py`, `build_simonmd_mod.py` (call sites); test `_scanC_fix135_test.py` (generates into a temp dir).

### 136. Bug scan fixes (data): poster XP, crate capacity, trowel tag, variant labels, locker facing, lamp lights, IsMoveAble (2026-12-12)
Source: `BUG_SCAN_2026-12-12.md` items 4-10. Standalone generators re-run and the results read back (tile props via `kbw_tilepatch._parse`,
JSON); builders NOT run yet. Not tested in game. Needs a full restart.
- **4. Squid poster XP.** `strip_poster_xp` only looked at `stage.construction`; `blackwood_props.py` writes `construction` at the top level of the
  buildable. The pass now strips both places (`name_tooltip_pass.py`). Subcategory stays "Posters". Dry run over every deliverable / work
  definition: this poster is the only new catch.
- **5. Wooden Crate** (`community.dirkies.containers.industry_ddd_01_9`, file 74): `community_addon_batch2.py` now sets `crate` / 60 (the tile's own)
  instead of the transpiler's `smallcrate` / 25. Its Reinforced sibling is made by `counter_variants` at build time (capacity 100, unchanged).
- **6. Hedges** (file 51): the tool was the non-existent tag `base:trowel` (or a hammer). Now the same tool as Knox VE's Tall Hedge
  (`kbw.vanillaexpanded.vegetation.hedges.vegetation_ornamental_01_1`, user 2026-12-12): tag `base:digplow` (shovel / trowel-type
  digging tools), flags `Prop1`, `MayDegradeLight`; the hammer is no longer accepted. Materials unchanged (`emit_obs04_hedges.py`).
- **7. Variant labels** (file 53): `IGUI_KBW_Variant_PunchingBag_Red / Black`, `..._ExerciseBall_Pink / Blue / Yellow` = "Red", "Black", "Pink",
  "Blue", "Yellow". `name_tooltip_pass.variant_label_texts()` (table `VARIANT_LABELS`, any other variant `labelKey` falls back to its last word) is
  merged into IG_UI by `build_community_mod.py` and `build_merged_test_mod.py`.
  **Duplicate "Default" fix (user, test bundle):** Knox's picker (`Catalog.lua`, `PlanningCatalog.lua`) always adds the base as `IGUI_KBW_DefaultVariant`
  ("Default") and cannot label it per piece, so the first-colour variant (`red` / `pink`, same sprite as the base) listed the colour twice. `emit_drf02_misc.py`
  (generator of file 53, deliverable is generated) no longer emits those two variants: Punching Bag = Default (red) + Black; Exercise Ball = Default (pink) +
  Blue + Yellow. Ids and costs of the rest unchanged. Scan of all deliverables for a variant whose stage geometry equals the base: only these two.
  **Default label fix (user, 2026-12-14): the base should read "Red" / "Pink", not "Default".** New client Lua
  `KBWCommunity_VariantDefaultLabel.lua` (Community submod, ours; NOT WE-owned, so `we_sync` carries it; generator `variant_default_label.py`,
  mapping `name_tooltip_pass.DEFAULT_VARIANT_KEYS` = punching bag -> `IGUI_KBW_Variant_PunchingBag_Red`, exercise ball -> `..._ExerciseBall_Pink`,
  kept in the Lua only, no new JSON field). It wraps, once each (flag on the class), at load and again at `OnGameStart`:
  `KBWCatalog:refreshVariantMaterialControls` (calls the original, then rewrites ISComboBox option 1: B42 `addOption` stores a plain string in
  `combo.options[1]`, `addOptionWithData` a table with `.text`; both are handled) and `KBWPlanningCatalog:refreshOptionChoices` (sets
  `variantOptions[1].__kbwDefaultLabel`). The piece is found by `Groups.resolveDefinition(selected, rawStage)` then by `selected.id`. Everything is in
  pcall / type checks; if Knox changes, the stock "Default" stays. The `_Red` / `_Pink` texts are used again (`variant_label_texts` writes them
  into IG_UI when the piece is built). Picker now: Punching Bag = Red + Black; Exercise Ball = Pink + Blue + Yellow.
  Test: `_variant_default_label_test.py` (lupa, Knox method bodies copied verbatim). Builders: `build_community_mod.py` (+ `build_merged_test_mod.py`).
  **WITHDRAWN (user, 2026-12-14): no extra Lua for labels; keep Knox's "Default".** `variant_default_label.ENABLED = False`: the Lua is not written
  and stale copies are deleted (bundle, WE work copy). Final picker: Punching Bag = Default (red) + Black; Exercise Ball = Default (pink) + Blue +
  Yellow (confirmed in game: no colour twice). The `_Red` / `_Pink` IG_UI texts may remain; unused, harmless.
- **8. Green Military Locker 148** (Facing S): `attachedW` -> `attachedN` in `simonmd_doors_furniture._copy_props` (149 stays attachedW). In WE's
  `kbwravencreek.tiles`, `neon_placement.export_tiles_to_expansion` (new pure core `port_tiles`, `PROP_FIXES`) now also ports this one tile's
  Facing / attached props and logs it.
- **9. Lamps.** Tsargate Replica Lamp (110 / 206) light 90/200/255 -> 0/170/255 (weakest channel subtracted and rescaled: same hue, lantern rule).
  Disco Ball (302): explicit `lightR 0`, so 0/198/255 (the lit art is cyan-blue: hue 150-240, mean 85/182/230; warm white would not match it).
  Lamp lit art NOT changed: the 37 "fringe" px are identical in the lit and unlit tile (2 differ); they are the pack's stone / ring texture,
  not grey panel blends like the lanterns, so recolouring would damage the art. The light port now takes any light tile (and adds a channel WE
  lacks), not only the neon strips.
  **Unlit art, second round (user, in game, 2026-12-14: "our fix is far worse for the unlit form. The original was almost right, the angle was
  just slightly off, and it needed to be a bit darker. Now you've angled it the wrong direction and expanded it significantly").**
  REJECTED: the first fix (2026-12-13) of `_gate_platform_fix`: glow pixels recentred on the stone's median plus 164 px of stone filled inside the
  cut horizon along two 2:1 back edges rising to an apex near row 114. That fill and its geometry are REMOVED from the generator (a copy lives only in
  `tsargate_options_preview.py` as panel 4). Cause of the original complaint, in `gate_off_art`: the platform top's blue glow (brightest right under
  the ring) became plain luminance grey, patch mean 126 vs 103 for the pedestal's own stone (front / side faces), and the cut horizon (rows 93-123)
  leaves a flat top edge at row 124 across the patch (517 px).
  Now `GATE_UNLIT_STYLE` in `simonmd_doors_furniture.py` picks the unlit art (lit sprite untouched, pair still aligned, bottom row 170 both):
  0 = original (glow -> grey, flat edge); **1 = darker only (DEFAULT)**: the patch's mean luminance set to the stone's mean (102.6), its own variation
  kept at half (`GATE_TEXTURE_K` 0.5; std 31.6 -> 15.7), tint of the stone, 517 px recoloured, none added or removed; 2 = 1 + tilt A: the flat edge
  descends to the right, +-2 rows over its width (6 px removed, 6 added from the patch's own texture); 3 = tilt B: same, rising to the right.
  The direction of the correct tilt was guessed wrong once, so it is not known: the first fix raised the middle (left half rose to the right, right
  half fell), A is the opposite on the left half, B on the right half.
  **Chosen (user, 2026-12-14): option 2** (`GATE_UNLIT_STYLE = 2`), with the edge smoothed: it is now the exact line `124 + slope * (x - xc)`
  (slope 1/8), rows below it solid and the row it crosses at partial alpha (its covered share), so the integer steps are gone.
  Composite of all options (6x and 1x on wood): `zomboid/simonmd/_tsargate_options.png` (script `pz_craft_loops/tsargate_options_preview.py`).
  Art reaches the game through `KBWRavenCreek.pack` (tiles 110 / 206 only; the build is deterministic, the
  rest of the pack is byte-identical). The Expansion work copy has NO `KBWRavenCreek.pack` (it uses WE's own file, identical to ours before this
  fix) and no port step exists for it: the dev must take the rebuilt pack (or a small `copy2` step like the Tops / Elevator packs is added).
  Builder: `build_simonmd_mod.py` (then `build_merged_test_mod.py`, `we_sync.py`).
- **10. IsMoveAble.** Dirkies nightstands 37 / 38 (`d_furniture_bedroom_01..05`): the pack omits it on the E / W facings only; added by
  `_PATCH_GROUPS` (add-only). Side effect: map-placed E / W nightstands can be picked up like the S / N ones. Stacked Storage Boxes
  (`KBWCommunityStore_38 / 39`): `store_assets.tile_props` kind `tt` now has `IsMoveAble` (note 103 reason).
- **Files:** `variant_default_label.py` (new), `_variant_default_label_test.py` (new), `name_tooltip_pass.py`, `community_addon_batch2.py` (re-run: file 74), `emit_obs04_hedges.py` (re-run: file 51), `blackwood_props.py`
  (re-run: file 68, unchanged), `build_community_mod.py`, `build_merged_test_mod.py`, `simonmd_doors_furniture.py`, `neon_placement.py`,
  `kbw_tilepatch.py`, `store_assets.py`.
- **Builders to run:** `build_community_mod.py`, `build_simonmd_mod.py` (Expansion tiles port), `build_tikitown_mod.py` (patch tiles), `build_merged_test_mod.py`, then `we_sync.py`.
- **Test status (user, in game, 2026-12-14):** all of 136 CONFIRMED in the test bundle (crate, hedges, locker, Tsargate / Disco Ball
  lights, smoothed Tsargate edge, nightstands, storage boxes).

### 137. Escalator glass railings (Knox Buildworks Expansion, NEW file 11) (2026-12-14)
- **What:** vanilla's glass escalator rails (`fixtures_escalators_01_16`-`45`, `WallNTrans` / `WallWTrans` map tiles) were not buildable;
  Knox VE builds only the escalator stairs ("Elevator Stairs"). New `definitions/11_escalator_railings.json` in the Expansion (generator
  `escalator_railings.py`): **Escalator Glass Railing (Back)** (`worldessentials.kbw.escalator_rail_back`) and **(Front)**
  (`..._front`), category Stairs / Metal Stairs, beside the Elevator Stairs. Each is one buildable with both facings (N = stairs along x,
  W = stairs along y), 6 / 5 rail tiles including the 2 upper-floor pieces.
- **Layout** taken from vanilla's Muldraugh mall escalators (lotpack scan, `_escalator_map_scan.py`): the back rail runs on the row /
  column north / west of the stairs, the front rail on the one south / east; the bottom end cap sits one square past the bottom stair;
  the two top pieces are on z+1, one over the stair top and one on the landing. Anchor = the bottom end cap; z+1 via the second geometry
  layer (`"z": 1`). Preview against the VE stairs: `pz_craft_loops/_escalator_preview.png`.
- **Placement:** `kind: wall`, `requiresFloor: false`. Knox's per-cell `hasWallSupport` still applies to wall-type sprites, so the two
  upper pieces need a floor on their square or the square north / west of it on the upper level.
- **Recipe** (on the level of the VE Elevator Stairs, same magazine `TheFamilyHandyman_StairsFences`, MetalWelding 5): welding mask,
  screwdriver, 2 small sheet metal, 3 metal bars / pipes, 2 glass panels, 4 screws, blowtorch 5, welding rods 3; time 300, XP 40.
- **Keys:** `IGUI_WEKBW_escalator_rail_back / _front` added to the Expansion's `IG_UI.json` (WE-owned file, lines added only).
- **Test status:** built and checked; NOT tested in game. `In Progress` in the test bundle.

### 138. TikiTown decor batch: posters, trim, LED lights, black half wall, windows, fish tank, planters (TikiTown, NEW file 57) (2026-12-14)
- **What:** `definitions/57_tikitown_decor_batch.json` (62 pieces, generator `tikitown_decor_batch.py`), all on Drazion's pack tiles
  except the glowing half wall. Coverage checked first against every definition we ship, your installed Expansion and Knox core / VE.
  - **Already yours:** `tikitown_wall_decoration_06` is built by your Expansion (`20_tikitown.json`, 0-47 and 52-63). Only 48-51
    (Framed Tree Landscape, 2 wide) are left and the 2-wide pieces of that sheet are held back, so nothing new from 06.
    Your Ren & Stimpy (05: 29 / 30) is not duplicated.
  - **Posters (25, subcategory Posters, no construction XP):** your wall-art model (overlay on the host wall, isProp, plank + nails +
    cotton fabric). `tikitown_wall_decoration_05` 11/12, 13/14, 15/26, 24/25, 32-47, 56-63 and Fancy Cat 48-51 (2 wide);
    `tikitown_walls_decoration_09` 6/7, 8/9, 12-19, Chinese Landscape 20-23 (2 wide), PA License Plate 28/29. Facing S = north wall,
    Facing E / W = west wall; 2-wide order from a composite (`_tiki_batch/compose.png`).
  - **Trim (12):** `tikitown_trim_01` (all but tile 24): Tan Stone, Gray Stone and Black Base Trim (run, corner, end) and White Crown
    Moulding (run 4 / 5, corner 7, end bracket 6), the Newburbs trim model (file 35) incl. the corner validator.
  - **LED wall lights (4):** `tikitown_whatthefun_01` 44-47 (north) / 49-52 (west), green, blue, purple, red, the pack's own light
    colours (radius 12, no lit art), the TikiTown wall-lamp model (native light switch, file 52 recipe and magazine).
  - **Black Half Wall (2):** whatthefun 0-3 as a normal half wall (corner 2, pillar 3), plus **Black Half Wall (Green Glow)** on OUR
    copies of 0 / 1 (new tileset `KBWTikiTownGlowWalls` in `kbwtikitown_walloverlays.tiles`, tiledef 8179, already in your mod.info)
    with a soft green light 90/255/60, radius 3, and IsMoveAble (a light outside a map room needs it), built as a native light switch.
    Map-placed half walls are untouched. No corner / pillar for the glow version. Cost adds 2 electric wire, a green bulb, a
    screwdriver, Electricity 2.
  - **Windows (15):** panes into a window frame (Knox VE window model, `needWindowFrame`, Fine Woodworking magazine).
    `tikitown_windows_01`: Brown Round, Small Slit (locked, unbreakable per the pack), 3 tall arched / paned panes (north only) and
    their 3 cream frames 19-21 (window-frame walls, north only), Brown Double, White Double-Hung. `tikitown_windows_02`: three 2-wide
    windows (0-3, 16-19, 32-35) and two full-height Old Style windows (48 / 49, 56 / 57). Open / broken / glass-removed states use the
    tiles' own offsets.
  - **props-05:** Toilet Roll Holder (10 W / 11 N, on a wall, walk-through; added 2026-12-14), Fish Tank (8 S / 9 W) and 3 window planters (49-54) on the same "Window Planters" card as the Dirkies ones
    (levels 5-7; the card id is the Community one, so both submods share it).
- **Tile coverage note:** `tikitown_windows_01` / `_02` panes are true windows in a separate frame, so the note-120 cut-flag patch
  does not apply to them.
- **Test status:** built and checked (pack props asserted by the generator); NOT tested in game. `In Progress` in the test bundle.
- **Copy tileset renamed before shipping:** the glow wall copies live in `KBWTikiTownExtras` (indexes 0 / 1), shared with note 139.

### 139. TikiTown bins and dumpsters, raised floor pieces, well-water spigot (TikiTown, NEW file 58, 2 shared Lua) (2026-12-14)
- **What:** `definitions/58_tikitown_bins_raised_floors.json` (30 pieces + 16 Reinforced added at build = 46; generator
  `tikitown_decor_batch.py`, `build_document2`).
  - **Already built:** `tt_newburbs_details_01` 16-47 (the angled pole flags) are file 32 "Newburbs Flag 1-8", in your submod.
  - **Bins (`trashcontainers_tterika_01`, pack tiles):** Blue / Black / Brown Wheelie Bin (4 facings each, 0-11), 8 dumpsters
    (24-55, 2 tiles, flat and ribbed lids, the TK dumpsters' face layout), 4 garbage bins (56-59) and the Grey Restaurant Garbage Bin
    (60 / 61). Not built: 12-15 (no art), 16-23 (wrecked bins). Containers rule: each has a Reinforced version (100). Capacity as
    the TK bases: cans 30, dumpsters 40 per tile, set by the same onCreate callback (note 134). New opt-in tag `bin-capacity` in
    `counter_variants.py` (base + Reinforced get the callback, the Reinforced keeps the base's build time). Cost: the TK cans' (metal,
    halved for the base by the metal rule).
  - **Raised floor pieces (`tt_flooring_raised_02_ddd_add`, pack tiles, attachedFloor, nothing solid):** 13 pieces, walk-through
    props: black / metal / wooden platform steps, dark and concrete edges (run, corner, small corner, end, stepped), and two 2-wide
    concrete steps (8 + 10 / 9 + 11, 32 + 34 / 33 + 35, order from a composite). Concrete = mason's trowel + 1 use of a concrete
    bucket per tile; metal = sheet metal + screws; wood = planks + nails.
  - **Outdoor Water Spigot (Well Water):** our copies of details 52 / 53 (`KBWTikiTownExtras` 2 / 3) with the hand-pump sinks' water
    (999999 + waterPiped), Knox well (`"well": true`), the Large Water Tank cost, against a wall, walk-through.
- **Shared Lua, now in the TikiTown submod too (byte-identical to the Community copies, so either submod alone works):**
  `lua/shared/KBWCommunity_ContainerEnforce.lua` (bin capacity callback) and `lua/server/KBWCommunity_PumpSinkWater.lua` (clean
  water; its sprite list now also names the spigot copies, so the Community copy changes too). The collision check reports the
  second as "also in Community": intended, keep both copies identical.
- **Test status:** built and checked (`_container_enforce_test.py`, `_lua_check.py` pass); NOT tested in game. `In Progress`.

### 140. Dirkies furniture_more + outdoor seating (Community, NEW file 85, tile patch additions) (2026-12-14)
- **What:** `definitions/85_community_dirkies_furniture_more.json` (28 pieces, generator `dirkies_furniture_more.py`), pack tiles,
  everything on `furniture_more_ddd_01` and `furniture_seating_outdoor_ddd_01` (nothing built them before):
  7 beds (Black Slat Single / Double, Wooden Single x2, Dark Wood Double, Wooden Double, Green Bunk Bed), 5 Dining Tables and 5 Large
  Dining Tables (2 wide), 5 Dining Chairs (4 facings), Large Deluxe Bathtub and two Fancy Toilets (Knox VE's Deluxe Bathtub / Fancy
  Toilet recipes, plumbed), Red Striped Deck Chair (upright and reclined) and Garden Armchair.
- **Pack data fixes in our Community patch (`kbwcommunity_tvpatch.patch.tiles`; they also apply to map-placed copies):**
  every bed model was "Swikea Bed" and every 2-tile table "Large Dark Table", so one facing's sprite grid held up to four beds at the
  same positions, and most bed SpriteGridPos were transposed or scrambled. Each bed model and table colour gets its own GroupName,
  and every bed tile gets the SpriteGridPos / Facing of the layout read from composites (`_bed_solve.py`, renders in
  `pz_craft_loops/_tiki_batch/`). Bath tiles 4-7 (N / W) get the water of 0-3 (100, waterPiped).
- **Not checked:** the outdoor chairs have no Facing in the pack; their facing is read from the art.
- **Test status:** built; every face rendered from the JSON and checked by eye. NOT tested in game. `In Progress`.
- **Not linked (user, 2026-12-14):** `fixtures_windows_ddd_01` / `flooring_raised_02_ddd` are the same art as the TikiTown sheets of
  notes 138 / 139; only the TikiTown versions are built for now.

### 141. Dirkies interior walls + fixtures_windows_ddd_02 (Community, NEW file 86) (2026-12-14)
- **What:** `definitions/86_community_dirkies_walls_windows.json` (59 pieces, generator `dirkies_walls_windows.py`), pack tiles.
  - `walls_interior_house_ddd_01`, all 10 wall types (standard 2x4 blocks: wall W / N, corner, pillar; window W / N, door frame
    W / N): wall, wall with window, door frame, corner and pillar each, one card per type (TikiTown file 21 model and cost).
  - `fixtures_windows_ddd_02`: White Storefront Glass Wall (+ pillar) and Tall Grid Window Wall (glass walls as file 51, with the
    windowGlass onCreate); White and Chrome Double-Hung Windows and four Paneled Storefront Window panes (into a window frame).
- **Not checked:** the paneled panes (24-31) have no wall flag and their pairing (end, middle, two corners) is read from the art;
  they use `ignoreWindowShape`.
- **Test status:** built and checked; NOT tested in game. `In Progress`.

### 142. Rest of Dylan's Block_Trasher (Community, NEW file 87, 32 more KBWCommunityStore copies) and two TikiTown trellises (file 57) (2026-12-14)
- **Block_Trasher (a Blockbuster spoof):** already built and NOT rebuilt: 0-7 large shelf (file 54), 48-55 counters and 60-63 shelf
  (file 41), on your WECommunity_* copies; their fill overlays (8-15, 56-59) are the pack's own `WorldFiller_dylan.lua`.
  The new tiles are not in your WECommunity map, so they go on OUR copies in `KBWCommunityStore` (tiledef 8170, already in your
  mod.info; indexes 192-223 appended, nothing earlier moves), built by `store_data.py` / `store_sheets.py` like files 81 / 82:
  BLOCKTRASHER Wall Sign (3 wide, 16-21) and Wall Letters (3 wide, 32-37), small BLOCKTRASHER sign (22 / 23), "All You Can Watch"
  (2 wide, 26-29), "Newest Releases" (30 / 31), all walk-through wall pieces; "Buy Ten" Standing Sign (38 / 39), walk-through;
  Block Trasher Display Rack (24 / 25) and Blue Store Rack (4 wide, 40-47), shelves 20 per tile with Reinforced versions. The racks'
  fill overlays (vanilla `food_01` / `food_02`, as the pack registers them) are added to our `KBWCommunity_StoreOverlays.lua`.
  Joins from composites (`_tiki_batch/bt_comp.png`). The large shelf's N / W tiles (4-7) have no fill art in the pack.
- **Trellises (TikiTown props-05 62 / 63; user: two separate pieces):** our copies in `KBWTikiTownExtras` 4-7 (62 and 63, each with a
  whole-tile mirror for the other wall; WallOverlay dropped so each is its own object). **Vine Trellis Ladder** (62): ladder flag +
  `BlocksPlacement` + `forceFade` like our ladders, `KBWLadderGuard.OnIsValid` (needs a wall), walk-through. **Small Trellis** (63):
  against a wall, walk-through. One "Garden Trellises" card.
- **Test status:** built and checked; NOT tested in game. `In Progress`.

### 143. OneLife graffiti (TikiTown file 57, generated art) (2026-12-14)
- **What:** your two server-branding images (`media/ui/ServerBranding/OneLife_LoadingEmblem.png`, `OneLife_ServerIcon_source.png`)
  as spray-painted wall overlays: **OneLife Emblem Graffiti** and **OneLife Heart and Knife Graffiti**, both wall directions, centred
  about 2/3 up the wall (128 of 192 px), 58 px square on the wall plane, sheared to the wall. Art generated by
  `tikitown_decor_batch.graffiti_art` into `KBWTikiTownExtras` 8-11 (vanilla graffiti props: WallOverlay + attachedW / N).
  Knox VE's graffiti model: overlay on a wall, 2 uses of `Base.SprayPaint`, no skill, no XP. Preview `_tiki_batch/graffiti_preview.png`.
- **Centring (user, 2026-12-14: the north-wall versions sat too far east):** each image is now placed by its visual weight
  (alpha centroid) on the centre of the wall square (x 32.5 on a W wall, 92.5 on a N wall, measured on a vanilla wall tile).
- **Placement note:** they sit in the TikiTown submod (its copy tileset already has a tiledef); move them if you'd rather have them
  in the base or the Expansion.
- **Test status:** built; NOT tested in game. `In Progress`.

### 144. TikiTown tterika batch: mirrors, low tables, outdoor seating, office blinds, window frame trim, windows (TikiTown, NEW file 59) (2026-12-14)
- **What:** `definitions/59_tikitown_tterika_batch.json` (62 pieces + 4 Reinforced = 66, generator `tterika_batch.py`), pack tiles.
  The BuildingCraft Erika addon has no Erika version of any of these sheets (checked), so pieces come from the tile data.
  - **Already yours, not rebuilt:** every curtain of `fixtures_windows_curtains_tterika_02` (its other 44 tiles are the closed state)
    and the Wooden / Fancy coffee and side tables of `furniture_tables_low_tterika_01`.
  - **Low tables (rest of the sheet):** Light / Black / White / Brown Coffee and Side Tables, Fancy Dark / Dark Oak / Black Coffee
    Tables, a TV Bench in every colour (15), 4 TV Units (shelves 20, Reinforced versions). Your coffee / side table recipes, and
    they join your "TikiTown Coffee Table" / "TikiTown Side Table" cards.
  - **Outdoor seating (`furniture_seating_outdoor_tterika_01`, all):** Fancy Dark / Blue / Dark Oak Outdoor Benches, Red / Yellow /
    Green Beach Chairs, Picnic Table (2x2), Green Plastic Garden Chair.
  - **Mirrors (`walls_decoration_mirrors_tterika_01`, all 10):** wall overlays on W / N walls (the pack's E / S facing tiles), plank +
    glass pane.
  - **Office Blinds (`fixtures_windows_curtains_tterika_03`, 4 colours):** your curtain model and recipe.
  - **Window Frame Trim (`fixtures_windows_frames_tterika_01`, 6 colours):** wall overlays.
  - **Windows (`fixtures_windows_tterika_01`, 4):** White Half-Tiled, Brown Tiled, Brown / Black Sliding, into a window frame.
- Every multi-tile face rendered from the JSON (`_tiki_batch/tterika_final.png`).
- **Test status:** built and checked; NOT tested in game. `In Progress`.
- **Tooltip fix (user, 2026-12-14):** the Office Blinds showed the Hanging Bead Curtain's doorway text, because the tooltip pass gave
  every piece in subcategory "Curtains" that text. Now the bead curtain keeps it, blinds get `Tooltip_KBWCB_WindowBlinds` ("Blinds that
  hang over a window. Open or close them for privacy."), other curtains `Tooltip_KBWCB_WindowCurtain`. New keys in `Tooltip.json`.

### 145. Dirkies beds and bathtub: depth seams fixed (Community, NEW depth override, file 85 unchanged) (2026-12-14)
- **Report (user, in game):** the double beds show seams when zoomed out, the Dark Wood Double Bed also when zoomed in; the single
  beds have a seam too; the 2-wide pieces a bit less.
- **Cause:** the pack's `DEPTH_furniture_more_ddd_01.png` cells have the right outlines but their depth doesn't continue across the
  tile joins (measured with `_depth_seam85.py`: p95 depth step at the join 50-79 on the Dark Wood Double Bed, 98 on the bathtub N,
  63 on the Wooden Double S; tile 91 had 1914 art pixels with no depth at all). A per-tile offset couldn't fix it (still p95 30-55),
  because the cell shapes themselves disagree.
- **Fix:** `dirkies_furniture_depth.py` rebuilds the depth of every bed and bathtub tile (tiles 0-7, 64-119) from one box per
  piece face over its whole footprint, with the box height picked to best match the art outline. The other tiles of the sheet keep
  the pack's depth. The dining tables are not touched (the pack assigns them vanilla depth cells).
  - Written to `common/media/depthmaps/DEPTH_furniture_more_ddd_01.png` in the Community submod (same mechanism as the
    `DEPTH_d_location_sofaking.png` override we already ship). It replaces the pack's file of the same name when our submod loads after CommunityTilePack.
  - Result: join step p95 2 (one depth unit) on every bed and bath face, 0 art pixels without depth.
- **Not fixed (art):** some join pixels in the pack art are see-through (up to 164 px on the Black Slat Double Bed, 74 on the single).
  If a thin seam remains in game, it's the art; the fix would be tile copies in `KBWCommunityIceShell` with the joins closed.
- **New file for WE:** `work/World Essentials - Community Buildworks/common/media/depthmaps/DEPTH_furniture_more_ddd_01.png`.
- **Test status:** built and checked; NOT tested in game.

### 146. Fixes after the in-game check (2026-12-14): Block_Trasher movie overlays, escalator rail placement, Wall Bin is a trash can, two-storey trellis
- **Block_Trasher movie overlays (Community, `KBWCommunity_StoreOverlays.lua`, `KBWCommunityStore` 224-235 appended).** Report: "the movie
  overlays dont seem to be applying to any of the containers". Cause: the movie fill overlays belong to the shelves you already build on
  your copies (large shelf `Block_Trasher_0-3`, file 54; shelf `60-63`, file 41). The pack registers them on `Block_Trasher_*`
  (`WorldFiller_dylan.lua`), which never matches a `WECommunity_Block_Trasher_*` object, and nothing registered them on your names.
  Now registered on `WECommunity_Block_Trasher_0-3` (overlays 8-15) and `_60-63` (56-59), as the pack pairs them, with the overlay art
  copied to `KBWCommunityStore_224`-`235` (append-only; no copy index moved, file 87 still ends at 223). The two file-87 racks keep the
  pack's vanilla food overlays (`food_01_*` / `food_02_*`); not changed. Overlays are drawn with the shelf's own depth cell (yours).
- **Escalator glass railings (Expansion file 11).** Placement is now `{"kind": "object", "requiresFloor": false}`, the same as our TikiTown
  stair railings (files 54 / 55, cloned from VE's stair railings). With `kind: wall` the two upper pieces needed wall support / a floor on
  the upper level. Geometry, cost and object flags unchanged (not hoppable: glass).
- **Wall Bin (Reinforced) is a trash can (Community file 42, `KBWCommunityIceShell` 68 / 69).** Report: "works as a container, but not a
  trash bin". Vanilla's Remove All button (`LootWindow/Handlers/RemoveAll.lua`) and the `emptyTrash` command check only the sprite
  property `IsTrashCan`, and `trashcontainers_01_32` / `_33` don't have it. The piece now uses our copies of those two tiles (vanilla
  art, vanilla props + `IsTrashCan` + `container=bin`, vanilla depth cells), at the free slots 68 / 69 between the pump sinks and the
  decor copies. Vanilla's tiles and Knox VE's decorative Wall Bin are untouched. On a server Remove All also needs `TrashDeleteAll`.
- **Vine Trellis Ladder is one two-storey piece (TikiTown file 57).** User: the small trellis lines up with the top of the tall one and
  should be placed on top of it as one item. `worldessentials.tikitown.props05_trellis_ladder` ("Vine Trellis Ladder (2 Storey)") now has
  two layers per face: the ladder tile on z, the small trellis on z+1 (N: `KBWTikiTownExtras_4` + `_7`, W: `_5` + `_6`). The separate
  `props05_trellis_small` piece and the "Garden Trellises" group are removed (never shipped). Cost = both former pieces (6 planks, 8 nails,
  dirt bag 4 uses), time 250, XP 25. The upper tile has no ladder flag, so the climb still ends one floor up. Pick-up / dismantle of both
  parts go through your `WorldEssentialsBuildworksMultiPart.lua` (kind object, `worldessentials.tikitown.` ids).
  - **Correction after the in-game check (user, 2026-12-14: upper part swapped and on the wrong side of the tile):** the small
    trellis continues the ladder from the square BEHIND the wall one level up. N face: `KBWTikiTownExtras_6` (63 as drawn) on the north
    neighbour (layer `"y": -1`); W face: `_7` (63 mirrored) on the west neighbour (`"x": -1`). Checked by render (`_trellis_stack2.py`).
    Climbing still ends one floor up, stepping off onto that square (the trellis top is walk-through).
  - **Ladder guard (`KBWCommunity_LadderGuard.lua` / `KBWTikiTown_LadderGuard.lua`, ours, generated by `ladders.py`, identical code):**
    `OnIsValid` now returns true for a tile with `dz > 0`, so only the ground tile needs its wall. Single-tile ladders are unaffected.
- **Checks:** `_fix145b_verify.py` (work copy + test bundle: overlay rows, tile props of 68 / 69, definitions, guard in every copy), 0
  failures; `_we_collision_check.py`, `_lua_check.py`, `_container_enforce_test.py` pass. Built and checked; NOT tested in game.

### 147. LED wall lights centred; escalator rails no longer drawn under the floor (TikiTown file 57, Expansion file 11) (2026-12-14)
- **LED wall lights (TikiTown, `KBWTikiTownExtras` 12-19 appended).** Report: the four LED lights sit off-centre. The pack art's
  alpha centroid was x 88-96 on the north wall (centre 92) and 17-34 on the west wall (centre 32.5). Our copies move each light
  along its own wall plane (west wall dy = -dx/2, north wall dy = +dx/2), so it keeps its height and is centred (now 92.0-92.1 /
  32.9). Props are the pack tiles' unchanged; the north ones get the wall preset depth from their `attachedN` flag (the west
  ones have no attach flag, as the pack). The four Green / Blue / Purple / Red LED Wall Light pieces now use the copies; ids and
  costs unchanged. Map-placed pack lights untouched.
- **Escalator glass railings (Expansion file 11, NEW second tileset `WEKBWEscalatorRails` inside `kbwravencreekelevator.tiles`,
  tiledef 8173, so no new mod.info line).** Report: floors draw over the rails. Vanilla draws the rails with the cells of
  16 / 24 / 32 / 40. Measured (`_esc_floor_check.py`): the upper-floor pieces 17 and 36 have 16-22 % of their art FARTHER than
  their own level's floor plane (up to 79-92 depth steps), 37 / 44 / 45 4-5 %, so any floor on that level wins (the vanilla mall
  has no floor there). The 22 rail tiles are now our copies: vanilla art and props, depth = vanilla's cell with each art pixel
  clamped to at most the floor plane, 2 steps nearer (`DEPTH_WEKBWEscalatorRails.png`, in the Expansion's `common/media/depthmaps`);
  26 art pixels of tile 25 that had no depth now have it. Pixels already in front of the floor keep vanilla's value. Map-placed
  vanilla escalators are untouched. Written by `escalator_railings.py` (through `simonmd_elevators.write_assets`, which now writes
  both tilesets into the elevator's tiles file and pack).
  - **Placement over a stairwell (user, in game 2026-12-14: the upper part needed a floor):** Knox's `Placement.validate` runs
    `hasWallSupport` (a floor on the square, or a wall below) on every tile whose sprite type is a wall, whatever the placement
    kind, and `WallNTrans` / `WallWTrans` make a wall type. Vanilla's stair railings block their edge with `collideN` / `collideW`
    and are no wall type. Our rail copies now do the same (`WallNTrans` -> `collideN`, `WallWTrans` -> `collideW`, `wall` dropped;
    not hoppable), so no floor or wall is needed above. Built and checked; NOT tested in game.
  - **New / changed files for WE:** `kbwravencreekelevator.tiles` and `texturepacks/KBWRavenCreekElevator.pack` (now also the rail
    copies), NEW `common/media/depthmaps/DEPTH_WEKBWEscalatorRails.png`, `11_escalator_railings.json` (sprites now the copies).
- **Checks:** `_fix147_verify.py` (both work copies + test bundle: tile props, no rail pixel behind its floor plane, no art without
  depth, definitions use the copies, LED centroids), 0 failures; `_lua_check.py` passes. Built and checked; NOT tested in game.

### 148. Dirkies in-game round (files 85 / 86): re-cut beds / bath / 2-wide tables, 2-tile deck chair, double-hung depth, wall-type paneled storefront windows (2026-12-14)
- **Confirmed in game (user, test bundle):** all dining chairs, the garden armchair, the 1-tile tables, both fancy toilets, the tall grid
  window wall, and every standard wall piece of the 10 wall types (wall, window, door frame, corner, pillar).
- **Beds, Large Deluxe Bathtub, 2-wide dining tables: NEW copies `KBWCommunityIceShellB_88`-`171` (generator `dirkies_fm_copies.py`).**
  Report: the beds still had seams after note 145, the N / S bathtub had a seam, the 2-wide tables a "texture issue in the middle".
  Cause (`_fm_join_view.py`): the pack's tiles overlap. Each double bed's tiles both draw 2,400-7,000 px of the same screen area, the
  tables ~950 px (their semi-transparent floor shadow), and each tile is sorted on its own square, so in game the shared pixels fight
  (one tile's shadow or anti-aliased rim drawn over the other's art). There were also 1-40 px holes on the joins (the bath's green line).
  A depth map can't fix that, so the art is re-cut per piece face: the tiles are composited as the placement ghost draws them, the holes
  on the joins are closed (only within 3 px of a cut line or tile frame edge, so gaps that belong to the art, e.g. between the slats,
  stay), and every pixel is given to ONE tile, the square under the surface it shows (the box geometry of note 145). Result: 0 px drawn
  twice, 0 join holes, every art pixel has depth (box geometry under the new art, capped 2 steps in front of the floor so floor shadows
  show). Props: the pack's, with the Community patch for these tiles (bed groups / grid, table groups, bath water). File 85 now uses the
  copies; ids, names and costs unchanged. Map-placed pack furniture untouched (note 145's depth override still applies to it).
  Note: the game lights each square separately, so a big piece can still show a soft brightness change where two squares meet under
  uneven light; the cut now follows the square line instead of the tile frame.
- **Red Striped Deck Chair: one 2-tile piece.** Report: the chair and the "reclined" one are the two ends of one object. Now
  `community.dirkies.furniture_more.deck_chair` "Red Striped Deck Chair (2 Tile)", 4 facings (layout from renders, `_deck_solve.py`);
  `deck_lounger` removed (never shipped). Cost: planks and nails doubled.
- **Double-hung windows (White / Chrome): NEW copies `KBWCommunityIceShellB_176`-`191`.** Report: wrong on a north wall. The pack's
  `tileDepthTextureAssignments.txt` gives every tile of 8-23 vanilla's WEST window depth (`fixtures_windows_01_0`), the north ones
  included, and flags the N open tiles `attachedW`. The copies keep the whole block in order (closed / open / smashed / glass removed,
  so the state offsets still work), with vanilla's window depth of their own edge and `attachedN` on the north tiles.
- **Paneled Storefront Windows: standalone wall-type windows** (the storefront glass wall model: a wall that provides its window frame
  + `windowGlass` onCreate, like the White Storefront Glass Wall), in the "Dirkies Glass Walls" card. Names per the user: End 1 (29 / 24),
  End 2 (27 / 26, was "Corner 1"), Middle (28 / 25), Single (31 / 30, was "Corner 2"). Same ids.
- **Checks:** `_fix148_verify.py` (work copy + test bundle), 0 failures; `_lua_check.py` passes. Built and checked; NOT tested in game.

### 167. Knox VE "Security Spotlight" pieces renamed: they are pedestrian crossing signals (Community, NEW file 89) (2026-12-16)
- **Report (user):** "security spotlight and security spotlight 2 ... they arent security spotlights, they are walk / dont walk signs for sidewalk
  crossings".
- **Whose:** Knox Vanilla Expanded's (`kbw.vanillaexpanded.tiles.appliances_com_01_154` / `_158`, `lighting/outdoor.json`, Outdoor Lights),
  named by its own keys `IGUI_KBWVE_Tiles_appliances_com_01_154 / _158`. Not ours, not yours. The art is vanilla's pedestrian signal head on its
  bracket (`_walk_sign_view.png`).
- **Fix (no Knox VE file touched, no Knox VE key shipped):** NEW `definitions/89_community_kbwve_names.json` in the Community submod (listed in
  its `manifest.json`), a `patches`-only file (`kbwve_name_fixes.py`): each piece gets a translation key of ours, with
  `IGUI_community_kbwve_appliances_com_01_154` = **Pedestrian Crossing Signal** and `..._158` = **Pedestrian Crossing Signal (2)** in the Community
  `IG_UI.json`. Knox collects patches from every bundle before it loads definitions, so load order does not matter, and a patch for an id that
  is not loaded does nothing (no Knox VE: no effect). Ids, recipes, sprites and category unchanged.
- **For the KBW dev (FYI):** the real fix is the two values in Knox VE's `IG_UI.json`; once that is done, file 89 can go.
- Checks: `_fix167_verify.py` (ids in the installed Knox VE, manifest entries, Knox's merge gives our key and name, stages unchanged, no Knox VE
  key in our IG_UI; Community work copy and test bundle), `_we_collision_check.py`. Built and checked; NOT tested in game.

### 166. Fish Tank, crown moulding end, LED Bar Floor Lights; the theatre neon strips are back to yours (2026-12-16)
- **Fish Tank (TikiTown file 57, `KBWTikiTownPolish` 36 / 37), confirmed in game.** The green triangle at the top of the glass (notes 158 / 162) is
  gone. The glass that reaches over the squares behind the tank is drawn before those squares' table or floor, and that table's far edge is stored
  at the farthest depth (255), so it lost the depth test against the glass and the floor showed through. No depth value can fix that. The glass
  pixels over the squares behind (NW, N, NE of the tank on a Surface-34 table) are removed; the frame, gravel and plants stay, the glass over
  its own table still tints (`tt_polish_copies._behind_glass_mask`). `LightRadius` 1 -> 3 on the two copies (the pack's 1 lit only its own
  square). A table under a light is lit as one flat square: that is how the engine lights objects, accepted as is.
- **White Crown Moulding, End (TikiTown file 57, `KBWTikiTownTrim` 18 / 19), confirmed in game.** The end cap is built over the open end of the
  last run and both sat on the same wall-plane depth, so they z-fought (a hatched strip at the join). The crown end now sits 4 steps nearer
  (`tt_trim_depth.END_CAP_EXTRA_BIAS`). The base trim ends are unchanged.
- **NEW: 7 LED Bar Floor Lights (Community file 88), confirmed in game.** Vanilla's bar floor tiles (`recreational_01` 88-94) are not lights:
  their art is one grey tile, the colour is on `recreational_01_on_88..94`, and the tiles have no `HasLightOnSprite` and a dim colour (several
  without `lightR`, so the engine makes them room switches). **Cyan / Green / Yellow / Red / Magenta / Blue / White LED Bar Floor Light** (Floors >
  Illuminated Floors, card "LED Bar Floor Lights") are working lights on our copies:
  - NEW tilesets `KBWCommunityLEDFloor` (grey, off) and `KBWCommunityLEDFloor_on` (vanilla's coloured art, at the same index), added as tilesets
    3 / 4 to `kbwcommunity_store.tiles` and their art to `KBWCommunityStore.pack` (so no new mod.info line beyond the 12-06 `kbwcommunity_store`
    one). NEW depth maps `DEPTH_KBWCommunityLEDFloor.png` / `_on.png` (the floor plane). Generator `led_floor_lights.py`.
  - Props: `lightswitch`, `HasLightOnSprite`, light colour = the matching vanilla bulb (`LightBulbCyan` 0/255/255 ...; the first build used the art's
    mean colour and looked white), `LightRadius` 4, `IsMoveAble` (so it switches outdoors), `MoveType FloorRug`, `CanScrap` + `Material Electric`.
  - Built as a light lying on the floor (`kind object` + `nativeObject lightSwitch`; a Knox `kind floor` is a plain floor object and can't be a
    light). Recipe: screwdriver, 1 wire, 2 electronics scrap, the bulb of its colour; Electricity 3. Icon = the lit tile.
- **Your 7 LED Bar Floors (Expansion `05_floors.json`), confirmed in game:** `99b_neon_strip_names.json` also gives them `iconSprite`
  `recreational_01_on_<i>`, so the build menu shows the coloured tile instead of the grey one.
- **Theatre neon strips: all our changes reverted (user: "lets revert our changes to the theatre neon strips and leave them untouched").** This
  supersedes the strip part of note 164: `99b_neon_strip_names.json` no longer touches your 24 strips (no names, no cards), your `IG_UI.json` has
  your strip names again and none of the 6 strip card keys, and the 12 Community **... Neon Strip End Cap** pieces are withdrawn (file 88 now
  holds the 5 signs and the 7 floor lights). The outdoor switch lift and strip link that were added to `KBWCommunity_LightGroup.lua` during this
  round are taken out again: it is note 165's file.
- **Floors (user decision):** floors are not made disassemblable. Building a floor already replaces the floor under it, so a player who wants
  to scrap one lays a Wood Floor over it and disassembles that.
- Checks on the final build: `_fix166e_check.py` (floor light colours, recipes), `_fix166f_verify.py` (strips back to yours, no end caps, no copy
  tileset, Lua = note 165), `_light_group_test.py` (lupa, `next` removed), `_lua_check.py`, `_we_collision_check.py`: 0 failures. (The round's
  intermediate checks `_fix166_verify` / `_fix166b_check` / `_fix166c_verify` / `_fix166d_verify` test states that were replaced later.)
  Confirmed in game in single player (test bundle).

### 165. Multi-tile lights switch as one (Community, NEW `KBWCommunity_LightGroup.lua`) (2026-12-14)
- **Report (user, in game):** "unlike our neon strips, the pole position light doesnt turn on all at once, each part must be turned on individually".
- **Cause:** a light built from several tiles is several `IsoLightSwitch` objects (Pole Position: 16 over 8 squares and 2 storeys; the Show Girls /
  Live Show signs: 2). Vanilla links the tiles of one light only through the sprite grid (`SpriteGridPos`), which 12 of Pole Position's 16 tiles
  do not have, and Knox builds each tile as its own object. Our Simon MD strips link by colour and square (`KBWRavenCreek_NeonLink.lua`), which
  does not reach the second storey.
- **Fix (NEW shared file `media/lua/shared/KBWCommunity_LightGroup.lua`, generated by `light_group.py`, Community submod + test bundle):** Knox
  stamps every tile of one build with the same `modData.KBW.groupId` and `partCount`. `ISToggleLightAction:complete` is wrapped once (vanilla's
  action runs first): when the light switched belongs to a build with one of our ids (`community.`, `tikitown.`, `worldessentials.`) and more than
  one part, every other light switch with the same `groupId` (searched 9 squares around and one storey up / down, stopping at `partCount`) is set
  to the same state with the engine's `toggle()`, which reaches every client as vanilla's does. Single lights, other builds and other mods' pieces
  are untouched. Covers the 5 signs of note 164 and any later multi-tile light of ours. Pieces already built keep working (the ids are in their
  modData since the build).
- **For WE:** one new file in the Community submod, no change to your files. Kahlua-safe (no `next`, `goto`, `//`, bitwise, `load`, `debug`).
- Checks: `_light_group_test.py` (lupa, `next` removed; 16-tile sign over 2 storeys on and off, 2-tile sign, other builds / single parts / non-ours
  untouched, original action still runs, wrapped once), `_lua_check.py` pass. Tested against mocks; NOT tested in game, not on a server.

### 164. Vanilla neon: proper names + colour cards for WE's neon strips; Community end caps and neon signs (2026-12-14)
- **Request (user):** the vanilla "Neon Light" tile `location_entertainment_theatre_01_140` and its sheet were not fully implemented; "fix the WE version
  as well ... giving them proper names", build the end caps and the signs in Community, check the strips for the counter issue.
- **What vanilla has / who builds it** (`_vanilla_neon_scan.py`, `_kve_neon_scan.py`, `_vanilla_neon_shapes.py`):
  - `location_entertainment_theatre_01` 136-279: neon STRIPS along the edge of a square, 6 colours (red 136, orange 160, blue 184, green 208,
    pink 232, white 256), each 3 blocks of 8: LOW (floor level: 4 straight edges + 4 corners), END CAPS (dots at the 4 corners, low + high),
    HIGH (top of the wall, `FasciaEdge`). **Your Expansion** builds the strips as 24 pieces "Neon Light - Style 18..41" (`06_furniture.json`,
    light switches). **Knox VE** builds them too ("Neon Light 1..24", wall overlays) and the W / E corner caps; nobody builds the N / S corner caps.
  - Neon Open (`lighting_outdoor_01` 42-47) and Diner Neon (`location_restaurant_diner_01` 48-55): Knox VE builds both; not duplicated.
  - `signs_one-off_lights_01` 0-31 (Pole Position, Show Girls / Live Show pink and blue): built by nobody.
- **For you (Knox Expansion work copy, your files):**
  - NEW `definitions/99b_neon_strip_names.json`, a `patches` file (`displayName` + `group`) listed in `manifest.json` right after
    `99_catalogue_finish.json` (one line). The 24 strips get proper names and one card per colour (as note 69, which had been withdrawn, now
    with names): "Red Neon Strip (Low)", "Red Neon Strip Corner (Low)", "Red Neon Strip (High)", "Red Neon Strip Corner (High)" (levels 1-4),
    the same for Orange / Blue / Green / Pink / White; cards "Red Neon Strips" ... (`worldessentials.family.decorations_and_landscaping_neon_signs_
    <colour>_neon_strips`). The 18 BuildingCraft lights stay in your "Neon Light" card.
  - `Translate/EN/IG_UI.json`: the 24 `IGUI_WEKBW_location_entertainment_theatre_01_*` values replaced with those names, 6 card keys
    `IGUI_WEKBW_neon_strips_<colour>_group` added; your layout kept. Ids, recipes, sprites unchanged.
  - **Counter check:** your strips are `kind: object` with no `needToBeAgainstWall`, and their tiles have neither `solidtrans` nor
    `BlocksPlacement`, so Knox's against-wall branch and "solid placement blocked" never run: a counter or upper cabinet on the square does not
    refuse them. No change. From the code only, NOT tested in game (the test bundle runs without your Expansion).
- **Also in `99b_neon_strip_names.json` (user: "rename and recard like we did with the others"): your 7 light-up bar floor tiles** (`05_floors.json`,
  vanilla `recreational_01` 88-94, Floors / Illuminated Floors). They were "Bar - Style 1 - Glow Floor 1" ... "Bar - Style 5 - Glow Floor 1" (no card)
  and "Bar - Style 6 / 7" (card "Bar"). Now **Cyan / Green / Yellow / Red / Magenta / Blue / White LED Bar Floor** (colour = each tile's own
  `lightR/G/B`), all in one card **LED Bar Floors** (`worldessentials.family.floors_illuminated_floors_led_bar_floors`, levels 1-7), names in your
  `IG_UI.json` (7 values replaced, 1 card key added). Category, recipe, sprites unchanged.
- **Community (NEW file `88_community_vanilla_neon.json`, `vanilla_neon.py`):**
  - 12 **... Neon Strip End Cap (Low / High)** (6 colours): all 4 corner dots as the piece's W / N / E / S faces, on your strips' model (kind object,
    requiresFloor, light switch; the tiles carry the vanilla light), cost screwdriver + 1 wire + 1 electronics scrap + 1 bulb of the colour. Same
    card id and name as your colour cards (levels 5 / 6), so with the Expansion loaded they share the card.
  - 5 signs on the neon validator (`KBWNeonPlacement.OnIsValid`, counters / upper cabinets ignored; its sprite list now includes the 32 sign tiles):
    **Pole Position Neon Sign (8 Wide, 2 Storeys)** (north wall only, tiles 8-15 on the lower storey, 0-7 above, layout checked by render
    `_pole_position_A.png`), **Pink / Blue Show Girls Neon Sign (2 Wide)**, **Pink / Blue Live Show Neon Sign (2 Wide)** (both walls).
  - In the test bundle: In Progress.
- Checks: `_fix164_verify.py` (Community work copy + bundle + Expansion work copy), 0 failures; `_lua_check.py`, `_we_collision_check.py` pass.
  Built and checked; NOT tested in game.
- **Test bundle only (ours, not for WE):** the bundle runs without your Expansion, so for the in-game check it carries copies of your 24 strips and 7
  floors exactly as you define them, with the patch above applied (`vanilla_neon.test_bundle_document`, built in memory by `build_merged_test_mod.py`,
  pack "Knox Expansion - In Progress"; no file of it in the hand-off). Their cards and the Community cards are kept in the bundle. Checked by
  `_bundle_we_neon_check.py`.

### 163. TikiTown trim01 trims: no seam at the joins (own depth); Office Blinds confirmed (file 57, new tileset `KBWTikiTownTrim`) (2026-12-14)
- **Confirmed in game (user):** the 4 Office Blinds (`tterika.blinds_*`). Test bundle: Completed.
- **Report (user, in game, 2 screenshots):** Black / Gray Stone / Tan Stone Base Trim show a thin see-through line where a corner meets a run and where a
  run meets an end; the White Crown Moulding End join "still has issues" (a notch where the cap meets the run).
- **Cause (measured, `_trim_footprint_check.py`):** these are attached sprites whose depth is vanilla's wall preset of their edge (W footprint x 0-65, N
  60-126); a pixel outside the footprint has no depth and is discarded. The stone / black W run is drawn on x 3-66, and its column 66 is exactly the one
  that meets the next square's piece (the next tile starts at 3 = 67 - 64), so every W join lost a 1 px column (the black N run also starts at x 59, the
  corner join). The crown moulding overhangs far more (run W 2-75, run N 50-123, end 50-75): 10 px of each crown join and most of the 26 px end cap.
- **Fix (`tt_trim_depth.py`):** 20 copies (run W / N, corner, end W / N of the 4 sets) in a new tileset `KBWTikiTownTrim` (in
  `kbwtikitown_walloverlays.tiles`, no mod.info change, 24 tiles) with its own `DEPTH_KBWTikiTownTrim.png` (listed in
  `tikitown_wall_overlays.CUSTOM_DEPTH_TILESETS`, no preset assignment): the wall plane of the tile's edge (`kbw_tilepatch._wall_plane_depth`, the
  preset extended along its plane under every art pixel) 4 steps nearer, masked to the art; the inside corner takes the W plane left of x 64 and the N
  plane right of it. Props = the pack tiles' (the ends: note 160's attach flags). The 12 trim01 pieces' faces and icons use the copies; ids, names,
  costs unchanged. Note 160's end copies in `KBWTikiTownExtras` 54-58 are no longer used by file 57 (left in place: indexes are never moved); the
  Newburbs end copies 59-78 are still used by file 35. Newburbs trims (runs 2-65 / 60-123) are inside their footprint and unchanged.
- Checks: `_fix163_verify.py` (work copy + bundle: tileset, depth map = the generated cells, every art pixel has depth, run -> run and run -> end joins
  leave no empty column on either wall), `_fix160_verify.py`, `_fix159_verify.py`, `_fix154_verify.py`, `_lua_check.py`, `_we_collision_check.py`
  pass. Built and checked; NOT tested in game.

### 162. Fish Tank glass: maximum depth (TikiTown file 57, `KBWTikiTownPolish` 36 / 37) (2026-12-14)
- **Report (user, in game, after note 158):** "close". The tank sits on the table and the table shows through the glass, except a small green triangle
  at the back-top of the glass (two screenshots, red arrows) where the floor still shows.
- **Cause (best reading, not proven in game):** note 158 put the glass at the floor cap, at most 250. In the top rows of the tank the surfaces behind it
  (the table's far part, the neighbouring table) are stored at 250-255 in a depth map, so a glass at <= 250 still beat them and hid them.
- **Change (`tt_polish_copies._glass_behind_table`):** every glass pixel is now at the maximum, 255 (`GLASS_MAX_DEPTH`), behind anything that can stand
  behind it. Frame, gravel and fish unchanged (in front of the table top). Consequence: a tank standing on the FLOOR loses the glass tint over the floor
  (the floor wins at 255); frame, gravel and fish stay. If the glass tint matters on the floor, that needs a second copy for floor placement.
- Checks: `_fix154_verify.py`, `_fix152_verify.py`, `_lua_check.py`, `_we_collision_check.py` pass. Built and checked; NOT tested in game.

### 161. Wall art, decals, posters and mirrors confirmed (TikiTown files 57 / 59) (2026-12-14)
- **Confirmed in game (user: "all mirrors, decals, posters, and art can be marked complete"):** all 25 file-57 Posters (wall art and decals,
  the note 159 centred copies included: Abstract Clocks, Sail Boats, Smashing Pumpkins, Alice in Chains, Steppenwolf, Traditional Jesus
  Painting, "What?" Cat Decal) and the 10 tterika Tall / Wide Framed Mirrors. Test bundle: Completed (35 pieces).
- Still In Progress under Decorations: Fish Tank, the 12 trim01 trim pieces (runs, corners, ends), the 4 Office Blinds. The Window Planters
  are Completed since note 152 (their centred copies of note 159 are untested).
- Status change only: no definition or art changed.

### 160. Trim End pieces can be placed on both wall edges (TikiTown files 35 / 57, `KBWTikiTownExtras` 54-78); window frame trims confirmed (2026-12-14)
- **Confirmed in game (user):** all TikiTown window frame trims (the 6 `tterika.window_frame_*`, subcategory Wall Trim). Test bundle: Completed.
- **Report (user, in game):** the White Crown Moulding End and the Base Trim Ends cannot be placed; "it should be the same system".
- **It is the same system** (`kind: overlay` + `needToBeAgainstWall`, an attached sprite on the wall). The difference is the number of faces. Knox pins
  a piece's facing to the faces it has (`KBWBuildingObject` `explicitDirections` / `normalizedDirection`): a run has a W tile and an N tile, so the
  cursor switches between the W and the N wall edge as you aim; an End has ONE tile (the pack gives one end per sheet), so `cursor.north` is always
  false and it can only go on a W-edge wall, never an N wall. Two more pack problems: `tikitown_trim_01_6` (Crown Moulding End) has NO tile
  properties, so Knox does not treat it as a wall decoration at all (it would be built as a loose object); and the Newburbs Base Trim End is a
  single E-face tile flagged `attachedE` (a wall on the NEIGHBOUR square), while Knox's wall check only looks at the piece's own square.
- **Fix (`tt_trim_ends.py`):** every End gets a W face and an N face. 25 copies in `KBWTikiTownExtras` 54-78 (appended; indexes 0-53 do not move;
  tileset 80 tiles): the N end is the mirrored end tile (in every sheet the N run tile is exactly the mirror of the W run tile, IoU 1.0, with a
  2 px shift on the Newburbs sheets and the crown), props = the pack tile's with `WallOverlay` + the attach flag of the edge the copy hangs on,
  depth = the wall preset of that flag (the other copies' rule). Tan / Gray / Black Base Trim End: W = the pack tile (already `attachedW`), N =
  copy. White Crown Moulding End: W = copy of tile 6 flagged `attachedW`, N = copy. Newburbs Base Trim End (10 colours, file 35): W = tile 67
  re-flagged `attachedW`, N = copy. Ids, names and costs unchanged; map-placed pack tiles untouched.
- **Crown Moulding End orientation (user, in game, same day: "the two orientations are reversed"):** the pack tile has no properties, so nothing says
  which wall it is drawn for; the first build used the pack art for W and its mirror for N. Swapped: W = the mirrored copy, N = the pack art
  (`tt_trim_ends.COPY_KEYS`, same copy indexes 57 / 58, box x 50-75 either way). The Tan / Gray / Black and Newburbs ends are unchanged (their
  W tiles are flagged by the pack). If any of them also looks reversed, it is the same one-line swap of the mirror flag.
- **Not changed:** the inside-corner pieces (a free-standing object with its own validator) and the runs.
- Checks: `_fix160_verify.py` (work copy + bundle), 0 failures; `_fix159_verify.py` updated for the bigger tileset; `_lua_check.py`,
  `_we_collision_check.py` pass. Built and checked; NOT tested in game.

### 159. TikiTown Trash Cans and Toilet Roll Holder confirmed; wall art centred on its wall (file 57, `KBWTikiTownExtras` 34-53) (2026-12-14)
- **Confirmed in game (user):** the whole TikiTown Trash Cans category (the 16 file-58 bins and their Reinforced versions) and the Toilet
  Roll Holder (note 154's neon-validator placement). Test bundle: Completed.
- **Report (user, in game):** "a large number of the tikitown decorations dont sit in the middle of the tile, and thus overlap partly into the
  next wall, which then causes it to clip behind" (screenshot: Abstract Clocks Wall Art lost its right frame, Graytoned Sail Boats beside it).
- **Cause (measured, `_wallart_overlap_scan.py`):** the vanilla wall footprint a wall-hung sprite is depth-tested against (preset 4 / 5) is 67 px
  wide, but wall squares step 64 px, so neighbouring wall footprints overlap by 3 px: N walls on x 60-62 and 124-126, W walls on x 0-1 and
  64-65. Art that reaches those columns loses to the neighbouring wall's end and is cut off. Abstract Clocks' black frame is x 124-126 on the N
  face (the whole frame column); Drazion's art for these pieces runs right up to the footprint edge.
- **Which pieces:** of the single-tile wall-hung decorations only these touch the overlap columns: Traditional Jesus Painting, Abstract Clocks,
  Graytoned Sail Boats, Smashing Pumpkins, Alice in Chains, Steppenwolf, the "What?" Cat Wall Decal, and the 3 Window Planters (Blue, Purple, Black).
  The other 18 posters, the graffiti and the LEDs (already centred) are inside. Multi-tile pieces (Fancy Cat, Chinese Landscape: the join is
  the art), the edge-to-edge trim strips (they must join the next square), flags and roofs are not touched. The Window Air Conditioner reaches
  the edge too (confirmed complete, not a decoration): not changed.
- **Fix (`tt_centre_copies.py`):** 20 copies (both faces of those 10 pieces) in `KBWTikiTownExtras` 34-53 (appended; 34-39 were empty padding of the
  last row, so indexes 0-33 do not move; tileset 56 tiles). The art is slid ALONG its wall plane to the middle of the safe interval (N 63-123,
  W 2-63): dy = +dx / 2 on a N wall, -dx / 2 on a W wall, so it keeps its height on the wall (as the LED copies). Props = the pack tiles'. Depth =
  vanilla's wall preset of the attach flag (the other copies' rule); 2 tiles (the Cat Decal, flagged `attachedE` by the pack) have none, as the
  pack's. Pieces keep ids, names, costs; their faces and icons use the copies. Abstract Clocks' N art is 62 px wide, 1 px more than the interval:
  centred, one frame column is still in the overlap. Map-placed pack tiles untouched.
- Checks: `_fix159_verify.py` (work copy + bundle), `_fix154_verify.py` (statuses), 0 failures; `_lua_check.py`, `_we_collision_check.py` pass.
  Built and checked; NOT tested in game.

### 158. Fish Tank glass: farther back, so the table shows through (TikiTown file 57, `KBWTikiTownPolish` 36 / 37) (2026-12-14)
- **Report (user, in game, after note 154's seating fix):** the tank now sits on the table, but the glass still shows the floor, not the table.
- **Cause:** note 154 put the glass 4 steps behind the table-top cap, i.e. only 2 behind a VANILLA table top (the cap is 2 in front of it). A
  table of another sheet sits farther back than that estimate, so the glass (written first, translucent) kept beating the table at those
  pixels and hid it.
- **Change (`tt_polish_copies._glass_behind_table`):** the glass depth is now the floor cap (the farthest value that still beats the floor),
  at most 250, and never nearer than the old value. Rows 130-200: 195-250 (was 126-223), the table-top cap is 122-219. Frame, gravel and
  fish unchanged (in front of the table top). Art and position unchanged.
- **Expected look:** over the table the table shows (the glass tint does not blend over it: a translucent pixel behind the table is
  covered); over the floor / air the glass stays tinted. If the tint over the table is wanted, that needs the table drawn first and
  the glass nearer, which the engine's draw order here does not give us (the report says it does the opposite).
- Checks: `_fix154_verify.py` (depth map in the work copy and bundle equals the cells), `_fix152_verify.py`, `_lua_check.py`,
  `_we_collision_check.py` pass. Built and checked; NOT tested in game.

### 157. Orange Door Trim walk-through like the other colours (TikiTown tile patch) (2026-12-14)
- **Report (user, in game):** Orange Door Trim deletes nothing but is solid, so it blocks the doorway it goes around. Black Door Trim works.
- **Cause (Drazion's pack data):** the Door Trim of every trim sheet is tiles 6 (W) / 7 (N) with `attachedW` + `doorFrW` / `attachedN` + `doorFrN`.
  Knox's `applyPartFlags` reads the `doorFr` type as a door frame (`isDoorFrame`), so the piece is a walk-through frame. On
  `tt_newburbs_trim_add_01_orange` tiles 6 / 7 have no properties at all (the art is the same door frame, render `_door_trim_view.png`),
  so Knox built a plain solid wall-edge piece.
- **Fix:** `kbwtikitown_tterika.patch.tiles` (tiledef 8180, additive) gives orange 6 / 7 exactly the black sheet's props. No other tile
  on that sheet changes. Definitions unchanged. Map-placed copies of those two tiles become door trim too (none expected: the pack never
  typed them). Orange Door Trims already built keep their solid object; remove and rebuild them.
- Checks: `_fix157_verify.py` (work copy + bundle), 0 failures; `_lua_check.py`, `_we_collision_check.py` pass. Built and checked; NOT
  tested in game.

### 156. Window trim and garage door trim no longer destroy the wall (TikiTown file 35) (2026-12-14)
- **Report (user, in game):** Yellow Window Trim, Corner 2 and Yellow Garage Door Trim 3 destroyed the wall they were placed on.
- **Cause:** the earlier fix (overlay model) covered only the Wall Trim and Base Trim pieces. The 10 window trim pieces (2 corners, 8 runs)
  and 3 garage door trim pieces of each colour were still `placement.kind: wall`, although their tiles are pure overlay art (`WallOverlay` /
  `attached*`, no Wall / Window / Door flags). For a `kind: wall` piece Knox's `findReplaceableWall` replaces the wall on that edge, so the
  wall became the bare trim.
- **Fix (`newburbs_trim.py`):** those 130 pieces (10 colours) are now `{"kind": "overlay", "needToBeAgainstWall": true}` like the wall trim:
  drawn on the wall, which stays. Object block = the wall trim's (pass-through, not barricadable, dismantable), no wall `health`,
  `pieceClass` decoration. The window trim loses `dontNeedFrame` / `providesWindowFrame` (an overlay hangs on a wall, window or door frame
  that is already there; it no longer stands in for a window frame). Door Trim (`doorFrW` / `doorFrN`, a real door frame) stays a wall
  piece. Same ids, names, costs.
- Pieces already built stay as they are (the replaced wall does not come back).
- **Not changed, flagged:** `_wall_kind_overlay_scan.py` also lists `kind: wall` pieces on overlay-only tiles in files 27 / 28 (garage
  frames), 40 (lower walls, 315), 42 (garage trim, 189), 55 (6 newel posts) and the Soundproof window panel copies the old window trim model.
  None reported; to check in game whether they replace the wall.
- Checks: `_fix156_verify.py` (work copy + bundle), 0 failures; `_lua_check.py`, `_we_collision_check.py` pass. Built and checked; NOT
  tested in game.

### 155. LED wall lights confirmed; wall art pick-up patch withdrawn (TikiTown file 57) (2026-12-14)
- **Confirmed in game (user):** all 10 LED Wall Lights (note 151 validator, note 152 blue, note 148b colours).
- **Wall art: note 151's tile patch is withdrawn.** Pick Up still did not work on Sunset Wall Art (Tall). Cause (vanilla, not ours):
  `ISMoveablesAction:new` builds the pick-up props from the WALL (`ISMoveableSpriteProps.fromObject`); for a player-built wall (a
  dismantable `IsoThumpable`) that returns `ISThumpableSpriteProps`, which has no `spriteProps`, so the search for the attached art is
  skipped and the action tries to pick up the wall. Art on map walls would pick up; art on built walls cannot (WE's posters too). Fixing it
  needs a new Lua wrapper; the user chose to keep the wall art as plain overlays with Knox's Remove instead. So
  `kbwtikitown_tterika.patch.tiles` no longer adds `MoveType WallObject` to the 36 `tikitown_wall_decoration_05` tiles (they are the
  pack's again, map-placed copies too). Definitions unchanged.
- Checks: `_fix151_verify.py` (now checks the patch adds no MoveType) and `_fix154_verify.py`, 0 failures; `_lua_check.py` passes. Built and
  checked.

### 154. Dylan / TikiTown confirmations; BLOCKTRASHER sign raised; toilet roll on the neon validator; fish tank seated on the table (2026-12-14)
- **Confirmed in game (user):** every Dylan piece that was still In Progress (test bundle: all 329 Dylan pieces Completed), all TikiTown
  floors (raised edges and steps, file 58), all TikiTown furniture (the 26 tterika low tables / TV benches), all couches (Red / Yellow /
  Green Beach Chair, Fancy Dark Outdoor Bench, on the note 152 copies) and the 4 remaining tterika windows (Brown Tiled, White Half
  Tiled, Brown / Black Sliding).
- **TikiTown bins, Reinforced versions:** they already exist (all 16 file-58 bins have the `reinforce` tag, so `<Name> (Reinforced)`,
  capacity 100, is built). In the test bundle the `.reinforced` rule had filed them under Completed while their bases were In Progress,
  so they looked missing. Test bundle only: the 32 pieces are now In Progress together. Nothing changed in the definitions.
- **BLOCKTRASHER Wall Sign (3 Wide) raised** (Community file 87, `KBWCommunityStore` art / depth only): the gap to the wall top was 64 rows
  (W) / 52 (N), now 5 on both faces (`store_data.SHIFTED`, Block_Trasher 16-18 up 59, 19-21 up 47; the tiles' top rows allow 60 / 57, so no
  art is lost). Depth = the wall plane of its edge, as the raised letters (note 149).
- **Toilet Roll Holder still wanted the opposite wall** (after note 152's copies). It now uses the neon placement validator
  (`KBWNeonPlacement.OnIsValid`, as the LED lights): `needToBeAgainstWall` removed, the wall test reads the tile's attach flag, which is the
  edge the copy's art sits on (`KBWTikiTownExtras` 32 attachedW / 33 attachedN), and refuses a second one on the same edge.
  `KBWNeonPlacement.lua`'s sprite list now includes the two copies.
- **Fish Tank: "placement spot is off the table", and the glass showed the floor instead of the table.**
  - Position: the table-top Lua lifts a piece by (table Surface - own Surface) units (2 px each). The tank's Surface 18 / 20 lifted it 32 /
    28 px on a Surface-34 table, and its art (bottom row 193 / 192) landed 12 / 8 px above the table top, behind the table. The copies
    (`KBWTikiTownPolish` 36 / 37) now seat it as vanilla table-top items (`k._dylan_recentre`, plus that lift): moved (-4, +11) / (0, +8).
    On the floor the same rule puts it on the floor plane. The depth cell moves with the art.
  - Glass: the 1,629 translucent px per tile (alpha 41-199) wrote depth in front of the table, so the table under the tank lost the depth
    test there. They now sit 4 steps behind the table-top cap of their row (no farther than the floor cap); frame, gravel and fish stay in
    front of the table.
- Checks: `_fix154_verify.py` (work copy + bundle), 0 failures; `_fix149` / `_fix151` / `_fix152_verify.py` 0 failures; `_lua_check.py` and
  `_we_collision_check.py` pass. Built and checked; NOT tested in game.

### 153. TikiTown: windows trimmed, trellis top on its own square (file 57) (2026-12-14)
- **Confirmed in game (user):** the TikiTown shelves (White / Black / Light / Dark Brown TV Unit), both Black Half Walls, and the 9
  remaining TikiTown windows (Brown Round, Small Slit, Brown Double, White Double-Hung, the three 2-wide ones, both Old Style).
- **Removed (never shipped):** Tall Arched Window (Left / Right), Tall Paned Window and their three Tall ... Window Frames
  (`tikitown_windows_01` 16-21): too big for any window wall piece, wrong angle, misaligned. File 57 is now 66 pieces.
- **Vine Trellis Ladder (2 Storey):** the upper part now sits on the ladder's OWN square one level up (like the Iron Ladder Top),
  not on the neighbour square behind the wall, where it clipped. The art is moved by that square's screen offset (N +64 / -32, W
  -64 / -32), so the picture is the same; copies `KBWTikiTownExtras_6` (N, attachedN) / `_7` (W, attachedW). Render
  `_trellis_stack3.png`. CONFIRMED in game (user, 2026-12-14).

### 152. TikiTown in-game round: cleaned-up copies for beach chairs / Fancy Dark bench / 2-wide concrete steps / fish tank; toilet roll on its own wall; blue LED (files 57 / 58 / 59) (2026-12-14)
- **Confirmed in game (user):** OneLife graffiti (both), window planters, Outdoor Water Spigot, Picnic Table, Green Plastic Garden Chair,
  Blue / Dark Oak Outdoor Benches.
- **NEW tileset `KBWTikiTownPolish` (38 copies, in `kbwtikitown_walloverlays.tiles`, no mod.info change) with its own
  `DEPTH_KBWTikiTownPolish.png` (generator `tt_polish_copies.py`):**
  - Red / Yellow / Green Beach Chair (clipping) and Fancy Dark Outdoor Bench (see-through pixels, worst on the rear-facing ones):
    Drazion's pack gives most of these tiles no depth (the engine then uses the whole-tile slab) and 2,500-3,200 partly transparent px
    per bench tile. Re-cut like the Dirkies beds (note 148): one tile per pixel, joins closed, 1 px bleed, box depth over the footprint,
    halo cleared and hard rim. The gaps between the bench slats are art and stay.
  - Concrete Platform Steps (2 Wide) (clipping, N orientation): the same re-cut (no pack depth either).
  - Fish Tank (see-through pixels, clipping on a table): halo cleared (the glass stays translucent); depth = the pack cell capped at
    the table top it stands on (Surface 18 / 20) and at the floor. The copies are on the TikiTown table-top list.
  - Props = the pack tiles'. Same ids, names, costs. Map-placed pack tiles untouched.
- **Toilet Roll Holder** wanted the opposite wall: the pack draws 10 / 11 on the square's E / S edge but flags them attachedW / N. Copies
  `KBWTikiTownExtras` 32 (W) / 33 (N) move the art onto the flagged edge (one square back; Facing E / S as vanilla's wall objects).
- **Blue LED Wall Light:** the pack's north blue tile is a dark teal; its copy is now the green north LED recoloured to the west one's blue.
- **Vine Trellis Ladder top, clipping:** not changed. The art continues through the upper level's floor line; a floor on the square
  above the ladder draws over it (and blocks climbing, as for any vanilla ladder). Leave that square open.
- Checks: `_fix152_verify.py` (work copy + bundle), 0 failures; `_lua_check.py` passes. Built and checked; NOT tested in game.

### 151. Wall art picks up, LED lights no longer stack; escalator railings confirmed (TikiTown file 57) (2026-12-14)
- **Escalator Glass Railings (Expansion file 11): confirmed in game (user).**
- **Wall art pick-up.** Report: many of the new framed pieces (e.g. Sunset Wall Art (Tall)) only offer Remove. Vanilla picks wall art up as
  a moveable only when the tile has `MoveType WallObject`. Drazion's `tikitown_wall_decoration_06` (your posters) and `_09` tiles have it;
  the 36 `tikitown_wall_decoration_05` tiles file 57 builds have only `IsMoveAble` + `PickUpWeight`. The TikiTown tile patch
  (`kbwtikitown_tterika.patch.tiles`, tiledef 8180, additive) now adds `MoveType WallObject` to them (`kbw_tilepatch._tt_poster_groups`).
  Map-placed copies of those tiles become pick-up-able too, like vanilla wall art.
- **LED wall lights could stack.** They now use the neon placement validator (`KBWNeonPlacement.OnIsValid`, same as the neon signs):
  a wall behind, and no other neon / LED light on the same edge of the square. The pack's west LEDs had no attach flag, so our copies
  (`KBWTikiTownExtras` 13, 15, ... 31) now carry `attachedW` (their depth = the wall preset of that edge). `needToBeAgainstWall` removed
  from the 10 LED pieces (the validator does the wall test). `KBWNeonPlacement.lua`'s sprite list now includes the 20 LED copies.
- Checks: `_fix151_verify.py` (work copy + bundle), 0 failures; `_lua_check.py` passes. Built and checked; NOT tested in game.

### 150. TK confirmed (2026-12-14)
- **Confirmed in game (user):** every TK piece that was still In Progress: the 8 Reinforced trash cans / dumpsters (note 134) and the Wall
  Bin (Reinforced) on its trash-can tile copies (note 146). Test bundle: all 64 TK pieces Completed. Note 134 is still HELD (not in a tag)
  until the user releases it.

### 149. Block Trasher fixes after the in-game check (Community file 87, `KBWCommunityStore` art / depth only) (2026-12-14)
- **Display Rack / Blue Store Rack: food overlays only showed where they overlapped the rack's own art** ("an overlay on the rear side,
  nothing on the front"). An overlay sprite is drawn with its shelf's depth cell; the cell was masked to the shelf art plus our COPIED
  overlays only, and these racks use vanilla `food_01_*` / `food_02_*` overlays (by name), so every overlay pixel outside the rack had
  no depth and was discarded. The cells now also cover the vanilla overlay art (`store_assets.write_store_assets`).
- **Wall signs: "invisible pixels" at the ends.** The faint anti-aliased rim (alpha 1-250, 300-900 px per tile) wrote full depth and cut
  a see-through line into the wall. Every Block Trasher wall sign now gets the hard edge the other store copies have (note 104).
- **BLOCKTRASHER Wall Letters: raised to the top of the wall**, as far as the tile allows (120 rows W, 117 N; the top of tiles 34 / 35
  is now row 0; ~26 rows under the wall top). Depth = the wall plane of their edge (the pack cell no longer lines up after the move).
- Same sprites and ids. Checks: `_fix149_verify.py` (work copy + bundle), 0 failures. Built and checked; NOT tested in game.

### 148c. All Dirkies confirmed; Block Trasher shelf names (2026-12-14)
- **Confirmed in game (user):** every Dirkies piece that was still In Progress (beds, bathtub, deck chair, double-hung windows, paneled
  storefront windows, storefront pillar). Test bundle: all 552 Dirkies pieces Completed.
- **Names (Community, `name_tooltip_pass.NAME_BY_ID`, translation values only; ids and keys unchanged):** the two movie shelves you build on
  your `WECommunity_Block_Trasher_*` copies (their movie fill overlays are note 146): `blocktrasher_bookshelf` "Store Bookshelf" ->
  **"Movie Store Shelf"** (and its Reinforced), `Block_Trasher_60` "Angled Shop Display Shelf" -> **"Angled Movie Display Shelf"**.

### 148b. Second Dirkies pass + more LED colours (2026-12-14)
- **Confirmed in game (user):** all Dirkies tables (1-tile and the re-cut 2-wide), the White Storefront Glass Wall.
- **Beds / bath (re-cut copies):** report: seams at some zoom levels and in the faded see-through view, and a texture problem on a
  headboard in one orientation. (1) Every copy now also draws the opaque pixels 1 px past its own region (same colour and depth as
  the neighbour's), so the hard cut no longer blends with transparency when the game filters the texture at zoom or fades the
  piece. (2) Art above the box was always given the back plane; a headboard on the FRONT edge (Dark Wood Double S / W, the
  Wooden Double's tall footboard posts, the bath's front shower pole) then sorted behind things. Those pixels now take the front
  plane where the pack's own depth clearly says so (12+ steps); everything else keeps the continuous box. Same slots and names.
- **Double-hung windows: Restore Window.** Report: no option with Glassmaking 5, a pane and the glass cleared. The restore check
  only accepted TikiTown buildable ids, and the sprite fallback only lists pack sheets, not our copies. `KBWTikiTown_WindowRestore.lua`
  now also accepts `community.*` ids (any glass-removed IsoWindow built from our Community pieces). For WE: this Lua ships in the
  TikiTown submod, so Community windows get Restore only when TikiTown Buildworks is loaded too.
- **LED wall lights (TikiTown file 57):** 6 new colours to match the neon strips and lanterns: Orange, Yellow, Cyan, Magenta, Pink,
  White (`worldessentials.tikitown.light_led_<colour>`, the same card, levels 5-10). Art: the green LED recoloured (hue change; white
  desaturated), centred like the others, `KBWTikiTownExtras` 20-31. Light = the neon / lantern light of that colour. Same cost.
- **Checks:** `_fix148_verify.py` 0 failures; `_lua_check.py` passes. Built and checked; NOT tested in game.

## Hand-off 2026-12-06 (tag `handoff-2026-12-06-dylan-store-garden-lights`)
Compare: https://github.com/AvaliraL/pz-buildworks/compare/we-baseline-2026-12-06...handoff-2026-12-06-dylan-store-garden-lights

### 132. Addendum 2026-12-06b: custom counter tops and neon strip light colours now in the Expansion
Second compare (tag `handoff-2026-12-06b-ravencreek-tops-neons`, on top of the first; new baseline `we-baseline-2026-12-06b` = your
2026-12-06 files plus two more files we now track, exactly as you ship them):
https://github.com/AvaliraL/pz-buildworks/compare/we-baseline-2026-12-06b...handoff-2026-12-06b-ravencreek-tops-neons

This replaces the "held" item of the first compare. Three files, all yours, all additions or value changes only:
- `raven_05_simonmd_countertops.json`: your 4 marble tops are untouched. 13 custom-texture tops are added (notes 115, 119, 122, 127):
  almond granite, azul, babylon, bamboo, bardiglio, basalt, cloudy quartz, fantastico, gray granite, green, red, stringy marble,
  white marble. Same scheme as yours: ids `worldessentials.simonmd.countertop_<slug>`, group `worldessentials.simonmd.countertop_marble`
  ("Marble Counter Tops", levels 5-17 after your 1-4), keys `IGUI_WESimon_countertop_<slug>`, tooltip `Tooltip_KBWCB_CounterTop`,
  callbacks `KBWRavenCreekCounterTop.OnIsValid / OnCreate`. They use tiles 96-511 of `KBWRavenCreekTops`, which is already in the
  first compare (together with the Lua mapping, `CCOUNT = 13`). No manifest change (your manifest already lists `raven_05`).
- `Translate/EN/IG_UI.json`: 13 name keys (`IGUI_WESimon_countertop_<slug>`); the group key is yours.
- `kbwravencreek.tiles`: only `lightR` / `lightG` / `lightB` change, on 110 tiles (neon strips and signs 311-336, neon wall lights
  154-205, colour copies 409-422 and 478-495; notes 125, 127: the lantern rule, pink 255/40/140). Every other byte is your file
  (checked: it parses and re-serialises to your exact bytes, and apart from these values it equals ours). Art, pack, depth maps
  and tile indexes are unchanged.

Tested like the rest: confirmed in game in single player (test bundle), not on a server. The build step is
`simonmd_countertops.export_defs_to_expansion` and `neon_placement.export_tiles_to_expansion` (run by `build_simonmd_mod.py`).

**Baseline:** your 2026-12-06 update (Steam manifest 9064544845109447764). It removed the Woodwork XP from every poster
(TikiTown 23 / 25, Expansion `raven_07_simonmd_decor.json`) and newly tracks `raven_07_simonmd_decor.json` and
`KBWRavenCreek_CounterTops.lua` in the Expansion. Our sources already carry your poster change. You merged none of notes
78-131, so this compare holds the whole round (notes 78-131 below, by number).

**Tested:** every piece was confirmed in game in **single player** (test bundle, user). **Multiplayer was not tested.**
Also not tried in game: Lifestyle's "requires mat" option for Yoga Aids (note 83 / 130). MP-sensitive items, please look at
these on a server: electric heaters (84, 88: the switch and heat on a second client, generator power on a dedicated server),
the elevator ride (85: no kick or rubber-band), street light bulbs and the sledgehammer on two-storey lights (80, 94, 112,
121: bulb change seen by a second client), Restore Window (81, 116, 120), Take Pinned (82).

### 133. Addendum 2026-12-06c: no construction XP on our posters either (your 2026-12-06 rule)
Third compare (tag `handoff-2026-12-06c-poster-xp`, on top of the second):
https://github.com/AvaliraL/pz-buildworks/compare/handoff-2026-12-06b-ravencreek-tops-neons...handoff-2026-12-06c-poster-xp

- **Your rule, as we read it from your update:** every piece with subcategory `Posters` lost `construction.xp` (Woodwork 10): the
  2 TikiTown 23 and 4 TikiTown 25 posters and the 7 `raven_07` posters. Pieces in other subcategories kept their XP (statues,
  wall shelves, chalkboard, speakers, neon signs). Time, sounds, skill requirements and cost are unchanged.
- **Applied to ours:** 5 Community pieces in two files lose the `xp` key (Woodwork 5) and nothing else: `77_community_dylan_diorama.json`
  (Apollo 11 Board, Blue Information Board, Mars Surface Poster, Mars and Mankind Poster) and
  `82_community_dylan_bookies_store.json` (Store Notice Poster). Your TikiTown posters, the Cosplay Squid Poster (file 68) and the
  `raven_07` posters already had no XP, so they are unchanged.
- **Build step:** `name_tooltip_pass.strip_poster_xp` (called from `apply`, so every builder and the test bundle get it).
- Built and checked; not tested in game.

### 134. Reinforced TK trash cans and dumpsters (Community, files 42 / 49) (2026-12-06)
Goes out in `handoff-2026-12-16-decor-dirkies-lights` (listed there). Confirmed in game (2026-12-14).

- **Pieces (8 new `.reinforced` buildables):** `community.tk.containers.trash_containers_tk_01_0` Steel Trash Can, `_2` White Trash Can,
  `_4` Green Recycling Bin, `_6` Blue Recycling Bin, `_8` Yellow Waste Bin, `_10` Black Trash Barrel (file 42), and `dumpster_green`
  Green Dumpster, `dumpster_brown` Red Dumpster (file 49). Names "<Name> (Reinforced)", translation key `<id>_reinforced`, tooltip
  `Tooltip_KBWCB_StorageReinforced`.
- **Mechanism:** the 8 bases got the `reinforce` tag (file 42 is a hand-maintained deliverable now, so the tag is in the JSON; file 49
  in `emit_tk_dumpsters.py`). `counter_variants.add_variants` adds the sibling: same art and faces (dumpsters stay 2 tiles, 4
  facings, same tile layout), same container type `metal_shelves`, capacity 100 per tile (bases: 30 per trash can, 40 per dumpster
  tile), military-crate cost.
- **Cost (reinforced):** welding mask (tool), torch 4, rods 4, small sheet metal 2, sheet metal 2, scrap 1 (skills / knowledge as the base).
- **Base cost UNCHANGED (user, 2026-12-06):** the 8 bases keep `kbwve.extended.metal_light` (torch 2, rods 1, small sheet metal 2,
  scrap 2). They are in `counter_variants.HALVE_EXCLUDE`, so note 24's half-cost rule does not apply to them; their requirements
  are byte-identical to WE's. (Base stages may get `allowSpriteReuse` for the shared art.)
- **Files:** `42_community_tk_containers.json` (6 bases changed, +6), `49_community_tk_dumpsters.json` (2 bases changed, +2).
  Nothing else changed. Knox Vanilla Expanded's bins untouched.
- **Test status:** built and checked (no duplicate ids, WE collision check clean). NOT tested in game. In the test bundle the 8
  Reinforced pieces are In Progress, the bases stay Completed.
- **In-game report (user, single player, 2026-12-06): "dumpsters don't have the new capacity and build instantly".**
  - **Instant build, cause found:** every Reinforced piece gets the military crate's construction (stage level, time 50,
    `BuildMetalStructureMedium`). The TK bases build in 75 (cans) and 100 (dumpsters, `BuildWallMetal`, set at buildable level), so the
    Reinforced ones took half the time. All ~210 other reinforced pieces are also at 50 against bases of 60-220, so this is the same
    everywhere; the TK pieces were just compared against their base. **Fix:** for these 8 only (`counter_variants.BASE_CONSTRUCTION_IDS`)
    the Reinforced piece copies the base's effective construction (time, timedAction, completion sound, category, xp 30). Nothing else changed.
  - **Capacity, cause NOT proven.** Code path read (Knox `KBWBuildingObject:create`): the dumpsters and cans are plain `IsoThumpable`s
    (no `isProp`, no attached / floor / roof flags), the tile's container type `bin` replaces the definition's `metal_shelves`
    (`nativeContainerType`), then `Properties.applyToObject` sets `stage.container.capacity` on `part:getContainer()`: the same code and the
    same stage keys as the base (the only differences base vs Reinforced in the bundle are cost, construction, name, tooltip). The tiles are
    `container=bin`, `ContainerCapacity` 30 (dumpster tiles, both tiles), 8-20 (cans), `IsTrashCan`, `IsMoveAble`; nothing in Knox, WE or our Lua
    reads `IsTrashCan` / `bin` for capacity. console.txt (session of 13:42) has no build or container lines: Knox does not log a build,
    and our `ContainerCapacities` line only prints for stages using `kbwcbContainerCapacity`. **Change:** the 8 Reinforced stages now also carry
    `kbwcbContainerCapacity: {bin: 100}` (our property, keyed by the container's real type, applied after Knox's), so each tile's actual container
    is set to 100 and the console prints `[KBWCommunity] ContainerCapacities <id>: N container(s), set bin=100` per tile.
    If the capacity is still wrong in game, that line says how many containers each tile has and which type.
  - **Check next test:** build a Reinforced dumpster (expect 2 log lines, one per tile, `set bin=100`) and a Reinforced can; open it, capacity 100.
  - Bases byte-identical before / after (bundle, files 42 and 49 in `work/`); only the 8 `.reinforced` entries changed.
- **Second in-game report (user, 2026-12-06, after the `kbwcbContainerCapacity` change): "no change in our dumpster capacity".
  Investigation (2026-12-06, same day, code only):**
  - **Build path:** the dumpster and can tiles carry no `isProp`, no `IsoType`, and are not floor / wall decoration / roof / glass /
    garage door sprites, so `NativeObjectFactory.resolve` returns nil and `KBWBuildingObject:create` takes the final `else` branch
    (`IsoThumpable.new`, `buildUtil.setInfo`, `AddSpecialObject`). SpriteGridPos is read only by `Placement.lua` (cursor), not by `create`.
    **Every branch of `create` that makes a world object calls `Properties.applyToObject`** (lines 1488, 1515, 1563, 1594, 1650 of
    `KBWBuildingObject.lua`; the Steam copy is byte-identical to `reference/`). So the "skips applyToObject" hypothesis is wrong.
    The dumpster path is the one at line 1650, the same as every fridge, and fridges do print `ContainerCapacities` lines
    (last seen 2026-11-23).
  - **Why the console had no line:** the latest `console.txt` session (13:52 to 14:01) loaded the new bundle (staged 13:51, both new
    Lua lines registered) but holds only ~40 seconds of play after `OnGameStart` and no build. The report most likely came from the
    session before the property was added, or from an object built earlier. So the second attempt has NOT been tested at all.
  - **Vanilla:** `ItemContainer.setCapacity` only warns above 100 (vehicle part, item) and stores it; `getEffectiveCapacity` is capacity
    x 1.3 / 0.7 for Organized / Disorganized and nothing else; nothing reads `IsTrashCan` or the `bin` type for capacity (`bin` is only in
    a "can a corpse fit" list). `createContainersFromSpriteProperties` only runs when the object has no container.
  - **Base dumpsters' 40:** same path, `container.capacity` 40 runs after `setInfo`, so by code they get 40 (cans 30). Knox logs nothing,
    so this was never visible in a log; the new log line shows it (`before -> after` for the bases too).
  - **Change (new file, nothing else touched):** `KBWCommunity_ContainerEnforce.lua` (shared, generated by
    `container_caps.write_container_enforce_lua`, written by both builders). It wraps `Properties.applyToObject`, for `community.tk.containers.*`
    builds only: (1) prints `ContainerEnforce <id> tile=<n> sprite=<sprite>: bin=30 -> bin=100`; (2) sets `kbwcbContainerCapacity` again
    right after; (3) re-reads the capacity 2 and 120 ticks later and sets it again if something put it back (and sends the containers to
    clients on a server), printing `capacity had changed` / `capacity holds`. It is a separate file because
    `KBWCommunity_StageProperties.lua` is WE-owned (work/ holds WE's copy, which we did not touch). Mock-tested only (lupa, `next = nil`).
  - **New file for WE:** `work/World Essentials - Community Buildworks/42/media/lua/shared/KBWCommunity_ContainerEnforce.lua`. A
    diagnostic plus safety net; the WE dev can drop it once the in-game result is known.
  - **Check next test:** console must show `ContainerEnforce: watching community.tk.containers.* builds` at load, then per tile of a
    built piece a `before -> after` line, and a `tick 120 ... capacity holds: bin=100` line. No line at all after building = `create`
    never reached `applyToObject` (send me the console). `capacity had changed` = something resets it after the build (send that line).
    A `bin=100` that holds while the panel shows less = the screen reads another number.
- **Third in-game report (user, single player, 2026-12-06 ~14:45, "both sides say 39") and the REAL cause of "no log line":**
  - **The world did not run our bundle.** `console.txt` (session start 14:46:26) has two Lua states. State 1 (main menu, no `st:`
    tag) loaded `TikiTownCommunityTest` and printed our `ContainerEnforce: watching` line. State 2 (`st:0`, the actual game) loaded the
    save's own mod list: `WorldEssentials`, `TikiTownKBW`, `KnoxCommunityTilepack` (line 9999 / 10142 / 10148, the Steam WE copy),
    and NOT `TikiTownCommunityTest`. So everything built in that world came from WE's Steam definitions: there is no Reinforced
    dumpster in them (grep of its `49_community_tk_dumpsters.json`: no `reinforced`, only the base with `container.capacity 40`), and
    none of our Lua (Enforce, `kbwcbContainerCapacity`) exists there. The missing `ContainerEnforce` / `ContainerCapacities` lines are
    therefore expected, not a failed wrap. The test bundle must be the enabled mod of the SAVE (instead of WE), not only in the main menu.
  - **Real build path (Knox 3772269882, `KBWBuildingObject.lua`):** dumpster and cans have no `isProp`, `NativeObjectFactory.resolve`
    returns nil (no `IsType`/native class), so `create` takes the final `else` (line 1599-1657): `IsoThumpable.new`, `nativeContainerType`
    gives `bin`, `buildUtil.setInfo` (`ISBuildUtil.lua:362`), `AddSpecialObject`, `Properties.applyToObject` (1650), `runOnCreate` (1657),
    `transmitPart`. `Properties` is a module table (`local Properties = require(...)`, line 14) and `create` calls `Properties.applyToObject`
    through the table field, so a wrap of the field IS seen by `create`; the earlier wrap was not wrong, just never loaded in that world.
  - **Base dumpster's 40:** by code the base gets it (`container.capacity 40`, handler `Properties.lua:128`, only if `part:getContainer()`
    is non-nil). The reported 39 (30 x 1.3 Organized) came from the WE BASE dumpster, so IF the user is Organized, the base's 40 did NOT
    apply in that world (52 expected). Not proven (Organized is an assumption); not changed (bases stay as shipped, user rule 2026-12-06).
    The new log line prints only for the 8 Reinforced stages, not the bases. To see a base, build one in the bundle and compare the
    displayed number with 40 (52 with Organized).
  - **Fix (nothing relies on module caching any more):** the 8 Reinforced stages get `callbacks.onCreate = "KBWCommunityContainers.OnCreate"`
    (`counter_variants`). Knox resolves it by global name and calls it for every built tile right after `applyToObject` (same
    mechanism as `KBWElectricHeat.OnCreate`). `KBWCommunity_ContainerEnforce.lua` was rewritten (the `Properties.applyToObject` wrap is gone):
    `OnCreate` sets each container to `kbwcbContainerCapacity` (`bin=100`), prints
    `[KBWCommunity] ContainerEnforce <id> tile=N sprite=...: bin=30 -> bin=100`, checks again 2 and 120 ticks later
    (`capacity had changed, set again` / `capacity holds`), and on a server sends the containers to clients.
    A stage whose callback does not resolve is refused by Knox (`runOnCreate` precheck line 1080), so WE must ship the Lua file with
    these two definition files. Mock-tested (lupa, `next = nil`, Knox call path faithfully mocked, 14 checks); built (community, merged
    test bundle, we_sync, rc=0). Bases byte-identical in files 42 / 49; only the 8 `.reinforced` stages gained `callbacks`.
  - **Check next test:** enable `TikiTownCommunityTest` (not WE) on the save, full restart. Console at world load (state 2, `st:0`) must
    show `ContainerEnforce: onCreate callback KBWCommunityContainers.OnCreate ready`. Build a Reinforced dumpster: one
    `ContainerEnforce ...dumpster_green.reinforced tile=1 ... bin=30 -> bin=100` per tile, then `tick 120 ... capacity holds: bin=100`.
    Display: 130 with the Organized trait, 100 without.
- **Fourth in-game report (user, test bundle, new save, 2026-12-12): Reinforced CONFIRMED, base wrong.** "Green Dumpster (Reinforced)
  shows 100 capacity, Steel Trash Can (Reinforced) too": the onCreate callback works. "The base Green Dumpster says 40 per side (build
  menu), but when built it shows 30" (the tile's own `ContainerCapacity`). This is also how the 8 bases ship in WE today.
  - **Evidence that Knox's own `container.capacity` did not reach these builds (console.txt, this session):** the Reinforced onCreate
    printed `dumpster_green.reinforced tile=1 ...: bin=30 -> bin=100` and `trash_containers_tk_01_0.reinforced ...: bin=15 -> bin=100`.
    Knox calls `Properties.applyToObject` (container handler: `part:getContainer():setCapacity(stage.container.capacity)`,
    `Properties.lua:128-133`) BEFORE `runOnCreate` (`KBWBuildingObject.lua:1650` then `:1657`), and those stages say 100, so "before" should
    have been 100. Our own `kbwcbContainerCapacity` handler (`KBWCommunity_StageProperties.lua`), which prints a
    `ContainerCapacities <id>` line unconditionally whenever the stage has the key, printed nothing for these builds although the stage
    has the key (the onCreate read it from the same `self.stage`). So in this session no `Properties` stage handler took effect on these
    builds; the base, which has only Knox's handler, kept the tile's 30.
  - **Where the 30 comes from (vanilla bytecode, `projectzomboid.jar`):** `buildUtil.setInfo` (`ISBuildUtil.lua:366`) calls
    `IsoThumpable.setIsContainer(true)`, which creates the `ItemContainer` and copies the sprite's `ContainerCapacity` into it (30 per
    dumpster tile, 8-20 per can); without that property the container keeps `ItemContainer`'s default 50. `setCapacity` just stores the value
    (warns above 100), `getCapacity` is `min(capacity, 100)`, `createContainersFromSpriteProperties` (from `addToWorld`) returns at once when a
    container exists. Nothing else writes the capacity on this path.
  - **Why exactly the handler had no effect: NOT proven.** Knox's Steam `KBWBuildingObject.lua` (2026-11-18) is byte-identical to
    `reference/`, `Properties.lua` differs only in line endings, no loaded mod replaces `Properties.applyToObject` or the `container` handler
    (searched the test bundle and all Knox / WE / TikiTown / TableSaw Lua), the `isServer()` sync wrap is off in single player, WE (whose
    `WorldEssentialsServerOverlay` patches Knox's file) was not loaded. Older reports point the other way: note 46 (2026-11-08, WE loaded) had a
    pallet hold the definition's 25 over the tile's 90 on this same branch, and the Reinforced counters (tile `counter` without
    `ContainerCapacity`, so 50 by default) were confirmed at 100 on 2026-08-28. So the definition's capacity has taken on this branch before;
    what differs now (Knox 2026-11-18 update, test bundle without WE) is not pinned down. The next base build's log line shows it either way.
  - **Fix (base pieces, only the callback and the property added):** `counter_variants.enforce_base_capacity` (called at the end of
    `add_variants`, so every builder and the test bundle get it), keyed by `BASE_CAPACITY_IDS` (the 8 base ids, derived from
    `BASE_CONSTRUCTION_IDS`). Each base stage gets `callbacks.onCreate = "KBWCommunityContainers.OnCreate"` and
    `kbwcbContainerCapacity = {bin: <its own container.capacity>}`: dumpsters 40 per tile, the six cans 30 each (all six define 30; tiles
    15 / 10 / 8 / 8 / 20 / 10). Cost, construction, ids, names, container, tags unchanged; the 8 Reinforced pieces and every other piece in files
    42 / 49 are identical to the build before this change (mock-checked). Chosen over editing file 42 by hand and `emit_tk_dumpsters.py`
    because the Reinforced ones get the same two keys in the same place. The onCreate Lua is unchanged except its header comment.
  - **Consequence for WE:** Knox refuses a stage whose onCreate does not resolve (`runOnCreate` precheck, `KBWBuildingObject.lua:1080`), so
    from now on the BASE trash cans and dumpsters also need `KBWCommunity_ContainerEnforce.lua` shipped with files 42 / 49 (before, only the
    new Reinforced ones did).
  - **Other pieces on the same path (scan `pz_craft_loops/_cap_path_scan.py` -> `_cap_path_scan.md`, read-only, nothing changed):** IsoThumpable
    branch (no `isProp`, not `canPassThrough`, no native IsoType, not a floor / wall-decoration / roof sprite) with definition capacity above the
    tile's: Community 47 (16 are these TK pieces, now all handled), TikiTown 6, Raven Creek (held) 10, bundle total 63. 22 more Community pieces
    on this path have no container on the tile (they get vanilla's 50 if the definition does not apply), and 263 bundle stages (235 counters)
    rely on the definition over vanilla's default 50 (every Reinforced counter, 100). The prop path (placeMoveableInternal) is a different
    branch and is not affected by this question. If the next base dumpster log line shows `bin=30 -> bin=40`, all of these probably hold the
    tile's number (or 50) today; the user decides whether they get the same callback.
  - **Checks:** `_container_enforce_test.py` 40 / 40 pass (14 old + base keys on the real deliverables, byte-identical rest, idempotent second
    pass, base Lua run 30 -> 40 per dumpster tile and Yellow Waste Bin 20 -> 30, "nothing to change" when the capacity is already right),
    `_lua_check.py` OK. Mock-tested only; not built (the master builds: `build_community_mod.py`, `build_merged_test_mod.py`, then `we_sync.py`).
  - **Status:** the 8 Reinforced bins stay HELD (not shipped). Next test: build a base Green Dumpster in the bundle; console
    `ContainerEnforce community.tk.containers.dumpster_green tile=1 ...: bin=30 -> bin=40` (one per tile), panel 40 (52 with Organized).
- **Wall Bin (Reinforced), 9th piece (user, 2026-12-14): `community.tk.containers.wall_bin.reinforced`, file 42, Trash Cans, HELD with the rest.**
  - **Why Knox VE's "Wall Bin" (`kbw.vanillaexpanded.containers.metal_containers.trashcontainers_01_32`) is decoration only:** its definition has no
    `container` block, and its tiles `trashcontainers_01_32` (Facing E) / `_33` (Facing S) carry no `container` / `ContainerCapacity` either
    (vanilla props: `MoveType=WallObject`, `IsMoveAble`, `PickUpTool=Hammer`, no `IsTrashCan`, no attached flag). Built through the final
    `IsoThumpable` branch of `KBWBuildingObject:create` (not `isProp`, `isWallDecorationSprite` false because no `attached*` flag), `isContainer` is set
    false when the tile and the stage declare none, so the object has no container. Tooltip `Tooltip_KBW_DecorativeWallFixture`. Knox's piece is untouched.
  - **New piece:** same faces (W `trashcontainers_01_32`, N `_33`), placement (`kind object`, `needToBeAgainstWall`), `object.blockAllSquare false`,
    construction (200, `BuildMetalStructureMedium`, xp MetalWelding 30, Welding) as Knox's; cost = the standard Reinforced (military crate) cost
    (mask, torch 4, rods 4, small sheet 2, sheet 2, scrap 1, MetalWelding 7); tooltip `Tooltip_KBWCB_StorageReinforced`; tags like the other TK bins.
    There is NO base piece: the id ends in `.reinforced` and is written by hand, so `counter_variants._is_counter` skips it (no `.reinforced.reinforced`),
    `halve_metal_bases` skips it (no base to halve), it is not in `HALVE_EXCLUDE` / `BASE_CONSTRUCTION_IDS` / `BASE_CAPACITY_IDS`.
  - **Container:** `container {type bin, capacity 100}` (vanilla trash cans use `bin`) + `kbwcbContainerCapacity {bin: 100}` + `callbacks.onCreate =
    KBWCommunityContainers.OnCreate` (same as the 8 Reinforced bins; the callback keys on the `community.tk.containers.` prefix, no Lua change).
    `Properties.applyToCursor` turns the stage `container` into `isContainer` + `containerType`, so `buildUtil.setInfo` creates the container. No tile
    copy was needed: this piece goes the IsoThumpable path (not the prop / `placeMoveableInternal` path of note 23, which only the attached Red
    Wall Cabinet takes). Tile has no `ContainerCapacity`, so the container starts at vanilla's 50 and is set to 100 by Knox and the callback.
  - **Not copied:** the vanilla trash cans' `IsTrashCan` tile flag (would need a tile copy); nothing in the game reads it for capacity.
  - **Test bundle:** added to `INPROGRESS_ID_PREFIXES` (In Progress). Built and checked (`build_community_mod`, `build_merged_test_mod`, `we_sync`,
    `_we_collision_check`, `_container_enforce_test` ALL PASS, `_dylan_electronics_test` OK); no duplicate ids; the other 18 pieces of file 42 unchanged;
    no tileset touched. NOT tested in game.
    A can: Steel Trash Can `bin=15 -> bin=30`. If the line says `bin=40 -> bin=40 (nothing to change)`, Knox's own value did take that time.

### Summary by submod

**Community** (NEW files 76-84: 248 buildables)
- 76 Dirkies radiators heat on electricity (88). 77 / 78 / 79 / 80: the rest of Dylan's Diorama, Electronics, Future Room and
  Random Furniture sheets (90, 91, 98-101, 104-107, 111, 113, 117). Working TVs, radios, lamps, ham radio, field radio (91, 113,
  117); the ten lanterns share one "Lanterns" card, in all the neon colours (106, 108, 110, 125, 127).
- 81 / 82: Dylan store pieces: neon beer sign, gun store shelf, bar, Bookies store (92, 102). 83 / 84: Dylan garden sheets on our own
  copies (95, 103). Record player is a static decoration (no Lifestyle hook; 128-131).
- Fixes: stacked Dirkies stairs (89), hand-pump sinks "Well Water" (97), counter / table-top placement and depth fixes
  (98, 101, 104, 105), IceShell split (98), Cream Equipment Cabinet and Desk Safes (107), Wall Screen TV and neon placement (96).
- NEW tileset `KBWCommunityStore` (8170). Existing `KBWCommunityIceShell` / `TVScreens` packs grew (all tilesets <= 512).
  NEW depth maps `DEPTH_KBWCommunityIceShellB`, `...Store`, `...Store_on`, `...TVScreens`.
- NEW Lua: `KBWCommunity_DylanOverlays.lua`, `KBWCommunity_StoreOverlays.lua` (server/Items), `KBWElectricHeat.lua`,
  `KBWNeonPlacement.lua` (shared). `KBWCommunity_Rotation.lua` gets 12 offset lines.

**TikiTown** (NEW files 53-56: 86 buildables)
- 53 industry pieces (86), 54 / 55 stair railings and railings (87, 100), 56 bar counters (corner, straight, reinforced) and
  the bar cladding (114, 126; cladding art is in the existing wall overlay sheets plus `DEPTH_KBWTikiTownBarCladding.png`).
- Glass walls and windows draw correctly over things in front of them (78; `tileDepthTextureAssignments.txt` +431 lines).
  In-wall bookshelf no longer blocks movement (79; file 24). Wall vents heat on electricity (84). Neon pieces buildable where a
  counter or cabinet is on the square (96; files 47, 52). Neon light colours follow the lantern rule (125, 127; files 47, 52).
- Street lights: sledgehammer the whole light, change the bulbs from the ground (80, 94, 112, 121). Restore Window (81, 116, 120).
- NEW Lua: `KBWTikiTown_StreetLightBulbs.lua`, `KBWTikiTown_WindowRestore.lua`, `client/KBWTikiTown_WindowRestoreMenu.lua`,
  `KBWElectricHeat.lua`, `KBWNeonPlacement.lua`. No new tileset, no mod.info change.

**Raven Creek (inside your Knox Buildworks Expansion; our separate submod stays out of the hand-offs)**
- NEW `raven_10_simonmd_elevators.json` (Elevator Doors, 2 Wide; note 85) with 5 Lua files, `ContextMenu.json`, one line in
  `manifest.json` and one key in `IG_UI.json`. Tileset `KBWRavenCreekElevator` (8173).
- `KBWRavenCreek_CounterTops.lua` (our change on top of your file, 64 lines; notes 93, 115, 119, 122) and the NEW tileset
  `KBWRavenCreekTops` (8172, 512 tiles): marble tops now show on other packs' counters, and the tileset already holds 13 more
  textures (their buildables are in the addendum, note 132).
- `raven_07_simonmd_decor.json`: 42 neon strips and signs get the neon placement validator (96), your formatting kept.
  NEW `KBWNeonPlacement.lua` (identical file in Community, TikiTown and the Expansion).
- **In the addendum compare (note 132):** the 13 custom counter top buildables (`raven_05`, notes 115, 119, 122, 127) and the neon strip
  light colours (`lightR/G/B` in your `kbwravencreek.tiles`, notes 125, 127).

**World Essentials base (WE-owned files)**
- NEW `WorldEssentialsYogaAids.lua` (client, 83, 130): gym mats and the Community floor mats count as a yoga mat (Lifestyle: Hobbies).
- `WorldEssentialsTakePinned.lua` (82): one animation per container, no stuck button (on top of your 11-24 form).
- `WorldEssentialsBuildworksMultiPart.lua` (80): one line, the level test is now `math.abs(z - sq:getZ()) > 1`.
- `KBWCommunity_TableTop.lua` (98, 101, 105, 124): only our `SPRITES` list grows. `fixHeight` is your upstream body again
  (note 124 took note 118 back out; if you took 118, please drop it).
- `KBWCommunity_TVScreens.lua` (98): 4 more screen rows.

### mod.info lines you need to add
- Community: `pack=KBWCommunityStore` and `tiledef=kbwcommunity_store 8170`.
- Expansion: `pack=KBWRavenCreekElevator`, `tiledef=kbwravencreekelevator 8173`, `pack=KBWRavenCreekTops`, `tiledef=kbwravencreektops 8172`.
- TikiTown and base: none.

### Superseded or withdrawn
- Note 118 (radio / TV text lift) is reverted by 124. The floating text on a floor radio / TV is vanilla behaviour: won't fix.
- The two emblem neon signs of note 123 are removed again (no art, no definitions, nothing shipped).
- Record player: Lifestyle hook off, plain decoration (129 was undone by 131).
- Note 122: green and red counter tops were removed, then restored the same day.
- Note 109 is an FYI for your own "Tile Floors - Style 1-8" pieces (see below).

### For the KBW dev (FYI)
- Knox VE "Door Mat Rug" (`kbw.vanillaexpanded.decorations.rugs.floors_rugs_01_57`, `rugs.json`): the two tiles are in the
  wrong order for both facings (W rows `[56],[57]`, N row `[58, 59]`), so the halves show swapped. Vanilla has no `SpriteGridPos`
  for them, so the order is only in that definition (note 131). Not changed by us.
- "Tile Floors - Style 1-8" (`05_floors.json`) can't be broken; building them like our Simon MD floor wedges would fix it (note 109).


### 78. Glass walls and windows draw over things in front of them (TikiTown) (2026-11-24)
- **Symptom (user, in game):** a TikiTown glass window drew over a pallet and a work-light pole standing
  outside, in front of the wall.
- **Cause:** our glass walls and windows use Drazion's own sprites, and most have no depth texture. His
  pack assigns depth only to tiles 0-3 of each `tikitown_walls_commercial_0X` sheet, and none to
  `walls_commercial_tterika_*` or most of `tikitown_newburbs_windows_01`. The other tiles have the same
  roles but no depth, so they drew flat over everything. Audit (`pz_craft_loops/_glass_depth_audit.py`):
  file 26 (glass walls), 125 tiles without depth; file 51 (storefront glass walls), 288 of 336; file 34
  (Newburbs windows), 18 of 26.
- **Fix (`tikitown_wall_overlays.py`, `glass_depth_assignments`):** the TikiTown submod's
  `common/media/tileDepthTextureAssignments.txt` now gives 431 of those sprites a depth, the presets vanilla
  uses for the same tile roles in `walls_commercial_01`:
  - by tile flag: W window / wall `preset_depthmaps_01_4`, N `_5`, corner `_6`, end post `_7`, door
    frames W `_2` / N `_3`;
  - with no direction flag, by the face the piece is built on: Tterika's N glass walls (they carry only
    `WindowLocked`) and flagless frame pieces get W `_4` / N `_5`, and the Newburbs window objects get
    vanilla's window depth (`fixtures_windows_01_0` / `_1`).
  Only sprites our definitions place. Drazion's own 76 assignments are left alone. Not touched: 25
  sprites used only as menu icons, and 5 flagless file 26 sprites placed on both faces
  (`tikitown_walls_commercial_0X_5 / _6 / _27`). This also changes how those Drazion tiles draw where
  his map places them, which should be right too, as it's the vanilla wall depth.
- **Test status:** built and checked (full build rc=0; 431 lines in the work copy and the test bundle).
  NOT yet tested in game.

### 79. "Bookshelf - In-Wall" blocks movement (TikiTown) (2026-11-26)
- **Symptom (user, in game):** the in-wall bookshelf is solid and blocks movement.
- **Cause:** its tile (`tikitown_furniture_03_40` / `_41`) is `MoveType=WallObject`, which vanilla hangs on
  the wall edge so you can walk past it. Knox builds a non-prop object as an `IsoThumpable`, and without
  `canPassThrough` / `blockAllSquare: false` that thumpable fills the whole square.
- **Fix (`24_tikitown_bookshelves.json`, via `pz_craft_loops/fix_inwall_bookshelf_passthrough.py`):** the
  piece gets `canPassThrough: true, blockAllSquare: false`, the same object flags as our Raven Creek in-wall
  shelves. The Reinforced version is generated from it and has them too. Only newly built ones change:
  bookshelves already built keep their old flags until they're picked up and placed or rebuilt.
- **Same pattern elsewhere, NOT changed yet (waiting on the user):** `_wallobject_solid_audit.py` lists 54
  more pieces whose tile is a `WallObject` but which are built without `canPassThrough`, e.g. upper
  cabinets (files 35, 67), Dirkies wall cupboards (file 40), TikiTown floating counters (file 23), wall
  posters and signs (files 23, 49), pegboard gun racks (file 66), lockers (files 03, 65).
- **Test status:** built and checked (full build rc=0; work copy and test bundle carry the flags). NOT yet
  tested in game.

### 80. Two-storey street and traffic lights can't be destroyed with a sledgehammer (base) (2026-11-30)
- **Symptom (user):** our street lights can't be destroyed with a sledgehammer.
- **Cause (`WorldEssentialsBuildworksMultiPart.lua`, `M.allowed`):** the check required the player to be on
  the same level as every part (`character:getZ() ~= sq:getZ()` refused). Our two-storey street and
  traffic lights (TikiTown file 52) are one 2-part Knox build, with the pole on the ground and the head one
  storey up, so the head always failed and `ISDestroyStuffAction.complete` returned false. Single-tile
  lamps don't go through this path.
- **Fix:** that test becomes `math.abs(character:getZ() - sq:getZ()) > 1`, so a part one storey above or
  below the player is allowed. The x / y distance check (4 squares) and everything else are unchanged.
- **Test status:** tested against mocks only (lupa): head at z+1 allowed, same z allowed, z+2 refused, more
  than 4 squares away refused. NOT tested in game. The test bundle's own `KBWCommunity_MultiPart.lua` has no
  level check, so only WE with this file can show it.
- Also found (no change): permanent lights are capped at radius 20 by the engine
  (`LightingJNI.checkLights`), and our street light heads are already at 20; bulb burn-out is the sandbox
  option `LightBulbLifespan` (0 disables it server-wide).

### 81. Restore Window for broken TikiTown windows (TikiTown, 2 NEW Lua) (2026-11-30)
- **What:** right-click a broken TikiTown window, "Restore Window": costs 1 `Base.GlassPanel`, needs
  Glassmaking 5, puts the window back unbroken (`IsoWindow.setSmashed(false)`, which also clears
  `glassRemoved` and refills health). Offered from the glass-removed state, or from broken when the tile has
  no glass-removed art. 198 window sprites (188 with a glass-removed state, 10 broken-only).
- **Files (generated by `pz_craft_loops/window_restore.py`, called from `build_tikitown_mod.py`):**
  `lua/shared/KBWTikiTown_WindowRestore.lua` (sprite tables + `ISRestoreWindowGlass` timed action) and
  `lua/client/KBWTikiTown_WindowRestoreMenu.lua` (the option). Details: `zomboid/TODO_window_restore.md`.
- **Decisions made without the user (to confirm):** matching is by sprite name, so map-placed windows with
  these sprites get the option too; no Glassmaking XP; English fallback text (no translation keys).
- **Unchecked:** `setSmashed(false)` doesn't call `PolygonalMap2.squareChanged`, so zombie pathing right
  after a restore isn't verified.
- **Test status:** tested against mocks only (lupa, `next` removed). NOT tested in game. Not in the test
  bundle yet (`build_merged_test_mod.py` doesn't call the generator).

### 82. Take Pinned: one animation per container, and no stuck button (base) (2026-11-30)
- **Symptoms (players, on the server, after note 76 shipped):** the take animation repeats for every item;
  with a big pile the button can stay on "Stop Taking Pinned" with nothing taken.
- **Causes (`WorldEssentialsTakePinned.lua`):**
  - The loop queued the next item only once the queue was empty, so vanilla never merged the transfers.
    Vanilla merges consecutive `ISInventoryTransferAction`s with the same source and destination into one
    looped action (`canMergeAction` / `checkQueueList`), which is why Take All shows one long animation.
  - The button label is only set when the controls row is laid out (`buildControl`), and `finish()` never
    asked for a relayout. The "none found" / "no room" messages were never shown, and a wait on a queue
    that never empties had no time limit.
- **Fix:**
  - One batch per source container: every pinned item from it is queued together (room checked with the
    weight already reserved), then the loop waits for the queue to empty and for the MP sync (note 76's
    3 s, once per batch instead of per item). A batch where nothing arrived still ends the run (cancel).
  - `finish()` refreshes the loot window (`renderDirty`, `refreshBackpacks`), shows "Taking pinned items:
    N" / "No room for N pinned item(s)" / "No pinned items nearby", and logs found / queued / moved / no
    room counts.
  - A watchdog ends the run after 10 s without progress (queue length unchanged and nothing moved).
  - The scan is unchanged.
- **Test status:** tested against mocks only (`pz_craft_loops/_takepinned_mp_mock.py`, lupa, `next`
  removed). Your current file vs ours, 8 items: queued at once 1 vs 8; MP-timing run 656 ms vs 208 ms;
  stuck queue never ends vs stops at 10 s; messages none vs shown; cancel still stops both. Kahlua scan
  clean. NOT tested in game. The test bundle now carries this file for a single-player check.

### 83. Yoga Aids: gym mats and our floor mats count as a yoga mat (base, NEW Lua) (2026-11-30)
- **What:** with Lifestyle: Hobbies (`LifestyleHobbies`), standing on or next to (1 square) a vanilla Gym
  Mat (`recreational_sports_01_34/35`) or one of the six Community floor mats (`WECommunity_PitStop2_12`-
  `35`) gives the same +1 yoga bonus as a bath mat (it stacks with a real bath mat, capped at Lifestyle's
  6), and counts as the mat when `SandboxVars.Yoga.RequiresMat` is on (the menu option is enabled too).
- **How:** NEW `World Essentials/42/media/lua/client/WorldEssentialsYogaAids.lua` wraps
  `LSYogaAction.waitToStart` and `ZenWellnessContextMenu.Options.Yoga.canPerform`; Lifestyle's own mat list
  is a local function and can't be extended. Does nothing without Lifestyle. Installs at load and again at
  OnGameStart (in case Lifestyle loads after World Essentials), each wrap only once.
- **Test status:** tested against mocks only: 45 checks on Lifestyle's REAL files under lupa (`next`
  removed), including Lifestyle loading after this file (`pz_craft_loops/_we_yoga_aids_test.py`). Kahlua
  scan clean. NOT tested in game. Also in the test bundle.

### 84. TikiTown wall vents heat on electricity (TikiTown, NEW Lua) (2026-11-30)
- **What:** the four TikiTown wall vents (file 53, `industry_tterika_01_0`-`7`, ids
  `worldessentials.tikitown.industry_vent_high/upper/middle/low`) heat like a fireplace (`IsoHeatSource`
  radius 6, temperature 35) while their square has power: the square's electricity flag, or grid power before
  the shut-off on an indoor square (the ice machines' check). Right-click "Turn Heater Off / On", one switch
  per vent, default on, stored in modData `KBWHeatOn`. Only vents built from our definitions (`KBW.buildableId`);
  map-placed vent tiles don't heat.
- **Why 35 and not 22 C:** indoors the engine targets `temperature + clamp(roomTemp - 30, -7, +7)`, so a 22 C
  source gives no warming in a room above 15 C.
- **Electric only:** a vent needs power (grid or generator) and doesn't add to a generator's fuel use, by design.
- **How (NEW `World Essentials - TikiTown Buildworks/42/media/lua/shared/KBWElectricHeat.lua`, generated by
  `src/pz_craft_loops/electric_heating.py`):** heat sources aren't saved or synced, so each client and the server
  add one when the square loads (its own `LoadGridsquare` handler filtered by the 8 vent sprite names, because
  `WorldEssentialsCommunityGrid.register` takes only its fixed allowlist), when a vent is built (stage
  `onCreate = "KBWElectricHeat.OnCreate"`) and when the switch changes. They are removed on `ReuseGridsquare` and
  `OnObjectAboutToBeRemoved`. EveryTenMinutes re-checks power, the switch and pieces removed without an event;
  EveryOneMinute only picks up newly built vents. Toggles go through `OnClientCommand` / `OnServerCommand`
  (module `KBWElectricHeat`); the server checks the module, numeric coordinates, that the piece is there and that
  the player is within 10 squares.
- **Note for the build:** the vents' `onCreate` must resolve when Knox builds them, or Knox refuses the build
  ("OnCreate callback is unavailable"), so the Lua must ship with file 53.
- **Test status:** tested against mocks (`src/pz_craft_loops/_electric_heating_test.py`, lupa, `next` removed,
  0 failures). NOT tested in game. Open questions that only a game test answers: `IsoHeatSource` from shared Lua
  on a server, whether Knox calls `onCreate` for these plain wall objects, `haveElectricity()` for generator power
  on a dedicated server, and the context menu on a walk-through wall object. In the test bundle.
- **CONFIRMED in game (user, 2026-11-30, test bundle, single player):** the vent heaters work. A server
  (generator power on a dedicated server) is not reported yet.

### 85. Elevator Doors (2 Wide) (Knox Buildworks Expansion, Raven Creek part; NEW file, Lua, tileset) (2026-11-30)
- **Where:** in your Knox Buildworks Expansion, next to your Raven Creek files, as
  `definitions/raven_10_simonmd_elevators.json`, so your `WorldEssentialsKnoxSimon.lua` gates it on `RavenCreek_B42`
  like raven_02..09. `manifest.json` gets one line after raven_09, and `IG_UI.json` one key at the end. Our separate
  Raven Creek submod stays out of the hand-offs: we follow your layout from now on.
- **mod.info (yours, please add after `tiledef=kbwravencreek 8174`):** `pack=KBWRavenCreekElevator` and
  `tiledef=kbwravencreekelevator 8173`. Without them the doors have no art.
- **What:** one buildable, "Elevator Doors (2 Wide)" (`worldessentials.simonmd.elevator_doors`, Doors > Elevator
  Doors). One build places both halves; each half is a normal KBW door (IsoThumpable) that opens and closes.
  Right-click either half -> Elevator -> floor list moves the player to the same x,y on the chosen level, on the
  side of the door they stood on, facing away from it. Needs power at both floors. Removing one half removes
  the other. Doors stay closed during the ride. W and N facings only.
- **Stops:** a complete pair of the same half type on the same two squares at another level, any distance, no
  shaft check. Landing must be free (`isFree(true)`); no fallback to the other side. Safehouse guard as the ice
  machines.
- **Art:** Simon MD `fixtures_doors_Simon_MD` 48-51 / 56-59 (permission confirmed by the user), copied into a NEW
  tileset `KBWRavenCreekElevator` (8 tiles): `pack=KBWRavenCreekElevator`, `tiledef=kbwravencreekelevator 8173`
  (8173 isn't used by any WE submod). Each half gets its own open sprite in `onCreate`.
- **Files (generated by `src/pz_craft_loops/simonmd_elevators.py`):** `10_simonmd_elevators.json`;
  shared `KBWRavenCreek_Elevator.lua`, `KBWRavenCreek_ElevatorLink.lua` (`OnObjectAboutToBeRemoved`, server / SP),
  `TimedActions/KBWRavenCreekElevatorAction.lua` (all checks repeated in `complete()`); client
  `KBWRavenCreek_ElevatorMenu.lua`, `KBWRavenCreek_ElevatorClient.lua`; `kbwravencreekelevator.tiles`,
  `texturepacks/KBWRavenCreekElevator.pack`; a NEW `Translate/EN/ContextMenu.json` (13 `ContextMenu_KBWRC_Elevator*`
  keys; the Expansion had none) and `IGUI_WESimon_elevator_doors` in `IG_UI.json`. The Lua loads without Raven
  Creek too, but does nothing unless a door from our tileset exists.
- **Your MultiPart file:** `WorldEssentialsBuildworksMultiPart.lua` `ours()` doesn't cover `worldessentials.simonmd.`,
  so the linked removal is our own hook. If you extend `ours()`, both run; ours guards against re-entry.
- **Known gaps:** a lone half stays if its partner was on an unloaded chunk when removed (the menu says it's missing
  a door). No sound or animation; followers and animals on a lead aren't moved. `AntiCheatNoClip` (off by default)
  might revert a ride; not resolved.
- **Test status:** tested against mocks (`src/pz_craft_loops/_test_elevator_mock.py`, lupa, `next` removed, re-run
  2026-11-30: all pass, Kahlua scan clean). NOT tested in game. In the test bundle. Needs a full game restart
  (new tileset).
- **Fix after the first in-game check (user, 2026-11-30):** opening a door swapped it to the other wall, like a
  hinged door. Elevator doors slide into their own wall, so the open tiles now keep the closed tile's wall:
  W 48 -> 50 and 56 -> 58, N 49 -> 51 and 57 -> 59 (was 51 / 59 and 50 / 58). Mock test updated and passing.
  Doors built before the fix keep their old open sprite; rebuild them.
- **CONFIRMED in game, single player only (user, 2026-11-30, test bundle):** the elevator works (menu, ride,
  landing). Not tested on a server yet. The open-sprite fix above is not re-checked in game yet.
- **Marked Completed by the user (2026-11-30, single player).** The ride and the open sprites work in single player.
- **PLEASE READ, dev: never tested in multiplayer.** The ride moves the player between floors (`teleportTo` plus our
  own server command). It has not been run on a server, so we don't know how anti-cheat or rubber-banding treat it.
  You may prefer not to ship the ride. In that case it is easy to keep the 2-wide door and drop the elevator part:
  - **Delete these 3 files** (they hold the whole ride: the right-click "Elevator" menu, the timed action and the
    server's "arrive" handler; nothing else requires them):
    - `42/media/lua/client/KBWRavenCreek_ElevatorMenu.lua`
    - `42/media/lua/client/KBWRavenCreek_ElevatorClient.lua`
    - `42/media/lua/shared/TimedActions/KBWRavenCreekElevatorAction.lua`
  - **Keep `42/media/lua/shared/KBWRavenCreek_Elevator.lua`.** It registers no events. It holds
    `KBWRavenCreekElevator.OnCreate`, which gives each half its own open sprite, and `raven_10` calls it from
    `callbacks.onCreate`. If this file is missing, Knox refuses the build ("OnCreate callback is unavailable").
  - **`42/media/lua/shared/KBWRavenCreek_ElevatorLink.lua` is optional.** Keep it and removing one half removes the
    other. Delete it and the two halves are independent doors.
  - **Optional clean-up:** rename the piece in `IG_UI.json` (`IGUI_WESimon_elevator_doors`, e.g. "Steel Sliding Doors
    (2 Wide)"). The 13 `ContextMenu_KBWRC_Elevator*` keys in `Translate/EN/ContextMenu.json` are then unused and can go.
  - **Nothing else changes:** the definition, tileset, mod.info lines and costs stay. Power is only checked by the ride,
    so the plain doors work without power.
  - If you'd rather drop the piece entirely: remove `raven_10_simonmd_elevators.json` and its manifest line, the 5 Lua
    files, `kbwravencreekelevator.tiles`, `texturepacks/KBWRavenCreekElevator.pack`, the two mod.info lines and the
    translation keys above.

### 86. TikiTown industry pieces (TikiTown, NEW file 53) (2026-11-30)
- **What:** `53_tikitown_industry.json` (7 buildables, generated by `src/pz_craft_loops/tikitown_industry.py`) from
  tterika's `industry_tterika_01`, tiles 0-11, 32-33 and 40-41 only (user's choice). Pack tiles, no copies.
  - Wall Vent (High / Upper / Middle / Low), tiles 0-7 (N / W pairs), one card "TikiTown Wall Vents". Hung on the
    wall and walk-through (the file 39 object flags). They heat on electricity: note 84.
  - The High vent sits a few pixels above the top of the wall. That is Drazion's art (no offset in our definition);
    the user checked it in game and keeps it as is.
  - Electrical Cabinet, tiles 8-11 (S / E / N / W). Solid. Decoration: the tile has no container.
  - Wall-Mounted Computer, tiles 32-33. Walk-through, decoration. Other mods that look for a computer by sprite
    name (e.g. Server Economy's `appliances_com_01_72`-`79` list) won't count it.
  - Window Air Conditioner, tiles 40-41. A copy of KBW VE's Wall Air Conditioner (same recipe and flags), which is
    decoration too.
- **Test status:** CONFIRMED in game (user, 2026-11-30, test bundle): the four vents, the electrical cabinet
  and the wall-mounted computer. The Window Air Conditioner is not reported yet.

### 87. TikiTown stair railings and railings (TikiTown submod: NEW files 54 and 55) (2026-12)
- **What:** stair railings that need no floor, plus railings and posts, from three TikiTown sheets. Each piece clones the
  matching KBW Vanilla Expanded definition (recipe, knowledge magazine, object flags) with our sprites swapped in.
  The stair railing is ONE piece in two layers, laid out like VE's Wooden Stair Railing (`requiresFloor: false`, the
  2-tile upper part one level up over the first two squares). This removes the "needs a floor on the upper level" and
  "break the stairs and rebuild" steps. Railings are hoppable like VE's.
- **File 54** (`54_tikitown_railings.json`, `src/pz_craft_loops/tterika_railings.py`), sheet `fixtures_railings_tterika_01`, 21 pieces:
  Dark Brown Wood (stair, railing, railing with tall post, tall post), White Wood (the same four), Wood and White
  (stair, stair top, landing railing, landing corner, landing post, landing end), Dark Wood (the same six), Grey Metal (stair only).
- **File 55** (`55_tikitown_railings_02.json`, `src/pz_craft_loops/tikitown_railings_more.py`), 11 pieces: sheet
  `tikitown_railings_02`, five colours (Green, Red, Cream, Blue, Taupe Baluster), each a stair railing and a railing;
  sheet `tikitown_railings_01`, "Dark Metal Wall Stair Handrail" (wall-mounted, walk-through, 3-square run, one layer).
- **Cost:** copied from the VE piece each one clones. Wood stair railing: hammer, 6 planks, 6 nails, 4 screws, Woodwork 4.
  White Wood and Wood and White add a paintbrush and white paint. Metal stair railing (Grey Metal, Dark Metal handrail):
  welding mask, 2 small sheet metal, 6 metal bars or pipes, torch and welding rods, 4 screws, MetalWelding 4. Runs and
  posts: planks, nails, Woodwork 3 (white ones with paint). The five baluster colours use the plain wood cost (VE has no
  coloured-paint recipe).
- **How the tile order was checked:** by rendering every stair on its 3+2 layout and looking at the handrail join
  (`zomboid/railings/_stair_check_tterika.png`, `_stair_check_ts02.png`, `_probe_ts01.png`). All five tterika finishes and all
  five baluster colours join cleanly.
- **Second pass (2026-12, same files, built and checked, NOT tested in game):** file 54 is now 27 pieces: Wood and White
  "Stair Rail Stub" (tterika 54 / 70, pass-through like the landing post) and five Grey Metal pieces cloned from WE's own
  "Stair Fence" styles 1 / 2 / 3 (tterika 104-110, 112): Stair Fence, Stair Fence B (second run variant), Stair Fence Sloped End,
  Stair Fence Corner, Stair Fence Post. Cost and object flags are WE's, with the floor requirement dropped and hoppable on the
  runs and the corner. File 55 is now 41 pieces: per baluster colour Short Railing (ts02 13 / 14), Short Railing B (13 / 15),
  Tall Post (7), Newel Post (20), Newel Post (Rear) (21), Post (23); they clone VE's railing / railing post / tall post
  (posts walk-through). Renders in `zomboid/railings/_leftover_*.png`.
- **Skipped (reasons in `zomboid/TODO_stair_railings.md`):** Community `railings_ddd_01` (no tile properties or addon entry;
  panels do not sit on a tile edge, and the steep panels do not follow a stair, `_ddd_on_diamond.png`, `_ddd_stair_try_*.png`),
  tikitown_railings_01 12-15 (floor spurs) and 19 / 20 (V pair on two diagonal squares). No new Community file was made.
- **Files:** NEW `TikiTown/.../definitions/54_tikitown_railings.json`, NEW `55_tikitown_railings_02.json`, manifest, `IG_UI.json` (names).
- **Test status:** built and checked (ids unique, every sprite in the tiledefs, JSON valid, no vanilla sprites left), NOT
  tested in game. To check: stairs going up both ways (W and N) place without a floor above and the handrail joins; the
  wall handrail walks through and sits flush to the wall; railings can be hopped. In the test bundle (In Progress).
- **Stair Top End versions (user, 2026-11-30):** the stair railing is one two-level piece, so a separate Stair Top
  Railing couldn't go at its upper end (and needed a floor there). Wood and White and Dark Wood now also have
  "<finish> Stair Railing (Stair Top End)": the same piece with its highest upper tile swapped for the finish's
  Stair Top tile (W 53 / 77, N 64 / 88), which turns into the landing. The separate Stair Top Railing no longer
  needs a floor. The other finishes and colours have no Stair Top tile. Checked by render
  (`_stairtop_final.png`), NOT tested in game.

### 88. Dirkies radiators heat on electricity (Community submod: NEW file 76, shared Lua now holds both lists) (2026-12)
- **What:** two new buildables in `76_community_dirkies_radiators.json` (generated by `src/pz_craft_loops/dirkies_radiators.py`),
  from Dirkies' `edit_ddd_RUS_decor_house_01` tiles (pack tiles, no copies): "Cast Iron Radiator (White)" (tiles 4 W, 5 N,
  6 E, 7 S; id `community.dirkies.radiators.radiator_white`) and "Cast Iron Radiator (Weathered)" (13 W, 12 N, 15 E, 14 S;
  `...radiator_weathered`). Category Furniture and Appliances, subcategory Climate. Facing = the wall edge, read off the art.
  They stand on the floor against a wall and are walk-through (same object flags as the wall vents), because the pack
  tiles are not solid.
- **Cost (copied from Knox VE's Air Conditioner inputs, scaled down):** screwdriver + wrench (kept), 2 sheet metal,
  2 small sheet metal, 2 thin copper pipe, 3 electric wire, 2 electronics scrap, 8 screws. Electricity 4, MetalWelding 2.
- **Heating:** same as the vents (note 84): radius 6, temperature 35, power only, one right-click switch per piece, only
  pieces built from our definitions heat. Stage `onCreate = "KBWElectricHeat.OnCreate"`, tag `electric-heater`.
- **Lua clash (please check):** `KBWElectricHeat.lua` now ships at the SAME path in BOTH submods (TikiTown and Community),
  byte-identical, each containing the vent AND radiator ids and sprites. Two mods with one path load only one copy, so
  identical files make it safe whichever loads, and the radiators' `onCreate` resolves with Community alone (Knox refuses
  a build whose `onCreate` is unavailable). If you merge it into one place, keep one copy of this file.
- **Files:** NEW `Community/42/media/KnoxBuildworks/definitions/76_community_dirkies_radiators.json`, NEW
  `Community/42/media/lua/shared/KBWElectricHeat.lua`, CHANGED `TikiTown/.../KBWElectricHeat.lua` (longer lists, same code),
  `IG_UI.json` (2 names).
- **Test status:** tested against mocks (`_electric_heating_test.py`: built radiator heats, power cut, switch, map tile
  ignored, both lists, identical file; 0 failures), Lua syntax and Kahlua scan clean. NOT tested in game. Same open
  questions as note 84, plus: the radiator art/facings are read from the tiles only, and the walk-through setting on a
  floor object (`canPassThrough`) is untested. In the test bundle (In Progress).
- **CONFIRMED in game (user, 2026-11-30, test bundle, single player):** both radiators work (heat, switch). A server is not
  reported yet.

### 89. Dirkies stairs can stack straight above each other (Community, file 60) (2026-11-30)
- **Symptom (user, in game):** a flight of our stairs can't be built directly above the flight below, so stairwells have to
  be offset on every level.
- **Cause:** Knox's `Placement.validate` requires a floor on the anchor square unless `placement.requiresFloor` is `false`.
  Above a flight there is no floor (vanilla's stairs `OnIsValid` forbids one over every stair square), so the next flight
  up is refused with "floor required". Vanilla `ISWoodenStairs` has no floor rule (`isFreeOrMidair`).
- **Fix:** the 7 Dirkies stairs get `"requiresFloor": false` in their placement (`dirkies_stairs.py`). Nothing else in the
  file changed. Knox still runs `BuildRecipeCode.stairs.OnIsValid` on each tile (no floor above, a clear top).
- **Note for you:** KBW Vanilla Expanded's own stairs (`stairs.json`) have the same limit. They aren't ours, so we didn't
  touch them; the same one-field change would fix them.
- **Test status:** built and checked. NOT tested in game. In the test bundle.

### 90. Rest of Dylan's Diorama, Electronics, Future Room and Random Furniture sheets (Community, files 77-80) (2026-12)

- **What:** 141 new pieces from the Community pack's `dylanstiles` sheets, all on OUR OWN copies of the art (the user wrote
  "FandomFurniture"; `dylanstiles.tiles` has no such set, the match is DylansRandomFurniture01-04).
  - 77 `community_dylan_diorama.json` (38): 16 diorama blocks (moon sand / grey, 8 grass; tables, Surface 30), 18 models that
    stand on them (table-top pieces), 4 wall posters / boards.
  - 78 `community_dylan_electronics.json` (36): computers, printers, radios, media players, mics, keyboards, fan tower, server
    rack, 3 vacuum cleaners, wall air-conditioner unit, security camera, and the Retro Teal Refrigerator.
  - 79 `community_dylan_future_room_more.json` (4): DylansFutureRoom01 4-11 (plant pod, delivery robot, black low table,
    treatment chair). The user counted 2 missing pieces; the unused tiles hold 4 distinct ones. Drop what you don't want.
  - 80 `community_dylan_random_furniture.json` (63): RandomFurniture01-04 (pet beds, cradles, safe, benchtop machines, casino
    tables, photocopiers, office / lab / radio equipment, electrical boxes, whiteboard, sacks, rope ladders, desk racks).
- **Why copies:** Fort Waterfront registers a different `dylanstiles`, so raw Dylan names place the wrong tiles, and WE's private
  `WECommunity_*` set covers only 139 sprites (none of these). The build would refuse the sync on unmapped Dylan sprites; it
  didn't (no raw Dylan names in the work copy).
- **Copies:** `KBWCommunityIceShell_320..577` (258 tiles) in the existing tileset `KBWCommunityIceShell`, a new FIXED block after the
  monitoring TV screens (last used 317). Existing indexes unchanged. `kbw_tilepatch.DYLAN_MORE_BASE`, catalogue in
  `dylan_more_data.py`, definitions by `dylan_more_sheets.py`. Tileset is now 584 tiles (was 320). **No new tiledef, no change to
  WE's mod.info.** Depth: the pack's cell for the source tile where the pack has one; 139 copies (most of RandomFurniture03 / 04, unused
  Electronics / Diorama / Future Room cells) have no depth cell and draw with the engine default, like the Blackwood copies.
- **Table-top pieces:** raised art (counter height) is Surface 34 (diorama models 30) + IsTableTop + IsSurfaceOffset and its sprites are
  added to WE's `KBWCommunity_TableTop.lua` SPRITES list (WORK copy, done by the build: `sync_we_tabletop_sprites`). **Flag to
  the WE dev:** that WE-owned file changed again.
- **Not functional (decoration):** TVs, radios, lamps, computers, the treatment chair (no seat). Only storage (safe, vending cooler,
  4 sacks, with Reinforced versions) and the Retro Teal Refrigerator (vanilla fridge flags, VE refrigerator cost) work.
- **Costs (closest existing piece):** electronics = Dylan CRT Television (file 53; small items half amounts); metal items = Future low
  table (50); wood = Future bed (50), half for diorama blocks; fabric decor = Dylan punching bag (53); containers = Dylan locker
  (41) / crate (41) for sacks; plant table = Future planter (67); fridge = VE white refrigerator.
- **Orientation is read from the art** for Diorama / Electronics / FutureRoom (no tile properties): first tile of a pair = Facing S.
  RandomFurniture uses the pack's Facing. Contact sheets + composites: `zomboid/communitytilepack/dylan/`.
- **Skipped:** Diorama 8 / 15 / 33 (hung from above), 39 and 56-63 (empty); RandomFurniture02 14 / 15 / 44-47 and 04 22 / 23 / 28-31
  (empty); RandomFurniture04 12-19 (metal racks, duplicates of existing shelving, with fill overlays).
- **Whiteboard (user, 2026-11-30):** RandomFurniture03 40-43 are one 2-tile whiteboard in two orientations, now
  "Whiteboard on Stand (2 Wide)": W face 41 (north square) over 40, N face 42 (west) + 43 (east), joins checked by composite.
  41 / 43 are copies 578 / 579, appended after the others, so no earlier copy index moved. The KBWCommunityIceShell tileset
  (584 tiles) now has 4 free slots (580-583).
- **Test status:** built and checked. NOT tested in game. Files are `In Progress` in the test bundle ("Dylan").

### 91. Working TVs, radios, lamps and optional-mod pieces in the Dylan Electronics sheet (Community, file 78) (2026-12)

- **What became functional** (file 78, same piece ids, so existing definitions keep their ids; generated by `dylan_more_sheets.py`
  + `dylan_more_data.FUNC`, tile data in `kbw_tilepatch`):
  - **Grey CRT Television** (DylansElectronics01 12 / 13) and **Retro Portable TV** (18 / 19): working TVs (`nativeObject` television,
    vanilla TV tile flags, own generated screen frames, test card / broadcast / tape as every other TV). Cost = the Dylan CRT
    Television (file 53). Renamed (the "Prop" is gone). Category Appliances / Radios & TVs.
  - **Orange Retro Radio** (27 / 28) and **Boombox** (56 / 57): `nativeObject` radio. The copies got vanilla radio tile flags
    (`IsoType=IsoRadio`, `signal=radio`, `CustomItem=Base.RadioBlack`, table-top as before). Cost = Vanilla Expanded's ValuTech Radio
    (receiver, amplifier, speaker, bulb, scrap, wire, aluminium, sheet metal, screws; CraftMakeshiftRadio knowledge or Electricity 7).
  - **Tripod Table Lamp** (7) and **Studio Spotlight** (16, on a stand): `nativeObject` lightSwitch with vanilla light flags on the copy
    (`lightswitch`, `lightR/G/B`, `LightRadius`: lamp 240/240/200 radius 6 like vanilla's lamp, spotlight 255/250/240 radius 8 like the
    floor lamp's radius). No lit art exists, so there is no `HasLightOnSprite`: the light switches, the sprite does not change (the TikiTown
    pole copies work the same way). Cost = TikiTown lamps (VE basic light setup: 10 electronics scrap, 4 wire, 5 scrap metal, bulb,
    5 screws, Popular Mechanics: Lighting or Electricity 5), the spotlight + 1 metal pipe (floor lamp rule). Now in Lighting / Table
    Lamps and Floor Lamps. B42 lights are radial, so the spotlight is just a light.
  - **Black Alarm Clock Radio (32 / 33) and Brown Alarm Clock Radio (34 / 35) are working radios now (user, 2026-12, note 92):** they were
    "Black / Brown Media Player" (decoration); the user says they are nightstand alarm-clock radios. Same ids, renamed, `FUNC` `"radio"`:
    `nativeObject` radio, vanilla radio tile flags on their copies, cost = the same ValuTech radio cost as the Orange Retro Radio / Boombox.
  - Left as decoration on purpose: the Desktop Speaker Bar (22 / 23): flat unlabeled box, not clearly a radio (the radios in file 80,
    e.g. the Field Radios, are not touched either).
- **TV tiles are not in the ice shell.** A TV's own index +16 / +32 / +48 must hold its screens (IsoTelevision.setupDefaultScreens adds
  those sprites before WE's TVScreens Lua replaces them; on an ordinary copy that draws some other piece's tile, the bug the Wall Screen
  TV copies were made for). So the 4 TV art tiles are at `KBWCommunityTVScreens_32..35` (the generated-screens tileset, tiledef 8186,
  already in WE's mod.info) with the screens at +16 / +32 / +48 (48-51, 64-67, 80-83). The tileset grew from 30 to 88 tiles
  (8 x 11); existing indexes unchanged. The old IceShell copies of 12 / 13 / 18 / 19 stay where they are, unused (index never
  moves; TVs already built from them stay decoration). Facing was read against vanilla's TVs: 12 / 18 are Facing E (KBW face W),
  13 / 19 Facing S (face N), the reverse of the sheet's "first tile of a pair = S" rule. **That rule may be wrong for other Electronics
  pairs too** (it only matters for pieces whose behaviour depends on the facing).
  Screen quads measured from the art, checked by composite (`_tvpreview91.png`).
- **REMOVED by the user (2026-12, note 92): the Sapph's Cooking blender hook.** `KBWCommunity_DylanOptional.lua` no longer touches the
  blender tiles (only the Lifestyle record player hook stays); the Red Blender is plain decoration again with its earlier small-electronics
  cost (`elec_s`, half the Dylan CRT Television), same id. The paragraph below is history.
- **Sapph's Cooking blender (nothing to hook into; hook since removed):** the mod (Workshop 3409143790, id `SapphCooking_B42`) has **no placed blender**. `SapphCooking.Blender`
  is a hand-held `base:weapon` item (scripts/items/SapphCooking_items_misc.txt), used as the BaseItem of its evolved recipes
  (milkshake, smoothie, puree, juice) and in BlendContents recipes. Craft recipe "SapphCooking Make Electrical Blender" (recipesPans.txt):
  2 Small Sheet Metal, 2 Electronics Scrap, 1 Electric Wire, screwdriver (kept), MetalWelding 2 + Electricity 1, time 60.
  Our blender now costs exactly that. With the mod active, `KBWCommunity_DylanOptional.lua` sets `IsMoveAble` + `CustomItem=SapphCooking.Blender`
  on our two blender tiles, so vanilla's pick-up of the built blender gives the real item (the item is only set if the item
  script exists). Without the mod the blender stays decoration. It cannot be "used" in place: B42 evolved recipes work on inventory items.
- **Records / record player:** vanilla B42 has no vinyl and no record player (media scripts and Lua: only the Oldies Jukebox
  `recreational_01_0 / 1` / `Base.Mov_Jukebox`, a plain moveable with an ambience sound). No installed mod has records or a
  record player: no True Music (not installed), no vinyl mod; the "Vinyl" hits are vehicle roofs and Melos' Tiles for Miles distribution names.
  The only working player is **Lifestyle: Hobbies** (3403870858, id `LifestyleHobbies`): its jukebox and its table-top **Gramophone**
  (tile `LS_Inventions_2 / 3`, built from its Inventions skill) are found purely by tile properties: `CustomName=Jukebox`
  (ContextSelfNames, server command handlers, interaction scan) with `GroupName=Gramophone` for the table-top version (no lights).
  It needs power (`sqrHasEnergy`); music is its own tracks (+ True Music tracks if that mod is present). With the mod active the
  same shim sets `CustomName=Jukebox`, `GroupName=Gramophone`, `IsMoveAble` on our two Record Player tiles (its gramophone tile has the
  same table-top flags), so Lifestyle's menu (on / off, styles, volume) applies. Cost = Lifestyle's gramophone: 20 scrap metal,
  10 electronics scrap, 10 brass scrap, 20 screws, 2 amplifiers, 3 electric wire, speaker, CD player, plank (+ screwdriver). Its own skill
  (Inventions 7) has no KBW equivalent: **Electricity 5 instead** (my choice). Properties are set at runtime so without the mod
  the tile stays a plain "Record Player". There are no records to play (it uses Lifestyle's tracks); real vinyl needs a record mod.
- **Optional Lua (new, Kahlua-safe, guarded):** `KBWCommunity_DylanOptional.lua` (shared, in the Community submod, generated by
  `dylan_more_data.write_optional_lua`, registered in `build_community_mod.py` and `build_merged_test_mod.py`). Uses `getActivatedMods():contains`,
  `getScriptManager():FindItem`, `getSprite(n):getProperties():set` (vanilla's MOFarming uses the same call), all in pcall; runs at load, OnGameBoot,
  OnGameStart and OnServerStarted until it has applied. Tested with lupa mocks (`_dylan_electronics_test.py`, `next = nil`): no mod, one
  mod, both, item script missing, sprites not loaded yet, no Events table.
- **WE-owned files changed (flag to the WE dev):** `KBWCommunity_TVScreens.lua` in `work/World Essentials (base, our files only)` got 4
  rows (`KBWCommunityTVScreens_32..35` -> their 3 screens each), added by the build (`sync_we_tv_screens`). Nothing else WE-owned.
- **mod.info:** no new lines. The TV tiles use the existing `tiledef=kbwcommunity_tvscreens 8186`, the other tile changes are in
  the existing `kbwcommunity_iceshell 8181`. The new Lua file is an ordinary file of the Community submod (not in WE's owned lists).
- **IceShell:** 584 tiles, slots 580-583 still free. Radio / lamp / spotlight tile flags changed on their existing copies
  (400 / 401, 416 / 417, 438 / 439, 442): pieces already built from them are plain objects with the new flags, still decoration.
- **Not done / needs the user:** no depth cells for the 4 TV tiles (default depth, like the Blackwood copies); the speaker bar (the media players became radios, note 92)
  stay decoration; spotlight and lamp have no lit sprite.
- **Test status:** built and checked (JSON valid, ids unique, no raw Dylan names, every sprite in a shipped tiledef, WE sync not refused,
  `_lua_check.py` OK) and Lua tested against mocks. NOT tested in game. Pending item added.

### 92. Dylan store sheets: neon beer sign, gun store shelf, Bookies_Store; blender hook removed, alarm clock radios (Community, files 78, 81, 82) (2026-12)

- **New tileset, NEW tiledef: WE's Community `mod.info` needs two new lines** (the IceShell has only 4 free slots, so the copies could not go there):
  ```
  pack=KBWCommunityStore
  tiledef=kbwcommunity_store 8170
  ```
  8170 was checked free in every installed `mod.info` (Steam workshop, base game, Zomboid\mods + Workshop, our WE copies) and every builder
  (8173 = elevator doors, test bundle; 8174-8189 used; 8190 ceiling). Our canonical build's mod.info (`build_community_mod.py`) and the test
  bundle (`build_merged_test_mod.py`) have the lines; the WE work copy's mod.info is WE-owned and was NOT touched. New files for WE
  (synced into `work/World Essentials - Community Buildworks`): `media/kbwcommunity_store.tiles`, `media/texturepacks/KBWCommunityStore.pack`,
  `common/media/depthmaps/DEPTH_KBWCommunityStore.png` + `DEPTH_KBWCommunityStore_on.png`, `media/lua/server/Items/KBWCommunity_StoreOverlays.lua`,
  definitions 81 / 82. The tiledef holds two tilesets (`KBWCommunityStore` and its lit twin `KBWCommunityStore_on`, same grid), exactly like
  Simon MD's `KBWRavenCreek` + `KBWRavenCreek_on`: the game shows `<tileset>_on_<i>` for a lit `HasLightOnSprite` tile, so no third line is needed.
  Code: `store_data.py` (catalogue, data only), `store_assets.py` (pack with 2 px gaps via `_write_pack`, tiledef, depth, overlay Lua),
  `store_sheets.py` (definitions). 65 copies (72 cells). Copy numbering is by first use in `PIECES`: **append new pieces at the end only**.
- **Where `bookies_store.png` comes from:** tileset `Bookies_Store` (8 x 8, 64 tiles) in `dylanstiles.tiles` / `DTilesPack.pack` of the Community
  Tile Pack (3628736763, `UnofficialMappersCommunityTilePack`), by Dylan, the same author and pack as every other Dylan sheet we use, so it is
  used the same way (tiles read from the installed pack, art copied into our own pack). It also exists in the original Dylan's Tiles (2599752664)
  and in Fort Waterfront B42 (3486814612) under the SAME tiledef with different contents (Fort Waterfront: `DylansBar01` is 8 x 8 there, 8 x 6 in
  the Community pack; fewer tiles carry properties). **So DylansBar01, Bookies_Store and DarthGunStore all have the Fort Waterfront clash
  risk**: copies, no raw names (checked: none in files 77-82).
- **A. Neon Beer Mug Sign** (file 81, `community.dylan.store.neon_beer_sign`): DylansBar01 0 (Facing S, attachedN = face N) and 1 (Facing E,
  attachedW = face W) are **two facings of one sign**, not off / on (art: a red neon beer mug, "BEER"; the pack already marks both `lightswitch`
  but with a near-white 255 / 200 / 200). No unlit / lit pair, so as Simon MD's Tsargate lamp: **lit = the pack art** (`KBWCommunityStore_on_<i>`),
  **unlit = the pack art dimmed x 0.45** (`KBWCommunityStore_<i>`). Light colour from the art: the mean of the bright saturated pixels is
  (180, 79, 79), scaled to max 255 = **255 / 112 / 112 (RGB 0-255, not HSB)**, radius 6. Stage `nativeObject: {type: lightSwitch}`; tile flags
  `lightswitch`, `lightR/G/B`, `HasLightOnSprite`, `IsMoveAble`, `PickUpWeight 50`, `MoveType WallObject`, `attachedN / W`, `IsHigh` (the pack's
  `PickUpTool/PlaceTool Electrician` and the shared `Neon Beer` GroupName are dropped; single tiles need no grid). Cost = the TikiTown neon sign
  recipe for 1 tile (file 47: 2 electric wire, 4 electronics scrap, 1 small sheet metal, 1 bulb, screwdriver, Electricity 3) with Simon MD's
  red bulb (`Base.LightBulbRed`), same construction (120, BuildWallNoTool, Electricity 20) and walk-through wall object. Pack depth cells 0 / 1
  are used for both tilesets. The other DylansBar01 tiles (stools, beer-sign letters, rugs, counters, machines) were not asked for (counters 40-47
  are already built in file 41).
- **B. Gun Store Shelf (2 Wide)** (file 81, `community.dylan.store.gun_shelf`, container `shelves` 40 per tile, tag `reinforce` -> Reinforced version):
  DarthGunStore 38 (west, left end panel) + 39 (east, right end panel), both Facing S = face N, row [38, 39]. **Generated orientation = face W
  (Facing E)**: each tile mirrored left-right, rows north -> south = [mirror 38], [mirror 39]. This is the same relation the pack itself shows for
  the identical Oakwood shelf in Bookies_Store (12 / 13 are the S pair, 15 over 14 the E pair: overlay 19 is pixel-exactly the mirror of 8, 17 of 10,
  18 of 9, 16 of 11). Mirror 38 is the NORTH square (the index order of the pack's own E pair is swapped the same way). Fill overlays 36 / 37
  (ammunition boxes) are mirrored with it. Registration: `KBWCommunity_StoreOverlays.lua`, the same vanilla `getContainerOverlays():addOverlays`
  call as `KBWCommunity_GunRackOverlays.lua`, `{ name = "other", tiles = {...} }` per shelf tile, as the pack's `WorldFiller_dylan.lua` does for
  38 -> {36}, 39 -> {37, 37}; the mirror's tiles map to the mirrored overlays. **The pack has no depth for DarthGunStore 36-39** (cells empty in
  `DEPTH_DarthGunStore.png`), so there is nothing to mirror: these copies draw with the engine default, like the other Dylan copies without a cell.
  The shelf is wood art; cost = the Dylan Store Bookshelf (file 54) requirements. Composite: `zomboid/communitytilepack/store/_gun_shelf_orientations.png`
  (both orientations join, overlays sit on their shelf).
- **C. Bookies_Store** (file 82, 12 pieces + 7 Reinforced versions). Storage pieces are containers (`shelves`, capacity 40 as on the pack tiles,
  tag `reinforce`), signs / poster / boxes are decoration, all with BOTH orientations (the sheet has them; **no mirror was generated** for Bookies):
  - Dark Wood Bookcase (22 / 23, overlays 20 / 21), Book Display Stand (26 / 27, 24 / 25), Cardboard Book Bin (30 / 31, 28 / 29), Blue Book Bin
    (38 / 39, 28 / 29), Book Display Table (42 / 43, 40 / 41), Gray Metal Store Shelf End (60 / 61, 56-59): containers, 1 tile.
    The grey shelf pair 44-47 and the Oakwood shelf pair 12-15 are **not rebuilt**: they already exist in file 41 (`Bookies_Store_13` "Wooden Bookstore
    Shelf", `_45` "Metal Bookstore Shelf", on WE's `WECommunity_Bookies_Store_*` copies, confirmed in game).
  - **Books for Charity Drop Box** (36, container): the pack has ONE orientation (S; cell 37 is empty). It carries lettering, a mirror would print it
    backwards, so it is single-facing (face N only), not mirrored.
  - **BOOKIES Wall Sign (3 Wide)** (0-2 on the W wall, 3-5 on the N wall; reads B-book-KIES on both, checked by composite
    `_bookies_sign.png`), Quiet Please Wall Sign (32 / 33), Store Notice Poster (34 / 35), Big Sale Sign (62 / 63): wall pieces, walk-through
    (`canPassThrough`), `_wallobject_solid_audit.py` lists none of them.
  - **Stacked Storage Boxes** (6 / 7): table-top decoration (`IsTableTop`, Surface 34). The pack gives them `ContainerCapacity 15` but no `container`
    type, i.e. they are not containers in the pack either, so I built decoration; their two sprites are on WE's table-top list.
  - Costs: wood containers = Dylan Store Bookshelf (file 54), metal ones = the Dylan pegboard gun rack (file 66), bins = the Dylan crate (file 41),
    signs / poster / boxes = the Dylan decor class (punching bag, file 53). No depth: the pack ships no `DEPTH_Bookies_Store`, so they use the
    engine default.
  - **Overlays registered for the new pieces AND for the 8 existing file-41 shelves** (on `WECommunity_Bookies_Store_12-15, 44-47`, the sprite names
    those pieces really use; the pack only registers the raw `Bookies_Store_*` names, which those pieces don't use) using overlay art copies 8-11,
    16-19, 48-55. That makes the existing, game-confirmed shelves show their fill when stocked: **a visible change to confirmed pieces**; drop the
    first 8 rows of `OVERLAYS` / `EXISTING_SHELVES` in `store_data.py` to undo.
  - Names went through `name_tooltip_pass` ("Grey" -> "Gray").
- **D. File 78 (user):** the Sapph's Cooking blender hook is removed (see note 91). The Black / Brown Media Players are now **Black / Brown Alarm Clock Radio**
  (same ids, `nativeObject` radio, radio tile flags on the copies, cost = Orange Retro Radio's). `_dylan_electronics_test.py` updated and passing.
- **WE-owned files changed (flag to the WE dev):** `KBWCommunity_TableTop.lua` in `work/World Essentials (base, our files only)`: +2 sprites
  (`KBWCommunityStore_38`, `_39`), added by the build. `mod.info` of the Community submod needs the two lines above (not edited in our work copy).
- **Test status:** built and checked (JSON valid, 873 ids unique, every sprite in a shipped tiledef, no raw Dylan names, WE sync not refused,
  `_lua_check.py` OK on `KBWCommunity_StoreOverlays.lua` / `KBWCommunity_DylanOptional.lua`, `_dylan_electronics_test.py` OK, `_verify92.py`). Composites
  in `zomboid/communitytilepack/store/`. NOT tested in game. Files 81 / 82 are `In Progress` in the test bundle (prefix `community.dylan.store.`).

### 94. Light bulbs of the two-storey street / traffic lights can be changed from the ground (TikiTown, NEW Lua) (2026-12)

- **Symptom (user, in game):** on our street and traffic lights the "Add / Remove light bulb" entry shows but nothing happens.
- **Cause (vanilla code, read from the game files):** the head (z+1) and its pole (z) are two `IsoLightSwitch` objects of one
  sprite grid, each with its OWN bulb (`bulbItem`, default `Base.LightBulb`). `ISWorldObjectContextMenu.onLightBulb` does
  `luautils.walkAdj(player, light:getSquare())`. For a head one storey up, `AdjacentFreeTileFinder.Find` finds no free tile on
  that level, so `walkAdj` returns false and queues nothing (it has already cleared the player's queue): silent. Clicking
  the pole works as an action, but it puts the bulb into the pole (radius-1 light) while the head keeps its old or burnt bulb.
  Toggling worked because the pole is a switch and `switchLight` walks the grid.
- **Fix:** `KBWTikiTown_StreetLightBulbs.lua` (NEW, shared, generated by `tikitown_lighting.py`; built by
  `build_tikitown_mod.py` and the test bundle). It treats head + pole as one unit (found by sprite number and the square
  one level up / down; other lights are untouched): the right-click menu always works on the pole (event
  `OnPreFillWorldObjectContextMenu` swaps `fetchVars.lightSwitch`; the pole's displayed bulb follows the head), and
  `ISLightActions` Add / Remove light bulb (`isValid*` / `complete*` wrapped) apply to the head and mirror onto the pole
  (`setBulbItemRaw`, colours, `syncCustomizedSettings`). No WE-owned file changed.
- **MP:** `complete()` runs on the server and edits both objects there, then broadcasts. No distance check is involved.
- **Not covered:** a player standing on the upper storey. Disassembling a light (ISDisassembleMenu) still takes only one bulb.
- **Test status:** Lua tested against mocks only (`_street_light_bulbs_test.py`, `_lua_check.py` OK). NOT tested in game.

### 95. Dylan garden sheets (DylansGardenStuff01 / 02) on our own copies (Community, NEW files 83, 84) (2026-12)

- **Why:** note 72 left the Dylan garden stuff out (raw `dylanstiles` names clash with Fort Waterfront, sprites not in `WECommunity_Dylan`).
  Since we ship our own copies now (note 92), they are built on **KBWCommunityStore (tiledef 8170, the tileset of note 92)**. **No new
  tiledef and no new `mod.info` lines**: the two lines from note 92 are enough. The tileset grew from 8 x 9 to **8 x 23 (184 cells, 179 copies)**; copy indexes 0-64 (files 81 / 82) did not move (checked against the old list), the 114 garden copies are
  `KBWCommunityStore_65` .. `_178`. Code: end of `PIECES` in `store_data.py`, `store_assets._garden_props`, `garden_sheets.py`.
- **Source of the entries:** the 45 "skipped" Dylan Building Menu addon entries (Plant_Containers / Plant_Shelves: `PlantCrateRecipe`,
  `FlowerBedRecipe`) plus the rest of the two sheets. Already built from WE's `WECommunity_*` copies and NOT rebuilt: GardenStuff01 8-11, 18 (crates,
  file 41), GardenStuff02 8-13 (trellis walls, file 44).
- **File 83, Vegetation (57 pieces):** Wooden Plant Crates (G1 20, 22-31, 11 variants) and Stacked Plant Crates (G1 19, 21); Shrub Planters (G2 2, 14 / 15
  with sign, 3); Stone Flower Planters (G2 4-7); Raised Garden Beds (G2 16-31 = 8 beds, each pair is one bed seen from both sides: N = 16 + k,
  W = 31 - k); Tiered Plant Stands (G2 32 / 33 planted, 34 / 35 empty); Flower Barrels (G1 38-42, "Barrel Planters"); Potted Shrubs (G2 42, 43, 45-47),
  Empty Plant Pot (44), Stacked Empty Pots A / B (49-52); Iron Flower Stand (G1 0 / 1); Sunflowers (G2 0 / 1); table-top Small Plant Crate (G1 4 / 5) and
  Sapling Tray (G2 40 / 41); Plant Displays (G2 48, 53-61, plants on cardboard boxes).
- **File 84, Decorations and Landscaping / Fencing (15):** Wheelbarrow (G1 2, 3, 6, 7 = four views), Lawnmower Red (32 / 33) and Yellow (60-63, four views),
  Step Ladder (43 / 44), Garden Spade (36 / 37), Garden Gnome (34 / 35), Pink Hat Garden Gnome (45 / 46), Wooden Bee House (G2 62 / 63, a roofed box with
  a bee badge; no name in the pack, my reading), 3 Bicycles (orange / red / green, 2 tiles, N face = G1 49 over 48 etc., W face = 50 beside 51),
  wall pieces Green Wall Plant Shelf (G2 36 / 37) and Ivy Garden Art Frame (38 / 39) (walk-through), low hoppable fences Garden Picket Fence (G1 12 / 13)
  and Short Wooden Divider (16 / 17) ("Fencing / Low", `hoppable`, no corner or post tiles exist). Colour / size variants are group cards.
- **Tile properties:** copied from the pack tile (`BlocksPlacement`, `IsMoveAble`, `PickUpWeight`, `CanScrap`, `Material*`, `solidtrans`, `IsLow`, `IsHigh`,
  `ForceSingleItem`), plus: Facing = opposite of the KBW face, `SpriteGridPos` / `GroupName` (= the piece name, never the pack's colour label) for the
  bicycles, wall pieces get `MoveType WallObject` + `attached<face>` and lose `BlocksPlacement`, fences get `wall` + `WallN/W` + `HoppableN/W`, table-top
  pieces `IsTableTop` / `IsSurfaceOffset` / `Surface 34`. A piece blocks its square only where the pack tile has `solidtrans` (checked by an assert).
  Facing-less pairs (spade, gnome, sunflowers, flower crate, sapling tray, bee house, bed views) are two faces of one piece.
- **Planters are decoration, not farming plots** (as the Dirkies pots, the TikiTown barrel planters and the Future Planter): category Vegetation, a dirt bag
  drain, Farming XP, nothing growing. **No container among them, so no Reinforced versions.**
- **Costs:** plant crates, beds, shrub boxes, tiered stands = the addon's `PlantCrateRecipe` (shovel + hammer, 4 planks, 5 nails, 2 uses of a dirt bag, Woodwork 4,
  Farming 2; defaults of the addon's sandbox values); stone planters = `FlowerBedRecipe` (shovel, 5 stones, 1 dirt bag use, Farming 4). **The addon's water
  buckets are left out** (no KBW piece takes water). Closest existing piece otherwise: barrels = TikiTown barrel planter (file 46), pots / plants / sunflowers /
  trays = Dirkies Marigold Pot (file 64), metal tools / bicycles = Dylan Future low table (file 50, ladder / spade half), gnomes / wall pieces = Dylan decor
  (file 53), bee house = the wood part of the plant crate recipe, fences = Dirkies Picket Fence (file 59; the divider without paint).
- **Depth:** the pack's depth cell where it has one (flipped with the art); 48 of the 114 copies have none (the pack's cell is empty for them, e.g. the plant crates, wheelbarrow,
  bicycles, barrels), they draw with the engine default.
- **Not built:** GardenStuff01 14 / 15 / 47 (no art in the pack), no gates (the sheets have none).
- **Check:** `_verify95.py` (ids unique over all 764 buildables, every sprite in the shipped tiledef and pack, no raw Dylan names, old indexes unchanged),
  `_wallobject_solid_audit.py` lists none, WE sync not refused. Composites: `zomboid/communitytilepack/garden/_garden_pieces_1-6.png`.
  Files 83 / 84 are `In Progress` in the test bundle (prefix `community.dylan.garden.`). NOT tested in game.

### 93. Marble counter tops hidden on the Dirkie Black Counter (and 4 other counter families) (Raven Creek, in the Expansion) (2026-12)
- **Defect (user, in game):** the marble top drew below the Dirkie "Black Counter" (`d_furniture_kitchen_01_107`); only a thin strip
  showed at the front edge. Measured by `_countertop_scan.py` / `_countertop_black_composite.py` (composites
  `zomboid/simonmd/_countertop_black_*.png`): our top is drawn as an attached sprite right after the counter with the depth cell of
  vanilla's counter, so it only shows where its depth is <= the counter's own. Dirkie 48-111 and sofaking 8-15 have a depth 1 step nearer than vanilla's
  (marble visible on 17-39% of its pixels, 100% on vanilla) and a silhouette 2-5 rows higher (top-edge shift measured against vanilla).
  TikiTown `fixtures_counters_tterika_01` (all 168 tiles) lead by 1-2 steps (1-9% visible), also medical_ddd_01_8 and the theatre glass counters.
- **Fix:** three more marble sets in a NEW tileset `KBWRavenCreekTops` (the 512-tile KBWRavenCreek is full): B = depth 2 steps nearer,
  C3 / C4 = art 3 / 4 rows higher as well. The Lua picks the set from the counter's own sprite name (table baked from the scan,
  `simonmd_countertop_variants.json`); a counter not in the table, or a missing tileset, uses the old set. Vanilla counters are unchanged.
- **For the dev (Expansion):** `42/media/lua/shared/KBWRavenCreek_CounterTops.lua` (our change on top of your file: only added lines, your
  `RemoveTileObject(part, false)` kept), NEW `42/media/kbwravencreektops.tiles`, `42/media/texturepacks/KBWRavenCreekTops.pack`,
  `common/media/depthmaps/DEPTH_KBWRavenCreekTops.png`, and two lines in the Expansion's mod.info: `pack=KBWRavenCreekTops` and
  `tiledef=kbwravencreektops 8172`. No definitions change. The existing pack / tiles / depth files are untouched.
- **Still partly hidden:** vanilla crafted counters (`carpentry_02` 17-39: 9-15% of the marble's edge pixels, their depth leads by 4-6). Not fixed.
- **Test status:** composites and a lupa mock test only; NOT tested in game. Test bundle In Progress.

### 96. Neon lights can be built (and placed) where a counter or upper cabinet is already on the square (TikiTown, Community, Raven Creek in the Expansion, NEW Lua) (2026-12)
- **Defect (user):** "our neon lights should be buildable even when an upper counter is in the way. lower too."
- **Cause (Knox Buildworks `Validation/Placement.lua`, `Placement.validate`):** a piece with `placement.needToBeAgainstWall` takes the
  against-wall branch (~line 527). A sprite with MoveType WallObject (Simon MD strips, OPEN sign, Dylan beer sign) is tested by
  `hasAttachedWallSupport` (~147), which refuses when the square holds another WallObject on the same attachment that is IsHigh while ours is
  IsHigh (every upper cabinet) or has neither IsHigh nor IsLow. A sprite without MoveType (TikiTown neon signs, file 47) goes through the generic
  loop (~549) that answers "square already occupied" for ANY non-floor IsoThumpable on the square (every Knox-built counter / cabinet). The stage
  `onIsValid` runs per tile after that branch (~647), so it can't override it; the solid check (~712) already ignores high wall objects.
- **Fix:** the 49 neon pieces that had `needToBeAgainstWall` lose it (`requiresFloor` unchanged) and get the stage callback
  `KBWNeonPlacement.OnIsValid`: the wall the tile's `attachedN/W/E/S` names (E / S = the neighbour's W / N wall; door and window frames count as in
  Knox), and none of our neon pieces on the same edge. Counters, cabinets, upper cabinets are ignored. Corner / cap pieces never had the flag: unchanged.
  The same file wraps vanilla's moveable Place (`ISMoveableSpriteProps:canPlaceMoveableInternal`) for our neon sprites (vanilla's yes kept, a no
  re-checked with the same rule; vanilla refuses an IsHigh object next to an upper cabinet / counter, `ISMoveableSpriteProps.lua` ~1766 / ~1800).
- **Pieces changed:** TikiTown 47: 5, 52: 1 (OPEN sign); Community 81: 1 (Dylan Neon Beer Sign); Raven Creek 07 (Simon MD strips and signs): 42, same 42
  in the Expansion's `raven_07_simonmd_decor.json`. Nothing else in any definition changed (diffed before / after).
- **For the dev:** NEW `42/media/lua/shared/KBWNeonPlacement.lua`, the IDENTICAL file in TikiTown, Community and the Expansion (same path in two mods:
  only one loads, and the stage callback must resolve at build time, so each mod that has a neon piece ships it). Definitions: TikiTown
  `47_tikitown_entertainment.json`, `52_tikitown_lighting.json`; Community `81_community_dylan_store_bar_gun.json`; Expansion
  `raven_07_simonmd_decor.json` (our change on top of YOUR file: only the `needToBeAgainstWall` line removed and a `callbacks.onIsValid` block added
  per piece, your CRLF / formatting kept). No tile, pack, mod.info or manifest change. The raven_07 change must go with the Lua file.
- **Test status:** a lupa mock test (`_neon_placement_test.py`: wall present / absent per face, upper cabinet, counter, second neon on the edge, door
  / window frame, moveable Place) and the Kahlua syntax check only; NOT tested in game. Test bundle In Progress.

### 97. Hand-pump sinks renamed to "Well Water" (Community) (2026-11-30)
- **What (user):** "hand pump" was a confusing name. The sinks are now "<Sink> (Well Water)", the card is "Well Water
  Sinks", the medical sinks are "Large Industrial Sink (Well Water)" / "(Well Water, Reinforced)", and the tooltips say
  "Draws well water". The picked-up item name (tile `CustomName`) is "Well Water Sink".
- **Unchanged:** every id, translation key and sprite, so sinks already built keep working. Only the display text changed.
- **Test status:** built and checked (no "hand pump" text left in the work copy or the test bundle). NOT checked in game.

### 98. IceShell tileset over the 512-tile limit: radios / blender / keyboard floated, fridge not a fridge; Dylan TVs now table-top and solid (Community, files 77-80) (2026-12)

- **User report (test bundle):** Grey CRT TV, Black / Brown Alarm Clock Radio, Red Blender, Electronic Keyboard, Boombox, Orange Retro Radio float
  at table height on the floor; Grey CRT TV and Retro Teal Refrigerator have no collision; the fridge is not a fridge; the Retro Portable TV
  only places on the ground.
- **Root cause of the floating, the no-collision fridge and the dead fridge (one bug, found in the game log
  `Zomboid\Logs\2026-12-04_17-30_DebugLog.txt` line 3384):** `java.io.IOException: ...kbwcommunity_iceshell.tiles: invalid number of tiles 584,
  must be from 0 to 512 in KBWCommunityIceShell`. Note 90 grew the tileset to 584 tiles. The game rejects the tileset, so the **whole
  KBWCommunityIceShell tileset loaded without ANY tile properties** (art still shows, the texture pack loads separately). So 398-417 had no
  `IsTableTop` / `IsoRadio` / `signal` (no height fix, not radios), the blender and keyboard no `IsTableTop`, and the fridge 448 / 449 no
  `solidtrans` / `container=fridge` / `IsFridge` / `Freezer` (walk-through, no container). This hit **every** IceShell piece in that session
  (couches, Future fridges, pump sinks, Blackwood copies ...), not only the Dylan ones. Not caused by the table-top Lua: it logged no
  "offset" line because no radio tile had `IsTableTop`. The definitions of these pieces already match the working ones (the fridge stage is
  `{isProp, dismantable, blockAllSquare}` exactly like the confirmed Future fridge tiers, file 70).
- **Fix:** the tileset is now split inside the same `.tiles` file (no mod.info change, same texture pack): `KBWCommunityIceShell` keeps slots
  0-511 (512 tiles, the maximum; firstId 1) and the new **`KBWCommunityIceShellB`** (firstId 2) holds slots 512-579 as `KBWCommunityIceShellB_0..67`
  (`dylan_more_data.slot_name` / `copy_name`, `kbw_tilepatch.write_iceshell_assets`, second depth map `DEPTH_KBWCommunityIceShellB.png`).
  **Names of the 68 Dylan copies at slots 512-579 changed** (they cannot exist in a 512-tile tileset): pieces built in a test world from
  the old `KBWCommunityIceShell_512..579` names become unknown sprites (test worlds only, nothing shipped). Indexes below 512 did not move.
  The builder now raises if any tileset has more than 512 tiles.
- **Dylan TVs (separate cause, `KBWCommunityTVScreens_32..35`, that tileset loads fine):** in note 91 I stripped the vanilla table-top flags
  from the TV tiles. The art is table-height art (lowest pixel at rows 208-214; vanilla's Surface-15 table TVs `appliances_television_01_0-5` 206-211,
  vanilla's floor TV 8 / 9 at 238), so on the floor both TVs hovered, and without `solidtrans` the CRT was walk-through. The tiles now carry **all** of
  vanilla's TV flags (`IsTableTop`, `IsSurfaceOffset`, `Surface 15`, `BlocksPlacement`, `IgnoreSurfaceSnap`, `solidtrans`; only `CanScrap` stays dropped), and the
  four sprites are on the table-top height list, so the finalize hook (KBW's native IsoTelevision gets no offset) lowers them on the floor and seats them on a
  table / counter. Screens unchanged (+16 / +32 / +48).
- **Why the radios / blender / keyboard need nothing else:** radios and TVs are native objects (KBW's `radio` / `television` handlers do not set a table-top
  offset, only `lightSwitch` and `mannequin` do), so the existing `NativeObjectFactory.finalize` wrap in `KBWCommunity_TableTop.lua` applies it; the blender and
  keyboard go through vanilla `placeMoveableInternal`, which applies it itself. Both only act when the tile has `IsTableTop`, which the lost props prevented.
- **Other pieces in files 77-84:** all table-top / radio / lamp / fridge pieces of files 77-80 had the same cause (fixed by the split). Files 81-84 use
  `KBWCommunityStore` (184 tiles) and are not affected. Every tileset of the canonical build is at most 512 tiles (checked by `_dylan_electronics_test.py`).
- **WE-owned file changed (flag to the WE dev):** `KBWCommunity_TableTop.lua` (work copy, by the build): +4 sprites `KBWCommunityTVScreens_32..35`, and the
  Dylan copies at 512+ are listed as `KBWCommunityIceShellB_<n>` (the old `KBWCommunityIceShell_512..` lines came off). Files for WE (synced): the second
  tileset is inside the existing `kbwcommunity_iceshell.tiles`, its sprites in the existing `KBWCommunityIceShell.pack`, plus
  `common/media/depthmaps/DEPTH_KBWCommunityIceShellB.png`. WE's mod.info needs no new line.
- **Test status:** `_dylan_electronics_test.py` updated (tileset sizes, names, props of the six pieces, TV flags, table-top list), passing; `_lua_check.py` OK.
  NOT tested in game. Needs a full game restart.

### 100. Grey Metal stair top railing and Stair Top End (TikiTown submod: file 54, extends note 87) (2026-12)
- **What:** the "Stair Fence Sloped End" (tterika 107 W / 112 N) is the metal stair top, not a fence end. A render
  (`zomboid/railings/_stairtop_metal.png`) shows it matches the wood stair tops: a sloped last section plus the turn into the
  landing, and it replaces the highest upper tile of the Grey Metal stair railing (W row 0 = vanilla 84, N column 0 = 97).
- **Changes (`tterika_railings.py`):** renamed to "Grey Metal Stair Top Railing" (same id `...railing_metal_fence_slope`, so built
  pieces still work; no floor needed, as before). NEW "Grey Metal Stair Railing (Stair Top End)" (`...railing_metal_stair_topend`):
  the Grey Metal stair railing with 107 / 112 as its top upper tile, same cost and placement. File 54 is now 30 pieces.
  The builder shows "Gray" in built names. Built and checked, NOT tested in game.

### 99. Dylan test round 2026-12-04: what the 584-tile IceShell caused, and the real bugs (Community, files 77-84)

- **Follow-up (user, in game): thin line across the Black Low Table (2 Wide).** Each of Dylan's tiles is anti-aliased along the
  edge it shares with the other half (alpha ~200 on both sides), so together they never reach full opacity and the floor shows
  through. `kbw_tilepatch._dylan_close_seams` now makes such pixels opaque on our copies when they lie inside the piece's
  silhouette (composited on the iso grid); outer edges keep their anti-aliasing. It runs for every multi-tile Dylan copy: it
  changed the Black Low Table (226 px), the Casino Roulette Table (296 px) and the Whiteboard on Stand (38 px). Art only: same
  sprite names, no definition change. Checked by composite (`zomboid/communitytilepack/dylan/_lowtable_seam_fixed.png`), NOT
  re-checked in game.

- **Rule used:** the 2026-12-04 test ran with `KBWCommunityIceShell` over 512 tiles (log line 3384 "invalid number of tiles 584"), so every
  file 77-80 piece had NO tile properties. Knox's `applyPartFlags` sets `blockAllTheSquare` from the tile's `BlocksPlacement` and
  `canPassThrough` from `solidtrans`; a thumpable without them blocks only ONE edge, the placement check (Placement.lua ~712) never
  fires, and light / container props are gone. Files 81-84 (`KBWCommunityStore`, 184 tiles) were not affected.
- **1 Garden Picket Fence / Short Wooden Divider (file 84): real bug.** They were `placement.kind = wall` with `wall` / `WallN` / `HoppableN`
  tile flags, so Knox's `findReplaceableWall` replaced the wall on that edge. Now plain walk-through decorations (kind object,
  `canPassThrough`, no wall flags, no BlocksPlacement so an N and a W edging can share a corner), category Decorations / Garden Edging.
  Same ids and names. They are no longer hoppable. Two on the same edge can stack (an edging, not a solid piece).
- **2 Studio Spotlight / Tripod Table Lamp (file 78): old tileset (no light, no switch props) plus a real gap (no lit art).** Both moved to
  `KBWCommunityStore` copies 179-181 (appended) with `HasLightOnSprite`, the light flags, and lit twins in `KBWCommunityStore_on`
  (shade / light panel pushed to warm white, `store_assets.lit_lamp`; `_lamps_lit.png`). Vanilla lamp flags checked
  (`lighting_indoor_01_8` / `_56`: `lightswitch`, `lightR/G/B`, `LightRadius`, `HasLightOnSprite`, table-top flags on the lamp); same ids,
  nativeObject lightSwitch unchanged. The old IceShell copies stay, unused. The lamp is on the table-top list (Store name).
- **3 Storage Sacks, 7 Roulette / Poker Table, 5 stacking (file 80 and the rest of 77-84): old tileset, hardened.** Without the tile props
  the pieces blocked one edge only. Now also `blockAllSquare: true` is set in the definition for every solid piece, containers included
  (their cost-source object had no flag). `_audit99.py` reads the built mod: 90 solid pieces, every tile has BlocksPlacement +
  solidtrans, so the solid-on-solid check refuses a second one. No shared onIsValid was needed. Exempt as asked: table-top pieces,
  wall pieces, walk-through floor decor (the lamps / TVs / radios on tables, planters made walk-through).
- **4 Safe container title: real bug.** Vanilla B42 has no `safe` type (IG_UI.json lists none). `container_titles.py` adds
  `IGUI_ContainerTitle_safe = "Safe"` to our IG_UI for any container type vanilla lacks (only `safe` today; `counter`, `shelves`,
  `vendingsnack` are vanilla's). **The test bundle build needs the same call** (`ig_ui.update(container_titles.missing_titles(all_buildables))`).
- **6 Black Low Table (file 79): real bug.** 8 + 9 are the two halves of one table (9 north, 8 south). Now one 2-tile piece "Black Low Table
  (2 Wide)": face W = [9], [8]; face N = the mirrored picture, row west to east [mirror 9, mirror 8] (new copies `IceShellB_68 / _69`, appended).
  Composite `communitytilepack/dylan/_black_low_table.png`. Same id.
- **8 / 9 Diorama: models: old tileset (no IsTableTop). Bases: real change.** The models were already table-top pieces (Surface 30) on the height
  list; `KBWCommunity_TableTop.lua` seats one on a base through `IsTable` + `Surface` (30 + base offset - 30). Bases now have no collision (no
  solidtrans, walk-through object) but keep `IsTable`, `Surface 30` and BlocksPlacement.
- **10 BOOKIES sign: real change.** Art of Bookies_Store 0-5 moved up 114 rows (measured on vanilla walls: tightest gap top 119 rows, bottom 5;
  the shift makes them equal and no art leaves the tile), `IsHigh` on the tiles, no depth to move (pack has none). Composite
  `store/_bookies_sign_raised.png` (before / after, W and N).
- **11 Neon beer mug sign: real bug (depth).** Pack depth cell put it behind the wall. Tiles are on the right edges (tile 0 = N, 1 = W, checked
  by `store/_neon_walls.png`). Depth is now the wall plane of the sign's own edge, 12 steps nearer (`NEON_DEPTH_BIAS`, the gun rack margin); lit twin same.
- **12 Bicycles, Step Ladder, Wheelbarrow (file 84): real change.** Walk-through (solidtrans dropped from our tiles, object blockAllSquare false).
- **Not touched / flag:** `build_merged_test_mod.py` (status sets, container titles call). `kbw_tilepatch._dylan_more_props` now adds `GroupName`
  to multi-tile copies (whiteboard, low table, same value as the piece name). WE-owned `KBWCommunity_TableTop.lua`: +`KBWCommunityStore_179`
  (tripod lamp), `IceShellB_*` unchanged. Needs a full game restart. Built and checked (`_audit99.py`, `_dylan_electronics_test.py`, `_lua_check.py`),
  NOT tested in game. No new Lua.

### 102. BOOKIES sign ends inside its wall, Ivy Garden Art Frame no longer spills over the next square, Short Wooden Divider is a fence again (Community, files 82 / 84) (2026-12)

- **1 BOOKIES sign (user, in game: the last "S" stuck into the next wall).** Measured on 3 vanilla wall squares (`_bookies102.py`, composite `communitytilepack/store/_bookies_w_edge.png`):
  W face: tile 2 (north square) art reached 28 px (757 px of art) past the wall's end line; N face: tile 3 (west) 23 px (820 px) before the west end and 84 px of tile 5 at the east end. The art is 216 / 218 px
  long along the wall and the 3 squares are 193 px, so it cannot be shifted in. Fix: `store_data.WALL_FIT` + `store_assets._art`: the 3 tiles are compressed along the wall plane (scale ~0.89, same shear as the wall slope, premultiplied
  bicubic) so the art spans the wall with a 2 px margin; 0 px outside after, both faces. Same sprite names, art only. The N face had the same defect (mirrored), so it was fixed too.
- **2 Ivy Garden Art Frame (user: see-through spot in the wall east of the W version / south of the N version).** Cause (measured, `_ivy102.py`, `_ivy102_render.py`, `garden/_ivy_frame_fit.png`): the pack's art is 77 / 81 px wide on a 65 px wall
  square, so 1208 / 1495 px of the art (W / N) lay over the neighbouring square, and its pack depth cell (a frame shape, a median 11 steps nearer than the wall plane) went with it: nearer depth over the neighbour's wall
  hides the wall there. Fix: the art is fitted into the wall square the same way (`WALL_FIT` groups `IVY_W` / `IVY_N`, faint halo cut at vanilla's wall silhouette) and its depth is the wall plane of its own edge, 12 steps nearer
  (`WALL_PLANE_SLUGS`, the Neon Beer Mug Sign method of note 99; vanilla preset cell 4 / 5, `_wall_plane_depth`). Now 0 depth pixels outside the preset's own wall footprint. Wall pieces checked, files 81-84: Neon Beer Mug Sign (wall-plane
  depth already, no spill), BOOKIES / Quiet Please / Store Notice / Big Sale signs (no depth cell at all, so nothing to draw nearer; art spill only on the signs' own continuation or <= 71 px), Green Wall Plant Shelf (pack depth 44 steps nearer,
  239 / 459 px of art + depth up to 7 px over the next square; user confirmed it fine, so NOT changed. If it ever shows the same hole, add `garden.wall_plant_shelf` to `WALL_PLANE_SLUGS` and a `WALL_FIT` group).
- **3 Short Wooden Divider: a fence again, same id.** `kind object`, object `{isThumpable, blockAllSquare false, hoppable true}` (as the TikiTown railings of file 54), tiles carry only `HoppableN` / `HoppableW` (+ Facing, materials): no `wall` /
  `WallN` / `WallW`, no `BlocksPlacement`, no `IsMoveAble` / `MoveType`. Knox's `findReplaceableWall` runs only for `kind wall` (`Placement.validate`, `cursor.canPassThrough ~= true`), so it can no longer replace the wall on the edge; with HoppableN / W
  `applyPartFlags` sets `canPassThrough false`, so the divider blocks crossing its edge and is vaulted. Category "Fencing / Low" (as the Dirkies picket). The Garden Picket Fence stays the walk-through edging of note 99.
- **Files:** `store_data.py`, `store_assets.py`, `garden_sheets.py`; regenerated `82_*`, `84_*` (and 81 / 83, unchanged content); checks `_bookies102.py`, `_ivy102.py`, `_ivy102_render.py`, `_fence102.py`. No new Lua, no builder run.
  Built-and-checked only, NOT tested in game; needs a full game restart.

### 101. Dylan files 77-80 test round: table-top placement, invisible borders, diorama depth, merges, lanterns, overlays (Community) (2026-12)

- **Log (2026-12-04_20-19):** no tile or Lua error for our tilesets (no "invalid number of tiles", every texture pack loaded, TableTop hooks
  installed, TVScreens gave all four Dylan TVs their screens). The table-top Lua fired as designed: radios lowered by 34 on the floor, figures by 30.
- **Table-top pieces could not go on a table / counter / diorama block (3, 5, 15):** Knox's solid-on-solid check (Placement.lua ~718) sends an
  `IsTableTop` tile to vanilla `ISMoveableSpriteProps:canPlaceMoveable`, and `canPlaceMoveableInternal` only accepts a tile with `IsMoveAble`
  (`s.isMoveable`); without it `canPlace` stays false. Vanilla's radios / TVs / lamps and the working Blackwood / TikiTown table-top tiles have it,
  ours did not. Every Dylan table-top copy now has `IsMoveAble` (126 tiles: models, figures, computers, desk phone, printers, lab gear ...).
  The Blue Electrical Cabinet (RF03 28 / 29) is a floor box (art rows 178-244), left as a floor piece.
- **Diorama (4):** the block's top face is the Surface-21 plane, not 30 (composite `dylan/_p101_onbase.png`). With 30 the models were lowered 60 px
  on the floor, their feet landed on the square in front, whose floor is nearer: legs hidden. Models and blocks are now Surface 21 (on a block
  offset 0, on the floor -21, feet on the floor diamond). Depth: every table-top / floor copy is capped at the floor depth it is drawn over (note 64
  clamp, `_dylan_floor_cap`); models never farther than the block top (Moon Sand 1's cell); the 15 blocks without a pack cell use that cell.
  `dylan/_diorama_on_base.png`. Game consoles (6): renamed "Game Console (Orange Cartridge)" (same id), both consoles and the VCR are table-top Surface 15.
- **Invisible border (2):** the pack art has a ring of nearly transparent pixels (alpha 1-40, plus faint shadow and specks: 101 around the Orange
  Retro Radio's 327 opaque ones), and the pack depth cell is 1-2 px wider than the art. Faint pixels still write depth, so they cut a ring out of
  whatever is behind. `_dylan_polish` clears pixels under alpha 64 on single table-top copies, under 41 on the rest; depth is masked to the cleaned art
  and its holes filled. TV art and its three screen frames get the same clean-up (screens clipped to the TV).
- **Alarm Clock Radios (1):** art was 14-24 px off the tile centre and 6-8 px low. Radios, alarm clocks, boombox, speaker bar are moved so the bbox centre is
  x 64 and the bottom is where vanilla's radio sits (Surface-34 plane + w/4); depth moves with them. `dylan/_radios_on_table.png` (vanilla radio first).
- **Treatment Chair (8):** one 2-tile chair: face N = [10, 11] west to east, face W = mirrored, rows [m10], [m11] (copies `IceShellB_70 / _71`, appended).
  Same id. `dylan/_treatment_chair.png`.
- **Whiteboard (12, 14):** the line came from the halves overlapping (882 px: 838 are one half opaque under the other's anti-aliased rim). Note 99's
  seam closing alone made 38 rim pixels opaque, i.e. a harder line. Now `_dylan_dedupe_overlap` draws each pixel once (rim cleared where the other half is
  opaque, both-partial pixels merged into one tile), then the seams are closed. Built overlap 0 px. `dylan/_whiteboard_seam.png` (pack vs built, 2x and 0.5x).
  Same pass on the low table, roulette table, chair. Walk-through now.
- **Merges (9, 13):** "Reel Audio Recorder Cabinet" = RF03 20-23 (pack Facing S/E/N/W, KBW N/W/S/E); "Telescope on Tripod" = RF03 8-11 (Facing N/W/S/E ->
  S/E/N/W), walk-through. Ids kept: `rf.recorder_cabinet`, `rf.telescope_tripod`. **Dropped:** `rf.dark_cabinet`, `rf.telescope_refractor`.
- **Overlays (10, 11):** pack `WorldFiller_dylan.lua`: RF04 25 -> 24, 26 -> 27; RF03 54 -> 52, 55 -> 53, 60 -> 62, 61 -> 63 (the file-41 Lab Shelving, on WE's
  `WECommunity_DylansRandomFurniture03_*`). New `KBWCommunity_DylanOverlays.lua` (ours, server/Items, mock-tested). The Black Desk Shelf Rack is a table-top
  container (`shelves` 20, Reinforced version). **Dropped:** `rf.desk_papers`, `rf.flasks`, `rf.flask_rack` (copies stay as overlay art, no props).
- **Lanterns (7):** "White Lantern" / "Red Lantern" (same ids) = lightSwitch floor lamps on **`KBWCommunityStore_182 / _183`** (appended at the end of
  `store_data.PIECES`), lit twins in `KBWCommunityStore_on` (paper panels brightened, `store_assets.lit_lantern`), light 255/245/215 and 255/70/60, radius 5.
- **Copies:** no index moved (`_p101_nomove.py` vs the test bundle). WE-owned `KBWCommunity_TableTop.lua` (work copy): +`IceShell_384-387, 412, 413`,
  -`IceShellB_40-43, 62, 63`. `build_merged_test_mod.py` also writes the overlay Lua (status sets untouched). Tests: `_dylan_electronics_test.py`, `_audit99.py`
  (its divider check now follows note 102), `_lua_check.py`, `_wallobject_solid_audit.py`. Built and checked, NOT tested in game. Needs a full game restart.

### 103. Dylan garden test round: five cards, pots on tables, no endless stacking, halo clean-up, stone item, item checker (Community, files 83 / 84) (2026-12)

- **Correction (master session):** the two garden gnomes stay FLOOR pieces (confirmed in game as built); this note's change
  that made them table-top was reverted.

- **1 Cards (user: merge by type).** Groups of file 83 (ids kept, only the group blocks changed): `plant_displays` "Plant Displays" (10), NEW `potted_plants` "Potted Plants" (9: 5 potted shrubs, Empty Plant Pot,
  Stacked Empty Pots A / B, Iron Flower Stand; replaces `potted_shrubs`), `flower_barrels` "Flower Barrels" (5), `plant_crates` "Plant Crates" (14: 11 wooden, 2 stacked, the table-top Small Plant Crate;
  replaces `plant_crates` "Wooden Plant Crates" and `stacked_crates`), `raised_beds` "Raised Garden Beds" (8). Unchanged cards: Shrub Planters, Stone Flower Planters, Tiered Plant Stands, Lawnmowers, Bicycles.
  Cause of the loose pieces in the test bundle: `build_merged_test_mod.COMM_KEEP_GROUPS` dropped every group of 83 / 84; added `"83"`, `"84"` (one targeted edit, status sets untouched).
- **2 Pots below tables.** Empty Plant Pot, 5 Potted Shrubs, Stacked Empty Pots A / B and the 2 Garden Gnomes were floor pieces with floor-height art. Now `kind tt` like the Small Plant Crate:
  tile `IsTableTop` + `IsSurfaceOffset` + `Surface 34` + `BlocksPlacement` + `IsMoveAble` (no `IsLow`), tag `table-top`, on WE's table-top list through the existing sync (WE-owned `KBWCommunity_TableTop.lua`
  work copy: +14 sprites `KBWCommunityStore_111..120, 153..156`). Art is raised like table-top art (the Lua lowers a Surface-34 piece 68 px on the floor): `kbw_tilepatch._dylan_recentre` for the centred pieces
  (shifts -56..-73 px), a plain 68 px lift for the stacked pots (they stand in a corner of the square; centring would make A and B identical). Depth moves with the art, `_dylan_floor_cap`. Floor-only pieces
  unchanged: barrels, displays, beds, crates, tiered stands, iron stand, sunflowers, spade, tools, bikes. Small Plant Crate and Sapling Tray were already correct (art not moved).
- **3 Endless stacking.** Cause: the pack tiles of the pots / shrubs had no `BlocksPlacement`, so Knox's solid-on-solid check (Placement.lua ~712) never fired. As table-top tiles they carry it, and Knox then asks vanilla
  `canPlaceMoveableInternal`, which refuses a second `IsTableTop` object on a square (`not square:has("IsTableTop")`). Every other square-filling garden piece already had `BlocksPlacement` (checked on all 72 pieces).
  Exempt (intended): wall pieces, Garden Picket Fence (edging), Short Wooden Divider (fence). `_audit99.py` now checks files 83 / 84 (BlocksPlacement on every non-exempt tile, complete table-top props, on the list) and prints the cards.
- **4 Halo.** `kbw_tilepatch._dylan_clear_halo` (factored out of `_dylan_polish`, same behaviour: alpha < 64 on single table-top copies, < 41 on the rest). `store_assets._garden_polish` runs it on all 110 garden copies with art
  (40,875 px) and masks every depth cell to the cleaned art (`_mask_depth`, then `_fill_depth_holes`). Ivy frame depth stays the wall plane (note 102). `_garden103_check.py`: 0 faint pixels left, 0 depth outside art (except the ivy wall-plane cells, intended).
- **5 Stone.** `Base.Stone` does not exist in B42. Stone Flower Planters (4) and the Stone Shrub Planter (cost class `stone_bed`) now use `Base.Stone2` (vanilla "Stone"; WE's vehicle ramps, file 73, use it too). NEW `_check_items103.py`
  checks every item in `deliverables/*.json` against vanilla scripts + KnoxBuildworks / VanillaExpanded / UnofficialMappersCommunityTilePack: 55 distinct references, 1 missing (`Base.Stone`), now 0.
- **Files:** `store_data.py`, `store_assets.py`, `garden_sheets.py`, `kbw_tilepatch.py` (halo helper), `build_merged_test_mod.py` (COMM_KEEP_GROUPS), `_audit99.py`; regenerated 83 / 84; built with `build_community_mod.py`. Checks: `_audit99.py`,
  `_wallobject_solid_audit.py` (nothing from 83 / 84), `_dylan_electronics_test.py`, `_verify95.py`, `_lua_check.py`. WE-owned file changed: `KBWCommunity_TableTop.lua` (+14 sprites). Needs a full game restart and REBUILT pieces
  (the pots / gnomes built earlier were plain floor pieces). Built and checked, NOT tested in game. No new Lua.

### 104. Furniture "invisible pixel outline" and the Red Lantern's half-bright strip (Community, IceShell / IceShellB / KBWCommunityStore) (2026-12)

- **User:** "most items under Furniture still have a small invisible pixel outline"; the lit Red Lantern had a few half-bright pixels left of the centre post.
- **Engine facts (read from `media\shaders\tileWithDepth.frag`, `IsoSprite.setupTileDepth`, `TileDepthTextureManager`):** the tile shader writes `gl_FragDepth` wherever the depth cell's `r > 0` and discards only where `r == 0`,
  whatever the art's alpha. A pixel with depth and transparent / faint art draws (almost) nothing but hides everything farther that is drawn later. The cell is its own 128 x 256 texture sampled GL_NEAREST (no bleed past its mask).
  A tile with NO cell of its own is drawn with `media\depthmaps\DEPTH_whole_tile.png` (a 28,672 px slab of the whole tile diamond prism): it covers every transparent pixel of the art.
- **Measured (`_depth104_measure.py`, `_depth104_alpha.py`, on the old test bundle, 448 Dylan / Store copies with art):** 243 copies had NO cell (all of IceShellB, the walls / posters, some solid pieces, the Store shelves): with the slab, the
  Black Binocular Microscope had 27,311 depth pixels over empty art and the Green Radio Cabinet 12,570. The 205 copies with a cell had 0 depth over empty art (note 101 masked them) but 121,874 depth pixels under semi-transparent rim art
  (41,861 under alpha < 128; lanterns 314 under alpha < 41). Vanilla tiles of the same kind (radios, tables, TVs, fridges, storage): depth never over empty art on the tight cells, and depth also under 3-10 % faint rim pixels
  (vanilla has the same soft rim; its cells stop AT the art's alpha edge, `edge_in` ~ the outer art ring, never beyond it). So the visible outline came mostly from the 243 slab copies; the soft rim made it worse on the others.
- **Fix (shared helpers, every copy rebuilt, no copy index moved):** `kbw_tilepatch._depth_rim_snap` (rim pixels alpha < `RIM_ALPHA` 128 cleared, the rest made opaque: no semi-transparent pixel writes depth) applied to every Dylan copy
  (not overlays, not wall-hung pieces whose cell is the wall plane) in `_dylan_polish`'s caller and to every Store copy (`store_assets._store_polish` / `_store_snap`, garden copies too); `_default_depth_cell` = the engine's slab values
  but only under the art (copies with no pack cell, incl. all of IceShellB, the Store shelves; wall pieces get `_wall_plane_depth`); `_art_union`: a container's cell covers its fill overlays' art too (they are drawn with it);
  `_depth_no_zero`: the 2 x 2 px at (63-64, 63-64) where the slab (and the pack cells of tall solid pieces) have `r == 0` were holes in the art (40 art pixels over 10 pieces); `r` is 1 there now. The 4 Dylan TVs get a cell from their
  art too. The lit twins use the unlit tile's cell.
- **After (`_depth104_measure.py` on the new build):** depth over empty art 0 on every floor / table-top / solid / slab / container piece; 0 depth under semi-transparent art on those (wall-hung pieces keep their soft art and the wall plane);
  410 tiles with a cell, 38 without (fill overlays, drawn with their parent's cell); art pixels without depth: 0 (was 40 on the solid pieces). What remains is wall-hung pieces (neon signs, Ivy frame, BOOKIES signs, posters): wall-plane
  depth and soft art by design (like vanilla wall objects), and the two fill-overlay containers whose cell is wider than their own art (Black Desk Shelf Rack, shelves).
- **Red / White Lantern lit art (`store_assets.lit_lantern`):** membership is decided from the UNLIT pixel by hue, not brightness. Red panel: `g / r <= 0.37`, `r - g >= 55`, `r >= 80` (panel g/r 0.25-0.36 incl. its dark shaded part; brown post 0.7-0.85;
  the blends of the two 0.40-0.6 stay as they are). White panel: neutral grey (spread <= 8, lum >= 100; the brown post / blends are spread >= 10). The 8 red / 6 white blend pixels at the post are no longer brightened.
  Composite `communitytilepack/store/_lantern_lit_fix.png`.
- **Composite** `communitytilepack/dylan/_outline_fix.png`: three pieces with a farther striped object behind them (shader rule simulated: depth > 0 hides it), before / after, 1x and 2x.
- **Files:** `kbw_tilepatch.py`, `store_assets.py`; helpers / reports `_depth104_*.py`, `_lantern104*.py`, `_outline104_render.py`, `_nod104*.py`, `_cnt104.py`. Rebuilt with `build_community_mod.py`; `_dylan_electronics_test.py`, `_audit99.py`,
  `_wallobject_solid_audit.py`, `_verify95.py` pass; every tileset <= 512. TikiTown / Raven Creek tilesets untouched, NOT measured for the same defect. Built and checked, NOT tested in game. Needs a full game restart and REBUILT pieces. No new Lua.

### 105. Pots clipped into tables, Short Wooden Divider drew over players: depth fixes (Community, KBWCommunityStore / IceShell / IceShellB / TVScreens) (2026-12)

- **User:** the table-top pots (file 83 "Potted Plants") showed the table texture instead of their bottom when placed on a table; the Short Wooden Divider (file 84) drew over player
  models instead of under / over them like a vanilla low fence.
- **Pots, measured (`_p105_measure.py`, test bundle, offset 0 + 2 px for a Surface-34 piece on a Surface-33 table):** vanilla `furniture_tables_high_01_0` top depth is a plane,
  186 at row 140, 166 at 150, 147 at 160, 127 at 170 (about 466 - 2 y). The pots' bottom rows had 162-171 at rows 159-164 (stacked pots A: 214 at row 141, B: 135 at row 180), i.e. 15-70
  steps farther than the table under them, so the table won the depth test: 125-283 pixels per pot lost (shrubs 111-115: 128 / 125 / 283 / 155 / 173, empty pot 164, stacked pots 118 / 164 / 197 / 232).
  Cause: the pots' depth was the pack's floor cell moved up 68 px with the art and capped only by `_dylan_floor_cap` (floor depth 637 - 2 y at the lowered row, a 35-step looser cap than the table top: 501 - 2 y vs 462 - 2 y).
  The confirmed-working vanilla radios (`appliances_radio_01_0 / _1`): 0 pixels lose on the same table; Small Plant Crate, Sapling Tray, storage boxes: 0.
- **Fix, shared helper `kbw_tilepatch._dylan_table_cap(cell, surface)`:** the note 64 round 4 clamp (`simonmd_doors_furniture._tabletop_row_cap`: per row no farther than the 90th percentile of vanilla's Surface-34 table-top depth,
  rows >= 140, non-increasing, 2 steps nearer), looked up at row `y - 2 * (34 - surface)` for a piece of another Surface; above row 140 the cap continues 2 steps farther per row (the stacked pots stand in the back corner);
  then `_dylan_floor_cap` (min of both, so the floor case holds: the table cap is ~35 steps tighter than the floor cap at the same rows). Used for every `tt` copy of `store_assets.write_store_assets` (garden and store: pots, shrubs, stacked pots,
  Small Plant Crate, Sapling Tray, lamps, boxes, desk rack), for every `tt` / `ttcont` Dylan copy in `write_dylan_more_assets` (IceShell / IceShellB) and for the four Dylan TVs (`write_tv_screen_assets`, Surface 15).
- **Dylan checked with the same measurement (`_p105_measure_all.py`, 171 table-top copies of IceShell / IceShellB / Store / TVScreens against four vanilla table tops, Surface-adjusted offsets):** they had the defect too: Surface-21
  models / figures (IceShell 337-369: 1-32 px each, a few more on the vanilla high table), the Surface-15 consoles / VCR (384-387, 412-413: 58-249 px) and the four TVs (TVScreens 32-35: 92-317 px). 38 copies / 3,978 px lost before, 0 / 0 after.
  Fixed in the same helper, so the Dylan files 77-80 changed too. Art, tile properties and copy indexes are unchanged.
- **Divider, measured (`_p105_divider.py`):** the pack's cell for DylansGardenStuff01 16 / 17 was ~100 steps nearer than a vanilla fence at the same row (row 149: median 77 / 84 vs 189 for `fencing_01_1`; row 162: 92 / 100 vs 182).
  Everything standing on either side lost to it, so it drew over players. Vanilla gives every HoppableN railing `fixtures_railings_01` depth cell 0 and every HoppableW railing cell 4 (`tileDepthTextureAssignments`; a slab on the edge plane, rows 0-229).
  `kbw_tilepatch._hoppable_edge_depth(edge, art)` copies that cell under the divider's art (N -> 0, W -> 4; the few art columns the cell does not cover, x < 50 on N, get the plane fit of the cell). Now row 149: 148-230 (N), row 162: 140-238, the range of the vanilla fence (147-217) and railing (133-234).
  Only `garden.wooden_divider` uses it; the Garden Picket Fence (edging) keeps its own cell and flags. `_fence102.py` OK.
- **Composites:** `communitytilepack/garden/_pots_on_table.png` (7 pieces, before / after, on a vanilla table and on the floor, depth rule simulated; the floor case is unchanged and complete),
  `communitytilepack/garden/_divider_depth.png` (N and W edge: before, after, vanilla iron fence; a flat red silhouette behind and in front. Before: the divider hides the character in front; after: it behaves like the vanilla fence).
- **Files:** `kbw_tilepatch.py` (`_dylan_table_cap`, `_hoppable_edge_depth`, three call sites), `store_assets.py` (two call sites); helpers `_p105_measure.py`, `_p105_measure_all.py`, `_p105_divider.py`, `_p105_cap.py`, `_p105_render.py`.
  Regenerated 83 / 84 / 77-80, rebuilt with `build_community_mod.py`; `_dylan_electronics_test.py`, `_audit99.py`, `_wallobject_solid_audit.py`, `_verify95.py`, `_fence102.py` pass; no tileset over 512.
  Built and checked, NOT tested in game. Needs a full game restart (depth maps) but NOT rebuilt pieces. No new Lua, no copy index moved, TikiTown / Raven Creek tilesets untouched.

### 106. Lantern lit art: border pixels stay dark; the lanterns in all the neon colours (Community, KBWCommunityStore) (2026-12)

- **User:** 3 pixels on the right of the lit Red Lantern still stuck into the post; "like the neon strips, create all the colours using the white one as the base".
- **Border pixels (`store_assets.lantern_masks`):** note 104's hue rule still passed anti-aliased pixels along the panel / frame border whose hue is the panel's (dark red mixed with the post). Now a panel pixel touching a frame pixel
  (opaque, non-panel 4-neighbour) gets coverage `(own - frame) / (panel - frame)` (mean channel; panel = the 1-2 pixels straight inward); below 0.75 (red) / 0.5 (white) it stays the unlit pixel. Red: 27 pixels given back
  (right side e.g. (68,202), (68,216), (66,198), (66,218); the bottom diagonals; the same on the left), white: 1 ((43,217)). Composite `communitytilepack/store/_lantern_lit_fix2.png` (6x, changed pixels marked).
- **Colours:** the neon strips are one card per colour (cyan, pink, red, orange, yellow, green, blue, purple, magenta, white; light colours in `simonmd_doors_furniture`). Red and white already exist, so 8 new lanterns, each its own card "<Colour> Lantern"
  (Lighting / Floor Lamps, one piece per card, so no group). Light RGB = the neon one: cyan 20/220/255, pink 255/60/200, orange 255/128/20, yellow 255/255/20, green 20/255/20, blue 20/20/255, purple 128/20/255, magenta 255/20/255 (lightR non-zero).
  Ids `community.dylan.rf.lantern_<colour>` (file 80, written by `dylan_more_sheets.py` from `store_data.PIECES`, no change needed there). Same cost, flags, radius 5 and depth cell as the White Lantern.
- **Art:** `store_assets.recolour_lantern` recolours the White Lantern's panels (same mask as its lit art; frame, post and blends untouched). Unlit = the colour at the grey's brightness; lit = pulled toward the colour (+15 % white), strength as the white lit art.
  Copies `KBWCommunityStore_184-191` (+ `_on_`): cyan, pink, orange, yellow, green, blue, purple, magenta; no index moved; tileset 184 -> 192 tiles (limit 512). Composite `communitytilepack/store/_lantern_colours.png`.
- Regenerated with `store_sheets.py` / `garden_sheets.py`; checked with `_lantern106_check.py` (temp output). NOT built, NOT tested in game. Needs a full game restart and REBUILT lanterns; `dylan_more_sheets.py` must be run to add the 8 ids to file 80.

### 107. Cream Equipment Cabinet (stackable container), Desk Safes (containers), Reel-to-Reel Tape Deck renamed (Community, file 78 / 80) (2026-12)

- **Cream Equipment Cabinet** (`rf.cream_cabinet`, RF02 34 / 35): now a `locker` container, capacity 30, plus a Reinforced version (tag `reinforce`, capacity 100), and **stackable 3 high**.
  Tile props: `IsStackable` + `IsTable` + `Surface 32` (+ `BlocksPlacement`, `solidtrans`), the Dirkies military case rule (vanilla allows another while stack height + Surface <= 96: 2 * 32 + 32 = 96, a 4th is refused).
  Measured: the art body is 66 px tall at 2x (= 2 * 33), so 32 sits flush; 34 leaves a visible gap (composite `communitytilepack/dylan/_p107_cabinet_stack.png`, 3 stacked at Surface 28 / 30 / 32 / 34, both facings).
  Rule in code: a `cont` Dylan piece with a `surface` is stackable (`kbw_tilepatch._dylan_more_props`); the Reinforced sibling shares the sprites, so it stacks too (and mixes with the base one).
- **White / Black Desk Safe** (`rf.safe_white`, `rf.safe_black`): kind `ttcont` (same as the Black Desk Shelf Rack), container type `safe` (the Heavy Safe's, titled "Safe" by `container_titles.py`), capacity 15, still Surface 34 table-top, tag `reinforce` (Reinforced versions get the counter rule's capacity 100).
- **Reel-to-Reel Tape Deck -> "Ham Radio Transceiver"** (`electronics.reel_recorder`, EL 2): the art is a grey receiver box with a tuning dial, meters, switches and a handheld walkie-talkie leaning on a base unit (`dylan/_p107_EL_2.png`), no reels. Rename only, still decoration (not made a working radio: untested gameplay change).
- Checks: `_dylan_electronics_test.py` (new "OK note 107" block, ttcont container type fixed to the type per piece), `_audit99.py`, `_wallobject_solid_audit.py`, `_p107_verify.py` (built mod: both Reinforced siblings, tile props); every tileset <= 512 (IceShell is exactly 512). Regenerated 77-80, built with `build_community_mod.py`. Built and checked, NOT tested in game. Needs a full game restart and REBUILT pieces. No new Lua.

### 108. The ten lanterns share one "Lanterns" card (Community, file 80) (2026-12-05)
- **User:** one tile in 10 colours with no other pieces, so a single card (unlike the neon strips, which have several pieces per
  colour). Group `community.dylan.rf.lanterns` "Lanterns", levels White 1, Red 2, then Cyan, Pink, Orange, Yellow, Green, Blue,
  Purple, Magenta. Ids unchanged; only the group block is new (plus its IG_UI title key `IGUI_community_dylan_rf_lanterns_group`).
- **Test status:** built and checked. NOT tested in game.

### 109. For the WE dev: "Tile Floors - Style 1-8" can't be broken; suggest building them like our Simon MD floor wedges (WE Knox Buildworks Expansion, `05_floors.json`) (2026-12)

- **Player report (server, 12/1):** "When you build certain floors they become unbreakable"; marked Resolved, still happens. Admin Nemi removed the stuck tiles by hand. Not one of our pieces; we changed nothing.
- **Pieces:** `worldessentials.kbw.floors_exterior_tilesandstone_01_16` .. `_23` (Styles 1-8). Same setup, so likely the same bug: `blends_natural_01_1 / _8 / _72` ("Natural - Style 2-4") and `blends_street_01_33 / _40` ("Road - Style 2-3").
  All are `placement.kind: "overlay"`, `requiresFloor: false`. Sprites (Style 1: `_16` W, `_24` N, `_32` E, `_40` S) have `FloorOverlay`, `attachedFloor`, `exterior`, `solidfloor`, and no `IsMoveAble` / `PickUpTool`.
- **Why they can't be removed (Knox Buildworks, Workshop 3772269882):**
  - On a square with a floor, `KBWBuildingObject.lua` (~1447, "overlay" + FloorOverlay + `target:getFloor()`) attaches the sprite to the map's floor (`AttachedSprites.attach`, tracked in the floor's `modData.KBWAttachedSprites`). No object is made, so the sledgehammer has nothing to pick.
    The only way off is Knox's right-click "Remove Tile Floors - Style 1" (`Client.lua` `attachedSpriteContextMenu`, server `handleRemoveAttachedSprite`), with no materials back.
  - On a square with no floor, the build falls through to the prop branch (~1529): a plain `IsoObject` with the solidfloor sprite (older Knox builds made an `IsoThumpable`, the final else). Vanilla `ISDestroyCursor.lua` line 360 (`if props:has(IsoFlagType.solidfloor) then return object:getZ() > 0 end`) refuses solidfloor objects at z = 0, and there is no pick-up. These are permanent on the ground floor.
  - Knox's comment at that branch, "Pieces built before this change stay as they are", suggests an update changed this path (my inference).
- **The sprites are half-tile borders, measured** (`Tiles2x.floor.pack`, alpha > 0 pixels of 4096 in the 64x64 floor diamond: full tiles `_0` and `_8` 4096; `_16` 2048, `_24` 2112, `_32` 2048, `_40` 2048, `_17` 1984, `_23` 2046).
  They are meant to lie on top of another floor, so building them as a real floor on their own would leave half the square bare.
- **Suggested fix: do what our Simon MD floor wedges do** (`worldessentials.simonmd.floor_wedge_*`, Raven Creek Buildworks `08_simonmd_floor_wedges.json`, copies `KBWRavenCreek_208..299` and `385..408`; confirmed in game 2026-11-17).
  The wedges are half-square floor art too, and they can be picked up and sledgehammered:
  - **Own tile copies with moveable props.** Vanilla sprite props can't be changed by a mod, so the wedges are copies in our tileset with: `FloorOverlay`, `attachedFloor`, `IsMoveAble`, `MoveType FloorTile`, `PickUpTool Hammer`, `PickUpLevel 1`, `PickUpWeight 20`, `PlaceTool Hammer`, `CanBreak`, `Material Wood`. **No `solidfloor`.**
  - **`placement.kind: "object"`** (not `"overlay"`). Knox's `isFloorAttachmentSprite` (true for `FloorOverlay` / `attachedFloor` / `MoveType FloorRug`) sends them down the prop branch (~1529, `ISMoveableSpriteProps:placeMoveableInternal`), the rug path. They become a moveable world object, never attached to the map floor.
  - Result: a hammer picks them up (moveable + `PickUpTool`) and the sledgehammer takes them (no `solidfloor`, so `ISDestroyCursor` line 360 doesn't refuse them at z = 0).
  - **Depth:** each copy gets vanilla's rug depth cell (`floors_rugs_01_0`) trimmed to the art (`simonmd_doors_furniture.py`, `WEDGE_DEPTH_FROM`), so it lies flat on the floor below.
  For WE that means: copy the 32 border sprites `floors_exterior_tilesandstone_01_16..47` (plus the blend pieces' sprites above) into a WE tileset (<= 512 tiles) with those props (`Material Stone` and a stone pick-up / break result instead of wood), point the definitions at the copies, and switch them to `kind: "object"`.
  The existing `object` block (`isThumpable`, `dismantable`, `canPassThrough`, `blockAllSquare: false`) can stay; the wedges use `isThumpable`, `canPassThrough`, `blockAllSquare: false`, `canBarricade: false`.
- **Alternatives (if copies are unwanted):**
  - (a) Real floors (`kind: "floor"`, Knox ~1466 `target:addFloor`): only works paired with a full base tile (e.g. the matching `floors_exterior_tilesandstone_01_0..15` as the floor with the border on it), built and removed as one floor. Changes the look (replaces the floor under it).
  - (b) Keep `kind: "overlay"` but set `requiresFloor: true`, so every build takes the attach path (never the unremovable object), and have Knox's "Remove" refund the plank + nails. Removal stays right-click only (no sledgehammer).
- **What happens to tiles already placed (any of the fixes):** changing the definition does not touch anything already in the world.
  - Attached to a floor (the common case): stays. Right-click "Remove ..." keeps working, because the menu reads the floor's `modData.KBWAttachedSprites`, not the definition (if the id is deleted it shows the sprite name instead).
    With the wedge fix, new builds use the copy sprites, so old and new pieces can sit on the same square; the old one still comes off with "Remove". (With alternative (a), a new real floor on that square should also clear it, since `addFloor` replaces the floor the border is attached to. NOT verified: Java `addFloor` not read.)
  - Standalone objects (built with no floor underneath, or by an older Knox): stay unremovable on the ground floor. They need a one-time cleanup: e.g. an admin context option / server command that removes objects on the square whose sprite is one of these 32 (`floors_exterior_tilesandstone_01_16..47`) plus the blends above, and whose `modData.KBW` is set (so map-placed borders are left alone).
  - Multiplayer: the definition change changes Knox's registry hash; server and clients need the same WE version (normal for any update).
- **Asked the player (open):** z-level of the stuck tiles, whether "Remove Tile Floors - Style 1" shows on right-click, and the sprite names from the debug tile info. That tells which of the two cases they hit.
- **Test status:** read-only investigation (Knox and WE Lua / JSON read, sprite art measured, wedge props read from the built `kbwravencreek.tiles`). Nothing changed, NOT tested in game.
  Wedge pick-up / sledgehammer is from the code path; the in-game confirmation (2026-11-17) covered building and the look, not removal.

### 110. Lantern colours: halo around the coloured panels (Community, KBWCommunityStore) (2026-12)

- **User:** the unlit Magenta, Purple, Blue and Pink lanterns show "invisible pixels around the coloured part" (Orange a few); the lit Blue and Purple the same, Blue worst, bottom-left, running into the post. White, Red, Cyan, Yellow, Green were fine.
- **Measured (`recolour_lantern` on the White tile, 403 panel pixels):** alpha is not the cause (only 0 / 255, panel alpha 255, all colours). The mask only takes neutral-grey pixels (spread <= 8, lum >= 100), so the grey / brown blends beside the panel
  (spread 9-20, lum 70-170, e.g. (46,197) 109/103/98, (43,200) 135/129/126, the bright (63,198) 170/169/178) stayed GREY in every colour. Against the dark saturated blue / purple / magenta / pink panel
  (unlit max channel ~160, but R/G at 8-13 % of it) they read as a light fringe or holes; against cyan / green / yellow (bright at the same max channel) they hide. The same pixels stay un-lit in the lit art, so the lit Blue / Purple fringe is the same grey.
- **Fix (`store_assets.recolour_lantern`, new constants `LANTERN_FRAME_RGB` (58,46,33), `LANTERN_FRAME_SPREAD` 25, `LANTERN_FRINGE_REACH` 2, helper `fringe_ok`):** every opaque non-mask pixel within 2 px of the panel mask (mean > 60) is treated as a blend
  `orig = (1 - c) F + c G` of the brown frame F and a neutral grey G: panel share `c = 1 - spread / 25`; pixels with c >= 0.25 become `(1 - c) F + c * recoloured(G)` (unlit and lit formulas as before). 44 pixels changed per colour, in both unlit and lit tiles.
  `lantern_masks`, `lit_lantern`, White and Red untouched (not proven buggy).
- **Files:** `store_assets.py` only. Regenerated with `store_sheets.py` and `garden_sheets.py` (192 copies of KBWCommunityStore, no index moved). Tiles changed: `KBWCommunityStore_184-191` and `_on_184-191` (cyan, pink, orange, yellow, green, blue, purple, magenta; all 8 get the 44 pixels, effect visible on blue / purple / magenta / pink).
- **Composite:** `communitytilepack/store/_lantern_halo_fix.png` (6x, grey and dark background, per colour: before unlit / lit above, after below; blue, purple, magenta, pink, orange, cyan).
- **Test status:** Regenerated and checked, NOT built, NOT tested in game. Needs a full game restart and REBUILT lanterns.

### 111. Alarm clock radios on nightstands, diorama blocks against walls, equipment cabinet stacks 2 high (Community, files 77 / 78 / 80) (2026-12)

- **1 Alarm Clock Radios on nightstands (user: "cannot be placed on tables like the nightstand ... should be centered on the top", d_furniture_bedroom_02_37).**
  - **Cause (data, not Lua):** the Dirkies nightstands (`d_furniture_bedroom_01..05` 36-39, "Swikea Table") carry `IsTable` + `Surface 15`, but their art top face is the Surface-22 plane
    (top diamond: top vertex row 161-163, left / right vertices rows 179.5-181.5, plane centre row = 224 - 2 * Surface -> 21.3-22.3; the Surface-34 shelf 52 measures 34.5 the same way, the Surface-22 tables 58 / 59 sit right).
    Every table-top piece gets `renderYOffset = table height - own Surface` (vanilla `placeMoveableInternal`, Knox `getStackRenderOffset` / `NativeObjectFactory`, our `KBWCommunity_TableTop.lua`). With 15 the radio (art drawn on the Surface-34 plane) was lowered by 19 instead of 12 units, 14 px at 2x too low,
    sunk into the top. The placement checks themselves accept the nightstand (Knox `Placement.lua` 715-727 -> `canPlaceMoveableInternal`: `IsTable`, no `IsTableTop` on the square, height <= 64); I found no code path that refuses it, so if the radio was really refused in game, that is NOT explained by this fix (please re-test).
  - **Fix:** `Surface 22` on tiles 36-39 of the five sheets via `kbw_tilepatch._PATCH_OVERRIDES` (+ empty `_PATCH_GROUPS` entries so the five sheets are emitted into the existing `kbwcommunity_tvpatch.patch.tiles`, 5 x 64 tiles, no new tiledef line). It applies to everything table-top (computers, phones, lamps, models ...), not only the radios.
    Verified by generating the patch: all 20 tiles read 22; 58 / 59 stay 22, 62 / 63 stay 15 (box-shaped, measured 17, left alone).
  - **Left over:** the nightstand art is not centred in its own tile (top-face centre x 59 / 66 / 61 / 63.5 for 37 / 36 / 38 / 39 vs tile centre 64), so a radio at x 64 is up to 5 px (2x) off the middle of 37. Not fixable in data without moving Dirkie's art. Table-top pieces already standing on a nightstand in a save keep the old offset only if they are not in the table-top Lua list (ours re-seat on load).
- **2 Diorama blocks clip into walls (user: "when placed next to a wall, the diorama block's upper portion clips into the wall and gets cut off").**
  - **Cause (depth map):** the 16 blocks (`community.dylan.diorama.*` slabs, IceShell 320-335) are full-tile boxes whose top face runs along the base of a wall on that tile edge. Against vanilla's wall cells (`walls_exterior_house_01_0 / _1` = `preset_depthmaps_01_4 / _5`, simulated with the engine depth rule) the Moon / Grey blocks lost 122 px (W wall) / 193 px (N wall), all in rows 149-181 (the top face),
    farther than the wall by up to 6 / 8 steps. The Grass blocks lost 188-1227 / 281-1107 px (tree pixels carry the extended plane, up to 70 steps behind the wall).
  - **Fix:** `kbw_tilepatch._wall_clear_depth(cell)`: every block depth pixel that lies under a pixel of the vanilla W / N wall cell and is not nearer than it becomes wall - 1 (nearer of the two). 586 px per Moon / Grey block, 738-2422 per Grass block, max change 9 steps (70 for the biggest tree). Called in the IceShell depth loop for `slab` copies; the model cap (`_b`, models never farther than the block top) now uses the same adjusted cell.
    After: 0 px lost against either wall for all 16 blocks. Art, props and indexes unchanged. Anything in front still draws over the block (character silhouette test unchanged).
  - **Figures unchanged:** compared the whole built `DEPTH_KBWCommunityIceShell.png` (old build vs new): only cells 320-335 differ; no figure / model cell changed a single pixel (their cap was already >= 2 steps nearer than the new block values).
  - Composite `communitytilepack/dylan/_diorama_wall_fix.png` (Moon Sand 1 and the pine grove block, W and N wall, before / after, with and without a character in front). Not measured: Knox-built walls of other packs (TikiTown, Raven Creek ...) if their wall cells differ from vanilla's preset 4 / 5 (they were not compared).
- **3 Cream Equipment Cabinet stacks, 2 high (user: "can't be built on top of each other ... model too big to stack 3 high").**
  - **Cause 1 (why nothing stacked):** Knox sends an `IsStackable` piece on an occupied square to vanilla `ISMoveableSpriteProps:canPlaceMoveable` ("stack blocked"), and `canPlaceMoveableInternal` (stack branch, `ISMoveableSpriteProps.lua` 1772) only runs for a tile with `IsMoveAble` (`s.isMoveable`). The Dirkies military cases (`furniture_storage_ddd_01` 4 / 9), which stack in game, have it; the cabinet tiles (note 107) did not.
    Same defect as note 101's table-top pieces. Fix: `IsMoveAble` on every stackable `cont` copy (`kbw_tilepatch._dylan_more_props`), only the cabinet today.
  - **Cause 2 (clipping):** the art box is 73 px (36.5 units) tall (left edge rows 151-224), not 66; Surface 32 sank each cabinet 4-5 units into the one below (`dylan/_cabinet_stack2.png`, first column).
  - **Fix:** `Surface 36` (`dylan_more_data.CABINET_SURFACE`). Vanilla: another is allowed while stack height + Surface <= 96. 2nd: 36 + 36 = 72 ok. 3rd: 72 + 36 = 108 refused. Exactly 2 high. 36 vs 37: both sit flush within half a unit (ideal 36.5); 36 overlaps the lower top by 1 px (hidden) instead of leaving a 1 px gap.
    The Reinforced version shares the sprites and props, so base / Reinforced / mixed stack the same. Side effect: a table-top item cannot be put on a stack of two (vanilla limit 64 < 72); on a single cabinet (36) it can.
  - Composite `communitytilepack/dylan/_cabinet_stack2.png` (painter's order only; the engine's depth handling of a stacked object is not modelled, it is the same mechanism as the Dirkies cases).
- **Files:** `kbw_tilepatch.py` (`_PATCH_OVERRIDES`, `_PATCH_GROUPS`, `_wall_clear_depth`, `DYLAN_WALL_CLEAR`, IceShell depth loop, `_dylan_more_props`), `dylan_more_data.py` (`CABINET_SURFACE`), `_dylan_electronics_test.py` (cabinet asserts: Surface 36, IsMoveAble, 2 high). `dylan_more_sheets.py` re-run (77-80 JSON, no content change). **No Lua changed, nothing WE-owned changed**; the new nightstand Surface travels in the existing tile patch file.
  `store_assets.py` / `build_*` / `we_sync.py` untouched. Checks: `_dylan_electronics_test.py`, `_audit99.py`, `_wallobject_solid_audit.py`, `_verify95.py` pass; no tileset over 512 (IceShell 512, patch tilesets 64-128; the build itself was NOT run, the depth map was generated into a temp dir and diffed).
- **Test status:** built and checked (mock / simulation only). NOT tested in game. Needs a full game restart (tile props + depth maps) and, to be safe, REBUILT cabinets and radios (all three fixes are tile properties / depth, so old pieces should pick them up after the restart, but stacked cabinets built at Surface 32 keep their old render offset); rebuilt blocks are not needed.

### 112. Street lights: sledgehammer the whole light, light bulbs; Restore Window (TikiTown) (2026-12)

- **Reports (user, test bundle "TikiTownCommunityTest", in game):** (1) "Destroying our streetlamps only destroys the bottom half." (2) "The lightbulb still cannot be removed or replaced." (3) "I don't see the Restore Window option for a broken window."
- **1 Sledgehammer, cause:** the bundle does NOT run WE's patched `WorldEssentialsBuildworksMultiPart.lua` (note 80). It runs its own `KBWCommunity_MultiPart.lua` (generated by `container_caps.py`, `_MULTIPART_LUA`), whose `groupMembers` scanned only the clicked object's level (`getGridSquare(x0 + dx, y0 + dy, z)`), so the head one storey up (same KBW groupId) was never found. **Fix:** it now scans z-1 .. z+1. WE's own file already handles it (its group is built from the stage cells with `dz`, and `M.allowed` accepts one level of difference), so nothing WE-owned changed.
- **2 Light bulbs:** the bundle does ship `KBWTikiTown_StreetLightBulbs.lua` (shared) and loads it (no error in `console.txt`), but it printed nothing, so the log can't show whether the menu hook fired. Static reading found two real gaps (both fixed in `tikitown_lighting.py`, `BULB_LUA`): (a) a light was recognised only by the sprite name `KBWTikiTownLights_<n>`; a LIT light may report `KBWTikiTownLights_on_<n>`, which was not recognised, so vanilla's pole-only path ran (the pole's bulb came out, the head kept its bulb and the light stayed on); (b) `syncDisplay` copied the head's bulb onto the pole only when the pole still had one, so a pole that had lost its bulb in the earlier tests (vanilla path) showed "Add light bulb" while the head still held a bulb, and Add did nothing; the head now decides. The hook now prints `[KBWStreetLightBulbs] menu on a two-storey light: head bulb .., pole bulb .., can modify ..` on each right-click, or `no head / pole pair found for <sprite>` once, so the next console shows where it stops. Vanilla's menu does not conflict (no other installed mod touches `ISLightActions`). `can modify` must be true, otherwise vanilla shows no bulb entries at all (needs `IsMoveAble` on the pole copy, which `copy_tiles` sets). I could not prove from the files that (a) / (b) is what the user hit: this is the least certain of the three.
- **3 Restore Window (corrected, user 2026-12-05):** the option must appear ONLY once the broken glass has been removed, and the window the user tested HAD its glass removed, so the cause was not the broken-only state. The old `M.canRestore` needed `isGlassRemoved()` AND the window's CURRENT sprite in the `REMOVED` table (built from each tile's `GlassRemovedOffset`). That sprite check is the only part that can fail for a Knox-built, glass-removed TikiTown window, so most likely the engine reports a different sprite name than the table expects (not confirmed in game). **Fix:** a Knox-built window whose `modData.KBW.buildableId` starts with `tikitown.` / `worldessentials.tikitown.` now qualifies by its id once `isGlassRemoved()` is true; the sprite table is only the fallback for pieces without an id. A broken window with the glass still in the frame gets nothing (the first version of this fix offered it from broken too; reverted). The entry is still shown greyed out, with a tooltip, without the glass pane or Glassmaking 5.
- **Files:** `pz_craft_loops/container_caps.py` (multipart template), `tikitown_lighting.py` (bulb Lua), `window_restore.py` (restore Lua + doc), new `_note112_test.py`. Generated Lua is NOT rebuilt yet (the master session runs the build chain).
- **WE-owned flags:** none changed. For WE: nothing to hand over for the sledgehammer (the patched file from note 80 is already there); the bulb and window files are TikiTown submod files regenerated by `build_tikitown_mod.py`.
- **Test status:** tested against mocks only (`_note112_test.py`: pole and head destroyed together from either half; Restore Window offered only when the glass is removed (also when the sprite is not in the table), not when just broken, never for map windows or other packs; `_street_light_bulbs_test.py` still passes; `_lua_check.py` clean). NOT tested in game. Needs a rebuild and a full game restart. Check the console for the `[KBWStreetLightBulbs]` lines if bulbs still fail.

### 113. Dylan: printers and microscope merged into their computers / microscope, Field Radio mirrored + working, Desk Shelf Rack overlay outline (Community, files 78 / 80) (2026-12)

- **User (test bundle):** the Beige Office Printer is the rear view of the green-screen PC; the Beige Line Printer is two rear views with no front; the White Binocular Microscope is the rear view of the black one;
  Field Radios need a mirrored orientation and should work as radios; the Black Desk Shelf Rack overlay (papers) has invisible pixels.
- **1 Beige Office Printer = back of the Beige PC with Green Screen.** Pack props, RandomFurniture02: 40 Facing E, 41 S (screen), 42 N, 43 W (back, no screen), all "Computer" / Electric / Surface 34. One piece `rf.green_screen_pc` now has
  4 faces: N 41, W 40, S 42, E 43. Dropped id: `community.dylan.rf.beige_printer`. Copy order (41, 40, 42, 43) unchanged, no copy index moved.
- **2 Beige Line Printer** (30 N / 31 W, "Computer", Mechanical): renamed "Beige Computer (Rear View)", id `rf.line_printer` kept, still 2 faces. No front exists: 28 / 29 (same property group, Facing S / E) is a dark-grey box of different art;
  18 / 19 (beige CRT PC) carries the same Facing labels N / W as 30 / 31 and has a tapered CRT back, 30 / 31 is a flat box, so they do not match. Left unmerged (composite `communitytilepack/dylan/_n113_zoom.png`: 18 19 30 31 40 41 42 43).
- **3 White Binocular Microscope = back of the Black one.** RandomFurniture03: 4 S, 5 E, 6 N, 7 W, all "Microscope" / Pipes. `rf.microscope_black` has 4 faces (N 4, W 5, S 6, E 7). Dropped id: `community.dylan.rf.microscope_white2`.
  The Old White Microscope (0 / 1, "Lab Scope", different art) stays.
- **4 Field Radios (grey / yellow / blue / orange, RandomFurniture03 12-15, one pack orientation each).** Second face = the left-right mirror (`i + 1000`) of each tile through the same `_IOD.mirror` as the other Dylan mirrors (table-top art, not floor art, so no `_iso_flip`).
  New copies appended: `KBWCommunityIceShellB_72..75` (slots 584-587; total copies 268, IceShell stays at 512, IceShellB has 76). Now working radios like the Orange Retro Radio (note 91): FUNC `radio` = tile props `IsoType IsoRadio` / `signal radio` /
  `CustomItem Base.RadioBlack`, nativeObject `radio`, VE ValuTech Radio cost, category Appliances / Radios & TVs (card "Field Radios" kept, 4 colours). No Lua. Art re-centred like the other radios (`RECENTRE`): bottoms were 3-5 px below the Surface-34 seat
  and up to 2.5 px off x 64; shifts (-2..2, -4..-5), depth moves with it.
- **5 Desk Shelf Rack papers (overlays RandomFurniture04 24 / 27) with invisible pixels.** Cause (javap, `IsoSprite.getParentSpriteDepthTextureToUse`): an overlay sprite is drawn with ITS OWN depth cell; the container's is used only for a `WallOverlay` or a
  sprite with `SDF_USE_OBJECT_DEPTH_TEXTURE`. Note 104 assumed "overlays are drawn with their parent's cell": wrong. The overlays had no cell, so they got the whole-tile slab. Measured (`_n113_measure.py`, temp build):

  | tile | before | after |
  |---|---|---|
  | papers 24 / 27 | slab cell: 28,668 depth px, 26,475 over empty art, 535 art px under alpha < 128 | own cell: 1,658 px = the art, 0 over empty, 0 faint |
  | rack 25 / 26 | cell widened to the papers' art: 848 depth px over empty art | 0 over empty (3,640 = the art) |
  | Lab flasks 52 / 53 / 62 / 63 (overlays of WE's Lab Shelving) | slab, 25-26k px over empty art, 1,305-1,452 faint | own cell = the art, 0 / 0 |

  Fix (`kbw_tilepatch.py`): overlays get the halo clear + hard-edge rim snap like the other copies; each tile's cell covers its own art only (the `_art_union` widening is gone for the Dylan copies); the rack papers' cell is the rack's cell on the union art
  (same table cap), cut to the papers; the Lab overlays get the engine slab values under their art. Composite `communitytilepack/dylan/_desk_rack_overlay_fix.png` (stripes = a farther object; before / after, empty rack and rack + papers).
  Reinforced rack uses the same sprites. **Same defect probably exists on `store_assets.py` overlays (Bookies / gun-store shelves, `ovl_keys` union): not touched, another agent owns it.** TikiTown / Gun Rack overlays (`GunRackOverlays`) not measured.
- **Status for the master:** no list in `build_merged_test_mod.py` names the dropped ids (status is by sheet / prefix: file 80 and 78 are not in COMPLETED_SHEETS, `community.dylan.rf.` is in INPROGRESS_ID_PREFIXES). So `green_screen_pc` and `microscope_black`
  stay **In Progress** (they were never confirmed; the 4-face versions are new). Nothing was edited in `build_merged_test_mod.py`. Translation keys of the two dropped ids disappear on the next build.
- **Files:** `dylan_more_data.py`, `kbw_tilepatch.py`, `_dylan_electronics_test.py` (note 113 block), helpers `_n113_measure.py` / `_n113_comp.py`. Regenerated files 78 / 80 with `dylan_more_sheets.py` (142 pieces).
- **Test status:** `_dylan_electronics_test.py` passes against a freshly generated tiledef (temp dir; against the built mod it fails until the master rebuilds: the 4 new IceShellB tiles are missing there), `_audit99.py` 0 fails,
  `_wallobject_solid_audit.py`, `_verify95.py` pass, no tileset above 512. No Lua changed. NOT built into the mod, NOT tested in game. Needs a full game restart and REBUILT pieces (merged PC / microscope, field radios, rack).

### 114. TikiTown bar counters and their cladding (tikitown_furniture_02 40-43, 48, 49, 56-64) (2026-12)
- **Tiles (pack data + art, contact sheets `zomboid/tikitown/_furniture02_bar.png`, `_furniture02_cladding_zoom.png`, `_furniture02_counters_zoom.png`):**
  - 56-63 are "Custom Bartop" counters (container counter, 10): the same eight silhouettes as `fixtures_counters_tterika_01` 0-7. Corners N 56, E 58, S 60, W 62; straights N 57, E 59, S 61, W 63. The pack's Facing props on these tiles are inconsistent (59 W, 63 E, 58 N, 60 W, 62 N), so the faces follow the art. 64 is empty.
  - 40-55 have NO tile properties in the pack (art only). 40 low panel on the E edge, 41 low panel on the N edge, 42 low corner (W + N panels), 43 thin post, 48 tall panel with brass foot rail on the W edge, 49 the same on the N edge. 44-47 and 50-55 are empty.
  - None of this sheet was implemented before (23_tikitown_furniture.json only uses tterika counters / desks; the sheet is listed `[ ]` in TILESHEET_INDEX.md).
- **New:** file `56_tikitown_bar_counters.json` (generator `pz_craft_loops/tikitown_bar_counters.py`, added to `build_tikitown_mod.py` SRC_FILES). Pack sprites used directly, no copies, no new tileset.
  - Card "Counter - Dark Wood Bar": Corner and straight, all four facings, container counter. Same requirements / knowledge / construction as the tterika counters (copied from `brown_countertop_modern`). Reinforced versions come from `counter_variants` (2 added).
  - Card "Bar Counter Cladding" (category Wall Paint & Cladding / Bar Cladding): Low Panel (N 41, E 40), Low Corner (42), Post (43), Tall Panel with Foot Rail (W 48, N 49). Cost: hammer, 3 planks, 4 nails, Woodwork 4 plus the Counters magazine gate.
  - Ids `worldessentials.tikitown.tikitown_furniture_02.{bar_corner,bar_straight,cladding_low_panel,cladding_low_corner,cladding_post,cladding_tall_panel}` (+ `.reinforced` on the two counters).
- **Placement choice:** the cladding tiles have no props, so there is nothing to attach. They are standalone walk-through edge pieces (same object flags as the barrel planters: not solid, `canPassThrough`), placed on the square edge in front of a bar counter. No Lua, no copies. Alternative if you want it solid: needs our own tile copies with wall props (like the note 93 / wall-overlay copies).
- **Depth:** the pack's `DEPTH_tikitown_furniture_02.png` covers every tile used except 58 (E corner) and 60 (S corner), which have none. Left as is (no copies made); those two corners may draw without depth sorting.
- **Build:** `build_tikitown_mod.py` ran clean (8642 buildables, 36 files, all tilesets <= 512). `KBWTikiTown_Rotation.lua` got offset entries for 57 / 59 / 61 / 63 (from the pack's Facing props). Not tested in game.

### 115. Custom counter top texture mapped onto the marble top shapes (Raven Creek, KBWRavenCreekTops) (2026-12)
- **Texture (user's `461223169.jpg`, 750x750, dark green malachite-like marble):** copy kept in `zomboid/simonmd/countertops/source/`; the generator reads that copy. Already seamless (wrap step 9.1 vs 8.7 between neighbouring pixels), so no blend was needed; `seamless_texture()` would do an offset blend otherwise.
- **Method (`simonmd_custom_tops.py`):** the 8 marble shapes (White Marble set, overlays_Simon_MD 64-71) are slabs: top face + 5 px front lip. Top face = 2:1 iso floor plane, u-v = (sx-64)/64, u+v = (sy-123)/32 (123 fitted so the corner shapes span u,v = 0..1). Texture sampled at (u,v) wrapped, **1 repeat per tile** (every square shares one sprite, so the period must be one tile), 4x4 supersampling from a box-filtered 256 px copy. Same world mapping for every shape and facing. Shading: lip = texture's bottom-edge colour extruded down x the marble's lip luminance ratio x 0.82; 1 px rim keeps the marble's rim darkening. Marble veins are not transferred. Alpha = marble's.
- **Tiles:** 32 APPENDED to `KBWRavenCreekTops` (96-127, tileset now 128 tiles, <= 512): `96 + set*8 + shape`, set 0 = A (vanilla counters, depth bias 0), 1 = B, 2 = C3 (art 3 rows up), 3 = C4 (4 up), depth built as for the marble sets. Marble indexes 0-95 unchanged. No new tiledef / mod.info lines.
- **Buildable:** `worldessentials.simonmd.countertop_green`, "Green Marble Counter Top" (group "Marble Counter Tops", level 5), same cost / callbacks as the marble tops. Placeholder sprites `KBWRavenCreekTops_96..99`.
- **Lua (`simonmd_countertops.py` template -> `KBWRavenCreek_CounterTops.lua`):** `topIndex` maps tops-tileset 96-127 to a 5th colour (FIRST+32+shape); `OnCreate` picks set A (`CFIRST + shape`) or the counter's variant set (`CFIRST + (set+1)*8 + shape`). Marble path unchanged. `_lua_check.py` OK; mapping checked with lupa.
- **Preview:** `zomboid/simonmd/countertops/_custom_top_preview.png` (marble vs custom per shape; run of straights + corner over vanilla counters, marble left, custom right).
- **Test status:** `simonmd_countertops.py` and `build_simonmd_mod.py` ran clean (241 buildables). NOT tested in game; needs a full game restart. Scale (1 repeat per tile) and name are open for the user.

### 116. Restore Window: restored windows keep the see-through fade (TikiTown) (2026-12)
- **Report (single player, test bundle):** a restored storefront / commercial window drew fully solid blue even with the player next to it. Intact and still-broken neighbours faded correctly.
- **Engine cause (javap on `projectzomboid.jar`):** `IsoWindow.setSmashed(false)` only writes fields (`destroyed=false`, `sprite = open ? openSprite : closedSprite`, `health=maxHealth`, `glassRemoved=false`). It never calls `IsoObject.setSprite`, which is the call that does `invalidateRenderChunkLevel(256)` (DIRTY_OBJECT_MODIFY) on the game thread. `IsoWindow.syncIsoObjectReceive` (MP clients) also writes the sprite field directly and only calls `square.RecalcProperties()`. The FBO renderer (`FBORenderCell.renderOneLevel` / `calculateObjectRenderInfo`) computes each object's render layer, target alpha and the cached square lists (e.g. `CutawayWindowFrames`) only when a chunk level is rebuilt. So the window keeps the render info it got while broken until the chunk is rebuilt. The fade itself is `calculateObjectTargetAlpha` (`_DoorOrWall` branch, uses the current sprite's `IsoSprite.cutW/cutN`).
- **Ruled out:** wrong sprite. `setSmashed(false)` restores `closedSprite`, and Knox's native window factory builds the `IsoWindow` with the same `getSprite(name)` instance, so the restored sprite is identical to a never-broken window. `IsoSprite.cutW/cutN` are only set in `IsoWorld.LoadTileDefinitions`, so they are the same for both.
- **Fix (`window_restore.py`):** new `KBWWindowRestore.refresh(window)` (client side, skipped when `isServer()`): `window:setSprite(window:getSprite())` (same sprite, but runs the chunk invalidation), `square:RecalcAllWithNeighbours(true)`, `window:invalidateRenderChunkLevel(18688)` (256 + DIRTY_CUTAWAYS 2048 + DIRTY_REDO_CUTAWAYS 16384), each in `pcall`. `complete()` calls it directly in single player / host. On a server it does `sync()` and then `sendServerCommand("KBWWindowRestore", "refresh", {x,y,z})`; the client menu file has an `OnServerCommand` handler that calls `refresh` on the windows of that square. Rules unchanged: glass removed only, TikiTown id, greyed-out tooltip.
- **Windows already restored in a save:** no code change touches them, but the stale data is only in memory. A reload (or walking far enough away that the chunk unloads and loads again) rebuilds the chunk render info, so they should fix themselves then; no re-restoring needed. If one still stays solid after a reload, the cause is something else and the engine reading above is incomplete.
- **Files:** `pz_craft_loops/window_restore.py` (-> `KBWTikiTown_WindowRestore.lua`, `KBWTikiTown_WindowRestoreMenu.lua`), `_note112_test.py` (new section 3: SP calls refresh, server syncs and sends the command). Ran `build_tikitown_mod.py`, `build_merged_test_mod.py`, `we_sync.py`.
- **Test status:** tested against mocks (`_note112_test.py`, `_lua_check.py` clean). NOT tested in game. The "render cache is stale" part is read from bytecode, not reproduced. Check: restore a window with the player next to it; it should fade like its neighbours straight away. Also restore one on a server and watch a second client.
### 117. Stacked cabinet seam, Ham Radio Transceiver works, lantern light colours, Electrical Cabinets card (Community, files 78 / 80) (2026-12)

- **1 Stacked Cream Equipment Cabinet, hatched V pattern (user screenshot).** Cause, from `projectzomboid.jar` (javap): a stacked object has `renderYOffset` = stack height (`ISMoveableSpriteProps` 2474-2480). `IsoSprite.setupTileDepth` passes `z + renderYOffset / 96` and `startTileDepthShader` moves that object's depth range nearer by `(z2 - z) * 0.0028867084` (SQUARE_DEPTH). One tile spans 2 * SQUARE_DEPTH = 255 cell steps, so Surface 36 = **47.8 steps nearer**, and the art is drawn 72 px higher.
  The cabinet's pack cell (RF02 34 / 35, built cell in IceShell slots 511 / 510) is the same for both cabinets. Where the upper one's lowest rows lie over the lower one's top rows (3048 / 3074 px), cell(y + 72) - cell(y) is 48 (sometimes 47), so the margin lower - upper is **-0.2 steps in 2457 / 2476 px (lower wins) and +0.8 in the rest**: a near-tie decided by integer rounding, i.e. the lower top face drawn over the upper front faces in a hatched pattern (reproduced by simulation, `communitytilepack/dylan/_cabinet_stack_seam.png`, before / after, same V shape as the screenshot). Not note 104's rim snap.
  The Dirkies cases (`furniture_storage_ddd_01_4 / _9`) have NO pack cell (engine default slab) and tie the same way (margin +0.2, -0.8 in 1645 of 6057 px); not touched, they were reported fine.
  **Fix:** `kbw_tilepatch._stack_seam_bias` (new, `STACK_MARGIN` 3, called for `cont` copies with a surface, i.e. the cabinet only): the cell pixels of the top rows that a piece one Surface higher covers are moved farther (raise of 4 steps = 9e-5 depth units) until the upper one wins by 3.8 steps. 3048 / 3074 px changed, nothing else (the upper piece's own pixels are untouched). Built cell re-measured: margin 3.8125 on every overlap pixel, lower wins 0. A single cabinet (and items on top, now 4 steps in front of the top) is unaffected.
- **2 Ham Radio Transceiver (`electronics.reel_recorder`) is a working ham radio.** `IsoWaveSignal` builds the device data from the tile's `CustomItem` item (javap; Knox's `NativeObjectFactory` "radio" is `IsoRadio.new(cell, square, sprite)`), so the tile now has vanilla's ham tile flags (`appliances_com_01_0`): `IsoType IsoRadio`, `signal radio`, `CustomItem Base.HamRadio1` (TwoWay, TransmitRange 7500, MicRange 5, BaseVolumeRange 10, battery or power), `CustomName Radio`, `PickUpWeight 150`; Surface 34 and table-top / floor placement unchanged. `nativeObject radio` on the definition, new `FUNC` "ham" (`dylan_more_data`, `kbw_tilepatch`, `dylan_more_sheets`). Cost = VE's Premium Technologies Ham Radio (`kbw.vanillaexpanded.world.appliances.premium_ham_radio`): receiver, transmitter, amplifier, speaker, microphone, 2 bulbs, scrap, wire, aluminium, sheet metal, screws; **Electricity 7 and the CraftMakeshiftHAMRadio knowledge (RadioMag3 or Electricity 9), hidden until learned** (as VE's own ham radio; say if the Dylan one should be cheaper). Built tiles 430 / 431 checked. Needs rebuilt pieces (old ones are decoration).
- **3 Lantern light colours.** The art and the light shared one table (`store_data.LANTERN_RGB`); new `LANTERN_LIGHT` holds the emitted light of five lanterns and `store_assets` reads it first, so **the art is unchanged** (neon colours). The Simon MD neon strips use their own table in `simonmd_doors_furniture` (not touched, no shared path).
  Engine: `IsoLightSwitch` reads `lightR/G/B` / 255 into `IsoLightSource` and `LightingJNI.addLight` (native, not readable). The tile is multiplied by (ambient + light) and each channel is clamped at 1, so only the channel ratio survives and weak channels wash out near the lamp. So: brightest channel 255, the others pushed down, 0 is fine (vanilla's traffic light has `lightB 0`). New values (hue): orange 255/90/0 (21, was 255/128/20), yellow 255/230/0 (54, was 255/255/20), pink 255/105/180 (333, was 255/60/200), magenta 255/0/255 (300, was 255/20/255), purple 110/0/255 (264, was 128/20/255). Cyan, green, blue, white, red unchanged. Hue gaps: orange-yellow 33 deg (G 90 vs 230), pink-magenta 33, magenta-purple 36, purple-blue 24. My choice, NOT seen in game.
- **4 "Electrical Cabinets" card:** group `community.dylan.rf.electric_cabinets` (Blue 1, Yellow 2), ids unchanged (`dylan_more_data.ELECG`).
- Regenerated store / garden / 77-80, `build_community_mod.py`, `build_merged_test_mod.py`, `we_sync.py`, `_we_collision_check.py` all ran clean. `_dylan_electronics_test.py`, `_audit99.py`, `_wallobject_solid_audit.py`, `_verify95.py` pass; no tileset over 512 (IceShell 512, IceShellB 80, Store 192). No Lua changed. `build_merged_test_mod.py` not edited.
- **Test status:** built and checked, depth simulated. NOT tested in game. Needs a full game restart (depth map, tile props, light colours) and REBUILT ham radios and the five lanterns (stacked cabinets: re-check the existing ones too, the depth map is shared).

### 118. Radio / TV floating text height on the floor (Community, Dylan electronics) (2026-12)

- **Report (user, in game):** the text a radio shows when on stays at table height when the radio stands on the ground; same on all the new radios and TVs.
- **Engine cause (javap, `projectzomboid.jar`):** `IsoWaveSignal.renderlast` (shared by `IsoRadio` / `IsoTelevision`, neither overrides it) places the text at `IsoUtils.XToScreen/YToScreen(getX(), getY(), getZ())` minus `IsoCamera.getOffX/Y` minus `IsoObject.offsetX / offsetY`, then +64 / +100, / zoom. `getX/Y/Z` are the square's integers. It never reads `renderYOffset`, the sprite's `Surface` or `IsTableTop`, and `ChatElement` has no offset of its own. `IsoObject.render` draws the ART at `offsetY + renderYOffset * 2` (default `offsetY` 192, set in `IsoObject.<init>`). Our radio / TV art is baked at the table plane (Surface 34 / 15) and `KBWCommunity_TableTop.lua` lowers it on the floor with `renderYOffset = -Surface` (68 / 30 px). So the art moved down and the text did not. Vanilla ignores `renderYOffset` in the text too (nothing in vanilla Lua sets `offsetY` either).
- **Not the cause / why not "art at floor level":** baking the art at floor level changes nothing for the text, which is anchored by `offsetY` alone whatever the art does. The only Lua-reachable lever is `offsetY` (`setOffsetY`, public), and it also moves the art, so it has to be traded against `renderYOffset`.
- **Fix:** in `fixHeight` of `KBWCommunity_TableTop.lua`, for the 22 radio / TV sprites in a new `TEXT_LIFT` list, when the object stands on the floor (nothing under it, want = -Surface < 0): `offsetY = 192 + 2 * want`, `renderYOffset = 0`. Art total `offsetY + 2 * renderYOffset` is identical (same pixels), the text drops by the same 68 px (Surface 34) / 30 px (TV, Surface 15). On a table / counter nothing changes (renderYOffset = table - Surface, offsetY 192), so table placement and table text are exactly as before. Applied client and single player only: the dedicated server keeps `-Surface` (what it saves and sends). Applied from `fixHeight` (placed, built), plus a `LoadGridsquare` handler and an `OnObjectAdded` handler of its own for those sprites (`offsetY` is not saved and the saved `renderYOffset` is now 0 on the floor; a client also never runs the server's finalize hook). Idempotent: every call recomputes from the table underneath.
- **Trade-off (depth):** `renderYOffset` also shifts the depth (`IsoSprite.render` adds `renderYOffset / 96` to z). A floor radio / TV now has `renderYOffset` 0 instead of -34 / -15, so its depth is the baked table-height depth: ~45 steps (Surface 34, ~0.18 tile) / ~20 steps (TV) nearer than before. Something standing within that distance in front of it could be drawn behind it. Not simulated beyond the arithmetic; check in game.
- **Pieces affected (22 sprites):** Orange Retro Radio, Boombox, Black / Brown Alarm Clock Radio, 4 Field Radios (both facings), Ham Radio Transceiver, Grey CRT Television, Retro Portable TV. Wall-mounted TVs (Future Room, monitors) are not table-top and are not touched. Record Player / lamps have no broadcast text.
- **Files:** `kbw_tilepatch.py` (`_TABLETOP_LUA` template, new `text_lift_sprites()`, `write_tabletop_lua`; the TikiTown copy gets an empty list), `_n118_port.py` (ports the same code into the WE work copy), `_n118_test.py` (mock test). **WE-owned `KBWCommunity_TableTop.lua` changed in the work copy `work/World Essentials (base, our files only)/...`: flag to the WE dev** (new `TEXT_LIFT` / `BASE_OFFSET_Y`, changed tail of `fixHeight`, the new handlers block). Ran `dylan_more_sheets.py`, `build_community_mod.py`; the generated Community copy has the same code. `build_merged_test_mod.py` / `we_sync.py` not run (the bundle gets it through `write_tabletop_lua`).
- **Test status:** `_n118_test.py` (lupa, `next` removed): floor client 0 / 124, 30-high table -4 / 192, server -34 / 192, other table-top pieces untouched. `_dylan_electronics_test.py`, `_audit99.py`, `_wallobject_solid_audit.py`, `_verify95.py` and `_lua_check.py` pass. NOT tested in game. Needs a full game restart; pieces already standing get it on load, no rebuild needed. Check: each radio / TV on the floor (text just above it) and on a table (text as before), re-load a save, a second client in MP (text only lowers once its chunk loads). Unverified: that `getOffsetY` / `setOffsetY` are exposed to Lua in B42 (the code skips quietly if not), and the depth effect above.

### 119. More counter top textures (Raven Creek, KBWRavenCreekTops) (2026-12)
- **Input (`zomboid/new_countertops`, contact sheet `zomboid/simonmd/countertops/_new_textures_contact.png`):** `461223163.jpg` red 750x750 (same format as the green one, seam step 11.4 vs 7.0, so `seamless_texture()` blended it); 5 PBR "unity" sets (2048 albedo used; ao / height / normal / metallic ignored; the `_preview.jpg` spheres ignored); `MARBLE SET-3-FREE-1` = 10 slabs, each a 1024 sphere render (ignored) + a folder of 2.6-5.2 k px `-diffuse.jpg` photos (used; ao / displacement / normal / specular ignored). Slab photos are not seamless (seam 3-27x the pixel step) and not square: a centred square (short side) is cropped, resized to 1024, then offset-blended.
- **Used (12 new, level 6-17):** red, almond_granite, cloudy_quartz, gray_granite, stringy_marble, white_marble (unity, already seamless), bardiglio, azul, basalt, fantastico, babylon, bamboo (slab crops, blended). **Skipped:** Alaska White, Bianco Fumo Mercury, Bianco Lasa Vena Nera, Bianco Lasa Venato Gold (usable, but near duplicates of White Marble / Bardiglio / Basalt / Babylon; the tileset is full at 13 textures). Adding them later needs a second tops tileset.
- **Sources:** 1024 px copies in `zomboid/simonmd/countertops/source/` (the slab ones are the crops). `simonmd_custom_tops.py` now has `TEXTURES = [(slug, name, file)]`; `make_tiles(ti)`, `texture_array(ti)`, `seamless_info(ti)`; `python simonmd_custom_tops.py new` writes `_new_tops_preview.png`.
- **Tiles:** texture `ti` (0 = green) = indexes `96 + ti*32 + set*8 + shape` (sets A / B / C3 / C4 as note 115). Red 128-159 ... bamboo 480-511. KBWRavenCreekTops is now **512 / 512 tiles (full)**; 96-127 unchanged, append-only.
- **Buildables** (`worldessentials.simonmd.countertop_<slug>`, group "Marble Counter Tops", same cost / callbacks): Red Marble (6), Almond Speckled Granite (7), Panda White Marble (8), Gray Granite (9), Beige Veined Marble (10), Cloud White Marble (11), Bardiglio Dark Marble (12), Azul Valverde Limestone (13), Brushed Basalt (14), Bianco Fantastico Marble (15), Babylon White Marble (16), Bamboo Quartzite (17), all "... Counter Top".
- **Lua:** only `ccount` 1 -> 13 in the generated `KBWRavenCreek_CounterTops.lua` (the mapping already generalised). Checked with lupa (127 -> colour 5, 128 -> 6, 511 -> 17, 512 -> nil), `_lua_check.py` clean.
- **Test status:** `simonmd_countertops.py` and `build_simonmd_mod.py` ran clean (253 buildables, depth map 1024x16384 = 512 tiles). NOT tested in game, needs a full game restart. Scale is 1 repeat per tile for all.

### 120. S/E-facing storefront windows: see-through fade when broken / repaired (TikiTown) (2026-12)
- **Report (single player, test bundle, blue full storefront window):** after note 116 one orientation fades correctly (intact and repaired); the other (south / east run) does not fade, and that includes broken ones, not only repaired ones.
- **Engine facts (javap, `projectzomboid.jar`):** `IsoWorld.LoadTileDefinitions` sets `IsoSprite.cutW` / `cutN` only for the keys `cutW` / `cutN`, `WindowW` / `WindowN` (upper case), `WallW` / `WallN` (+ Trans), `DoorWall*`, `WallNW*`, `WallSE`, `UnbreakableWindow*`. The lower-case `windowW` / `windowN` set no cut flag. `FBORenderCell.calculateObjectTargetAlpha` sends a sprite to the fading `_DoorOrWall` branch (0.4 near the player) only when `cutW` xor `cutN` (or a door type) is set; otherwise `IsoWindow` falls to `calculateWindowTargetAlpha`, a different rule meant for a window inside a separate wall. The cutaway wall lists are built from the squares' `cutW` / `cutN` flags, which come from the CURRENT sprites of the objects (`RecalcProperties`), so when a window's sprite changes to a tile with no flag, the square drops out of the cutaway.
- **Cause (tile data, Drazion's `tikitown_tiles.tiles`):** in the glass-wall sheets the pane is the wall, but only the INTACT pane tiles carry a cut flag. Every SMASHED (`SmashedTileOffset`) and GLASS-REMOVED (`GlassRemovedOffset`) tile (e.g. `walls_commercial_tterika_07_44 / 45 / 36 / 37`) has only `GrimeType` / `MaterialType`, in both orientations. In `walls_commercial_tterika_*` 7 of the 10 N panes (among them styles 24, 72, 88, 96, 112 at +1) also have only `windowN`, no cut flag, so those never fade even intact (W panes all have `WindowW`). The blue "full" style (40 / 41) has both flags when intact. Same gap in `tikitown_walls_commercial_01..05` and `tikitown_walls_exterior_01` (smashed / removed tiles only). A repaired window gets its intact sprite back, so with note 116's refresh it is right again for the style-40 panes; the N-panes without a flag and every broken state are what the data fixes. I could NOT explain from the data why the other orientation's broken windows seemed fine for the user (same missing flags); the W / N difference may come from `calculateWindowTargetAlpha` and the neighbour squares. Unverified.
- **Fix (data, `kbw_tilepatch.py`, new separate TikiTown section `tt_window_cut_plan` / `_tt_window_cut_groups`, appended to the TikiTown patch groups, Dylan parts untouched):** the patch adds the key `cutW` or `cutN` (the pane's own side, no value) to the smashed and glass-removed tiles of every pane in sheets whose panes already carry the flag, and to intact N panes that lacked it. A tile with any cut flag is left alone; no conflicts found. Only sheets with the pane as wall are touched: `walls_commercial_tterika_01..05,07,08` (36 tiles each), `tikitown_walls_commercial_01..05` (22 each), `tikitown_walls_exterior_01` (6). Not touched: `tikitown_windows_*`, `newburbs_windows`, `fixtures_windows_tterika_01`, `entertainment`, `hospital`, `train_station` (true windows in a separate wall). `cutW` / `cutN` alone change nothing else (no collision / pathing / tile type), and no art changed. It applies to map-placed copies of those tiles too (same sheets).
- **Files:** `pz_craft_loops/kbw_tilepatch.py` (TikiTown section only). The patch goes into the existing `kbwtikitown_tterika.patch` (tiledef id 8180, already in WE's TikiTown `mod.info`) and the test bundle's shared patch. Rebuilt with `build_tikitown_mod.py` (8642 buildables); `we_sync.py` and `build_merged_test_mod.py` NOT run (master).
- **WE-owned flags:** none (`mod.info` already has the 8180 line). For WE: `media/kbwtikitown_tterika.patch.tiles` grows by 16 sheets (115,931 bytes).
- **Existing broken windows in a save:** they are tile properties, read at game start, so after a full game restart every broken / glass-removed / repaired window fades with no rebuild or repair.
- **Test status:** `_note112_test.py` and `_lua_check.py` pass; built patch re-parsed and checked (e.g. `walls_commercial_tterika_07` 25 / 29 / 33 / 37 / 45 `cutN`, 28 / 32 / 36 / 44 `cutW`). NOT tested in game. Check: full restart, the blue full storefront window in both orientations: intact, smashed, glass removed, restored, and a second client. Also a style-24 N pane (previously never faded). If a broken one still stays solid, send a screenshot and which side.

### 121. Street lights: bulbs and sledgehammer, from the in-game console (TikiTown) (2026-12)

- **Evidence (`console.txt`, test bundle, single player, after note 112):** `[KBWStreetLightBulbs] no head / pole pair found for KBWTikiTownLights_22` (Traffic Light 2, W head) and `_19` (Double Street Light, N head), each followed by `IsoObjectUtils.dumpContentsInSquare` / `safelyRemoveTileObjectFromSquare > Failed to find all parts of a multi-tile object!`. `[KBWCommunity] MultiPart: sledgehammer ...` was installed, so the hook was there. User: bulb cannot be removed, sledgehammer only destroys the bottom row.
- **Index map (`tikitown_lighting.py`, `POLE_HEADS`, `POLE_BASE` 48):** heads are copies 8-15, 18-23 (z+1); each head has its OWN pole copy 48-61 (z). Street W/N/E/S 8-11 -> 48-51; Double Street W/N 18/19 -> 52/53; Traffic 1 W/N/E/S 12-15 -> 54-57; Traffic 2 W/N/E/S 22/23/20/21 -> 58/59/60/61. Both console sprites are HEADS (z+1), so the user clicked the upper part; 19 pairs with 53, 22 with 58.
- **One root cause for both: the built definitions were stale.** `zomboid/tikitown/52_tikitown_lighting.json` is a generated file that the builders only COPY. It was last written 2026-11-14 (first pass: shared poles 16 / 17 + `nativeObject.poleSprite`), while `tikitown_lighting.py` was changed later to per-head poles 48+ (grid props already in the tile copies, so the tiles were fine). `build_tikitown_mod.py` / `build_merged_test_mod.py` never ran the generator. The bundle (`90_merged_test_all.json`) therefore built pole = `KBWTikiTownLights_16` / `_17` (plain IsoObject, because the test pole guard returns nil for `poleSprite`) under heads 19 / 22 that carry `SpriteGridPos 0,0` / `SpriteGridLevel 1`. Checked: the built `.tiles` has grid props on 19 / 53 / 22 / 58 and none on 16.
- **Bulbs (`BULB_LUA`, `M.pair`):** looks for an `IsoLightSwitch` with sprite 48-61 at z-1. The built pole was sprite 16, not a switch, so no pair. Not a table or z bug.
- **Sledgehammer (bytecode, `projectzomboid.jar`):** `IsoObjectUtils.isObjectMultiSquare` is true for any sprite with an `IsoSpriteGrid`. `getSpriteGridMultiTileObjects` walks the grid including levels (`z + gridZ - posZ`) and needs the object on each square with EXACTLY the grid's sprite (`verifyObject` is `==`). For head 22 it wants sprite 58 at z-1, found 16, so `getAllMultiTileObjects` fails, `safelyRemoveTileObjectFromSquare` warns and returns without removing. The pole (no grid) is removed as a plain object, and our `MultiPart` removes the "other" members. Net: the clicked head stays or the pole goes alone. The grid is z-aware, so the sprite-grid props are right and are kept (dropping them would also lose the vanilla toggle of head + pole and vanilla pick-up).
- **Fix 1 (root cause):** `tikitown_lighting.regenerate()` (main now calls it); `build_tikitown_mod.py` and `build_merged_test_mod.py` call it at the start, so file 52 can no longer go stale. Regenerated: only the 4 two-storey pieces changed (pole 53 / 58 etc., no `poleSprite`).
- **Fix 2 (robustness, `container_caps.py` `_MULTIPART_LUA`, `installDestroy`):** after vanilla's `complete`, the loop now also retries the CLICKED tile (single player / server only) and, when the engine still refuses a tile (incomplete grid, `getObjectIndex() ~= -1` after `transmitRemoveItemFromSquare`), removes it with `RemoveTileObject`. This makes lights already in a save (old pole 16) destroyable. Not verified: that a client sees the removal in multiplayer on that fallback path (new lights never reach it).
- **Fix 3 (diagnostics, `BULB_LUA`):** the "no head / pole pair found" line now lists what stands on the squares above and below (`M.describeNeighbours`), so a future failure shows the real sprites.
- **WE-owned:** nothing changed. `WorldEssentialsBuildworksMultiPart.lua` builds its group from the definition's cells and needs the exact sprite names; with the regenerated definition and the complete grid, vanilla removes both halves from the first member. With a legacy-built light (pole 16) its `members()` returns false (no destroy at all), so for WE old lights must be rebuilt. WE's submod copy (`work/World Essentials - TikiTown Buildworks`) got the regenerated `52_tikitown_lighting.json` and the bulb Lua via `we_sync.py`; its `.tiles` already had the grid props.
- **Lights already in the save:** do NOT fix themselves (sprites are saved with the object). Rebuild them. In the bundle the old ones can now at least be sledgehammered whole (fix 2); their bulbs stay unfixable (the old pole is no switch).
- **Files:** `pz_craft_loops/tikitown_lighting.py`, `container_caps.py`, `build_tikitown_mod.py`, `build_merged_test_mod.py`, `_note121_test.py` (new), generated `52_tikitown_lighting.json`, `KBWTikiTown_StreetLightBulbs.lua`, `KBWCommunity_MultiPart.lua`.
- **Test status:** tested against mocks only. `_note121_test.py` (all 14 real head / pole indexes incl. 19 -> 53 and 22 -> 58; grid groups unique; emulation of the vanilla grid check passes for current builds and fails for pole 16; bulb Remove from head and pole clicks; sledgehammer on complete, legacy and client cases), `_note112_test.py`, `_street_light_bulbs_test.py`, `_lua_check.py` pass. Built in order: `build_tikitown_mod.py`, `build_merged_test_mod.py`, `we_sync.py`, `_we_collision_check.py` (all exit 0). NOT tested in game. Needs a full restart AND newly built lights (street, double street, traffic 1 and 2). Check: Remove / Add Light Bulb on the pole and on the head, then sledgehammer from the ground. If bulbs still fail, send the `[KBWStreetLightBulbs]` line (it now lists the sprites below). Pick-up of a light was not examined (no console evidence).

### 122. Counter tops: seam between neighbouring tops; green and red removed (Raven Creek, KBWRavenCreekTops) (2026-12)

- **Defect (user, screenshot, light grey top on an L of counters):** a thin light dotted line across the top where two neighbouring squares meet.
- **Cause (measured, `_seam_fix.py`):** the join edges are the ends of the straight shapes (shape 0 / 2: v = 0 and 1; shape 1 / 3: u = 0 and 1) and the corner edges that reach u / v = 0 or 1 (e.g. shape 6: v = 1 and u = 1). Our top copied the marble's 1 px rim shading onto them: 92-206 px per tile changed by 0.78x-1.12x (mix of lighter and darker, so a bright dotted line on a pale texture). The marble's own alpha at those edges is partial too (45-108 px per edge with alpha < 255, mean about 215): two edge pixels from neighbours stack to about 0.9-1, with the lip of the previous square under them.
- **Original Simon MD marble:** same edge alpha and rim, but only about 2 % rim luminance difference (216 / 210 vs 215 interior) and busy veins, so it shows at most a faint light diagonal in a zoom. Not changed.
- **Fix (`simonmd_custom_tops.py`, `make_tile`):** an edge counts as a join edge when the top reaches within `JOIN_EXTENT` of u / v = 0 or 1. Pixels within `JOIN_TOL` (0.06) of it get no rim shading and alpha 255 (top face stays on its own pixels, the existing 1 px overshoot of the diamond, -0.01..1.05, overlaps the neighbour, so no gap: measured 0 pixels with composite alpha < 1 along the seam). Rim stays on the outer front / back edges and the lip. Texture is unchanged and periodic (1 repeat per tile), so it is continuous across the boundary. `JOIN_FIX = False` gives the old look (used by `_seam_fix.py`). Interior partial-alpha pixels of an L: 626 -> 388 (the rest are outer edges / lip).
- **Composite:** `zomboid/simonmd/countertops/_seam_fix.png` (L of corner + straights over vanilla counters; marble original / before / after, Panda White and Cloud White, plus 8x zoom of the seam).
- **Green and red removed:** `countertop_green` and `countertop_red` have no buildable any more (`RETIRED` in `simonmd_custom_tops.py`, skipped in `simonmd_countertops.build()`). Their tile blocks 96-159 are still generated as before (not blanked), so no index moves and tops already placed still draw; the Lua `topIndex` mapping and `CCOUNT = 13` are unchanged. Group levels are 1-15 consecutive (4 original + 11).
- **Files:** `simonmd_custom_tops.py`, `simonmd_countertops.py`, `build_merged_test_mod.py` (only `SIMON_INPROGRESS_PREFIXES`: green, red removed), new `_seam_fix.py`.
- **Test status:** `simonmd_countertops.py`, `build_simonmd_mod.py`, `build_merged_test_mod.py`, `we_sync.py` ran clean in that order; `_lua_check.py` passes. Test bundle: 10037 buildables, no duplicate ids, green / red gone, the 11 other custom tops `Simon MD - In Progress`, the 4 originals `Completed`. NOT tested in game. Needs a full restart; placed tops pick up the new art then (sprite names unchanged). Check: an L of counters with a light top (Panda White, Cloud White): no line where squares meet, on all facings and corners.
- **Green and red RESTORED (user, same day: the removal request was a leftover line).** `RETIRED` is empty again; both are buildable (4 originals, then green, red and the 11 others: 17 tops) and In Progress in the test bundle (`SIMON_INPROGRESS_PREFIXES` lists green and red again). They get the seam fix too. Test bundle: 10039 buildables, no duplicates.

### 124. Radio / TV floating text on the floor, second attempt (note 118 did not work in game) (Community) (2026-12)

- **User (test bundle, single player, full restart):** a Grey Field Radio on the floor next to a CRT TV and a generator: the "<bzzt>" text still floats at table height (near the generator top). And the floor radio now clips against the TV (the depth side effect note 118 predicted).
- **Console (`console.txt`, 2026-12-06 01:12):** note 118's code ran. 27 `[KBWCommunityTableTop] load:` lines, e.g. `KBWCommunityIceShellB_18 offset -34.0 -> 0.0` (Grey Field Radio), `IceShellB_72`, `IceShell_402..405`, `IceShell_430 / 431` (Ham Radio), `TVScreens_32..35 offset -15.0 -> 0.0`. No Lua error and no `[KBWCommunityLoadGrid]` error line. The dispatcher runs `fixHeight` a second time on the same object and evaluates `obj:getOffsetY()` there, so the call works and does not throw. `setOffsetY` is not logged, so the value it left is not in the log. No build happened in that session (no `placed` / `built` lines).
- **Engine (javap, `projectzomboid.jar`):** `IsoObject.getOffsetY` / `setOffsetY` are public, with no annotation, like `setRenderYOffset`. `zombie.UsedFromLua` exists, but no Kahlua exposer class reads it. `offsetY` is written only in `IsoObject.<init>` (192), `IsoObject.reset()` (only from the pool `getNew`) and `setOffsetY`. No other class writes it, and it is not saved. `IsoWaveSignal.renderlast` (radio and TV; `ChatElement` has no offset of its own) puts the text at `YToScreen(getX, getY, getZ) - camOffY - offsetY + 100`, then / zoom. It reads no `renderYOffset`, no `sx / sy` and no sprite data. It is the only world caller of `ChatElement.renderBatched` and is called each frame from `FBORenderCell.renderInternal` (static updater list). The art is drawn at `offsetY + 2 * renderYOffset` (`IsoObject.render`; `IsoSprite.prepareToRenderSprite` caches `sy` from that). The depth follows `renderYOffset` only (note 117).
- **Why 118 failed:** the depth part is certain. `renderYOffset` 0 on the floor gives the table-height depth, about 45 steps (radios) / 20 (TVs) nearer, so the radio clips against the TV. The text part is NOT explained. By the bytecode, `offsetY` 124 should drop the text by 68 px: from about 77 px above the field radio's art top to about 9 px above it (depth-map bbox of `IceShellB_18`, rows 109-172, lowered 68). The user saw no move. That fits `offsetY` still being 192 at render time, and then the art would also have stood 68 px up, at table height. I found no engine path that could reset it. Unverified either way; it needs an in-game read-out of `getOffsetY()`.
- **Why there is no single-sprite fix (derived):** with one sprite, `offsetY` moves the art and the text, `renderYOffset` moves the art and the depth, and the baked art position moves the art and its depth cells. Lowering the text only on the floor, keeping the art and depth correct on the floor and on tables, and leaving the table text where it is gives contradictory equations. Option (b) (art baked at floor level, raised by a positive `renderYOffset` on tables) is exactly what vanilla does. It keeps the text at the same anchor (sy - 92) on the floor and on a table, because nothing changes `offsetY`, so vanilla radios on the floor float their text the same way. Option (a): no Lua hook exists (no text offset setter, `renderlast` is Java). What would work: a floor-only twin sprite per device (art and depth shifted 2 x Surface up in the tile, sprite swapped on the floor and back on a table, plus shifted TV screen overlays, moveable / pick-up handling), with `offsetY` lowered on the client. That is 22 new copies plus the TV overlays, and it rests on the `offsetY` lever that showed no effect in game. Not done.
- **Fix (chosen: match vanilla):** note 118 is reverted. `fixHeight` again sets only `renderYOffset = table - Surface` (floor -34 / -15) on client and server and never touches `offsetY`. Removed: `TEXT_LIFT`, `BASE_OFFSET_Y`, the client-only `LoadGridsquare` / `OnObjectAdded` handlers. Floor and table art and depth are exactly as before note 118. The text sits at the vanilla anchor (table height on the floor), like vanilla radios. Radios / TVs saved during a note 118 session (`renderYOffset` 0) are put back to -Surface on load by the existing load fix.
- **Files:** `pz_craft_loops/kbw_tilepatch.py` (`_TABLETOP_LUA`, `write_tabletop_lua`; `text_lift_sprites()` kept as a reference list only), new `_n124_port.py` (reverts the WE work copy), new `_n124_test.py`, `_n118_test.py` (now runs `_n124_test.py`), `_n118_port.py` (retired, exits). Regenerated with `dylan_more_sheets.py` and `build_community_mod.py`. The TikiTown / Raven Creek TableTop copies (empty lift list, so no behaviour change) pick up the template at their next build. `build_merged_test_mod.py` / `we_sync.py` not run (master).
- **WE-owned, flag to the WE dev:** `work/World Essentials (base, our files only)/42/media/lua/shared/KBWCommunity_TableTop.lua`: note 118's changes are taken back out. `fixHeight` is again WE's upstream body, and the only remaining difference from `upstream/` is our `SPRITES` list (plus blank lines). If WE already took note 118, it should drop it.
- **Test status:** `_n124_test.py` (lupa, `next` removed; generated copy and WE work copy): floor client and server -34 / -15 with `offsetY` 192 untouched, objects saved at 0 restored, 30-high table -4, other table-top pieces unchanged. `_dylan_electronics_test.py`, `_audit99.py`, `_wallobject_solid_audit.py`, `_verify95.py` and `_lua_check.py` pass. NOT tested in game. Needs a full game restart; no rebuild (pieces fix themselves on load). Check: no clipping between a floor radio and the TV next to it, and the radio is drawn on the floor. The text stays at table height, like vanilla.

### 125. Neon light colours to the lantern rule, Blue Lantern lit pixels (Community / TikiTown / Raven Creek) (2026-12)

- **Rule (note 117):** brightest channel 255, weak channels pushed down (0 is fine). Only the emitted `lightR/G/B` changed, no neon art. Where a neon colour has a lantern colour, both use the same value, so `store_data.LANTERN_LIGHT` now also holds red, green, blue, cyan (it held 5 colours in note 117).
- **Simon MD strips** (`simonmd_doors_furniture.NEON_COLORS`, `NEON_CYAN`, `NEON_PINK`; copy tiles built from them): red 255/20/20 -> 255/0/0; orange 255/128/20 -> 255/90/0; yellow 255/255/20 -> 255/230/0; green 20/255/20 -> 0/255/0; blue 20/20/255 -> 0/0/255; purple 128/20/255 -> 110/0/255; magenta 255/20/255 -> 255/0/255; cyan 20/220/255 -> 0/220/255; pink 255/60/200 -> 255/105/180; white 255/255/255 unchanged (nothing to push down; the White Lantern is warm 255/245/215, so these two still differ).
- **Dylan Neon Beer Mug Sign** (`store_data.NEON_RGB`): 255/112/112 -> 255/0/0 (art mean 180/79/79, hue 0).
- **Lanterns (changed so they match the strips, light only):** Red 255/70/60 -> 255/0/0, Green 20/255/20 -> 0/255/0, Blue 20/20/255 -> 0/0/255, Cyan 20/220/255 -> 0/220/255. Red is the one to check: the old value was the confirmed art colour; revert `"red"` in `LANTERN_LIGHT` if it looks too pure.
- **NOT changed:** the OPEN neon sign (`lighting_outdoor_tterika_01` 6 / 7) keeps the PACK light 255/200/200 (near white; lit art 241/113/144). We only add `HasLightOnSprite` to it, and setting the light would also change map-placed signs. Say if you want it patched (kbw_tilepatch group, remove + add lightR/G/B).
- **Blue Lantern lit pixels.** Cause: the note 110 fringe pass (`recolour_lantern`) recolours the anti-aliased grey / frame blends beside the panels, but only pixels with mean > 60 AND panel share c >= 0.25. The panel's border column next to the centre post (x 53 left, x 67 right, rows 205-217) is a blend of mean 56-66 and c 0.16-0.28: its upper rows were converted, the lower rows and the c < 0.25 ones stayed light grey-brown (76-93) beside the saturated blue, a strip that looks like a gap. The pale strip is most visible on blue because its panel is dark. Fix (`store_assets.py`, `fringe_ok`, new `fringe_blend`, `LANTERN_FRINGE_MIN_C` 0.10, `LANTERN_FRINGE_MIN_G` 75): a pixel also counts when it is clearly a blend of a bright grey, and the minimum c is 0.10. Post shading (implied grey ~ 25-40) is left alone. **41 pixels changed, the same 41 on every coloured lantern** (unlit and lit; they share the white tile's shape), where they were equally grey; White / Red lanterns are separate code (`lit_lantern`), untouched. Render before / after (lit and unlit, grey / dark, 10x): `zomboid/communitytilepack/store/_lantern_blue_on_fix.png` (columns: lit before, lit after, unlit before, unlit after).

### 126. TikiTown bar cladding low panel: joins and stray piece (tikitown_furniture_02 40 / 41) (2026-12)
- **Report:** low panel, "N/S" orientation: pieces don't connect. "E/W": they connect but a floating piece sits one tile over (upper left).
- **Art (measured, connected components + the pack's `DEPTH_tikitown_furniture_02.png`):** 41 = panel on the N edge (runs east-west), 40 = panel on the E edge (runs north-south). Neither is a 2-tile piece; the face assignment (N 41, E 40) is right.
  - **41:** a second component of 14 px at cols 0-1, rows 161-167, far left of the panel (x 50-124), with no depth. That is the floating piece. Otherwise it joins seamlessly (composite of 3 squares).
  - **40:** the rail's right end is bevelled down ~6 px (cols 123-127) and its left end has an end-face block, so a run steps at every seam. Worse, the pack's depth cell for 40 is shifted 2-3 px against the art: cols 124-127 and one edge pixel per column have no depth (357 of 4415 art px), so the right 4 columns are not drawn and the panels gap. 48 / 49 / 42 / 43 not touched (no defect looked for beyond the user's confirmation).
- **Files:** `tikitown_bar_cladding.py` (new), `tikitown_wall_overlays.py`, `tikitown_bar_counters.py` -> `zomboid/tikitown/56_tikitown_bar_counters.json`. Before / after composites: `zomboid/tikitown/_cladding_low_panel_fix.png` (41 before / after, 40 before / after). After the fix the 40 rail is nearly flat across seams, with a ~1-2 px wobble.
- **Test status:** `write_overlay_assets` run into temp dirs (clean: 17 tilesets, all <= 512; temp removed), generator regenerated. NOT built, NOT tested in game. Needs a full restart and REBUILT low panels (old ones use the pack sprites). Master: run `build_tikitown_mod.py`, `build_merged_test_mod.py`, `we_sync.py`. mod.info needs nothing new (same pack / tiledef).

### 127. Pink light softer-saturated; confirmed in game: bar counters, all counter tops, stacked stairs, glass depth; radio text won't fix (2026-12-06)
- **Pink Lantern light (user: "too white"):** `store_data.LANTERN_LIGHT["pink"]` 255/105/180 -> 255/40/140 (saturation 0.59 -> 0.84, hue 332 vs Magenta 300, so it stays a softer rose pink, not magenta). The Simon MD pink neon strips follow it (`simonmd_doors_furniture.NEON_PINK`), as note 125 made strips match lanterns. Lit art unchanged. Built: `KBWCommunityStore_185` and 14 `KBWRavenCreek` strip tiles read 255/40/140.
- **Confirmed in game (user, 2026-12-06):** the TikiTown bar counters (corner + straight, + Reinforced; NOT the low cladding panel, note 126), all 17 counter tops (4 Simon MD marbles + the 13 custom ones; `SIMON_INPROGRESS_PREFIXES` emptied), stacked stairs (note 89), the glass wall / window depth fix (note 78).
- **Won't fix (user):** the radio / TV broadcast text floating at table height when the device is on the floor (note 124: no single-sprite way; vanilla radios do the same).
- **Test status:** Pink light built and checked, NOT tested in game (full restart). Test bundle 10041 buildables, no duplicates.

### 128. Emblem signs removed; record player plain decoration; confirmed: Dylan appliances, low cladding, street lights, every lantern (2026-12-06)
- **Record player: Lifestyle: Hobbies hook removed (user).** `record_player` is no longer in `dylan_more_data.FUNC`: plain table-top decoration with the electronics decoration cost (was Lifestyle's gramophone recipe) and no `lifestyle-hobbies-optional` tag. `write_optional_lua` writes nothing (`OPTIONAL_ENABLED = False`) and deletes a stale copy; the stale `KBWCommunity_DylanOptional.lua` in WE `work/` (never shipped, not in upstream) was deleted. `_dylan_electronics_test.py` updated (checks the hook is not shipped; the disabled hook's logic is still tested from `render_optional_lua()`).
- **Confirmed in game (user, 2026-12-06):** every Dylan appliance (Gray CRT TV, Retro Portable TV, Orange Retro Radio, both Alarm Clock Radios, the four Field Radios, Ham Radio Transceiver), the bar Low Cladding panel (note 126), the street / traffic lights (bulbs + sledgehammer, note 121), every lantern (Blue too). The record player is marked Completed as plain decoration. Every Dylan piece in the test bundle is Completed except the Small Plant Crate.

### 129. Record player Lifestyle: Hobbies hook restored; confirmed: Small Plant Crate, bar cladding, in-wall bookshelf, Take Pinned, neons (2026-12-06)
- **Record player hook back on (user: Lifestyle: Hobbies is added for the yoga test, so the jukebox hook can be tested too).** Reverses note 128's record-player part: `dylan_more_data.OPTIONAL_ENABLED = True` brings back `FUNC["record_player"] = "record"` (Lifestyle gramophone cost, tag `lifestyle-hobbies-optional`) and `KBWCommunity_DylanOptional.lua` (unchanged from note 91, in the Community submod, the test bundle and WE `work/`). Setting it False again turns the piece into plain decoration and stops shipping the Lua. `_dylan_electronics_test.py` follows the flag both ways; passes. `_lua_check.py` passes.
- **Confirmed in game (user, 2026-12-06):** Small Plant Crate, the bar cladding Low Corner and Post (so the whole Bar Counter Cladding card), the in-wall bookshelf walk-through (note 79), Take Pinned (note 82), radio / TV floor clipping (note 124), the neon light colours (note 125) and neons next to counters / upper cabinets (note 96). The record player is In Progress again (its hook is untested in game); it is the only Dylan piece not Completed.
- **Test status:** test bundle 10039 buildables, no duplicates. Hook built and checked, tested against mocks only.

### 130. Yoga Aids: the Community pack's own PitStop2 mats count too, and a log line per session (WE base, WE-OWNED file) (2026-12-06)
- **User test (test bundle + Lifestyle: Hobbies, single player):** yoga on our Pink Floor Mat, then away from it. `console.txt` had nothing from the hook (it logged only errors), so the log could not show a result. Sandbox: `AidObjects true`, `RequiresMat false`. No `[WorldEssentialsYogaAids]` error or "not found" line, so the wraps installed.
- **Bug found:** the test bundle builds the floor mats on the Community pack's own sprites (`PitStop2_12..35`), but `AID_SPRITES` only listed WE's isolated copies (`WECommunity_PitStop2_*`). So in the bundle the pink mat never counted, and the on-mat and off-mat sessions got the same XP. In WE itself the mats are built on `WECommunity_PitStop2_*` and were fine.
- **Fix (WE-OWNED, flag to the WE dev):** `work/World Essentials (base, our files only)/42/media/lua/client/WorldEssentialsYogaAids.lua`: `PitStop2_<n>` is added next to `WECommunity_PitStop2_<n>` for the 24 mat sprites (same mats; also map-placed pack tiles), and each yoga session prints one line: `[WorldEssentialsYogaAids] yoga session: aid <sprite> counts as a mat, +1 bonus` or `... no aid nearby`. The bundle copies this file from `work/`.
- **Test status:** `_we_yoga_aids_test.py` (real Lifestyle files under lupa, `next` removed) all pass; `_lua_check.py` passes. NOT tested in game: needs a full restart, then yoga on the mat and off it; the console lines show which applied.

### 131. Yoga Aids works on a Community mat in game; record player stays a static prop (2026-12-06)
- **Yoga (in game, test bundle + Lifestyle: Hobbies, after note 130):** `console.txt` `[WorldEssentialsYogaAids] yoga session: aid PitStop2_12 counts as a mat, +1 bonus`. The pink Community floor mat is found and the bath-mat bonus is applied (`AidObjects true`). The off-mat session and `RequiresMat` are not logged yet.
- **Record player (user):** with Lifestyle: Hobbies active our hook set `CustomName Jukebox` / `GroupName Gramophone` on both tiles (console: "properties set on 2 tiles"), but Lifestyle still offered no menu on it. Cause not found (Lifestyle's jukebox code was not read). The user chose a static prop: `dylan_more_data.OPTIONAL_ENABLED = False` (no `record` func, electronics decoration cost, no `lifestyle-hobbies-optional` tag, `KBWCommunity_DylanOptional.lua` not shipped; the stale copy in WE `work/` is deleted). Marked Completed as a prop. Every Dylan piece in the test bundle is now Completed (319).
- **Yoga, off the mat (in game, same day):** `[WorldEssentialsYogaAids] yoga session: no aid nearby`. With the on-mat session above, the hook is confirmed in single player. Four stacked mats still gave one +1: by design (`findAid` returns the first aid object, and the bonus is one fixed slot, `boostVars[3] = 1`), so aids never stack with each other; they do stack with a real bath mat (slot 1). `RequiresMat` not tried yet.
- **Not ours (FYI for the KBW dev):** Knox VE's "Door Mat Rug" (`kbw.vanillaexpanded.decorations.rugs.floors_rugs_01_57`, `KnoxBuildworks_Vanilla_Expanded/.../decorations/rugs.json`) has its two tiles in the wrong order for both facings (W rows `[56],[57]`, N row `[58, 59]`; the user sees the halves swapped). Vanilla gives these tiles no `SpriteGridPos`, so the order is only in Knox VE's definition. Not changed by us.
- **Test status:** test bundle 10039 buildables, no duplicates; `_dylan_electronics_test.py` passes.

## Hand-off 2026-11-24 (tag `handoff-2026-11-24-takepinned-mp`)

Compare: https://github.com/AvaliraL/pz-buildworks/compare/we-baseline-2026-11-24..handoff-2026-11-24-takepinned-mp

The baseline is your 2026-11-24 update (Steam manifest 3524223825142291260). Thanks for the merge: it took
everything from 11-23 plus the older items we listed (Raven Creek, vegetation, Make Ice, Bushmaster
distribution, pickup no-break, stage sync). Your own edits to our files (Make Ice water cost, Wall Screen
child-sprite and safehouse checks, throttled stage sync, Pickup reorder, manifests) are now our working copy
too, and our builds won't overwrite them. This hand-off is two small Lua fixes in your base folder.

**Raven Creek layout (question, nothing changed):** you shipped it inside Knox Buildworks Expansion
(`raven_02..09` + pack / tiles / Lua) rather than as its own submod, so it no longer needs `RavenCreek_B42`.
We've stopped exporting our separate submod. Tell us if that's the layout you want to keep, and we'll
build Raven Creek changes into the Expansion from now on.

### 76. Take Pinned only moves one or two items per click in multiplayer (base) (2026-11-24)
- **Symptom (player, on the server):** "Would only grab a couple items per click from zombie corpses."
- **Cause (`WorldEssentialsTakePinned.lua`):** your one-item-at-a-time loop ends the run when the queue is
  empty and the last item isn't in the destination. In MP the client's `ISInventoryTransferAction:perform()`
  doesn't move the item (`if not isClient() then self:transferItem(item)`): the server does, and its
  container sync arrives after the action has left the queue, sometimes as a new item object. So the
  check reads a successful transfer as a cancel. Single player moves the item before the queue empties,
  which is why it only shows on the server.
- **Fix:** the last item counts as moved when it's in the destination *or* gone from its source. While
  it's still in the source, the loop waits up to 3 s (`LAST_WAIT_MS`) for the sync, then treats it as
  cancelled and stops, as before. Everything else in your file is unchanged.
- **Test status:** tested against mocks only (`pz_craft_loops/_takepinned_mp_mock.py`, lupa, `next` removed,
  8 pinned items). Your current file: single player 8 of 8, MP-timing 1 of 8. Fixed file: single player
  8 of 8, MP-timing 8 of 8, cancelled transfer stops after 3 s. **Not tested on a server yet.**

### 77. Reinforced pieces can break on pick-up again (base) (2026-11-24)
- **Cause (`WorldEssentialsBuildworksPickup.lua`, your 11-24 reorder):** inside the `instanceItem` wrapper
  you added `self._kbwNoBreak=priorNoBreak`. `priorNoBreak` is a local of `pickUpMoveableInternal`, so
  here it's a nil global, and the line clears the no-break flag. Vanilla calls `instanceItem` (line 1379)
  before `doBreakTest` (line 1388), so a reinforced piece with a storage record gets the vanilla break
  roll again (note 66).
- **Fix:** that one line removed. Your `priorNoBreak` save / restore in `pickUpMoveableInternal` is kept.
- **Test status:** built and checked only (syntax, Kahlua scan). Not tested in game.

## Hand-off 2026-11-23 (tag `handoff-2026-11-23b-no-neon`; replaces `handoff-2026-11-23-overlays-repack`)

Compare: https://github.com/AvaliraL/pz-buildworks/compare/we-baseline-2026-11-23-full..handoff-2026-11-23b-no-neon

Use the `-full` baseline. `we-baseline-2026-11-23` still carried our own earlier export of the Raven Creek
Buildworks submod, which you haven't shipped, so a compare against it hid the whole submod. `-full` is that
baseline minus the Raven Creek folder (a side commit; nothing pushed was rewritten).

Your updates of 2026-11-19 (manifest 7628044029899949491) and 2026-11-23 (manifest 2380534916916018674) each
changed one file we track, both your own: `WorldEssentialsReadIcons.lua` and `WorldEssentialsCommunityGrid.lua`.
We had no change in either, so our work copy carries your versions and the compare won't undo them.
Not in this hand-off: our experimental pieces (furnaces, bench tools).

**Still not in World Essentials from earlier hand-offs** (checked against your 2026-11-23 update; all of it is
in this compare again):
- **Raven Creek Buildworks**, the whole submod (2026-11-18 hand-off): Simon MD fencing, doors, furniture,
  barricades, countertops, decor (incl. the facehugger), floor wedges, planters. Your Expansion has only the 12
  fences (`35_simonmd_fencing.json`); the hand-off asks to move them into this submod (same ids).
- **Knox Expansion vegetation** (2026-11-18b): `10_vegetation.json` (yours is the 35-byte stub) and
  `WorldEssentialsKnoxVegetation.lua`.
- **Ice machine menu / Make Ice** (Community): `KBWCommunity_IceMachineMenu.lua`,
  `TimedActions/KBWCommunityMakeIceAction.lua`.
- **Bushmaster manual distribution** (base): `WorldEssentialsBushmasterManualDistribution_Server.lua`.
- **Pickup no-break** (base, note 66): our change to `WorldEssentialsBuildworksPickup.lua`.
- **Stage capacity sync in multiplayer** (Community): our change to `KBWCommunity_StageProperties.lua`.

### 69. WITHDRAWN (user, 2026-11-23): your own neon lights in one card per colour
- The first 2026-11-23 tag (`handoff-2026-11-23-overlays-repack`) still carried `99b_neon_colour_groups.json` and its
  manifest line. Please don't take them. The follow-up tag (`handoff-2026-11-23b-no-neon`) removes both, and your
  Expansion `manifest.json` is back to exactly yours. Our own neon (TikiTown, Raven Creek) keeps its colour cards.

### 71. Wall Screen TV can be placed with counters and upper cabinets (Community) (2026-11-19)
- **Symptom (user, on the server):** the Wall Screen TV couldn't be placed (moveable Place) on a wall square that
  had a counter or an upper cabinet. A placed TV also stopped both from being placed there. Building with
  Knox worked in every case.
- **Cause:** vanilla's Place check (`ISMoveableSpriteProps:canPlaceMoveableInternal`) only knows two heights on
  a wall. An `IsHigh` WallObject (the TV) can't share a square with another same-facing `IsHigh` WallObject
  (every upper cabinet on that wall). Floor pieces under an `IsHigh` object must be `IsLow`, and many pack
  counters aren't. Knox builds with its own rule (high wall objects pass over counters).
- **Fix (NEW `media/lua/shared/KBWCommunity_WallScreenPlacement.lua`, generated by `wallscreen_placement.py`):**
  `canPlaceMoveableInternal` is wrapped once. Vanilla's yes is always kept. A vanilla no is re-checked only
  when a Wall Screen is involved (IceShell 176 / 177 / 205 / 206):
  - **Placing the TV:** it needs vanilla's wall test, and the square must have no other Wall Screen and no
    same-facing mid-height wall object (a mirror, a wall cabinet).
  - **Placing anything else on a square with a TV:** vanilla's own rule is re-run with the TV left out.

  It's in shared, so the server's check agrees.
- **Test status:** tested against mocks (lupa, `next` removed, 11 cases: TV with low / plain counters and upper
  cabinets, no wall, two TVs, mirror, upper cabinet next to a real one). CONFIRMED in game (user, test bundle,
  2026-11-23).

### 70. FYI, your snow Lua errors on a server (2026-11-19, not ours)
- **Symptom (user's client on the server):** 7 Lua errors in an hour, all the same:
  `Object tried to call nil in forEachVehicleNear` from `WESeasonSpecSnowVehicleClient.lua`
  (`ISnow_VehicleSnow.lua:1094`, called from `poll`, line 1168).
- **Likely cause:** `forEachVehicleNear` walks `getCell():getVehicles():iterator()` with `it:hasNext()` /
  `it:next()`. Vanilla Lua never calls `:iterator()` on a Java list (0 uses in `media/lua`). It always loops
  `for i = 0, list:size() - 1 do local v = list:get(i)`. The same code is in Immersive Snow itself
  (3810071828), so it came along with the merge.
- **Suggested fix:** the indexed loop above, plus a nil check on `v`.
- Not touched by us (your file).

### 72. Community: Building Menu addon batch 2, Dirkies + TK (NEW files 74, 75) (2026-08-28)
- **Source:** the Dirkies and TK Building Menu addons' entries that weren't converted yet (`ADDON_SPRITE_MAP.csv`).
  Generated by `src/pz_craft_loops/community_addon_batch2.py`. Pack tiles only, no new tile copies, no Lua.
- **74_community_dirkies_architecture.json (27 + 2 reinforced):**
  - `walls_trim_ddd_02` foundation trim, plain and capped brick, 6 pieces each (edge, edge end, sloped edge,
    short sloped edge, outer corner, corner post), one card per style. Cost: the addon's concrete recipe as
    masonry (trowel + 1 use of concrete, Masonry 1).
  - 2 brick columns (14 / 15, 30 / 31). The pack tiles have no wall or Facing flags, so they're free-standing
    objects instead of the addon's against-wall overlay (the art already sits on the wall edge).
  - Floors: 5 painted diamond-plate metal floors (`misc_ddd_01`, your Industrial floor cost), 5 concrete floors
    (`shanty_ddd_01`: edge and corner edge in 4 facings, jointed W / N, 2 plain; trowel + 1 use of concrete),
    1 plank floor (your Wooden floor cost).
  - Containers through the same template as file 40, with reinforced siblings: Dark Hall Tree Bench
    (`edit_ddd_RUS_furniture_storage_03` 88-91, dresser) and Wooden Crate (`industry_ddd_01_9`).
- **75_community_tk_outdoor.json (7):** `seating_outdoor_tk_01` hammock, Old Alley couch, lawn lounger (2 tiles,
  laid out from the tiles' Facing + SpriteGridPos: the addon split them into two entries with mismatched
  facings), lawn chair, shell chair (KBW VE beach-chair / metal-chair material groups; the couch costs like the
  Dirkies couches). `walls_garage_tk_01` garage door 3 and 4 wide (the addon's garage door recipe, same layout
  as the Simon MD shipping-container doors).
- **New shared tooltip keys in Community:** `Tooltip_KBWCB_Floor` and `Tooltip_KBWCB_GarageDoor` (same text as
  TikiTown's).
- **Not converted, by decision:** the 2 Black Coffee lockers and the Dylan fridge (the Dylan garden stuff, 45 entries, is
  now built on our own copies, note 95). Their sprites aren't in your `WECommunity_Dylan` copies, and the raw `dylanstiles` names break with
  Fort Waterfront. We won't build them, and we aren't asking for more copies.
- **Test status:** CONFIRMED in game (user, test bundle, 2026-08-28: all Dirkies and TK pieces).

### 73. TikiTown wall overlays: Top (1/4) band + Newburbs overlays (file 39) (2026-08-28)
- **Why (user, on the server):** the White Plaster Wall Overlay (3/4) leaves the top of the wall bare. Its top
  edge is 0.20 of the wall height down. The plain bands that exist (tterika Paint Top Bands, crown molding) stop
  at 0.12, so a strip of the wall behind still shows.
- **Top (1/4), every TikiTown overlay sheet (63 x panel / corner / pillar = 189 buildables):** the sheet's full
  wall art (tiles 0-3) minus its own 3/4 overlay tile (72-75). The 3/4 piece and the top band meet exactly:
  0 gap / overlap pixels on all 252 tiles. They go into the existing cards ("White Plaster Wall Overlay"
  etc.) as "(Top 1/4)", so any colour's top can sit on any colour's 3/4 piece.
- **Newburbs (26 colours x 6 heights x panel / corner / pillar = 468 buildables):** the 10 clapboard sheets
  (`tt_newburbs_walls_*`) and the 16 interior paint colours (`tt_newburbs_interiors_01-04`, blocks 0 / 32 / 64
  / 96) as overlays at 3/4, 2/3, 1/2, 1/3, 1/4 plus the Top (1/4). Newburbs has no lower-wall tiles, so they are
  cut from the colour's full wall with the TikiTown lower-wall shapes (`tikitown_walls_plaster_01` 72-91). The
  full-wall outlines are identical (checked). New subcategories "Newburbs Exterior Wall Overlays" / "Newburbs
  Interior Wall Overlays", one card per colour and piece type. Cost: the colour's Newburbs wall recipe scaled by
  height, like the other overlays.
- **Tiles:** three NEW tilesets appended to `kbwtikitown_walloverlays.tiles` / `KBWTikiTownWallOverlays.pack`
  (no new mod.info lines): `KBWTikiTownWallTops` (256), `KBWTikiTownNewburbsOverlays1` / `2` (312 each). The 12
  existing tilesets keep their names and firstIds. Depth: the vanilla wall preset for each tile's attach flag
  (876 new assignments). Pack 16.2 -> 20.6 MB. New tile art needs a full game restart.
- **Generated by:** `tikitown_wall_overlays.generated_tiles` / `build_overlays`. File 39 has 726 -> 1602 buildables.
- **Test status:** built and checked: seams, ids, names, tileset order and depth. NOT tested in game.
- **Fix after the first in-game check (user, Newburbs Morning Blue, 2026-08-28): dashed line at every square
  seam, only on the 3/4 and Top (1/4) pieces.** The art is identical to the full wall (0 of 8,256 shared pixels
  differ between the 3/4 and 2/3 pieces; outline and depth cover the same pixels). The difference is the
  pack: `KBWTikiTownWallOverlays.pack` left a **1 px** gap between sprites, where vanilla `Tiles2x.pack` and
  Drazion's `tikitown_tiles.pack` leave **2 px** (measured). Zoomed out, the game samples the page at half size,
  where a 1 px gap is gone and a sprite's edge blends with its neighbour. On the page, the 3/4 and Top W tiles sit
  1 px from the lighter N-face tile. The 2/3 tile the user checked ends at the page edge, so it had no
  neighbour. Now 2 px, like vanilla. The whole pack is repacked: sprite names don't change, positions do.
  Built and checked (588 gaps, all 2 px). CONFIRMED in game (user, 2026-08-28: "texture issue is fixed").
- **Flat overlays and the sledgehammer (user's question, not a bug):** a panel is a sprite attached to the host
  wall, so the sledgehammer only finds the wall. Knox removes it with its own right-click "Remove <name>" on
  the wall (`IGUI_KBW_RemoveAttachedDetail`, Knox `Client.lua`). Corners and pillars are their own objects.

### 75. Community + Raven Creek: texture packs repacked with 2 px between sprites (2026-08-28)
- **Why:** the 1 px sprite gap behind the TikiTown overlay seam lines (note 73, confirmed fixed in game) came from
  the same packer we use for all our other packs (`kbw_tilepatch._write_pack`). Now 2 px, like vanilla
  `Tiles2x.pack`.
- **Repacked (pack files only, same sprite names, no tiledef or definition changes):** Community
  `KBWCommunityIceShell`, `KBWCommunityLCouch`, `KBWCommunityTVScreens`, `KBWCommunityViewscreens`,
  `KBWCommunityFears`, `KBWCommunityCases`; Raven Creek `KBWRavenCreek` (copies + `_on` lit art). Likely also the
  cause of the dotted seams on the Simon MD chalkboard (note 64 round 5).
- **Test status:** built and checked (every gap 2 px). Re-checked in game (user, 2026-08-28): Blackwood,
  Community, Dirkies, Dylan, TK, Simon MD all good, except two follow-ups:
  - **Dylan pegboard gun racks drew behind some wall trim.** Our copies (`KBWCommunityIceShell`, file 66) used the
    pack's `DEPTH_DarthGunStore` cells, which sit at the wall, where trim and overlays on vanilla's wall preset
    tie or win. Now vanilla's wall plane 12 steps nearer (`GUNRACK_DEPTH_BIAS`, the margin that fixed the Simon MD
    wall gun rack), and the gun fill overlay 14, so the rack is in front of everything on its wall but its own
    guns. Built and checked (cells -12 / -14 vs the wall preset). NOT re-checked in game.
  - **Fears 2-tile workbenches (mirrored orientation) showed a seam where their two tiles meet.** The art meets
    exactly (composites match the pack's orientation). With the 1 px gap gone, the edge pixel at the join is smoothed
    against transparency instead of against the bench's other half, which sat next to it on the page.
    `KBWCommunityFears.pack` now copies every sprite's border 2 px into its padding (`_write_pack_ex(..., 2)`), so the
    edge blends with its own colour. Only this pack. Air compressor and anvil were fine. NOT re-checked in game. If the
    seam also shows in the pack's own (south-facing) orientation, that art is Fears' pack, not ours.
- **Both follow-ups CONFIRMED in game (user, 2026-11-30, test bundle):** the gun racks and the Fears workbenches are good.

## Hand-off 2026-11-18 / 18b notes

## 66. World Essentials base: reinforced pieces never break on pick-up (WE-owned file, edited by hand) (2026-11-17)
- **Player report (server Discord):** picking up the 100-storage military crate made it vanish: no item,
  no break sound; "at carp 3 it's a 50% chance".
- **Cause:** vanilla's pick-up break roll (`ISMoveableSpriteProps:getBreakChance`, (10 - Carpentry) x 7.5 %,
  52.5 % at level 3). Our reinforced pieces share the base piece's tile (CanBreak + PickUpTool). The break
  sound and debris need the tile's `Material`; without it the object is removed and nothing is given back.
- **Change, in `World Essentials (base, our files only)/42/media/lua/shared/WorldEssentialsBuildworksPickup.lua`
  (WE-owned, so edited by hand in work/; please merge):** a new `isUnbreakable(object)` (KBW buildable id in
  `community.` / `tikitown.` / `worldessentials.` / `kbwcb.` ending `.reinforced` or `.crate`), and
  `doBreakTest` wrapped once to return false while `pickUpMoveableInternal` handles such an object
  (`self._kbwNoBreak`, cleared after the call). Everything else rolls as vanilla. The same change is in our
  generator (`container_caps.py`) for the test bundle.
- **Note:** this file only runs when Community or TikiTown Buildworks is active (its first line), and its
  `isOurs` list has no `worldessentials.simonmd.`. The no-break check has its own namespace test, but Raven
  Creek's reinforced pieces are only covered when one of those two submods is also on.
- **Test status:** tested against mocks (lupa, `next` removed; vanilla stand-in always breaks): reinforced,
  `.crate` and Simon reinforced kept; a plain piece and another mod's `.reinforced` object still break.
  NOT tested in game.

## 64. Raven Creek Buildworks: honeywood furniture, planters (NEW file 09), 3-wide fence (2026-11-17)
- **Heavy Barrier Fence (3 Wide)** replaces the 2-wide one (user: the wall is meant to have 3-wide
  sections). Id `heavy_3wide`. N face (south edges) west -> east 58 / 60 / 62, top layer 59 / 61 / 63;
  W face (east edges) north -> south 70 / 68 / 66, top layer 71 / 69 / 67. Costs three single panels.
- **Honeywood furniture (file 06, user "honeywood shelves"):** the sheet's "shelves" are Oak / White
  Glass-Front Wardrobes, Shoe Display Bench 1 / 2 and clothes racks. Our copies 341-350 (furniture-shelving
  depth, wall plane for the wall pieces), fill overlays on copies 351-370. Containers with reinforced
  siblings.
- **Planters (NEW file 09, 57 buildables, `planters()` in `simonmd_furniture2.py`, vegetation_indoor_Simon_MD,
  pages SimonMDsTiles198-200):** no overgrown tiles (user). Stone beds at three heights (low / tall /
  ground), each with Middle, Edge, Outer Corner, End (4 faces each), Strip (2), Inside Corner Post (4), plus
  a Low Single. Cost: mason's trowel, stone blocks, dirt bag uses, mortar. Seven plants (fern, yucca, snake
  plant, peace lily, boxwood, pothos, purple rose) in three versions: floor, in a low bed, in a tall bed
  (raised versions = our copies 371-384, art moved up, no BlocksPlacement, vegetation_indoor depth), plus a
  potted purple rose. Planter Boxes (grey / black / navy, one card per colour, four faces). Flower buckets
  43-55. The pack has no plant overlays (checked), so a plant is a separate object placed on the bed.
- **BuildingCraft vegetation (investigated only):** Knox and the Building Menu addons have no trees.
  BuildingCraft (3459887404) has ~270 entries in `AddModTextureBase.lua` (trees small to giant, shrubs,
  grass) built with `IsoTree.new` + attached leaves sprites, saplings + a digging tool. All vanilla tiles;
  which submod should hold it is the user's call.
- **Test status:** built and checked by composite (`_planter_check.py`); NOT tested in game. Test bundle In
  Progress.
- **Fixes after the in-game check (user, 2026-11-17, round 4):**
  - Star Destroyer: its mirrored copy (301) was missing from `KBWRavenCreek_TableTop.lua` and floated at
    table height on the floor. The list now takes every figure's mirror.
  - Stargate lamp: the 1st cut took the ring's inner rim (the dimly lit blue pixels) with the horizon. Now
    only the strongly lit blue (B > 140) is cut; the rim is kept and greyed.
  - Bottoms sinking into the ground (stargate DHD + stairs, bar corner shelf base; the build ghost has no
    depth, so it showed them). Two depth clamps on our copies: table-top figures are never farther than the
    90th percentile of vanilla's Surface-34 table-top depth at the same row (rows >= 140, made
    non-increasing; one gate pixel was at 253); everything else is never behind the floor it is drawn over
    (vanilla floor depth = 637 - 2y, exact fit of the rug cell), 2 steps nearer.
  - Sloped-wall shelves get the other slope direction: "Reversed" pieces on mirrored copies 409-414 (a
    N-wall tile mirrors into a W-wall one) with mirrored overlays 415-422.
  - Floor wedges: the W face (east half mirrored) was 2 px off. The floor diamond spans columns 0-125
    (centre 62.5), so a plain 128-wide flip moved it; now mirrored about the diamond centre. Carpets use the
    pack's own east halves (48-63; the 1st pass cut its own) and the six missing carpets 42-47 are added
    (copies 385-408). "Oak Plank" / "Oak" renamed "Cinnamon Plank" / "Cinnamon" (user: they match the
    Cinnamon floors; closest by colour: TikiTown Cinnamon Parquet / Inlaid Tiles).
  - W-wall chalkboard: light edge columns at the tile seams (24's last, 26's first column). Built on copies
    423-425 with those pixels taken from the next inner column, and wall-plane depth (the pack tiles' edge
    column was drawn under the next square's wall).
  - Neon lights did not light: their stages lacked `nativeObject: {type: lightSwitch}` (KBW makes an
    IsoLightSwitch only then; the TikiTown neon and the stargate lamp have it). All 18 now do.
- **Test status (round 4):** built and checked by composite / depth dumps; NOT tested in game.
- **Glass Display Cabinet fill overlays (user, 2026-11-17: overlay 44 on page SimonMDsTiles36 matches it,
  but no second orientation):** Simon registers 46 -> (45, 44) and 47 -> (47, 46); Raven Creek's pack ships
  only 44. User: copying art from the full Simon MD pack is fine (a standalone version on the full pack will
  follow). Overlays 45-47 are now copied from the standalone pack (Workshop 2852704777) into our tileset
  (`FROM_STANDALONE`; copies 428-431 = overlays 44-47), and the cabinet is built on copies 426 / 427 so the
  registration leaves map cabinets alone. Depth: best vanilla container of the same Facing; overlays take
  the cabinet's. Built and checked by composite; NOT tested in game.
- **Simon's own fill overlays for the rest (user: "yes switch them"):** container_overlays 48-77 copied from
  the standalone pack (copies 432-461), registered as Simon_MD_WorldFiller.lua pairs: wine shelf 48 / 49,
  bar corner shelves 50 / 51 (bottles), barrel table 53, in-wall shelves 88-90 / 93 / 94 / 96-99 and the
  ends 92 / 95. They replace the re-laid vanilla books (`shelf_relayout.py` no longer used; copies 154-205
  reserved, unused). The pieces that were on pack tiles (wine 48 / 49, barrel table 53, ends 92 / 95) are now
  on copies 462-466 (wall-plane depth for the wall pieces, a matched vanilla table for the barrel table).
  Simon registers no overlay for barrel table 52 or the outer pillar 91. 53's overlay mirrored onto 52 was
  tried (user) and dropped: 52 is the barrel seen from its closed side (the opening faces away), so the
  mirrored bottles drew over solid staves (`_barrel_check.py`).
- **Round 5 (user, in game 2026-11-17):**
  - Confirmed: every Simon MD piece in the test bundle's Counters (glass display counter, 4 marble counter
    tops), Garage Doors, Lockers and Tables (glass low tables, barrel table) subcategories, and all speakers
    -> Completed (`SIMON_COMPLETED_SUBCATS` / `_PREFIXES` in build_merged_test_mod.py).
  - White Glass-Front Wardrobe, W-wall (east-facing) face, partly filled overlay too high: container_overlays
    20 is overlay 21 less some items, drawn 10 rows higher (99 % of its pixels match 21 at +10). Our copy
    (355) moves it down 10 rows (`OVL_ROW_SHIFT`). The other three partial overlays line up (0 rows).
  - W-wall chalkboard, still dotted lines at the seams: it is the wall behind showing through on alternate
    rows where the next square's wall tile reaches 2 columns into this one. Pixel edits were tried and
    dropped (they ate letter strokes); the art is Simon's again and the board's wall-plane depth is 12 steps
    nearer (the gun rack's margin) instead of 2.
  - Built and checked by composite / alignment; the chalkboard fix can only be confirmed in game.
- **Round 6 (user, in game 2026-11-17):**
  - Confirmed -> Completed: Fences subcategory (incl. the barricades), all floor wedges, Disco Ball,
    Tsargate Replica Lamp.
  - Neon strips gave no visible light: the pack's colours (193 / 100 / 100, 30 / 100 / 100) are hue /
    saturation / brightness typed into lightR / G / B, so as RGB they were a dim teal and a dull red. Now
    cyan 20 / 220 / 255 (lightR kept non-zero) and pink 255 / 60 / 200 (strips and the dancer).
  - Flower buckets use the game's table-top mechanic (like crates and the figures) instead of separate raised
    copies: our copies 467-477 of 43-51, 54, 55 with IsTableTop (pack BlocksPlacement dropped), on
    `KBWRavenCreek_TableTop.lua`'s list. 52 / 53 were 48 / 49 drawn 61 / 66 rows higher: dropped. 54 / 55 have
    no floor twin: moved down 63 rows to the floor. 11 buckets now.
- **Note 65 changes (same round):** giant trees and grass removed. The build ghost of large and giant trees
  is drawn off the placement square (KBW draws their oversized JumboTrees textures as a normal tile; medium
  ones are fine). Large deciduous trees lose their tile 0, the bare winter tree (tiles 2-5 are spring
  blossom / summer / autumn / late autumn, checked by render). The large ghost offset remains.
- **Round 7 (user, in game 2026-11-17):**
  - Confirmed -> Completed: all in-wall shelves (oak and glass-door, straight / corner / end / outer pillar,
    and their reinforced versions).
  - Wine shelf clipped into the wall like the cabinet door once did: it is a deep standing unit, so
    wall-plane depth put its front inside the wall. Depth now from the best vanilla container with the art's
    facing (crafted_05_16 / _17, 0.81 / 0.85 overlap).
  - Bar corner shelves drew behind the straight shelves next to them (the ghost, drawn without depth, was
    right): the pillar planes now sit 16 steps nearer (was 2).
  - "Shoe Display Bench" -> "Wall Bench with Shoes" (1 / 2), Furniture / Seating: a seat like vanilla chairs
    (bed + chair<Facing> + BedType averageBed; the pack's IsTable / Surface dropped), seat position in the
    submod's NEW `common/media/seating.txt` (tileset KBWRavenCreek; facing away from the wall, 0.05 off it,
    height 0.095, scaled from vanilla couch seats). Shoe storage kept. Seat position NOT checked in game.
    `kbw_tilepatch.merge_seating` keeps other tilesets' seats when several mods share a common/media (test
    bundle).
  - Reversed sloped-wall shelves were identical to the originals: a plain mirror turns a W-wall tile into an
    N-wall tile with the same slope direction. Now reflected along their own wall (`_wall_reflect`: flip about
    the wall's middle + move each column along the wall's slope); the base stays on the wall line and the
    shelf is short at the corner and tall at the far end, the opposite of Simon's. Overlays the same way.
    Wall-plane depth.
  - Note 65: giant trees re-added (user: the trees have foliage now). Giant sheets' tiles 0 (bare) and 1
    (bare, snow) are dropped for the deciduous species, like large tile 0. Build ghost of large / giant trees
    fixed: `WorldEssentialsKnoxVegetation.lua` wraps `KBWBuildingObject:getCachedSprite` (in memory) and, for
    JUMBOXL / JUMBOXXL sprites only, returns a stand-in that draws the real sprite shifted (64, 128) x tile
    scale per size step (Large 1, Giant 2), BuildingCraft's ISBuildTree:render shift. getCachedSprite is
    only used by Knox's preview render. Tested against mocks (lupa, `next` removed); NOT tested in game.
  - Round 9 (user, in game): Completed -> Couches (wall benches) and Wardrobes subcategories, Retro Wave
    pictures + movie posters, T-800 and alien statues, wall shelves (flowers / bonsai / empty), chalkboard,
    every table-top figure, glass display cabinet, military wall gun rack, wall clothes rack. Flower buckets:
    on a table the grass showed through under the pots (Simon's faint halo + dark semi-transparent drop
    shadow won the depth test); cleared on our copies (alpha < 64, and semi-transparent pixels with luminance
    < 60), as for the figures. NOT re-tested in game.
  - Bar corner shelves, 2nd fix (still drew behind the pieces beside them): they are not thin pillars on the
    corner point but boxes filling the near half of their square (footprint top 192 / sides 33,206 and
    92,204 / front corner row 218). Depth was the wall planes at the corner point, ~50 steps too far back
    (the +16 margin could not make that up). Now `_contact_depth`: each column a vertical face standing where
    its lowest pixel meets the floor (floor depth 637 - 2y + vanilla's wall vertical gradient), 2 nearer.
    Their bottle overlays take the same cell. NOT re-tested in game.
  - Round 11 (user, in game): flower buckets and the Knox Expansion vegetation (note 65) -> Completed. Neon
    still gave no light although the switch clicked: the engine's IsoLightSwitch sets canBeModified from
    IsMoveAble (both names are in IsoLightSwitch.class), and setActive returns early for a light that cannot
    be modified on a square outside a map room (as Knox's World/LightSwitches.lua notes). The pack's neon tiles
    lack IsMoveAble; the working lamps (Tsargate, disco ball, TikiTown neon) have it. Our neon copies now carry
    IsMoveAble + PickUpWeight 10. CONFIRMED in game (user, round 12): neon -> Completed. Note: where a cyan
    and a pink neon's light overlap the ground turns white; the engine adds light colours, and cyan (G + B)
    plus pink (R + B) sum to every channel, clamped at full. Expected; dimmer colours would give lavender.
  - Round 13 (user, in game): wine shelves -> Completed. "The Italian Bowl" lit each half on its own: the
    game links a multi-tile light only when every tile of its GroupName + CustomName + Facing group has
    SpriteGridPos (the TikiTown 2-tile wall light fix). Copies 337-340 now CustomName "Neon Sign", GroupName
    "Italian Bowl", SpriteGridPos W 0,0 (north) / 0,1, N 0,0 (west) / 1,0; back to In Progress for a re-test.
    Bar corner, west side still wrong: depth margins over the walls / wall-plane shelves on the neighbouring
    squares are now the same on both sides (min 56-64 steps), so the remaining fault is not explained by
    depth; waiting on the user (what stands on that side). Reversed sloped shelves: the wall-reflection keeps
    every line along the wall right but turns lines going INTO the wall (bay sides, board depth) the wrong
    way; a true mirror along the wall cannot be done as an image transform in this projection. Waiting on
    the user's choice.
  - Round 14 (user): reversed sloped-wall shelves REMOVED (copies 409-422 stay reserved, unused). NEW
    `lua/shared/KBWRavenCreek_NeonLink.lua`: switching one neon strip (vanilla ISToggleLightAction:complete,
    wrapped in memory) switches every strip of the same colour and height joined to it square by square
    along the run (same level, up to 200 squares) with the engine's own toggle. Tested against mocks (lupa,
    `next` removed): a joined run follows, a strip past a gap, a touching pink strip and a low strip on the
    same square do not. NOT tested in game. Bar corner: the post (tile 50 is only the corner post) loses
    to the pieces beside it on the west side; none of our copies beats it there, so those pieces are pack or
    vanilla tiles; waiting on the user (which pieces).
  - Round 15 (user): neon strips in every vanilla bulb colour. Red, Orange, Yellow, Green, Blue, Purple,
    Magenta, White added (64 buildables): the cyan strips' six pieces per height recoloured (every pixel of
    Simon's cyan art, unlit and lit, is a saturated cyan, hue 170-210: hue changed, saturation / brightness /
    alpha kept; white desaturated). 96 new copies in the free slots (154-205, 409-422, 478-511), lit art in
    KBWRavenCreek_on. Light colour = the bulb's (lightR kept non-zero); each colour's recipe takes its own
    bulb (cyan LightBulbCyan, pink LightBulbPink now too). One card per colour with both heights ("<Colour>
    Neon Strips", 8 pieces); the test bundle keeps file 07's groups. The neon link covers the new colours
    (each colour + height its own run). Built and checked by render; the new colours NOT tested in game.
  - Heavy Barrier Fence (3 Wide) cost halved: 1.5 single panels (6 sheet metal, 6 bars, 3 barbed wire, 6
    concrete / torch uses, 3 rods; was 12 / 12 / 6 / 12 / 6). Built and checked by composite
  (`_shelf_overlay_check.py`, all 16 bases registered); NOT tested in game.
  - Round 17 (user, in game 2026-11-18): every neon colour + sign, the grey / black / navy planter boxes and
    the potted purple rose confirmed (Completed in the test bundle).
    - Bar corner shelves: the post still lost to the straight piece on its west side (red overlay = the build
      ghost, post over both sides). Depth now `_contact_depth(..., "flat")`: every column stands at the
      post's front corner, `BAR_POST_BIAS` 8 nearer (the left face's back end moves ~43 steps nearer). Built
      and checked by value; NOT tested in game.
    - Plants in a raised bed (copies 371-384) showed behind the bed. Raven Creek's bed tiles have no depth
      map and Simon drew the plants to be painted over them, so the plants' depth is now the square's front
      faces, `PLANT_IN_BED_BIAS` 4 nearer (`_contact_depth(..., "front")`). Built and checked by value; NOT
      tested in game. (Superseded by round 18.)
  - Round 18 (user, in game 2026-11-18):
    - Neon joins: the N-S (W wall) runs sat 1 row lower than the inside corner's W half, and the low runs
      end one row short in their own square (they rely on the next piece's overhang, which looked thin).
      `neon_seam_fix`: each run carries in its own columns the pixels the next run adds (W: from the run
      south of it, N: east of it); the corner's W half is the fixed W run's. Unlit and lit art, every colour.
      Checked per column on the built copies; NOT tested in game.
    - Plants handle height automatically (user: "both catches are fine"): the 14 "in Low / Tall Planter"
      plants are dropped. One plant per kind (7, card "Indoor Plants"), a copy of the floor plant with
      IsTableTop (371-377, halo / shadow cleared like the flower buckets), on KBWRavenCreek_TableTop.lua's
      list. The low / tall bed pieces use our copies in their own tileset `KBWRavenCreekBeds` (0-38, third
      tileset in kbwravencreek.tiles, own DEPTH_KBWRavenCreekBeds.png). First attempt put them at
      KBWRavenCreek 512-550: the game refuses a tileset over 512 tiles ("invalid number of tiles 552") and
      dropped the whole tileset; the builder now raises if KBWRavenCreek passes 512. Beds: IsTable + Surface 25 / 33 (Simon's raised
      plants were 50 / 67 rows up) and a box depth (`_box_depth`: front faces + flat top at that height).
      Catches: a plant on a map-placed bed (pack tile) stays at floor level. Composite matches Simon's raised
      art; NOT tested in game. Simon MD now 265 buildables.

## 65. Knox Buildworks Expansion: BuildingCraft's Vegetation tab (10_vegetation.json + 1 Lua) (2026-11-17)
- **Why:** user: "since they are vanilla tiles, add them to the base expansion". WE ships
  `definitions/10_vegetation.json` empty but already in the manifest, and already has
  `WorldEssentialsKnoxNative.OnCreateTree` (stage `worldEssentialsNative.attachedSprite`); no definition
  used it yet.
- **Content (258 buildables, 46 cards, `knox_vegetation.py`, read from BuildingCraft 3459887404
  `AddModTextureBase.lua` at build time):** Small / Medium / Large / Giant trees of 11 species (163; one card
  per size + species), Shrubs (41, one card), Grass (54, one card). All sprites vanilla (checked against
  vanilla's tiledefs).
  - One-tile trees: `OnCreateTree` makes the IsoTree. Two-tile trees (BuildingCraft's ISBuildTowTileTree):
    trunk as the geometry, leaves as `attachedSprite`.
  - Shrubs (ISBuildShrub): an IsoThumpable of the bush sprite with its leaves attached. New callback
    `WorldEssentialsKnoxVegetation.OnCreateShrub` in NEW `lua/shared/WorldEssentialsKnoxVegetation.lua`
    (`attachedSprites`), passable, dismantable.
  - Grass: the `blends_grassoverlays_01` sprite (attachedFloor, so Knox places it as a floor attachment).
  - Costs as BuildingCraft: saplings 4 / 6 / 8 / 8 (small / medium / large / giant), shrubs 2, Farming 1 / 1
    / 2 / 3, any of Shovel / Shovel2 / SpadeForged / SpadeWood / EntrenchingTool; grass 2 grass tufts, no
    tool. Farming XP as BuildingCraft. Timed action BuildLowNoTool (vanilla has no digging build action).
  - No translation keys (Knox shows `displayName`); please add IG_UI keys if you want them translated.
  - The build ghost of a two-tile tree shows its trunk only (the leaves are attached on completion).
- **Test bundle:** shipped as pack "Knox Expansion - In Progress", plus a test-only shim
  (`KBWTest_WEKnoxTreeShim.lua`, a verbatim copy of WE's OnCreateTree defined only when WE's is absent,
  since the bundle runs without WE).
- **Test status:** callbacks tested against mocks (lupa, `next` removed); NOT tested in game.

## 63. Raven Creek Buildworks: Simon MD batch 2, tables / shelves / speakers / decor (NEW files 06, 07 + Lua) (2026-11-17)
- **Source:** the user's pack-viewer list (pages SimonMDsTiles38 / 99 / 100 / 102). Not in the Building
  Menu addon, so layouts come from the user, the tiles' Facing / SpriteGridPos and the art; costs are our
  first pass (KBW VE material presets; speakers planks + electronics scrap + wire). Generated by
  `simonmd_furniture2.py`.
- **File 06 (containers, all with reinforced siblings):** 4 Glass Low Tables (2 tiles, 30-45), 3 In-Wall
  Shelves (88/89, 94/93, glass 97/98, W/N wall), 5 corner pieces (90, 96, 99, bar shelves 50, 51; need walls
  on W and N, WE's `KBWCommunityCornerTrim.OnIsValid`), Wine Shelf (48/49), Sloped-Wall Shelves tall /
  short / side panel (furniture_03 10-15).
- **File 07 (decor):** Large / Medium / Small / On-Stand speakers (4 faces), Small Wall Speaker (W/N), Hot
  Dog Cart (3 tiles: W->E 61-62-63, S->N 56-57-58), two statues (30, 33), five table-top figures (0, 32, 34,
  37, 38), two movie posters (1/2, 20/21).
- **Our tile copies (KBWRavenCreek 60-114):** low tables + their fill overlays (container_overlays 36-43,
  registered for our copies only); speakers and sloped shelves (Raven Creek ships the art but no tiledef;
  properties from the standalone Simon MD tiledef, speakers given a Facing from the art); figures (drawn
  raised for a display shelf, with IsSurfaceOffset but no Surface, so they would float: copies get
  Surface 25-61 from the art, plus `KBWRavenCreek_TableTop.lua`, our own copy of the table-top height fix).
  Depth: best-overlapping vanilla tile of the same kind and Facing (wall speakers: the wall plane).
  Copies 0-59 are byte-identical to before.
- **No fill overlays** for the in-wall and wine shelves: their overlays (48-77) are in the standalone Simon
  MD pack only, not in Raven Creek's.
- **Added on the user's word:** "Oak In-Wall Shelf End" (92 W wall / 95 N wall, the end pieces); "Oak
  In-Wall Shelf Outer Corner" (91, the pillar joining two in-wall shelves round an outer corner; needs a
  W wall on the square to the north and an N wall on the square to the west, or a WallSE post:
  `KBWRavenCreekPlacement.OnIsValidOuterCorner`, new `KBWRavenCreek_Placement.lua`); the hot dog cart's
  shadow as a 4th, walkable square past the pole end (59 east of 63, 60 south of 56; the standalone
  pack's tileGeometry and the pole position agree; neither tile has a solid flag).
- **Wall shelves (page SimonMDsTiles112, honeywood_Simon_MD 116-133):** 9 pieces in 3 cards (empty, with
  flowers, with bonsai; light wood / dark wood / white each), even tile = W wall, odd = N wall. The pack
  names every tile "Window Plant", Facing E, `solidtrans`, so they are built on our copies (KBWRavenCreek
  115-132) with the right Facing, no solid flag (walk-through, they hang mid-wall like the gun rack) and
  wall-plane depth. Decorative only: the pack gives them no container.
- **2026-11-17 fixes (user, in game):**
  - Hot dog cart REMOVED for now: it has many umbrella tiles not yet accounted for.
  - BT-BT figure notch (like the gun rack's) and facehugger invisible pixels. 1st pass (halo cleared,
    depth 12 steps nearer) made the facehugger worse: its translucent grey drop shadow then covered the
    table, showing the grass through. 2nd pass, vanilla's table-top convention: 220 of vanilla's 256
    IsSurfaceOffset table-top tiles are Surface 34 with the art's bottom at row 170. The figure copies now
    have their art moved to that row, Surface 34, halo (alpha < 64) and grey drop shadow removed, and depth
    from the best vanilla Surface-34 table-top piece (shift <= 5 rows; before, up to 79), trimmed to the
    art, 2 steps nearer (TV margin).
  - Heavy Barrier Fence (2 Wide) laid along the wrong axis (user, in game). 58-61 stand on a square's
    south edge and 68-71 on its east edge, so the run is now west -> east 58 + 60 and north -> south
    70 + 68 (end panels at the outer ends).
  - T-800 and Alienation statues now have both orientations: our copies (144 / 145) plus mirrored
    copies (146 / 147, Facing swapped E <-> S, depth = the original's flipped). Depth from vanilla's
    gallery statues.
  - In-wall shelves (88-99) get fill overlays on our copies (133-141). Simon's own are missing from Raven
    Creek's pack. 1st pass used vanilla's entries verbatim (furniture_shelving_01_10 / _9 / _8): in game
    the books drew in front of the shelves and between the boards (vanilla's shelf stands out from the
    wall and has 3 boards; ours are recessed with 4). 2nd pass: `shelf_relayout.py` cuts vanilla's book
    tiles (both sets, books&misc_01 / _02) into rows, moves each row back into our shelf along the wall
    normal, sets it on our board (lips 57 / 93 / 144 / 195), clips it to the shelf outline; glass-door
    pieces get the books at 60 % so the glass shows; corners lay the left half as W, the right as N.
    52 generated overlay tiles (154-205). The sloped-wall shelves (missing before) get the same, on their
    own boards, clipped to the slope. Wall-plane depth for the shelves; the overlays take their shelf's.
  - Bar corner shelves (50 / 51) are outer-corner pillars (user): placed with the outer-corner check (like
    91), depth N plane left / W plane right, no overlay (vanilla's fridge bottles did not fit).
  - Green Military Locker: Simon registers fill overlays for its two front-facing tiles (0 / 1, art in Raven
    Creek's pack); now built on our copies (148 / 149) with overlays 150-153. Copies 148+ keep the pack's
    solid flags (only the batch-1 copies 0-9 drop them).
  - The end pieces 92 / 95 and the outer pillar 91 stay on pack tiles (no shelves to fill). Wine shelf:
    still no overlay.
- **2026-11-17, round 3 (user):**
  - Glass Low Tables and the two floor statues no longer block movement (copies without solid /
    solidtrans; walk-through objects).
  - Facehugger and the stargate replica get both orientations (mirrored copies 207 / 206 of the cleaned
    figure art, depth = the original's flipped).
  - "Tsargate Replica Lamp" (was Tsargate Replica, same id): a table lamp like vanilla's (lightswitch,
    HasLightOnSprite, IsTableTop + IsSurfaceOffset, Surface 34, KBW native light switch, under Lighting /
    Table Lamps). Unlit sprite = the gate with its event horizon cut out and the horizon's blue glow on the
    platform and the DHD turned back to grey; lit sprite = the pack art, in a new tileset `KBWRavenCreek_on`
    at the same index (2nd tileset in kbwravencreek.tiles, own depth map). Light 90 / 200 / 255, radius 4;
    the recipe takes a cyan bulb (vanilla LightBulbCyan), and like any lamp the bulb can be swapped for
    another colour.
- **Floor wedges (NEW file 08, user 2026-11-17, page SimonMDsTiles97):** `floors_Simon_MD`, half-square
  floor overlays (FloorOverlay / attachedFloor, placed over an existing floor like a rug). 13 hardwoods
  (pack: north half 0-12, east half 16-28) and 10 carpets (north half 32-41 only), 23 pieces in two cards
  ("Hardwood Floor Wedges", "Carpet Floor Wedges"), four faces each on our copies 208-299: N = north half,
  S = north half flipped vertically, E = east half, W = east half flipped horizontally; a carpet's east
  half is cut from a full square of its north half + flip. Depth: vanilla's rug cell (floors_rugs_01_0)
  trimmed to the triangle. Costs: wood 1 plank + 2 nails + hammer, Woodwork 1; carpet = the TikiTown rug
  cost. Names are ours, from the look (the pack calls every one "Hardwood Floor").
- **Batch 3 (user, 2026-11-17):**
  - Overlay audit of Simon_MD_WorldFiller.lua vs Raven Creek's pack (`_simon_overlay_audit.py`): every base
    we build whose overlay art Raven Creek ships now has it. Still missing in Raven Creek's pack: the glass
    display cabinet (44-47), wine shelf (48-51), bar shelves (52-55), in-wall shelves (56-77; ours use the
    re-laid vanilla books). Overlays 160-167 ARE in the pack but WorldFiller never registers them: they are
    the sloped-wall shelves' (user spotted 160 / 166; by overlap 160 / 161 tall N furniture_03 10, 162 / 163
    short N 11, 164 / 165 tall W 15, 166 / 167 short W 14). The sloped shelves now use these (copies
    303-310, fuller tile first as vanilla / Simon list pairs) instead of the re-laid vanilla books.
  - Star Destroyer Figure (decoration_Simon_MD 36, the pack's "Solar Destroyer"): figure copy 300 + mirror 301.
  - Disco Ball (decoration_Simon_MD 137): ceiling lamp, walk-through. The pack already makes it a light
    (light blue, radius 10); copy 302 adds HasLightOnSprite: lit = the pack art (KBWRavenCreek_on_302),
    unlit = dimmed to 45 %. Depth: a vertical line through the square's centre (no close vanilla match).
  - Retro Wave Pictures 1-5 (decoration_Simon_MD 127-136, pack tiles; W wall odd, N wall even).
  - Barrel Table (furniture_02 52 / 53, pack tiles, shelves 15, reinforced sibling; its overlay 54 / 55 is
    not in Raven Creek's pack).
  - Chalkboard (3 Wide) (furniture_02 24-29, pack tiles, wall-hung, walk-through): W wall north -> south
    26 / 25 / 24, N wall west -> east 27 / 28 / 29 (user's order, matches SpriteGridPos).
- **Neon lights (user 2026-11-17, page SimonMDsTiles135):** every lighting_Simon_MD tile with a lit partner on
  lighting_Simon_MD_on; the neon ones built (14-53; the wall lamps 0-13 also have lit partners, not asked).
  Our copies 311-340: unlit = pack tile, lit = its _on partner in KBWRavenCreek_on, HasLightOnSprite, the
  pack's `streetlight` flag dropped, wall-plane depth. Light colours matched to the art: the pack has the
  cyan and pink strips' colours swapped (cyan tubes tagged 193/100/100, pink 30/100/100) and the pink dancer
  tagged teal. Facing set from the art (the signs' Facing did not match their wall).
  - Strips, cyan and pink, at the top of the wall (14-25) and floor level (26-37): run (W 16 / N 15), end
    (W 17 / N 14), inside corner (22 / 23, needs walls W and N), corner cap (24 / 25). 16 pieces in 4 cards.
  - Pink Dancer (40 W / 41 N).
  - "The Italian Bowl" (42-53): 2 tiles wide, each tile split by Simon into green text / white pasta / red
    bowl; merged into one tile per square (W wall 43+45+47 north, 42+44+46 south; N wall 48+50+52 west,
    49+51+53 east; checked by composite). One white light per tile.
  - Cost: the TikiTown neon signs'. Walk-through.
- **Wine shelf missing in game (user, 2026-11-17):** only the reinforced one showed. Its construction named
  a timed action that does not exist (`BuildWoodenStructureLarge`), and KBW drops such a buildable with a
  warning in console.txt. Now `BuildWoodenStructureMedium`; `simonmd_furniture2.py` refuses unknown timed
  actions at build time. No other Simon MD piece had the problem.
- **Wine shelf:** the pack's Facing is the opposite of the art (48 says E, its slots face south), so 48 is
  the N-wall face and 49 the W-wall face.
- **Test status:** built and checked by composite; NOT tested in game. Test bundle In Progress.
## 62. Raven Creek Buildworks: marble counter tops built onto counters (NEW file 05 + Lua) (2026-11-17)
- **Source:** Simon MD's `overlays_Simon_MD` 56-87 (standalone pack names: Dark / White / Gold / Blue
  Marble Counter Top, flagged `TileOverlay`). Raven Creek's pack has the art but no tiledef for that
  sheet, so they are copies 28-59 in our `KBWRavenCreek` tileset (no properties, like vanilla's counter
  overlays). Generated by `simonmd_countertops.py`.
- **Draw order (the user's requirement: above the counter, below anything on it such as a sink):** done
  the way vanilla draws its own counter overlays (`CounterOverlays.lua` -> `TileOverlays`, read from the
  jar). The top is an attached sprite of the counter, inserted FIRST in its attached list, with the
  counter's own depth cell (vanilla assigns `fixtures_counters_01_0` to all its counter overlays; ours
  use the same cell). It draws straight after the counter, so a sink or appliance on the square draws
  over it, whichever was built first. Other attached sprites (vanilla stains) stay above it.
- **How it builds:** the buildable is a placeholder. `KBWRavenCreekCounterTop.OnIsValid` needs a counter
  on the square (`container = counter`). `OnCreate` (server, same pattern as vanilla's barricade
  OnCreate) attaches the top, removes the placeholder before clients see it, transmits the counter, and
  returns `objectAlreadyTransmitted`. The shape (4 straight, 4 corner) comes from the counter's tile
  (`Facing`, and `Corner` in `GroupName`); the player's rotation is only the fallback for counters with no
  `Facing`. A second top on the same counter replaces the first.
- **Removal:** the top is recorded in KBW's own `modData.KBWAttachedSprites`, so KBW's context menu
  offers "Remove <name>" (no refund, as for KBW's wall details).
- **Costs (first pass):** 2 stone blocks, concrete 1 use, mason's trowel, Masonry 3, 10 xp.
- **Also fixed in file 02:** the Simon doors had `callbacks` (door-frame check) and `sprites` (open
  sprites) at buildable level. KBW reads both from the stage only, so they were moved into the stage.
- **Test status:** built and checked; shape choice checked on three vanilla counter styles by composite;
  Lua tested against mocks (lupa, `next` removed). Test bundle In Progress. NOT tested in game.
## 61. Raven Creek Buildworks: Simon MD heavy barrier fences + low barriers (NEW file 04) (2026-11-16)
- **Source:** `barricades_Simon_MD` (pack pages SimonMDsTiles32 / 33), in Raven Creek's copy. The Building
  Menu addon doesn't use this sheet, so the layout is the user's (from the pack viewer) and the costs are
  ours, first pass. Generated by `simonmd_barricades.py`.
- **The tiles** have no wall flags: each is a solid object filling its square (heavy `solid`, low
  `solidtrans`).
- **Heavy barrier fences, two storeys tall:** lower tile on the ground floor, its razor-wire top on the
  floor above, as two layers of one face. Pairs: 56/57, 62/63, 64/65, 58/59, 60/61, 66/67, 68/69, 70/71.
  "Heavy Barrier Fence 1" (W 60/61, N 68/69), "2" (W 58/59, N 70/71), "(Wide)" (W 62/63, N 66/67), and
  two posts (56/57, 64/65). The W/N pairing is from the art (same panel, matching pixel counts).
- **Low barriers:** "Low Barrier (Do Not Cross)", two wide (N wall: 73 west + 74 east; W wall: 76 north
  + 75 south, from composites), and two singles (72, 77).
- **Costs (first pass):** heavy fence 4 sheet metal, 4 metal bars / pipes, 2 barbed wire, concrete
  4 uses, blowtorch 4, rods 2, welding mask, MetalWelding 4 + Masonry 2; posts about half; low barrier
  3 planks, 4 nails, concrete 2 uses, hammer, Woodwork 2 + Masonry 1 (singles about two thirds).
- **Known risk:** Raven Creek ships no depth maps for this sheet. If they show draw-order problems in
  game, they get depth copies like the secret cabinet (note 59).
- **2026-11-17 (user):** the inner and outer corners are now ONE piece each, two orientations: "Heavy
  Barrier Corner" (W = inner 56/57, N = outer 64/65; replaces Heavy Barrier Post 1 / 2) and "Low Barrier
  Corner" (W = inner 77, N = outer 72; replaces Low Barrier 1 / 2). New "Heavy Barrier Fence (2 Wide)",
  the completed section: straight panel + end panel (W wall 60 north + 58 south, N wall 68 west + 70 east,
  both storeys), costing two singles. 8 pieces became 7.
- **Test status:** built and checked; test bundle In Progress. NOT tested in game.

## 60. Ice machines make ice, with Sapph's Cooking (2026-11-16)
- **Why:** players couldn't find how to make ice. Sapph's Cooking (3409143790, `SapphCooking_B42`) B42
  makes Ice Cubes from any item holding 0.2 cold water ("Make Ice Cubes"); its B41 Ice Tray can't hold
  water in B42 (old `CanStoreWater`). Our ice machines held items but made nothing.
- **What:** right-click a Commercial / Large / Industrial Ice Machine built with Knox -> "Make Ice":
  2 `SapphCooking.IceCubes` per use, 100 ticks, Sapph's own `IceBreaking` sound. Needs power (the
  machine's container `isPowered()`, as vanilla checks fridges); greyed with a tooltip without it.
  Map-placed TK ice machines are left alone.
- **Guard:** inert unless `SapphCooking_B42` is active AND its `SapphCooking.IceCubes` item exists: no
  option, no item, no sound reference.
- **NEW Lua (ours, Community submod):** `media/lua/shared/TimedActions/KBWCommunityMakeIceAction.lua`
  (B42 timed action; `complete()` re-checks and adds the items, so it runs on the server in
  multiplayer) and `media/lua/client/KBWCommunity_IceMachineMenu.lua`. Generated by `ice_machine_ice.py`.
- **Test status:** tested against mocks (lupa, `next = nil`): with / without Sapph, item missing,
  powered / unpowered, map-placed and other buildables. NOT tested in game.

## 59. Raven Creek Buildworks: Simon MD doors + furniture (NEW files 02 / 03) (2026-11-16)
- **Confirmed in game (user, 2026-11-17):** the three hinged doors (Half-Metal Plank Door,
  Reinforced Metal-Plank Door, Secret Entrance (Metal Cabinet)); test bundle Completed. The shipping
  container garage doors are still In Progress.
- **Source:** the B41 Building Menu Simon MD addon (3137092790): its scrap doors, secret entrance,
  garage doors and metal containers, on Raven Creek's copy of the sheets. Recipes are Building Menu's
  at its default sandbox values. Generated by `simonmd_doors_furniture.py`; in the gated submod
  (note 57), so none of it shows without Raven Creek.
- **02 Doors (5):** Half-Metal Plank Door and Reinforced Metal-Plank Door (one "Scrap Doors" card),
  Secret Entrance (Metal Cabinet) (`fixtures_doors_Simon_MD_20`-`31`, hinged doors with open sprites
  and the door-frame check), Shipping Container Doors 3 and 4 wide (`furniture_Simon_MD_72`-`77`, laid out
  like the TikiTown garages: same GarageDoor part numbers).
- **03 Furniture (4 + 4 Reinforced):** Green Military Locker (80, padlockable), Glass Display Counter
  (30), Glass Display Cabinet (60, `furniture_02_Simon_MD_46`/`47`), Military Wall Gun Rack (50, 2 tiles,
  against a wall; faces from the tiles' own attachedW / attachedN + SpriteGridPos, because the addon
  names them the other way round). Each has a Reinforced version (100) on the same card.
- **Costs:** everything uses the addon's own recipes. The four base containers are exempt from our
  half-of-Reinforced rule (note 24; `counter_variants.HALVE_EXCLUDE`, user 2026-11-16), so the glass
  counter and cabinet cost glass panes (`Base.GlassPanel`).
- **Gun rack walk-through (user, 2026-11-16):** the pack's 4 rack tiles carry `solid`. The buildable
  uses our copies without it, in the submod's own small tileset: NEW `KBWRavenCreek.pack` +
  `kbwravencreek.tiles`, `tiledef=kbwravencreek 8174` (free across every installed mod; collision check
  clean). Map copies of the pack tiles keep theirs. The object is `canPassThrough`.
- **Not built:** the Scrap Double Door Gate (sheet not in Raven Creek's copy) and the corrugated roof
  pieces on the furniture sheet (roofing).
- **Secret entrance drew behind its door frame (user, in game 2026-11-16).** Raven Creek ships no depth
  maps for this sheet, so the cabinet (which stands out from the wall) had none and the frame drew over
  it. The buildable now uses our copies `KBWRavenCreek_4`-`7` (closed W / N, open) with a depth map
  (`common/media/depthmaps/DEPTH_KBWRavenCreek.png`, + the minimal `tileGeometry.txt` the depth loader
  needs): vanilla's cell for the single-tile tall shelving whose outline matches best
  (`furniture_shelving_01_41` / `_40`, overlap 0.88 / 0.87), with uncovered art pixels filled from the
  nearest depth. Checked: every art pixel has depth, and the cabinet is nearer than its wall on 100% of
  pixels (median 56-69 steps). Renamed "Metal Wardrobe" -> "Metal Cabinet" (id `door_secret_cabinet`).
- **Gun rack notch (user, in game 2026-11-16, one orientation):** a triangle missing from the top at
  the join between its two squares. The pack art composites cleanly on both walls, so it came from depth:
  the rack copies had the Wall Screen TV's margin (2 steps in front of the wall), and the rack is the
  only wall piece spanning two squares, so the neighbouring square's wall corner won at the join. Now
  12 steps in front (the TV's light-switch margin). Not yet confirmed in game.
- **Fill overlays (user, 2026-11-16):** the standalone Simon MD pack registers "items inside" overlays
  for the gun rack and both glass display pieces (`Simon_MD_WorldFiller.lua`). Raven Creek ships the
  overlay art (`container_overlays_Simon_MD`) but no tiledef or registration for it. Our copies now
  include the overlay tiles for the rack and the Glass Display Counter (`KBWRavenCreek_16`-`27`), and
  NEW `media/lua/server/Items/KBWRavenCreek_ContainerOverlays.lua` registers them for our copies only.
  The Glass Display Counter is now built on copies (`_8` / `_9`) with matched vanilla depth.
  **Not possible:** the Glass Display Cabinet's overlays: Raven Creek's pack lacks 3 of its 4 overlay
  tiles (45-47).
- **Test status:** built and checked; test bundle In Progress. NOT tested in game.

## 58. Reinforced containers held the tile's capacity in multiplayer (2026-11-15) [in handoff-2026-11-16]
- **Player report:** Gray Bookcase (Reinforced) says 100 but holds 52 with Organized, so 40 (the
  tile's `ContainerCapacity`; `d_furniture_bedroom_02_48`-`51`).
- **Cause (Knox Buildworks, multiplayer only):** for `isProp` pieces KBW places the object with
  vanilla `placeMoveableInternal`, which sends it to every client straight away, with the tile's
  capacity. KBW's `container.capacity` (and our `kbwcbContainerCapacity`) then change it on the
  server only, and KBW sends just the modData. Clients keep the tile's number until they reload the
  chunk. Single player has no second copy, which is why every in-game test passed. The server's own
  copy, and the save, hold the right capacity (`ItemContainer` saves it, and
  `createContainersFromSpriteProperties` leaves an existing container alone on load).
- **Affects:** every reinforced container (counters, bookshelves, cabinets...) and the fridge /
  freezer tiers, on servers.
- **Fix (our file, `KBWCommunity_StageProperties.lua`, server only):** wraps KBW's
  `Properties.applyToObject`. After a stage that sets `container.capacity`, `kbwcbContainerCapacity`
  or `kbwcbContainerTypes`, it sends the object's containers to clients with
  `sendObjectChange(IsoObjectChange.CONTAINERS)`, as vanilla's campfire does. The send waits one tick,
  so it always follows KBW's own transmit of the object. Floor pieces and objects removed meanwhile
  are skipped.
- **Already-built pieces:** the server already has 100, so a player sees it after the area reloads
  (walk far away and back, or rejoin). Not checked: a piece picked up and placed again with Pick up
  is re-created from the tile, so it probably gets 40 on the server too unless WE's
  `WorldEssentialsBuildworksPickup.lua` restores the capacity.
- **For the KBW dev (FYI):** the same send after `Properties.applyToObject` belongs in
  `KBWBuildingObject` itself. Every mod using `container.capacity` on a prop has this bug.
- **Test status:** tested against mocks (lupa, `next = nil`). NOT tested in game or on a server.

## 57. Simon MD fencing: please move it back into a submod gated on Raven Creek (2026-11-15)
- **Problem with the current merge:** the 12 fences are in Knox Buildworks Expansion
  (`35_simonmd_fencing.json`), which doesn't require Raven Creek. Without Raven Creek, Knox loads them
  anyway: it logs `Missing sprite 'fencing_Simon_MD_…'`, the 12 entries show in the build menu with
  blank previews, and the server refuses each build (`footprint sprite … is unavailable`, before
  materials are taken).
- **Our submod (renamed, NEW):** `World Essentials - Raven Creek Buildworks`, mod id `RavenCreekKBW`
  (was "Simon MD Buildworks" / `SimonMDKBW`, never shipped). `require=...,RavenCreek_B42`, so it can't
  be enabled without Raven Creek and nothing shows up. It holds the same 12 fences with the same ids
  (`worldessentials.simonmd.*`), so fences already built keep their link. Future Raven Creek pieces
  (its `RCBucho` sheets and the rest of its Simon MD copy) go here too.
- **Please, in Knox Buildworks Expansion:** remove `definitions/35_simonmd_fencing.json`, its manifest
  line, and its translation keys: 14 `IGUI_WESimon_*` in `IG_UI.json`, and the 3 tooltip keys in
  `Tooltip.json` (`Tooltip_KBWCB_FenceHigh` / `_FenceLow` / `_FencePost`). Those 3 tooltip keys are
  also in Community Buildworks, so the text stays available there. We don't track those KBWE files,
  so this part can't show in the compare.
- Until then, the collision check reports the 12 ids twice (KBWE and Raven Creek Buildworks).
- **Coverage:** `TILE_COVERAGE_INVENTORY.md` now has a Raven Creek section (40 sheets, 3904 tiles; we
  build 41 tiles of `fencing_Simon_MD`, file R01). Inventory only, no new buildables yet.
- **Test status:** built and checked. The gate is the standard `require=`; NOT tested in game
  (enable without Raven Creek: the submod should refuse to enable).

## 56. Future Wall Screen TV draws over a light switch on the same wall (2026-11-15)
- **Symptom (user, in game):** the TV draws behind counters correctly (note 44), but a light switch
  on the same wall drew over it.
- **Cause:** the TV's depth sits 2 steps (of 255) nearer than the wall. A vanilla wall switch
  (`DEPTH_lighting_indoor_01` cells 0 / 1) is a slab 9-10.3 steps nearer, so it won.
- **Fix (depth only, `kbw_tilepatch._WALLTV_DEPTH_BIAS_UPPER`):** on rows 93-121 of the TV tile
  (where vanilla switch art is drawn: rows 93-119) the TV and its screens sit 12 steps nearer. Every
  other row stays at 2. A flat 12 would also have put the TV over the back strip of a counter on the
  same square (rows 125-225) and of an upper cabinet above it (rows 2-92).
- **Checked against vanilla depth cells (TVs 205 / 206, both walls):** switch art covered by the TV
  0 -> 288 of 288 px; counter (`fixtures_counters_01` cell 0) and Future upper cabinets (182-185) over
  the TV: unchanged, pixel for pixel.
- Only the depth sheet changes (`common/media/depthmaps/DEPTH_KBWCommunityIceShell.png`). TVs already
  placed get it too. Needs a full game restart.
- **Test status:** CONFIRMED in game (user, test bundle, 2026-11-16). Not a priority: held for the
  next major hand-off.

---

# Hand-off 2026-11-14b (tag handoff-2026-11-14b-sinks-ramps)
Compare: https://github.com/AvaliraL/pz-buildworks/compare/we-baseline-2026-11-14b...handoff-2026-11-14b-sinks-ramps

New baseline `we-baseline-2026-11-14b` = your second 2026-11-14 update (Steam manifest
6371434639292603896). Small update. The main reason is a bug fix for the server:

- **Hand-pump sinks give clean water (note 55).** On the server they still gave Tainted Water.
  The cause is in the engine: Knox builds them like a moved vanilla sink, so the game treats them as
  "moved, needs re-piping". NEW server Lua `KBWCommunity_PumpSinkWater.lua` clears that marker on our
  24 pump-sink tiles only, for new builds and for sinks already built. Confirmed in game.
- **Vehicle ramps (note 53, NEW file 73).** Vanilla B42's drivable `ramps_01`: 20 tiles, one
  storey, four directions, BuildingCraft's layout and cost. One square wide on purpose. Build several
  side by side for a wider ramp. NEW client Lua `KBWCommunity_RampRemove.lua` adds "Remove Vehicle
  Ramp" (with a destroy tool), because nothing in the game could remove a built ramp. Confirmed in
  game: building and removing.
- **Your declined costs are kept (note 54).** Files 40 / 41 / 42 now match your version exactly.
- **Still offered:** file 70 (Future Room fridge tiers) and `common/media/seating.txt`. I'll contact
  you about these separately.
- **Simon MD:** thanks for merging it into Knox Buildworks Expansion (`35_simonmd_fencing.json`,
  identical to ours). Our separate submod is no longer in the repo.

WE update 2026-11-14 (manifest 1762065395283229255): every tracked file unchanged.
WE update 2026-11-14 (2) (manifest 6371434639292603896): merged `handoff-2026-11-14` except
file 70's Future Room fridge tiers, `seating.txt` (MRI bed / wheelchair seats) and
the half-cost itemised recipes on 4 metal pieces (WE keeps `kbwve.extended.metal`). WE also fixed
the StageInfo script-item tooltip bug its own way and respelled the CommunityGrid sprite lists; both
WE-owned files are now in work/ as WE ships them. upstream/ refreshed (previous: upstream_2026-11-14/).
The Simon MD fencing WAS merged, but into Knox Buildworks Expansion
(`definitions/35_simonmd_fencing.json`, all 12 buildables identical to ours, same ids and keys),
not as its own submod.

## 54. Declined costs honoured; fridge tiers + seating still offered (2026-11-14)
- **Half-cost rule (note 24):** the 4 metal pieces WE declined keep WE's `materials:
  kbwve.extended.metal` cost: `community.dirkies.containers.location_community_medical_ddd_01_10`,
  `community.dylan.containers.DylansRandomFurniture03_34` / `_45`,
  `community.tk.containers.fixtures_counters_tk_01_0`. `counter_variants.HALVE_EXCLUDE` skips them.
  Files 40 / 41 / 42 now equal WE (0 differences).
- **Still offered, not dropped:** file 70 (10 Future Room fridge tiers, confirmed in game, note 26) and
  `common/media/seating.txt` (MRI bed / wheelchair seat positions, notes 28 / 31). The user is
  contacting you about these.

## 55. Hand-pump sinks still gave TAINTED water on the server: real cause (2026-11-14)
- **Note 41c was incomplete.** Read from projectzomboid.jar (`IsoObject`): an infinite source's
  fluid is `getInfiniteWaterType()`. It returns Water only if `isUnmovedPipedWaterSource()` (the sprite
  has `waterPiped` AND modData `canBeWaterPiped` is NOT `true`) or the sprite is `camping_01_16` /
  `64`-`67`. Anything else is TaintedWater. 41c assumed "not false", but it is "not true".
- **Who sets it:** Knox Buildworks builds `isProp` pieces through vanilla
  `ISMoveableSpriteProps:placeMoveableInternal`, which sets `canBeWaterPiped = true` on every
  `waterPiped` tile (vanilla's "moved sink, re-pipe it" marker). So every built pump sink counted
  as a moved sink.
- **Fix (NEW, our file, not WE-owned):** `media/lua/server/KBWCommunity_PumpSinkWater.lua`
  (generated by `kbw_tilepatch.write_pump_sink_water_lua`). Server / SP only, for our 24 pump-sink
  sprites only (`KBWCommunityIceShell_48`-`67`, `122`-`125`):
  - wraps `placeMoveableInternal`: after a build or re-place, clears the marker and sends modData;
  - `MapObjects.OnLoadWithSprite`: clears it on sinks already built, when their chunk loads.
  - A sink plumbed to a barrel (`canBeWaterPiped = false`) is left alone. Map and vanilla sinks are
    never touched. The vanilla Plumb option no longer shows on the pump sinks (they need no pipe).
- **Test status:** tested against mocks (lupa, `next = nil`), collision check clean, and CONFIRMED
  in game (user, test bundle, single player, 2026-11-14): pump sinks give Water. Not yet on the server
  (it needs this file in WE).

## 53. Community (KBWCB): vanilla B42 vehicle ramps (NEW file 73) (2026-11-14)
- **Tiles:** vanilla `ramps_01`, defined in `media/tile_definitions/tiledefinitions_b42chunkcaching.tiles`
  (art in `B42ChunkCaching2x.pack`). Four 20-tile runs that each climb one storey: 0-19 rise north,
  24-43 south, 48-67 west, 72-91 east. Every tile has the vehicle physics shape
  (`PhysicsMesh ramp20segment<n><dir>`), `SlopedSurfaceDirection` (the high end) and
  `SlopedSurfaceHeightMin/Max` stepping 5 per tile, plus `solidfloor`. Nothing built them before.
- **Buildable:** `kbwcb.stairs.vehicle_ramp` "Vehicle Ramp (20 Tiles, One Storey)", Stairs > Ramps,
  one card with four faces (N / S / W / E = the high end). Layout copies BuildingCraft's
  `ISBuildRamp` (B42), which places the same 20 tiles in a line. `isProp`, so KBW places plain
  IsoObjects like BuildingCraft does. Generator `vehicle_ramps.py` checks the tile props it relies on.
- **Top end:** BuildingCraft can also delete the floor one storey up along the run; KBW has no such
  step. The top of the run needs open air above it and a floor to drive onto.
- **Cost:** BuildingCraft's: 30 stones, 20 stone blocks, 4 full concrete buckets (16 uses), club
  hammer, Masonry 2. Tooltip `Tooltip_KBWCB_VehicleRamp` (new).
- **Width:** one square wide, the same as BuildingCraft (its `ISBuildRamp` has no width option).
  Kept on purpose (user, 2026-11-14): players build strips side by side for a wider ramp.
- Built and synced (collision check total 0). Building CONFIRMED in game (user, test bundle,
  2026-11-14).
- **Removing (found in that test: a built ramp could not be removed).** Nothing in the game can:
  vanilla `ISDestroyCursor:canDestroy` only destroys a `solidfloor` object above ground (`z > 0`),
  KBW's dismantle needs an `IsoThumpable` (the ramp tiles are plain props), and `ramps_01` has no
  `IsMoveAble`. BuildingCraft has the same gap and ships its own "Delete Ramp" option.
  - **Fix (NEW, our file):** `media/lua/client/KBWCommunity_RampRemove.lua` (generated by
    `vehicle_ramps.write_ramp_remove_lua`). Right-click a ramp tile that Knox Buildworks built
    (`modData.KBW`) -> "Remove Vehicle Ramp" removes the whole 20-tile strip. It needs one of
    vanilla's destroy tools (sledgehammer, stone maul, club hammer, pickaxe); without one the
    option is greyed with a tooltip. Map ramps and BuildingCraft ramps never get the option.
  - Removal works like BuildingCraft's: `sledgeDestroy` in multiplayer, a direct remove in single
    player. No materials are returned.
  - **Test status:** tested against mocks, then CONFIRMED in game (user, test bundle, 2026-11-14).

# Hand-off 2026-11-14 (tag handoff-2026-11-14-blackwood-lights-simon)
Compare: https://github.com/AvaliraL/pz-buildworks/compare/we-baseline-2026-11-14...handoff-2026-11-14-blackwood-lights-simon

New baseline `we-baseline-2026-11-14` = your 2026-11-14 World Essentials update (Steam manifest
8319602489478308039). It includes `handoff-2026-11-12-ladders-tvs` and part of
`handoff-2026-11-13-rugs-signs-sinks`: the ice-shell art and depth, the TV screen list, file 67 at
that version. We checked every file you changed against our hand-off tags. There were no edits of
your own to merge, so nothing of yours is overwritten.

**This compare also carries what the update did not take from the two 2026-11-13 hand-offs:**
- TikiTown rugs (file 48) and Ranger Station signs (file 49): notes 39 / 40.
- The Future Wall Screen TV fixes (file 67 + ice-shell tiles 205-254): note 44.
- The other 2026-11-13 items (neon signs as real lights, clean pump-sink water): notes 41c / 43.

**New since then (all tested in game unless the note says otherwise):**
- 45 upper counters walk-through; 46 container capacities (tile's own type / capacity, e.g. pallets 90)
- 47 tterika tile floors (TikiTown file 50); 48 tterika storefront glass walls + door frames (file 51)
- 49 NEW submod "World Essentials - Simon MD Buildworks" (`SimonMDKBW`, requires Raven Creek): scrap fences
- 50 tterika lighting (file 52): lamps, wall lights, exit sign, street and traffic lights, lamp post
- 51 Community Blackwood one-offs (file 68); 52 Monitoring Station / Bank as working TVs (file 69)
- 42 StageInfo tooltip fix (`hasModData` on script items)
- 41 / 41b are test-bundle-only experiments (furnaces): not part of WE, nothing to merge.

**WE-owned files changed (in `World Essentials (base, our files only)`, please merge by hand):**
`KBWCommunity_TableTop.lua` (Blackwood table-top sprites, note 51) and `KBWCommunity_TVScreens.lua`
(Wall Screen TV 205 / 206, note 44; Monitoring TVs 264-269, note 52).

(2026-11-14, user: everything outside the experimental group is Completed in the test bundle.)

## 52. Community: Monitoring Station + Monitoring Bank as working TVs (NEW file 69) (2026-11-14)
- **Source:** vanilla `security_01`. Monitoring Station = "Terminal" 0-3 (Facing S / E / N / W, two
  angled screens); Monitoring Bank = "Monitors" 4-5 (wall objects, Facing S / E, four screens).
  Generated by `monitoring_tvs.py`.
- **Copies:** `KBWCommunityIceShell_264..269` (station S/E/N/W, bank S/E) = vanilla art + props with
  the TV flags our working TVs use (`signal=tv`, `IsoType=IsoTelevision`, `TV`,
  `CustomItem=Base.TvWideScreen`; no `CanScrap`). Each has its own screen frames at +16 / +32 / +48
  (280-285, 296-301, 312-317), the layout `IsoTelevision.setupDefaultScreens` fills from, like the
  Wall Screen TV (note 44). Screens are drawn on all four station facings (the angled screens show
  from every side; `isFacing` only decides who counts as watching).
- **Generated screens:** found in the art (the pale green-grey glass), one quad per screen: the
  smallest parallelogram along the isometric directions that holds it. Vanilla's three TV screen
  frames are warped onto each quad and masked to the glass, so the bezel and rounded corners stay.
- **Depth:** vanilla's own `DEPTH_security_01` cell for each copy and its screen frames.
- **WE-owned file changed (please merge by hand):** `KBWCommunity_TVScreens.lua` (base folder),
  SCREENS table gains the six TVs (264-269) with their screen frames.
- **Cost:** the Dylan CRT TV's recipe (file 53) per screen plus casing metal, Popular Mechanics: Home
  Appliances gate (or Electricity 4). Station: 12 electronics scrap, 4 wire, 2 sheet metal, 2 small
  sheet metal, 4 screws, Electricity 3. Bank: 24 / 8 / 2 / 4 / 4, Electricity 4, against a wall.
- Built and synced (collision check total 0). CONFIRMED in game (user, test bundle, 2026-11-14).

## 51. Community: Blackwood one-offs (NEW file 68, 15 pieces) (2026-11-14)
- **Source:** Community pack `Blackwood.tiles` (sheets blackwood3 / 5 / 6 / 7). Names are the pack's
  CustomNames with the typos fixed. Generated by `blackwood_props.py`.
- **Pieces:**
  - Cosplay armour stands (blackwood3 14 gold, 15 trooper): walk-through floor pieces, one "Cosplay
    Armor Displays" card. Raccoon Figure cost (file 58).
  - Cosplay Squid Poster (blackwood3 17), Dartboard (blackwood5 16), Ye Ol' Winchester (blackwood5 17):
    wall pieces, walk-through, poster-style cost.
  - Table-top pieces (IsTableTop + IsSurfaceOffset, Surface 34), static decorations: Speedy Blue
    Hedgehog (5_40), Ocarina of Time (5_44), Shield of Hyrule (5_45), Gadget Figurine (6_60), Halo
    Helmets / Alien Gun / Needle Guns (7_24 / 25 / 26), Kermit the Murderer (7_61).
  - Zora Amulet Lamp (5_47): a table-top lamp (Lighting > Table Lamps), tterika table-lamp cost
    (file 52). Needs power like any lamp.
  - Red Suss Figure (7_32): walk-through floor figure.
  - Not built: the green Kokiri amulet (5_46).
- **Our copies (no new tiledef, `mod.info` unchanged):** in the existing ice-shell tileset (8181).
  Blackwood ships no depth maps, so the copies have none either.
  - `KBWCommunityIceShell_256..260`: mirrored second facings (pack art flipped left-right, attached
    flag swapped N<->W, new Facing) for the armour stands, poster, dartboard and rifle.
  - `261`: the squid poster's west face, unflipped with `Facing E`. The pack tile has `attachedW` but
    `Facing N`; vanilla's `ISMoveableSpriteProps` picks the wall from Facing (N = a south wall), so the
    pack tile was refused on a west wall (in game, 2026-11-14).
  - `262` / `263`: the armour stands' east faces, unflipped. Every armour copy (256 / 257 / 262 / 263)
    drops the pack's `solid`: WE's `applyPartFlags` makes any solid sprite block, and they should not
    (in game, 2026-11-14). The pack tiles are untouched, so map-placed armour stands still block.
- **Zora amulet is a lamp only (user, 2026-11-14):** the pack tile is a light switch (`lightswitch` +
  blue `lightR/G/B`) and also a `Storage 100` container. KBW makes any light-switch sprite a native
  `IsoLightSwitch` (`NativeObjectFactory` "lightSwitch"), which never creates the tile's containers,
  so a built one had no storage although the menu said 100. The definition now has no container.
- **WE-owned file changed (please merge by hand):** `KBWCommunity_TableTop.lua` (base folder),
  SPRITES table gains the 9 table-top sprites above (blackwood5_40/44/45/47, blackwood6_60,
  blackwood7_24/25/26/61). Without it they float at counter height on the floor.
- **Collision check:** total 0 (7 known shared tooltip keys, unchanged).
- **Test status:** CONFIRMED in game (user, single player, test bundle, 2026-11-14), all 15 pieces
  including the fixes above. Note: new tiles in a texture pack only appear after a full game restart
  (the copies 261-263 showed no art until then); a save reload is not enough.
  Completed in the test bundle.

## 50. TikiTown: tterika lamps, street lights and traffic lights (NEW file 52) (2026-11-14)
- **Sheets:** `lighting_indoor_tterika_01` and `lighting_outdoor_tterika_01`. No Building Menu or
  BuildingCraft addon covers them, so the pieces come from the tiles' own flags and art. Nothing
  built them before. Generator `tikitown_lighting.py`; it checks the tile flags it relies on.
- **Setup and cost:** copies KBW VE's lamps: native `lightSwitch`, VE's basic light materials, a
  screwdriver, Electricity 4, and the Popular Mechanics: Lighting gate (or Electricity 5).
  - Floor lamps add 1 metal pipe; the two-storey lights and the lamp post add 2.
  - Tooltips use KBW VE's own lamp keys, plus new `Tooltip_KBWCB_StreetLight` / `_TrafficLight`.
- **Indoor (20 pieces):**
  - 7 floor lamps
  - 8 table lamps (4 facings each, table-top)
  - Gold and Gold Beige wall lamps
  - fluorescent wall lamp, long (2 tiles) and short
  - exit sign (2 tiles)
- **Outdoor (6 pieces):**
  - Victorian lamp post
  - "OPEN" neon sign: on the pack tiles first (user). If WE builds it as a plain prop, like the
    18+ / GIRLS neon, it will need our own copy.
  - Street Light (single arm, pole 16) and Double Street Light (pole 17)
  - Traffic Light 1 / 2 (pole 16)
- **Two-storey poles (user):**
  - The lower half is never a piece of its own.
  - Built like WE's own pole lights (`06_furniture.json`): two layers, pole on the square and head
    one storey up, with `nativeObject.poleSprite`, so only the head becomes the light.
  - The pole tiles have no solid or car-stopping flags, and the piece isn't thumpable
    (`canPassThrough`, `blockAllSquare: false`), so players and cars should pass through.
- **TikiTown tile patch (`kbwtikitown_tterika.patch`), additive:**
  - Traffic-light heads 12-15 / 20-23 had no light. They become yellow street lights (255/255/0,
    vanilla LightBulbYellow's colour, radius 6), and their recipe takes a `Base.LightBulbYellow`.
  - `HasLightOnSprite` is added to every tile with art on the pack's `*_on` sheets (outdoor 6-13 and
    22-31; indoor 0, 4-13 and 16-61). Vanilla lamps have this flag, and without it the game never
    shows `<sheet>_on_<i>` when the light is on.
  - The patch also applies to map-placed copies of these tiles.
- **Not built yet:** the pole-top lamp heads 24-31 (they float above the pole tops, mounting unclear).
- Built and synced to `work/` (collision check total 0). NOT yet tested in game.
- **Rework after the in-game check (user, 2026-11-14): lights on our own copies.** New tilesets
  `KBWTikiTownLights` + `KBWTikiTownLights_on` (lit art, same index; the game shows
  `<tileset>_on_<index>` for a lit `HasLightOnSprite` tile), appended to the TikiTown copy tiledef
  `kbwtikitown_walloverlays` (8179). No new tiledef, `mod.info` unchanged. Map-placed tiles are not
  touched (user).
  - Lamp post, poles, street and traffic heads (copies 0, 8-23): no `streetlight` flag. Vanilla lights
    a streetlight tile only at night and only on grid power (`LightingJNI.checkLights`), never on a
    generator, and skips the switch click; the user wants them to work like player-built lamps.
    Traffic heads carry their yellow light (255/255/0, radius 6) on the copies.
  - Every outdoor copy has `BlocksPlacement`: KBW refuses a build on a square that already holds a
    BlocksPlacement sprite (`Placement.lua`), so pole lights no longer overlap (user: no overlap).
    It does not block movement; players and cars still pass the poles.
  - Long fluorescent lamp (copies 40-43): the game links a multi-tile light (one toggle, both halves)
    only when every tile in its GroupName + CustomName + Facing group has `SpriteGridPos`
    (`IsoWorld.LoadTileDefinitions`). The pack's long lamp shares its group with the short lamp
    (60 / 61, no SpriteGridPos), so its halves never linked; the exit sign's group is complete, which
    is why it linked (user saw it). In our tileset both groups are complete (checked).
  - Exit sign (copies 32-35): no depth, like the long lamp (which draws fine). The pack's exit-sign
    depth cells put one half behind its wall.
  - Depth: the outdoor copies reuse Drazion's assignments (vanilla `lighting_outdoor_01_*`).
  - Tile patch: the traffic-head light and the outdoor `HasLightOnSprite` entries are removed (they
    changed map-placed lights); only the OPEN neon sign (6 / 7, pack tiles) keeps `HasLightOnSprite`.
    The indoor lit-sprite entry is unchanged.
  - Lights built before this change keep the pack tiles: rebuild them to test.
  - Built and synced (collision check total 0). NOT yet tested in game.
- **Second pass (user, in game 2026-11-14: lamp post clicks but never lights; the two-storey lights
  can't be interacted with):**
  - Outdoors (no map room) vanilla `IsoLightSwitch.setActive` returns at once unless the light is
    modifiable, and the constructor sets `canBeModified` only for a tile with a light colour AND
    `IsMoveAble`. Every outdoor light copy now has `IsMoveAble`.
  - The head sits one storey up, out of reach of the ground context menu (BuildingCraft's
    `ISBuildTwoLayersLight` builds it the same way and has no toggle path either). Each head now has
    its own pole copy (`KBWTikiTownLights_48..61`), and the pair is one 2-level sprite grid
    (`SpriteGridPos 0,0` + `SpriteGridLevel 0 / 1`, a group of its own, e.g. "Street West Light").
    The pole is a light switch too (same colour, `LightRadius 1`, so not a room switch); vanilla's
    toggle switches every light in the grid (`switchLight` -> `getSpriteGridObjects`, which walks the
    grid levels). `nativeObject.poleSprite` is dropped from these definitions.
  - Built and checked (14 pole/head grids, no broken grid groups).
  - **In game (user, 2026-11-14):** the Victorian lamp post works (lights, click). The two-storey
    lights toggle by right-clicking the lit head. A test-only probe showed the earlier "can't
    interact" clicks never landed on the pole's own square: the game picks objects by the floor
    square under the cursor, and the tall pole art reaches over the squares behind it. The pole
    switch only answers at its base. Power note: these lights have no `streetlight` flag, so (as for
    any player-built lamp outdoors) they run on a generator, not on grid power
    (`IsoLightSwitch.hasElectricityAround`).
- **Test bundle only: street / traffic lights switched every lamp nearby (user, in game 2026-11-14).**
  Not a WE bug. The `poleSprite` guard that keeps the pole from becoming a light lives in WE's Knox
  Expansion (`WorldEssentialsKnoxConstructionSafety.lua`, `Factory.resolve`), and the test bundle runs
  without WE. Plain KBW made the pole (16 / 17, no `lightR`) an `IsoLightSwitch` too. KBW's
  `World/LightSwitches.lua` treats a KBW-built switch with no `lightR`, on a square with no map room,
  as a room switch, so toggling the pole toggled every wired lamp in the open area (up to 12 squares).
  The lamps have `lightR`, so they only switch themselves. Fix: the test bundle ships
  `lua/server/KBWTest_PoleLightGuard.lua` with WE's rule (tested against mocks with `next = nil`).
  Nothing changes in WE. Lights built before the fix keep their pole switch: rebuild them to test.


## 49. NEW submod "World Essentials - Simon MD Buildworks" (mod id `SimonMDKBW`): scrap fences (2026-11-14)
- **Why a new submod (user):** Simon MD's tiles get their own submod, requiring Raven Creek
  (`RavenCreek_B42`). Raven Creek bundles Simon MD's tiles as `LCB42_SimonMDsTiles` (tiledef 3333).
  A version for the standalone B42 Simon MD pack (2852704777) may follow if the server adds it.
- **Raven Creek's copy vs the standalone pack** (checked, `pz_craft_loops/_simon_compare.txt`):
  - It defines 36 of the standalone pack's 205 sheets, with the same names, indices and tile
    properties.
  - The only difference: `decoration_Simon_MD` 60-63 and 88-91 lose `SpriteGridPos`.
  - All 5,869 of its textures are pixel-identical to the standalone ones.
  - It carries art for 54 more sheets that it doesn't define.
  - Both register tiledef id 3333, so the two must not be enabled together.
- **Files:**
  - builder `build_simonmd_mod.py` (sources `zomboid/simonmd/*.json`, canonical build
    `zomboid/simonmd/mod_build`, synced to `work/World Essentials - Simon MD Buildworks`)
  - generator `simonmd_fencing.py`
  - The proposed `mod.info` is written once into the new work folder:
    `require=WorldEssentials,KnoxBuildworks,KnoxBuildworksVanillaExpanded,RavenCreek_B42`.
    It's the WE dev's to adjust.
- **Content:** `01_simonmd_fencing.json`, 12 pieces on `fencing_Simon_MD`, in two cards
  ("Scrap Fences 1 / 2").
  - Each card has a high fence, high fence post, low fence, low fence post, and high / low fence
    "(Back)" (brace on the other side).
  - Pieces and costs come from the B41 Building Menu Simon MD addon (3137092790), run in
    `map_buildmenu_addons`' Lua sandbox, at Building Menu's default sandbox values.
  - High fences: 9 planks, 5 sheet metal, 4 metal bars or pipes, 10 screws, 6 nails, blowtorch 6,
    welding rods 3; welding mask, screwdriver, hammer, saw; MetalWelding 7, Woodwork 9.
  - Low fences and posts: 4 planks, 3 sheet metal, 2 bars or pipes, 8 screws, 4 nails, blowtorch 2,
    rods 1; welding mask, hammer, saw; MetalWelding 4, Woodwork 4.
  - Fences are 2 tiles wide, in the same layout as Building Menu's 2-tile fences in KBW VE. Posts
    are pillars; their tiles have no properties in the pack.
  - Not built: the addon's Scrap Double Door Gate (`fixtures_doors_fences_Simon_MD`, which Raven
    Creek's copy doesn't define).
- **Test bundle:** now also requires `RavenCreek_B42` (category "Simon MD - In Progress").
- **Checks:** collision check total 0. The 3 new "duplicated" keys are the shared fence tooltip
  keys (`Tooltip_KBWCB_FenceHigh/Low/Post`) with the same text as in the Community submod.
- Built and synced to `work/`.
- **Confirmed in game (user, 2026-11-14):** all 12 scrap fence pieces work. They're Completed in
  the test bundle.

## 48. TikiTown: storefront glass walls + door frames, 7 tterika sheets (NEW file 51) (2026-11-14)
- **Sheets:** `walls_commercial_tterika_01/02/03/04/05/07/08`, one frame colour each: Black, Maroon,
  Gray, White, Green, Blue, Red. All seven have the same tile flags at every index (the generator
  checks this). Nothing built any of their tiles before.
- **Layout:** BuildingCraft's "Erika's tiles" addon, which covers 04/05/07/08 as Erika sheets.
  - **Glass styles (8 per sheet):** bases 24, 40, 48, 64, 72, 88, 96 and 112. Each is a card with:
    - the pane: W base, N base+1, can be smashed
    - the corner (base+2)
    - the post (base+3)
  - **Door frames (8 per sheet, one card):** 4 single frames (0/1, 2/3, 4/5, 6/7) and the
    double-door frame halves (left 8/10, right 9/11; with a glass transom, left 12/14 and right
    13/15). Each half is a one-tile door frame, as the addon builds it.
  - **Not built (as in the addon):** smashed (+4) and glass-removed (+8) states, and tiles 16-23
    (thin trim and overlays).
- **Setup and cost** copy our shipped storefront glass (`26_tikitown_glass_accurate.json`):
  - pane: `dontNeedFrame` + `providesWindowFrame` + the `windowGlass` onCreate, with
    `cornerSprite` / `pillarSprite`
  - vanilla B42 metal window frame cost: 3 small sheet metal, 4 blowtorch uses, MetalWelding 3
  - door frames: same cost with `isDoorFrame` + `canPassThrough`
  - The addon's wood cost (2 planks + 4 nails, Woodwork 4) isn't used: these are metal storefront
    frames, and our existing glass walls use the metal frame cost.
- **Size:** 224 buildables (7 x 32), with ids `worldessentials.tikitown.commglass.<sheet>_<piece>`.
- **Tooltip pass:** `name_tooltip_pass.piece_type` now lets an explicit `pillar` / `corner`
  `pieceClass` win over "window" in the name. This affects no earlier piece (checked: 0 others).
- Built and synced to `work/` (collision check total 0). NOT yet tested in game.

## 47. TikiTown: six tterika tile floors WE doesn't build (NEW file 50) (2026-11-14)
- **Source:** the BuildingCraft (B42) "Erika's tiles" addon. Drazion's `*_tterika_*` sheets are
  copies of Erika's tiles at the same indices. At every index the addon uses, the tterika copy
  has art and the tile flags the piece type needs (`buildingcraft_b42_inventory.py`). The addon
  builds `floors_interior_tilesandwood_tterika_01` 4, 5, 6, 11, 13 and 14 as floors. WE's
  `20_tikitown.json` builds the rest of that sheet's floors but not these six.
- **New file** `50_tikitown_tile_floors.json` (`tikitown_tile_floors.py`):
  - 4 Blue Diagonal Tiles, 5 Red Diagonal Tiles, 6 Orange Diagonal Tiles
  - 11 Blue Tiles, 13 Dark Blue Tiles, 14 Red Tiles
  - The pack names both 11 and 13 "Blue Tiles"; 13 is darker, so it's renamed.
- **Setup:** each is a copy of WE's own buildable for the nearest floor on the same sheet (7 Beige
  Diagonal Tiles, 12 Pink Tiles): placement `floor`, subcategory "Tile Checkered Large", and cost
  (mason's trowel, 1 concrete use, 2 clay tiles, Masonry 1). They sit with WE's floors in the menu.
  - BuildingCraft's cost (1 plank + 1 nails, Woodwork 4) isn't used: it doesn't fit ceramic tiles
    and would differ from the 60+ WE floors on the same sheet.
  - Ids `worldessentials.tikitown.floors_interior_tilesandwood_tterika_01_<i>`. The generator fails
    if WE ever builds one of these tiles itself.
  - New tooltip type `Tooltip_KBWCB_Floor`.
- Built and synced to `work/` (collision check total 0). NOT yet tested in game.

## 46. Container capacities lower than the tile's own (bug report dated 2026-11-08, fixed 2026-11-14)
- **Report:** a crafted "Pallet of Green Military Cases" holds 25 instead of 90. Placing one with
  debug gives 90, and one player-built pallet showed 90.
- **Cause:** our addon transpiler gave every addon "Crates" piece the generic `smallcrate` 25 and
  ignored the tile's own container. KBW sets the definition's capacity on the built object, while
  debug or moveable placement uses the tile's `ContainerCapacity` (90). The one correct pallet was
  probably picked up and placed again. That's a guess, not confirmed.
- **Audit:** `pz_craft_loops/container_capacity_audit.py` writes
  `zomboid/communitytilepack/CONTAINER_CAPACITY_AUDIT.md`. 16 buildables had a definition below
  their tile. The user chose to raise all 16 to the tile's container type and capacity
  (`fix_container_caps_to_tile.py`, which edits deliverables 40 / 41 / 42):
  - Pallet of Green / White Military Cases: `StackedAmmoPallet` 90 (was smallcrate 25)
  - Green / White Military Case: `locker` 30 (was smallcrate 25). Stacking is unchanged.
  - Oak / Dark Display Cabinet, Glass Display Cabinet, Hutch (6): `wardrobe` 25 (was dresser 20)
  - Dark Metal Shelving: `shelves` 80 (was locker 40)
  - In-Wall Bookshelf, Wooden / Metal Bookstore Shelf: `shelves` 40 (was 20)
  - Red Toolbox Cabinet: `StandingToolbox` 75 (was locker 40)
  - Large Cardboard Box: `crate` 30 (was smallcrate 25)
  - The Reinforced versions keep 100.
- **Already-built pieces:** they keep their old capacity until rebuilt, or picked up and placed again.
- Definitions above their tile (59, e.g. the Military Crate Cases at 100 and the trash cans) are
  deliberate and unchanged.
- Built and synced to `work/` (audit: 0 lower).
- **Confirmed in game (user, 2026-11-14):** the pallet now builds with 90.

## 45. Dirkie upper counters blocked movement (2026-11-13)
- **Symptom (user):** some of our upper counters block movement.
- **Cause:** the pack gives these tiles `solidtrans`. WE's `KBWBuildingObject.applyPartFlags` sets
  `canPassThrough = false` for any sprite with `solid` / `solidtrans`. A vanilla overhead cabinet
  has neither. The ones that didn't block (Future upper cabinets, Red Wall Cabinet) never had it.
- **Affected (file 35 and file 40):**
  - `d_furniture_kitchen_01` 0-7, 112, 113: the Dirkie "Swikea" upper counters (attached, own
    container).
  - `edit_ddd_RUS_fixtures_counters_03` 0-63: the RUS wall cupboards (8 colours).
- **Fix:** `solidtrans` is added to our runtime removals in `KBWCommunity_TileFixes.lua`, the same
  mechanism as the walk-through Dylan wall TVs.
  - `d_furniture_kitchen_01`: without it, WE builds them like the Future upper cabinets: a moveable
    wall prop plus the definition's properties.
  - `fixtures_counters_03`: these have no attached flags, so they stay on WE's thumpable path, now
    with `canPassThrough`.
  - This also applies to map-placed copies of these tiles.
- **Already-built pieces:** a built thumpable stores `canPassThrough` when it's built, so old ones may
  keep blocking until picked up and placed again, or rebuilt.
- Built and synced to `work/` (collision check total 0). NOT yet tested in game.

## 41. EXPERIMENT: fuel-fired furnace on B42's unused machine path (TEST BUNDLE ONLY, not for WE) (2026-11-12)
- **Vanilla furnaces:** `Blast_Furnace` (the Advanced Furnace) is a plain CraftBench. Every smelting
  recipe lists its charcoal as an ordinary input. Recipe counts: PrimitiveFurnace 7, Furnace 12,
  AdvancedFurnace 17; 29 of the 36 use charcoal.
- **Dead end: a tank on a bench.**
  - `CraftBench` `fluidInputChannels` / `energyInputChannels` are parsed but referenced nowhere else
    in the jar.
  - `CraftBench.getResources()` is a stub (`return new ArrayList()`).
  - Handcrafting only takes fluid from fluid-container items.
- **The implemented path: an automated machine.**
  - Component `CraftLogic` (also `FurnaceLogic`, `MashingLogic`) plus a `Resources` component.
  - These are registered ComponentTypes, and their systems are registered in `GameEntityManager`.
  - `CraftLogicSystem.start` -> `CraftRecipeData.consumeInputs(resources)` -> `consumeInputFromResources`,
    which switches on Item / Fluid / Energy.
  - UI: `ISCraftLogicPanel` + widgets, and `ISFluidSlot` -> `ISFluidTransferUI`, so players can pour
    into a fluid slot.
  - Vanilla only uses `DryingCraftLogic`.
- **Prototype:** `pz_craft_loops/fuel_furnace_proto.py`, wired into `build_merged_test_mod.py`.
  - Script `media/scripts/KBWCommunity_FuelFurnace.txt`: module KBWCommunity, entity `Fuel_Furnace` on
    the vanilla Blast Furnace art and cost, with its own xuiSkin style.
  - Resources: `craft_inputs` = `Item@Input@4` + `Fluid@Input@20`; `craft_outputs` = `Item@Output@4@StackAny`.
  - `CraftLogic`: Manual start.
  - One recipe: vanilla ExtractSteelFromSmallItem with `fluid 0.5 [Petrol]` instead of 2 charcoal.
  - Buildable `kbwcb.experimental.fuel_furnace`: one `entityCompat` stage, under "Community - In
    Progress / Experimental".
- **Unverified until in game:**
  - the standalone `fluid` input line (vanilla only uses the item-attached `-fluid`)
  - the unfiltered fluid slot
  - machine time units
  - multiplayer sync
- **Test status:** built and checked statically (script braces balanced, buildable present, nothing in
  WE work). NOT tested in game.
- **First in-game load crashed** (console.txt):
  - `Sprite 'crafted_02_11' is duplicate. entity script: Fuel_Furnace` (SpriteConfigManager). A sprite
    can belong to one entity only. That was a script load error, so the world refused to load.
  - Also `XuiSkin 'KBWCommunity.default' ignored, skin needs to be module Base`.
- **Fix:**
  - The entity now uses its own copies, test-bundle-only tileset `KBWFuelFurnaceProto`
    (tiledef `kbwfuelfurnaceproto` 8177, free across installed mods): copy j = crafted_02_(8+j) with
    vanilla props, depth from the crafted_02_8 cell as vanilla assigns it.
  - The xuiSkin block moved into its own `module Base` section of the script file.
  - Lesson for any entity work: never put a pack or vanilla sprite in an entity SpriteConfig. Use
    copies (it would also claim every map tile of that sprite).
- **Second run: the world loaded, but clicking the furnace threw an error.** The machine window opened
  (so CraftLogic is live), then vanilla `ISWidgetCraftLogicInputControl.lua:64` threw
  IndexOutOfBounds. That widget makes one item slot per recipe input, fluid inputs included.
  - Fix: one `Item@Input` per recipe input (2).
  - Also found: vanilla never shows a Resources fluid slot in the machine window
    (`ISCraftLogicPanel:createFluidSlotPanel` is defined but uncalled). The panel itself is complete:
    `ISFluidSlotPanel` -> `ISFluidSlot` -> Transfer -> `ISFluidTransferUI` on the resource.
  - New test-bundle Lua `KBWCommunity_FuelFurnaceUI.lua` (client) wraps
    `ISWidgetCraftLogicInputControl.createDynamicChildren`. It adds that panel in the input column's
    unused tools spot (`inputTools`, laid out by vanilla's own calculateLayout), only when the input
    group has Fluid@Input resources (no vanilla machine does).
  - Checked: Kahlua-safe grep, Lua syntax with `next = nil`. NOT tested in game.
- **Third run (a newly built furnace): still "Index 1 out of bounds for length 1".** Two identical
  `Item@Input@4` lines in a Resources group collapse into one slot (the script parser keeps one of
  duplicate value lines).
  - Fix: every slot line must differ (`Item@Input@4` + `Item@Input@2`).
  - Fourth run: **the machine window works** (2 item slots, the fuel bar, Craft / Cancel, timer,
    In Progress / Done). Two errors repeated every frame:
    - `ISItemSlot.lua:157`: vanilla gives the fluid input an item slot, and its preview asks for a
      possible item. Our hook now sets `showPreviewItem = false` on slots whose input is a fluid.
    - `ISLabel.lua:89`: ISGroupBox's default title label uses textColor `{1,1,1,1}`, but ISLabel
      reads `.r/.g/.b`. The panel now gets title "Fuel" and an r/g/b/a colour. The label error
      aborted drawing the panel, which is likely why Transfer / Clear were missing (their xui
      styles exist).
  - Fifth run: the window was clean (no errors) and the "Fuel" panel drew, but it had no Transfer /
    Clear buttons. The default skin's base `ISFluidSlot` style (xs_ISFluidSlot.txt) sets
    `enableTransfer = false` and `enableClear = false`, making a read-only gauge. Fix: the slots use
    vanilla's `S_FluidSlot_Editable` style, and the panel uses `S_FluidSlotPanel_Inputs`.
  - **Sixth run: crafting works end to end** (user confirmed): pour petrol in with Transfer, load
    the item, press Craft, and it drains the fuel and makes the output. The engine route is proven.
  - Recipes reworked (user: "require a crucible to output the liquid into"):
    - B42 has no molten-metal fluids. Molten metal is a filled crucible item (CeramicCrucible_Steel /
      _Iron, drainable, uses = units), which every casting recipe consumes. So there is no internal
      molten tank.
    - Generated from vanilla's own 11 charcoal Smelt* recipes (copper ore + iron / steel, smaller to
      large): crucible in, filled crucible out via their itemMapper and Java
      `RecipeCodeOnCreate.smeltIronOrSteel*` (it adds the units; the character is unused).
    - Charcoal becomes Petrol at 0.25 L per charcoal, as the last input. The tongs (mode:keep) are
      dropped.
    - Slots: `Item@Input@1` (crucible), `@10` (metal), `@2` (the fuel input's placeholder slot) +
      `Fluid@Input@20`.
    - Not ported yet: Extract* (keep a crucible as a tool) and Cast* (keep a mold), because kept tools
      don't work in machine slots.
  - Also: a placed machine keeps the resources it was built with. Changing the script does not
    update built ones. Before shipping, the slot layout must be final (or old ones need a Lua
    fix-up).
  - **v2: integrated molten tanks** (user: one built-in tank per crucible material = iron, steel,
    glass; 100 per type; player picks the pour amount, with a fill-all option). Built and checked
    only, NOT yet tested in game:
    - New fluids `KBWMoltenIron` / `KBWMoltenSteel` / `KBWMoltenGlass` (module Base, Industrial,
      Fluids.json names). Each has a `fluidFilter <Fluid>Filter { filterType = whitelist, fluid = X }`.
      The syntax was read from `FluidFilterScript.readBlock`: a filter name without a module resolves
      in Base, and a modded fluid's id is its bare name.
    - Tanks: `Fluid@Output@100@KBWMolten*Filter@null@null` in the output group. Inputs:
      `Item@Input@10`, `Item@Input@1`, `Fluid@Input@20` (petrol).
    - 13 recipes generated from vanilla's crucible recipes: 11 Smelt*, ExtractIronFromIronOre (12),
      MeltSand / MeltGlass (4). Charcoal becomes petrol. The crucible, tongs and startfire are dropped.
      The output is `fluid N [KBWMolten*]`, where N is the units vanilla's OnCreate adds. Copper ore
      is left out: it does not use a crucible.
    - A full tank blocks a recipe on its own (`CraftUtil.findResourceOrEmpty` skips full tanks, or
      tanks with too little free space). But a tank can't feed a recipe input: that function accepts
      only IO == Output for outputs, and CraftLogic passes the input and output groups separately.
      So the pour is Lua. The molten tank's vanilla Transfer button (`ISFluidSlot.onTransferFluids`
      hook) opens a menu of the player's crucibles: "Fill (+N)", then +1/2/4/8/12. A timed action
      sets the crucible's uses to litres poured, and empty crucibles turn into the filled type.
      Clear (vanilla `ISFluidEmptyAction`) dumps a tank.
    - Single player only: the pour changes the tank and the inventory locally, with no MP sync.
    - Old furnaces must be rebuilt: the resources changed.
  - In-game fixes, 2026-11-13:
    - Recipe OUTPUT lines take the bare fluid name (`fluid 4 KBWMoltenIron`). The bracketed form
      stopped world load with "Fluid not found: [KBWMoltenIron]".
    - Vanilla machines only load or start as many items as they have free ITEM output space. That
      comes from `ISCraftLogicPanel.ItemSlotAddItems` and `CraftLogic.willOutputsAccommodate`,
      built for drying racks. With only fluid outputs nothing could be loaded and Craft did
      nothing. Fix: an `Item@Output@20@StackAny` slot (headroom; it also receives the empty sacks).
    - The engine never applies a Resources line's fluid filter, so molten fluids went to the first
      empty tank. Recipe output does respect the tank container's whitelist, so the Lua sets
      `FluidContainer:setWhitelist(FluidFilterScript:getFilter())` per tank when the window opens.
    - The whitelist alone does not route. `CraftUtil.findResourceOrEmpty` records the first EMPTY
      tank before checking `canAddFluid`, and returns it unless a tank already holds the fluid. With
      iron in the Iron tank and Steel empty, glass was always aimed at Steel, refused, and the craft
      couldn't start. So each molten tank keeps a 0.01 L seed of its own fluid, and the engine then
      picks the tank already holding it. Pours ignore the seed, and Clear dumps everything above it.
      Tested against mocks only.
    - Melt Sand: a machine slot burns the whole sack (vanilla handcraft takes 1 of its 4 uses). Now
      it takes one FULL sack = 4 vanilla melts: 16 L glass, 2 L petrol, and the empty sack back.
    - StartMode Automatic was tried and reverted. In a machine window the Craft button also
      transfers the picked ingredients (`ISWidgetCraftLogicControl.startCraft` ->
      `GenericCraftTransferAndStart`), and Automatic hides it, so nothing could be loaded or started.
      Vanilla's quantity box is never used either: `startCraft` caches it in `self.craftTimes`, and
      nothing reads that. A Lua batch on Manual was tried next, but Manual start is gated on the
      player using the machine (`CraftLogic.isInvalidStartMode` -> `GameEntity.isUsingPlayer`), so
      it stopped once the window closed.
    - Automatic is NOT usable in this build. `CraftLogicSystem.start` calls
      `player.getPlayerCraftHistory()` unconditionally, after consuming the inputs. The system
      starts Automatic machines with player = nil, so the first auto-start threw an NPE
      (`CraftLogicSystem.java:173`) and froze the game. No vanilla machine uses Automatic.
      **Report to the WE dev / TIS.** StartMode is saved with the placed machine, so a furnace built
      while the script said Automatic stays Automatic. The Lua refuses to load items into one.
    - **Confirmed in game (user, 2026-11-13):** Melt Sand (with the empty sack back), steel smelting,
      per-metal tank routing (seed), and the crucible pour (Transfer button) for all 3 tanks.
    - Tuning (user, 2026-11-13): fuel 0.125 L per vanilla charcoal (half of before), fuel tank
      100 L, metal tanks 400 L each, material slot 99 (item output headroom 100). Loading an item
      takes 5 ticks instead of vanilla's 30 + 3 x weight. Cancel also clears the queued batch. The
      molten tank's Transfer button (the crucible pour) now has a "Pour into crucible" tooltip.
    - Final: Manual. Before each batch restart, the Lua marks the furnace as used by the player
      (`GameEntity:setUsingPlayer`), so the batch keeps going after the window closes. Quantity
      1-99, MAX = until it runs out. Single player only. Tested against mocks only.
    - Fluid bars use minimumBarSize 50 so the panel fits the window's grey area.
    - A Resources line's filter name (`Resource.filterName`) is only set from the script when the
      machine is built, and it isn't saved. After a reload `getFilterName()` is nil, so an old
      furnace showed only the fuel tank. The Lua now identifies tanks by position in the output
      group (script order Iron, Steel, Glass) and the furnace by entity name.
    - Vanilla lays out the quantity box only for Automatic machines (`allowBatchCraft`). The Lua
      hides it on the furnace, because the value is never used.

## 41b. EXPERIMENT: furnace suite on Dirkies' Production Furnace art (TEST BUNDLE ONLY) (2026-11-13)
- Generator: `pz_craft_loops/furnace_suite.py`. It reuses `fuel_furnace_proto.py` for the fluids, tank
  filters, machine UI, batching and crucible pour. Tileset `KBWFurnaceSuite`, tiledef `kbwfurnacesuite`
  8176 (free), from `edit_ddd_RUS_Production_Furnace`, with the pack's own depth cells. It is
  planned as its own WE submod later.
- Brick Fuel Furnace (72-75, 2x2, rows N->S `75 73` / `72 74`): the prototype machine on brick art,
  petrol and molten tanks. **Confirmed in game (user, 2026-11-13):** it builds and crafts, and a
  batch keeps going after the player steps away. So far only Smelt Large Iron Item (axe head) has
  been tested.
- Electric Furnace (32/35/38/39, faces S E N W): a machine with the same molten tanks, and the fuel
  recipes minus the fuel input (`KBWElectricFurnace*`). It needs power and its switch on.
  **Confirmed working in game (user, 2026-11-13).**
- Electric Smelter (48 / 50) and Electric Kiln (56/59/62/63): CraftBench workbenches, ground or table
  top (toaster-style props `IsTableTop`, `IsMoveAble`, `attachedSurface`). The smelter runs vanilla
  MeltSand/MeltGlass and Smelt(Small|Smaller)(Iron|Steel)Item; the kiln runs MakeCoke and
  MakeWoodCharcoal*. Charcoal and fire starter inputs are removed, and each recipe has
  `OnTest = KBWFurnaceSuite.smelterPowered / kilnPowered`. OnTest runs per input item as
  `OnTestItem(item, character)`, so the check is "a powered, switched-on bench of that kind within 2
  tiles of the crafter". **Confirmed in game (user, 2026-11-13):** the smelter's recipes show as
  missing every input until it's switched on, then appear.
- Smelter "on but idle" overlay (user, 2026-11-13): the pack has only one lit tile per
  orientation, so the idle state is the working overlay recoloured dimmer and redder (`DIM_RGB`,
  KBWFurnaceSuite_28/29).
- States are OVERLAYS, never sprite swaps (user). The pack only has full on/running tiles, so each
  overlay is the on-tile's pixels that differ from the off-tile. Three noise filters apply: blobs
  under 6 px, long 1-px lines (re-drawn outlines), and faint blobs with average alpha under 160
  (anti-aliased edges). The Lua attaches them as attached anim sprites: powered = power + switch
  on; running = CraftLogic running, or someone handcrafting at that bench.
- Power: `square:haveElectricity() or hasGridPower()`, plus an on/off switch (modData `KBWPowerOn`,
  context menu "Turn On/Off <name>", default off).
- Redraw: B42 caches each chunk's drawing, so a changed attached sprite only showed after leaving
  and coming back (user, 2026-11-13: "same display bug from wall panels"). The fix is to call
  `obj:invalidateRenderChunkLevel(256 + 1024)` (FBORenderChunk DIRTY_OBJECT_MODIFY + DIRTY_REDRAW)
  after each change. The overlay itself is confirmed (the kiln shows its "on" state after leaving
  and coming back); the live redraw is not yet confirmed. **The wall panels likely need the same call;
  flag it to the WE dev** (their runtime Lua is WE-owned).
- Status (2026-11-13):
  - Confirmed in game: Brick Fuel Furnace, Electric Furnace, the smelter's power gate, the kiln's
    "on" overlay.
  - Not yet tested in game: the smelter and kiln recipes end to end, entity table-top placement
    through KBW, 4-facing rotation, overlay depth and offset (especially on table tops), the live
    redraw, and the latest furnace tuning (99 slot, fast loading, Cancel clearing the queue).
  - **Confirmed in game (user, 2026-11-17):** the Electric Kiln and Electric Smelter on a table top, and
    the kiln halo / depth fix (no more invisible pixels getting in the way on a table; test bundle).
  - Not handled: multiplayer sync.

## 42. Storage tooltip: `hasModData` called on recipe script items (found 2026-11-12 with the fuel furnace)
- **Symptom:** with the furnace's machine window open, the console logged
  `Object tried to call nil in pcall` at `KBWCommunity_StageInfo.lua:84`, under the Tikitown Power Plant
  tooltip render, 32 times in one session.
- **Cause:** the ISToolTipInv storage-line hook calls `item:hasModData()`. Machine and craft windows show
  tooltips for recipe SCRIPT items, which have no such method. The pcall catches it, but debug mode
  logs every catch.
- **Fix (ours, `container_caps.py`):** return early unless `instanceof(item, "InventoryItem")`.
- **For the WE dev:** WE's consolidated `WorldEssentialsBuildworksStageInfo.lua` (line 85) has the same
  unguarded call. Suggested one-line guard as above. We have not edited that WE-owned file.
