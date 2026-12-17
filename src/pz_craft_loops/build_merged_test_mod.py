# -*- coding: utf-8 -*-
"""Single MERGED TEST mod combining ALL TikiTown + Community deliverables under a
testing-oriented build-menu taxonomy:

  TOP-LEVEL CATEGORY = "<TilePack> - <In Progress|Completed>"
  SUBCATEGORY        = generic object type (Walls, Doors, Counters, Roofs, Furniture, ...)

Tile packs (pack-level, not per-sheet):
  - TikiTown            (base sheets: 21,22,23,24,25,26,29,30)
  - TikiTown Newburbs   (newburbs sheets: 27,28,31,32,33,34)
  - Dirkies             (Community component pack; 35 counters) + future Community sub-packs
    (Blackwood, Dylans Tiles, Ekron, Fears, TK, Workshop) register here as added.

Status: a source sheet is Completed if listed in COMPLETED_SHEETS, else In Progress.
Rebuild this ALONGSIDE build_tikitown_mod.py / build_community_mod.py so it never drifts.
It is a TEST/dev mod (own ids-namespace clash avoided by reusing the real ids; do NOT run it
alongside the official standalone mods -> duplicate ids).

Output: C:\\Users\\<user>\\Zomboid\\Workshop\\TikiTownCommunityTest  (+ project mirror).
"""
import json, os, shutil, glob
import sys as _sys
_sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kbw_tilepatch import (write_community_tilepatch, write_removal_lua, write_tv_screen_lua,
                           write_tv_screen_assets, SCREEN_TILESET, SCREEN_TILEDEF_NAME, SCREEN_TILEDEF_ID,
                           write_destroy_lua, write_viewscreen_assets, add_viewscreen_north_faces,
                           write_viewscreen_lua, write_seating_lua, write_fears_assets, write_tabletop_lua, write_multistorey_lua,
                           FEARS_PACK, FEARS_TILEDEF_NAME, FEARS_TILEDEF_ID,
                           VIEWSCREEN_PACK, VIEWSCREEN_TILEDEF_NAME, VIEWSCREEN_TILEDEF_ID,
                           TILEPATCH_NAME as _TV_PATCH_NAME, TILEPATCH_ID as _TV_PATCH_ID)
from kbw_tilepatch import (write_cases_assets, add_case_mirror_faces,
                           CASES_PACK, CASES_TILEDEF_NAME, CASES_TILEDEF_ID)
from kbw_tilepatch import (write_orange_couch_assets, write_sofaking_depth_override, ORANGE_COUCH_PACK,
                           ORANGE_COUCH_TILEDEF_NAME, ORANGE_COUCH_TILEDEF_ID)
from kbw_tilepatch import (write_iceshell_assets, ICESHELL_PACK, ICESHELL_TILEDEF_NAME,
                           ICESHELL_TILEDEF_ID)
_write_tv_tiledef = write_community_tilepatch   # shared multi-group tile-property patch

TT   = r"c:\Users\josep\Kiro\zomboid\tikitown"
COMM = r"c:\Users\josep\Kiro\zomboid\communitytilepack\deliverables"



# --- source sheet -> (pack label, status key) -----------------------------------------
# Use the accurate variant where a cheap/accurate pair exists (parity with the official mod).
# key is the sheet-number prefix string.
PACK_OF = {
    "21": "TikiTown", "22": "TikiTown", "23": "TikiTown", "24": "TikiTown",
    "25": "TikiTown", "26": "TikiTown", "29": "TikiTown", "30": "TikiTown",
    "27": "TikiTown Newburbs", "28": "TikiTown Newburbs", "31": "TikiTown Newburbs",
    "32": "TikiTown Newburbs", "33": "TikiTown Newburbs", "34": "TikiTown Newburbs",
    "35": "Dirkies",
    # Community container deliverables (transpiled from the B41 BuildingMenu addons).
    "40": "Dirkies", "41": "Dylan", "42": "TK",
    # Community wall deliverables.
    "43": "Dirkies", "44": "Dylan", "45": "TK",
    # Community door deliverables.
    "46": "Dirkies", "47": "Dylan", "48": "TK",
    # TK merged dumpsters.
    "49": "TK",
    # Dylan Future Room one-offs.
    "50": "Dylan",
    # Dylan Obs_04 hedges + PitStop2 carpets.
    "51": "Dylan", "52": "Dylan",
    # Dylan RandomFurniture02 misc (balls/bags/TVs).
    "53": "Dylan",
    # Dylan Block_Trasher merged bookshelf.
    "54": "Dylan",
    # Dirkies secret-entrance openable bookshelves (option B).
    "55": "Dirkies",
    # Fears workbenches (+ generated E orientations) and single tiles. In Progress until costs
    # (match synced workbench) and storage (pack's 80) are revisited.
    "56": "Fears",
    # TK kitchen_misc_tk_01: slicer, wall shelf, ice machine, deep fryer, coffee makers.
    "57": "TK",
    # Fears RP tiles: raccoon figure.
    "58": "Fears",
    # Dirkies fencing_ddd_01/02 (incl. two-storey louvered fences, z+1 top layer).
    "59": "Dirkies",
    # Dirkies stairs (fixtures_stairs_ddd_01): 7 stairs, E/W + N/S orientations, 3 with pillars.
    "60": "Dirkies",
    # Dirkies bedroom (d_furniture_bedroom_01..05): beds, dressers, bookcases (75 pieces).
    "61": "Dirkies",
    # Dirkies couches (d_furniture_couches_01 = 27 couches) + corner couches
    # (d_location_sofaking = 4 colors x 4-facing 90-degree corners for L/C-shapes).
    "62": "Dirkies",
    # Dirkies decor-house drawer cabinets + red wall cabinet (dirkies_decor_house.py)
    "63": "Dirkies",
    # Dirkies exterior window trim, window planters, potted plants (dirkies_window_decor.py)
    "64": "Dirkies",
    # Dirkies medical sheet: lockers, cart, sinks, wheelchair, lab equipment, MRI (dirkies_medical.py)
    "65": "Dirkies",
    # Dylan DarthGunStore pegboard gun racks (dylan_gun_racks.py)
    "66": "Dylan",
    # Dylan Future Room extras: wall TV, fridges, cabinets, couch, planter (dylan_future_room_extras.py)
    "67": "Dylan",
    # Blackwood one-offs: cosplay stands, poster, dartboard, rifle, table-top figures (blackwood_props.py)
    "68": "Blackwood",
    # vanilla Monitoring Station / Monitoring Bank as working TVs (monitoring_tvs.py)
    "69": "Community",
    # vanilla B42 ramps_01 drivable car ramps (vehicle_ramps.py)
    "73": "Community",
    # Building Menu addon batch 2 (community_addon_batch2.py, 2026-08-28)
    "74": "Dirkies", "75": "TK",
    # Dirkies radiators, electric heaters (dirkies_radiators.py, 2026-12): In Progress until tested in game
    "76": "Dirkies",
    # Dylan Diorama / Electronics / FutureRoom 4-11 / RandomFurniture01-04 (dylan_more_sheets.py): In Progress
    "77": "Dylan", "78": "Dylan", "79": "Dylan", "80": "Dylan",
    # Dylan store sheets: neon beer sign + DarthGunStore shelf (81), Bookies_Store (82), store_sheets.py: In Progress
    "81": "Dylan", "82": "Dylan",
    # Dylan garden sheets (83 plants / planters, 84 decor / tools / fences), garden_sheets.py, note 95: In Progress
    "83": "Dylan", "84": "Dylan",
    # Dirkies furniture_more + seating_outdoor (note 140): In Progress
    "85": "Dirkies",
    "86": "Dirkies",   # walls_interior_house_ddd_01 + fixtures_windows_ddd_02 (note 141): In Progress
    "87": "Dylan",     # Block_Trasher signs + racks (note 142): In Progress
    "88": "Community", # vanilla neon strip end caps + Pole Position / Show signs (vanilla_neon.py, note 164): In Progress
}
# Completed = verified in-game; everything else -> In Progress.
# Whole sheets confirmed complete:
COMPLETED_SHEETS = {"21","22","23","24","25","26","27","28","29","31","32","33","34",
                    "35",   # Dirkies counters (26 lower + 5 upper) confirmed
                    "42",   # TK containers confirmed
                    "45",   # TK walls confirmed
                    "48",   # TK doors confirmed
                    "49",   # TK merged dumpsters confirmed
                    # Dylan: every In Progress Dylan sheet confirmed in-game (2026-08-28)
                    "41", "44", "47", "50", "51", "52", "53", "54",
                    "55",   # Dirkies secret-entrance openable bookshelves confirmed (build+storage+open)
                    # Fears: workbenches + singles (56) and RP raccoon figure (58) confirmed (2026-08-28)
                    "56", "58",
                    "57",   # TK kitchen misc (slicer, wall shelf, ice machine, fryer, coffee makers) confirmed
                    "43",   # Dirkies walls confirmed (2026-08-28)
                    "46",   # Dirkies doors + gates confirmed (2026-08-28)
                    "59",   # Dirkies fencing confirmed, except the broken louvered fence (see below)
                    # Dirkies bedroom (beds/furniture/storage) + couches confirmed (2026-08-28);
                    # the 4 sofaking corner couches are excluded below (not shipping as-is)
                    "61", "62",
                    # 2026-08-28 sheets: Dirkies decor house / window decor / medical, Dylan gun
                    # racks / Future Room extras ("all of dirkies / Dylan can be marked complete")
                    "63", "64", "65", "66", "67",
                    "68",   # Blackwood one-offs: all confirmed in game (user, 2026-11-14)
                    "69",   # Monitoring Station / Bank TVs: confirmed in game (user, 2026-11-14)
                    "73",   # vehicle ramps: build + remove confirmed in game (user, 2026-11-14)
                    # Dirkies addon batch 2 (foundation trim, columns, floors, hall tree, crate):
                    # "all of dirkies in progress can be marked complete" (user, 2026-08-28)
                    "74",
                    # TK addon batch 2 (outdoor seating, plank garage doors): "as can all TK in progress"
                    "75",
                    # Dirkies radiators (electric heaters): confirmed in game (user, 2026-11-30)
                    "76"}
# -> In Progress by omission: "30" (shelving), future sheets.

# PER-PIECE status overrides (finer than sheet-level), matched by buildable id PREFIX.
# Used when a sheet is partially confirmed (e.g. Future Room sheet 50).
COMPLETED_ID_PREFIXES = {
    "community.dirkies.stairs.wood_",            # all 3 wooden stairs (trims) confirmed (2026-08-28)
    "community.dirkies.stairs.",                 # all 7 stairs: step tiles confirmed; pillars removed (2026-08-28)
    "community.dylan.futureroom.bed",            # Sci-Fi Floor Bed (2-tile) confirmed
    "community.dylan.futureroom.ctable",         # Sci-Fi Laptop Table confirmed
    "community.dylan.futureroom.lowtable",       # Sci-Fi Coffee Table confirmed
    "community.dylan.futureroom.screen_",        # all 9 viewscreens confirmed
}
# EXACT buildable ids confirmed in-game (when a prefix would also catch unconfirmed siblings).
_DC = "community.dirkies.containers."
COMPLETED_IDS = {
    # Simon MD hinged doors: confirmed in game (user, 2026-11-17)
    "worldessentials.simonmd.door_scrap_1", "worldessentials.simonmd.door_scrap_2",
    "worldessentials.simonmd.door_secret_cabinet",
    # Dirkies containers (sheet 40), user review 2026-08-28: Medical, Dressers, Crates, Pallets,
    # Shelving, Tool Cabinets all good (Wardrobes/Cabinets/Counters still being reworked)
    _DC + "location_community_medical_ddd_01_8", _DC + "location_community_medical_ddd_01_10",
    _DC + "location_community_medical_ddd_01_16", _DC + "location_community_medical_ddd_01_28",
    _DC + "edit_ddd_RUS_furniture_storage_03_28", _DC + "edit_ddd_RUS_furniture_storage_03_100",
    _DC + "furniture_storage_ddd_01_12", _DC + "furniture_storage_ddd_01_20",
    # green _4 / white _9 cases (stackable) + their military-crate-capacity versions: confirmed
    _DC + "furniture_storage_ddd_01_4", _DC + "furniture_storage_ddd_01_9",
    _DC + "furniture_storage_ddd_01_4.crate", _DC + "furniture_storage_ddd_01_9.crate",
    _DC + "furniture_storage_ddd_01_7", _DC + "furniture_storage_ddd_01_8",
    _DC + "industry_ddd_01_4", _DC + "industry_ddd_01_5", _DC + "industry_ddd_01_6", _DC + "industry_ddd_01_7",
    _DC + "industry_ddd_01_52", _DC + "industry_ddd_01_53", _DC + "industry_ddd_01_54", _DC + "industry_ddd_01_55",
    _DC + "industry_ddd_01_56", _DC + "industry_ddd_01_57", _DC + "industry_ddd_01_58", _DC + "industry_ddd_01_59",
    _DC + "industry_ddd_01_60",
    _DC + "furniture_storage_ddd_01_14", _DC + "furniture_storage_ddd_01_30", _DC + "industry_dirkea_ddd_01_15",
    _DC + "location_community_medical_ddd_01_12", _DC + "furniture_storage_ddd_01_34",
    _DC + "edit_ddd_RUS_location_business_machinery_02_1",
    # Cabinets + Wardrobes confirmed (2026-08-28, after the merge / missing-tile fixes)
    _DC + "edit_ddd_RUS_furniture_storage_03_32", _DC + "edit_ddd_RUS_furniture_storage_03_33",
    _DC + "edit_ddd_RUS_furniture_storage_03_34", _DC + "edit_ddd_RUS_furniture_storage_03_41",
    _DC + "edit_ddd_RUS_furniture_storage_03_80", _DC + "edit_ddd_RUS_furniture_storage_03_81",
    _DC + "edit_ddd_RUS_furniture_storage_03_82",
    _DC + "edit_ddd_RUS_furniture_storage_03_3", _DC + "edit_ddd_RUS_furniture_storage_03_11",
    _DC + "edit_ddd_RUS_furniture_storage_03_67", _DC + "edit_ddd_RUS_furniture_storage_03_75",
    # Counters confirmed (2026-08-28): Sofaking pair + all 16 RUS upper cabinets
    _DC + "d_location_sofaking_10", _DC + "d_location_sofaking_11",
    # TikiTown props-14 (sheet 38): ATM confirmed (user, 2026-08-28); the rest still In Progress
    "worldessentials.tikitown.props14_atm",
    # TikiTown industry (sheet 53), user 2026-11-30: vent heaters, wall computer, electrical cabinet good.
    # The Window Air Conditioner is not reported yet.
    "worldessentials.tikitown.industry_vent_high", "worldessentials.tikitown.industry_vent_upper",
    "worldessentials.tikitown.industry_vent_middle", "worldessentials.tikitown.industry_vent_low",
    "worldessentials.tikitown.industry_electrical_cabinet", "worldessentials.tikitown.industry_wall_computer",
} | {_DC + "edit_ddd_RUS_fixtures_counters_03_%d" % i for c in range(2, 60, 8) for i in (c, c + 1)}
# Dirkies files 85 / 86 (user, in game 2026-12-14): dining chairs, garden armchair, the 1-tile tables, both fancy toilets, the
# tall grid window wall and every standard wall piece (wall, window, door frame, corner, pillar) of the 10 wall types
_FM, _WW = "community.dirkies.furniture_more.", "community.dirkies.walls_windows."
COMPLETED_IDS |= ({_FM + "chair_" + c for c in ("blue", "green", "tan", "burgundy", "teal")}
                  | {_FM + "table_" + c for c in ("red", "blue", "oak", "green", "teal")}
                  | {_FM + "garden_armchair", _FM + "toilet_low_tank", _FM + "toilet_high_tank", _WW + "tall_grid"}
                  # user, in game 2026-12-14 (second pass): the 2-wide tables (re-cut) and the White Storefront Glass Wall
                  | {_FM + "table_%s_large" % c for c in ("red", "blue", "oak", "green", "teal")}
                  | {_WW + "storefront_white"}
                  # TikiTown, user in game 2026-12-14: OneLife graffiti, window planters, well spigot, picnic table, plastic chair,
                  # the Blue / Dark Oak outdoor benches
                  | {"worldessentials.tikitown." + s for s in (
                      "graffiti_onelife_emblem", "graffiti_onelife_heart_knife", "props05_planter_tt_blue",
                      "props05_planter_tt_purple", "props05_planter_tt_empty_black", "tt_well_spigot",
                      "tterika.seat_picnic_table", "tterika.seat_plastic_chair_green", "tterika.seat_bench_blue",
                      "tterika.seat_bench_dark_oak")}
                  # user, in game 2026-12-14: TikiTown shelves (the TV units), both black half walls, the TikiTown windows of file 57
                  | {"worldessentials.tikitown." + s for s in (
                      "tterika.low_tv_unit_white", "tterika.low_tv_unit_black", "tterika.low_tv_unit_light",
                      "tterika.low_tv_unit_dark_brown", "wtf_black_half_wall", "wtf_black_half_wall_glow",
                      "tt_window_brown_round", "tt_window_small_slit", "tt_window_brown_double", "tt_window_white_double",
                      "tt_window_white_casement_2w", "tt_window_white_sash_2w", "tt_window_brown_awning_2w",
                      "tt_window_old_style_brown", "tt_window_old_style_white",
                      "props05_trellis_ladder")}     # Vine Trellis Ladder (2 Storey), confirmed 2026-12-14
                  # user, in game 2026-12-14: every TikiTown floor (raised edges / steps), all TikiTown furniture (tterika low
                  # tables / TV benches), all couches (beach chairs, Fancy Dark bench) and the 4 remaining tterika windows
                  | {"worldessentials.tikitown." + s for s in (
                      "tt_raised_edge_concrete", "tt_raised_edge_concrete_corner", "tt_raised_edge_concrete_small_corner",
                      "tt_raised_edge_concrete_stepped", "tt_raised_edge_dark", "tt_raised_edge_dark_corner",
                      "tt_raised_edge_dark_end", "tt_raised_edge_dark_small_corner", "tt_raised_steps_black",
                      "tt_raised_steps_concrete_2w", "tt_raised_steps_concrete_low_2w", "tt_raised_steps_metal",
                      "tt_raised_steps_wood",
                      "tterika.seat_beach_chair_green", "tterika.seat_beach_chair_red", "tterika.seat_beach_chair_yellow",
                      "tterika.seat_bench_fancy_dark",
                      "tterika.window_black_slider", "tterika.window_brown_slider", "tterika.window_brown_tiled",
                      "tterika.window_white_half_tiled")}
                  # user, in game (note 166): "mark it complete" (Fish Tank: opaque glass; the table lit as one square is the engine's
                  # per-object lighting, accepted as is)
                  # user, in game (note 166e): "fish tank is complete, as are the base trims ... the LED floor lights and the LED bar floor
                  # versions can be marked complete as well"
                  | {"worldessentials.tikitown.props05_fish_tank"}
                  | {"worldessentials.tikitown.trim01_%s_%s" % (s, r) for s in ("tan_stone", "gray_stone", "black")
                     for r in ("run", "corner", "end")}
                  | {"worldessentials.kbw.recreational_01_%d" % i for i in range(88, 95)}
                  # user, in game (note 166): "pole position light now works correctly. mark it complete as do the show neon signs"
                  | {"community.vanilla.neon_sign_" + s for s in (
                      "pole_position", "show_girls_pink", "live_show_pink", "show_girls_blue", "live_show_blue")}
                  # user, in game (note 166d): "LED floor lights are good"
                  | {"community.vanilla.led_bar_floor_light_" + c for c in ("cyan", "green", "yellow", "red", "magenta", "blue", "white")}
                  # user, in game (note 166): "crown moulding is complete" (run, corner, end)
                  | {"worldessentials.tikitown.trim01_crown_white_" + r for r in ("run", "corner", "end")}
                  # user, in game 2026-12-14: "the office blinds are complete"
                  | {"worldessentials.tikitown.tterika.blinds_" + c for c in ("beige", "brown", "pearl", "white")}
                  # user, in game 2026-12-14: "all of the tikitown window frame trims can be marked complete" (the Wall Trim subcategory)
                  | {"worldessentials.tikitown.tterika.window_frame_" + c for c in (
                      "black", "brown", "dark_brown", "light_oak", "mahogany", "white")}
                  # user, in game 2026-12-14: "the new led wall lights are complete" (all 10 colours)
                  | {"worldessentials.tikitown.light_led_" + c for c in (
                      "green", "blue", "purple", "red", "orange", "yellow", "cyan", "magenta", "pink", "white")}
                  | {"worldessentials.tikitown.tterika.low_" + s for s in (
                      "black_coffee", "black_side", "black_tv_bench", "black_wooden_tv_bench", "brown_coffee",
                      "brown_oak_wooden_tv_bench", "brown_side", "brown_tv_bench", "dark_oak_wooden_tv_bench",
                      "dark_wooden_tv_bench", "fancy_black_coffee", "fancy_black_tv_bench", "fancy_dark_coffee",
                      "fancy_dark_oak_coffee", "fancy_dark_oak_tv_bench", "fancy_dark_tv_bench", "light_coffee",
                      "light_oak_wooden_tv_bench", "light_side", "light_tv_bench", "light_wooden_tv_bench",
                      "oak_wooden_tv_bench", "white_coffee", "white_side", "white_tv_bench", "white_wooden_tv_bench")}
                  | {_WW + "%s_%s" % (t, p) for t in ("cream_diamond", "lilac_geometric", "dark_teal_stone", "teal_geometric",
                                                      "magenta_scale", "indigo_brick", "sage_plaster", "peach_plaster",
                                                      "orange_lattice", "green_lattice")
                     for p in ("wall", "window", "door_frame", "corner", "pillar")})
# Pieces explicitly NOT yet confirmed (force In Progress even if a sibling on the sheet is done):
INPROGRESS_ID_PREFIXES = {
    # re-check after the 2026-08-28 repack (user): the pegboard gun racks drew behind some wall trim (now
    # wall-plane depth + GUNRACK_DEPTH_BIAS), and the 2-tile Fears workbenches showed a seam where their tiles
    # meet (now edge-extruded in KBWCommunityFears.pack). Air compressor + anvil were fine.
    # -> re-checked and confirmed (user, 2026-11-30: "the gun racks can be marked complete", "the FEARS work
    #    benches are complete"): no longer held back.
    # (couches: standalone corner pieces dropped, L couches confirmed -> nothing held back)
    # (2026-08-28 additions - Dirkies decor house / medical / window decor, Dylan gun racks / Future
    #  Room - all confirmed: "all of dirkies in progress can be marked complete", "all of Dylan can
    #  be marked complete", user 2026-08-28)
    # (props-14 bird cage / terrarium / pet cage / Mahjong: confirmed with all of TikiTown, user 2026-08-28)
    # Simon MD doors + furniture (2026-11-16, simonmd_doors_furniture.py), incl. their reinforced
    # variants: not tested yet
    # the 3 hinged doors (scrap 1 / 2, secret cabinet): confirmed in game, user 2026-11-17 -> Completed
    "worldessentials.simonmd.garage_",
    "worldessentials.simonmd.locker_", "worldessentials.simonmd.display_",
    # (worldessentials.simonmd.gun_rack_: confirmed with the other gun racks, user 2026-11-30)
    "worldessentials.simonmd.barricade_",          # Simon MD barricades (2026-11-16): not tested yet
    "worldessentials.simonmd.countertop_",         # marble counter tops (2026-11-17): not tested yet
    # Simon MD batch 2 (2026-11-17, simonmd_furniture2.py): not tested yet
    "worldessentials.simonmd.low_table_", "worldessentials.simonmd.inwall_",
    "worldessentials.simonmd.bar_column_", "worldessentials.simonmd.wine_", "worldessentials.simonmd.sloped_",
    "worldessentials.simonmd.speaker_", "worldessentials.simonmd.statue_",
    "worldessentials.simonmd.figure_", "worldessentials.simonmd.poster_",
    "worldessentials.simonmd.wall_shelf",          # Simon MD wall shelves (2026-11-17): not tested yet
    "worldessentials.simonmd.floor_wedge_",        # Simon MD floor wedges (2026-11-17): not tested yet
    "worldessentials.simonmd.disco_ball", "worldessentials.simonmd.chalkboard_",   # batch 3: not tested yet
    "worldessentials.simonmd.barrel_table",
    "worldessentials.simonmd.neon_",                # Simon MD neon (2026-11-17): not tested yet
    "worldessentials.simonmd.hw_",                  # Simon MD honeywood furniture (2026-11-17): not tested yet
    "worldessentials.simonmd.planter_", "worldessentials.simonmd.plant_",   # Simon MD planters: not tested yet
    "worldessentials.simonmd.flowers_",
    # Dylan diorama / electronics / Future Room 4-11 / Random Furniture (files 77-80, 2026-11-30): not tested yet.
    # Listed so their Reinforced containers stay In Progress too (the ".reinforced" rule marks them Completed).
    "community.dylan.rf.", "community.dylan.diorama.", "community.dylan.electronics.",
    "community.dylan.future_room_more.",
    # Dylan store sheets (files 81 / 82, 2026-12): not tested yet; keeps their Reinforced containers In Progress too
    "community.dylan.store.",
    # TikiTown bar counters + cladding (note 114, 2026-12): not tested yet; keeps their Reinforced counters In Progress
    "worldessentials.tikitown.tikitown_furniture_02.",
    # Dylan garden sheets (files 83 / 84, note 95, 2026-12): not tested yet
    "community.dylan.garden.",
    # Reinforced TK trash cans / dumpsters (note 134, 2026-12-06): not tested in game; the base pieces stay Completed
    "community.tk.containers.trash_containers_tk_01_0.reinforced", "community.tk.containers.trash_containers_tk_01_2.reinforced",
    "community.tk.containers.trash_containers_tk_01_4.reinforced", "community.tk.containers.trash_containers_tk_01_6.reinforced",
    "community.tk.containers.trash_containers_tk_01_8.reinforced", "community.tk.containers.trash_containers_tk_01_10.reinforced",
    "community.tk.containers.dumpster_green.reinforced", "community.tk.containers.dumpster_brown.reinforced",
    "community.tk.containers.wall_bin.reinforced",
}

# RETEST (user, 2026-08-28: "we will need to mark all of those back to in progress so i can retest all of
# them"): kbw_tilepatch._write_pack now leaves 2 px between sprites (was 1 px: seam lines, as on the TikiTown
# overlays), so every pack it writes was repacked. Completed pieces whose art comes from those packs are
# shown as In Progress until re-checked in game: sprites of these tilesets anywhere in the definition, and
# the TVs that get generated screens (KBWCommunityTVScreens, via Lua). Empty this tuple once re-checked.
# Re-checked in game (user, 2026-08-28): Blackwood, Community (not the experimental pieces), Dirkies, Dylan,
# TK, Simon MD all good -> cleared. Still open: the Dylan gun racks (depth) and the Fears 2-tile workbenches
# (seam), held back in INPROGRESS_ID_PREFIXES.
RETEST_TILESETS = ()


def _retest_sprites():
    """Sprites that send a piece back to In Progress: the TVs with generated screens (pack + WE names)."""
    import kbw_tilepatch as _k
    import we_dylan as _wd
    out = set()
    if "KBWCommunityTVScreens" in RETEST_TILESETS:
        _map = _wd.sprite_map()
        for tv in _k.TV_SCREEN_MAP:
            out.add(tv)
            if tv in _map:
                out.add(_map[tv])
    return out


def retest_pass(merged):
    """Completed -> In Progress for pieces using repacked art (RETEST_TILESETS). Returns a Counter by pack."""
    import re as _re
    from collections import Counter as _C
    if not RETEST_TILESETS:
        return _C()
    pat = _re.compile(r'"((?:%s)_\d+)"' % "|".join(_re.escape(t) for t in RETEST_TILESETS))
    tvs = _retest_sprites()
    sprite_pat = _re.compile(r'"([A-Za-z0-9_\-]+_\d+)"')
    out = _C()
    for b in merged:
        cat = b.get("category") or ""
        if not cat.endswith(" - Completed"):
            continue
        s = json.dumps(b)
        if pat.search(s) or (tvs and any(x in tvs for x in sprite_pat.findall(s))):
            b["category"] = cat[:-len("Completed")] + "In Progress"
            out[cat[:-len(" - Completed")]] += 1
    return out


# Confirmed in game inside files that are otherwise held In Progress (checked FIRST, so they win over
# INPROGRESS_ID_PREFIXES). Prefixes; a prefix also covers the piece's ".reinforced" sibling.
CONFIRMED_ID_PREFIXES = (
    # user, in game 2026-12-14: "all dirkies in progress can be marked complete" (beds, bath, deck chair, double-hung and
    # paneled storefront windows, storefront pillar)
    "community.dirkies.",
    # user, in game 2026-12-14: "TK in progress can be marked complete" (the 8 Reinforced trash cans / dumpsters, Wall Bin)
    "community.tk.",
    # user, in game 2026-12-14: "all of dylan in progress can be marked complete"
    "community.dylan.",
    # user, in game 2026-11-30 (Dylan): pet beds, the Crates subcategory (book bins), all shelves, vending,
    # posters / boards, rope ladders, gnomes, bee house, spade, both lawnmowers, wall plant shelf, store signs and
    # storage boxes. NOT confirmed: the Neon Beer Mug Sign and the BOOKIES sign (fixed in note 99).
    "community.dylan.rf.pet_bed_", "community.dylan.store.cardboard_bin", "community.dylan.store.blue_bin",
    "community.dylan.store.dark_bookcase", "community.dylan.store.display_stand", "community.dylan.store.display_table",
    "community.dylan.store.gun_store_shelf", "community.dylan.store.metal_shelf_end", "community.dylan.store.charity_box",
    "community.dylan.rf.vending_cooler",
    "community.dylan.diorama.poster_", "community.dylan.diorama.board_",
    "community.dylan.rf.rope_ladder_", "community.dylan.garden.garden_gnome", "community.dylan.garden.pink_gnome",
    "community.dylan.garden.bee_house", "community.dylan.garden.garden_spade", "community.dylan.garden.lawnmower_",
    "community.dylan.garden.wall_plant_shelf", "community.dylan.store.quiet_sign", "community.dylan.store.sale_sign",
    "community.dylan.store.storage_boxes", "community.dylan.store.notice_poster",
    # user, in game 2026-12-04 (round 3): all safes, all storage sacks, the Lighting subcategory (Studio Spotlight, Tripod
    # Table Lamp; NOT the lanterns, made lights in note 101), bicycles, film camera, neon beer mug sign, fan tower, server rack,
    # wall AC unit, garden picket fence, future plant pod, control console, both photocopiers, green radio cabinet, round
    # electric box, recording tower, baby cradles, vacuum cleaners
    "community.dylan.rf.safe", "community.dylan.rf.sack_", "community.dylan.electronics.spotlight",
    "community.dylan.electronics.tripod_lamp", "community.dylan.garden.bicycle_", "community.dylan.electronics.film_camera",
    "community.dylan.store.neon_beer_sign", "community.dylan.electronics.fan_tower", "community.dylan.electronics.server_rack",
    "community.dylan.electronics.wall_ac_unit", "community.dylan.garden.picket_fence",
    "community.dylan.future_room_more.plant_pod", "community.dylan.rf.control_console", "community.dylan.rf.photocopier_",
    "community.dylan.rf.radio_cabinet_green", "community.dylan.rf.electric_box", "community.dylan.rf.tape_tower",
    "community.dylan.rf.cradle_", "community.dylan.electronics.vacuum_",
    # user, in game 2026-12-04 (vegetation): all plant displays, flower barrels, plant crates (wooden), raised garden beds,
    # stacked marigold / soil crates, trellis plant table, both tiered plant stands, sunflowers. NOT the Small Plant Crate
    # (halo fixed in note 103) and NOT the pots / potted shrubs (fixed in note 103).
    "community.dylan.garden.display_", "community.dylan.garden.flower_barrel_", "community.dylan.garden.plant_crate_",
    "community.dylan.garden.raised_bed_", "community.dylan.garden.stacked_crate_", "community.dylan.rf.plant_table",
    "community.dylan.garden.tiered_stand_", "community.dylan.garden.sunflower",
    # user, in game 2026-12-05: the Dylan Tables subcategory (casino roulette, round poker, black low table), shrub and stone
    # flower planters, sapling tray, retro teal fridge, black treatment chair, grey radio cabinet, reel audio recorder cabinet,
    # telescope on tripod, whiteboard on stand, teal test tube rack, fuse box. NOT the cream cabinet / desk safes (now
    # containers, note 107) and NOT the lanterns (note 106).
    "community.dylan.rf.casino_table", "community.dylan.rf.poker_table", "community.dylan.future_room_more.black_low_table",
    "community.dylan.garden.box_shrub", "community.dylan.garden.stone_shrub", "community.dylan.garden.stone_planter_",
    "community.dylan.garden.sapling_tray", "community.dylan.electronics.retro_fridge",
    "community.dylan.future_room_more.treatment_chair", "community.dylan.rf.radio_cabinet_grey",
    "community.dylan.rf.recorder_cabinet", "community.dylan.rf.telescope_tripod", "community.dylan.rf.whiteboard",
    "community.dylan.rf.test_tubes", "community.dylan.rf.fuse_box",
    # user, in game 2026-12-06: boombox, short wooden divider, potted plants (the Potted Plants card: empty pot, potted
    # shrubs, stacked pots, iron flower stand), ivy garden art frame, step ladder, wheelbarrow, BOOKIES sign, security
    # camera, and every diorama model / figure. NOT the diorama base blocks (moon_sand_ / moon_grey_ / grass_, wall
    # clipping fixed in note 111), NOT the alarm clock radios (note 111), NOT the lanterns (note 110), NOT the cream cabinet.
    "community.dylan.electronics.boombox", "community.dylan.garden.wooden_divider", "community.dylan.garden.empty_pot",
    "community.dylan.garden.potted_shrub_", "community.dylan.garden.stacked_pots_", "community.dylan.garden.flower_stand",
    "community.dylan.garden.ivy_frame", "community.dylan.garden.step_ladder", "community.dylan.garden.wheelbarrow",
    "community.dylan.store.bookies_sign", "community.dylan.electronics.security_camera",
    "community.dylan.diorama.astronaut", "community.dylan.diorama.kneeling_caveman", "community.dylan.diorama.caveman",
    "community.dylan.diorama.dish_antennas", "community.dylan.diorama.lunar_lander", "community.dylan.diorama.landing_pods",
    "community.dylan.diorama.habitat_", "community.dylan.diorama.solar_panels", "community.dylan.diorama.twin_domes",
    "community.dylan.diorama.three_rovers", "community.dylan.diorama.two_rovers", "community.dylan.diorama.moon_rover",
    "community.dylan.diorama.space_shuttle", "community.dylan.diorama.biodome_towers", "community.dylan.diorama.hide_hut",
    # user, in game 2026-12-06 (round 2): Dylan electronics / Random Furniture pieces and the diorama base blocks. NOT the
    # cream cabinet (stack seam, note 117), the Ham Radio Transceiver (made a ham radio, note 117), the lanterns (light
    # colours, note 117), the field radios (note 113).
    "community.dylan.electronics.blender", "community.dylan.electronics.camcorder", "community.dylan.electronics.car_battery",
    "community.dylan.electronics.compact_computer", "community.dylan.electronics.desk_fan",
    "community.dylan.electronics.desk_phone", "community.dylan.electronics.fax_machine",
    "community.dylan.electronics.game_console", "community.dylan.electronics.inkjet_printer",
    "community.dylan.electronics.keyboard", "community.dylan.electronics.mic_black", "community.dylan.electronics.mic_silver",
    "community.dylan.electronics.orange_terminal", "community.dylan.electronics.retro_computer",
    "community.dylan.electronics.scanner", "community.dylan.electronics.speaker_bar", "community.dylan.electronics.vcr",
    "community.dylan.future_room_more.delivery_robot", "community.dylan.rf.beige_computer", "community.dylan.rf.desk_rack",
    "community.dylan.rf.electric_cabinet_", "community.dylan.rf.green_screen_pc", "community.dylan.rf.grey_computer",
    "community.dylan.rf.heavy_machine", "community.dylan.rf.lab_unit", "community.dylan.rf.line_printer",
    "community.dylan.rf.metal_scrap", "community.dylan.rf.microscope_black", "community.dylan.rf.microscope_white",
    "community.dylan.rf.mill_machine", "community.dylan.rf.molding_machine", "community.dylan.rf.press_machine",
    "community.dylan.rf.robot_arm", "community.dylan.rf.white_terminal",
    "community.dylan.diorama.moon_sand_", "community.dylan.diorama.moon_grey_", "community.dylan.diorama.grass_",
    # user, in game 2026-12-06 (round 3): cream equipment cabinet (+ Reinforced), every lantern except Blue (lit pixels,
    # note 125), TikiTown bar cladding tall panel with foot rail
    "community.dylan.rf.cream_cabinet", "community.dylan.rf.lantern_white", "community.dylan.rf.lantern_red",
    "community.dylan.rf.lantern_cyan", "community.dylan.rf.lantern_pink", "community.dylan.rf.lantern_orange",
    "community.dylan.rf.lantern_yellow", "community.dylan.rf.lantern_green", "community.dylan.rf.lantern_purple",
    "community.dylan.rf.lantern_magenta", "worldessentials.tikitown.tikitown_furniture_02.cladding_tall_panel",
    # user, in game 2026-12-06 (round 4): the TikiTown bar counters (+ Reinforced), NOT the low cladding panel (note 126)
    "worldessentials.tikitown.tikitown_furniture_02.bar_",
    # user, in game 2026-12-06 (round 5): every Dylan appliance (TVs, radios, alarm clocks, field radios, ham radio), the bar
    # low cladding panel, the Blue Lantern (so every lantern). (The record player is NOT here: its Lifestyle: Hobbies hook was
    # restored the same day and is to be tested with the yoga test.)
    "community.dylan.electronics.retro_tv", "community.dylan.electronics.grey_crt_tv",
    "community.dylan.electronics.orange_radio", "community.dylan.electronics.black_media_player",
    "community.dylan.electronics.brown_media_player", "community.dylan.electronics.reel_recorder",
    "community.dylan.rf.field_radio_", "community.dylan.rf.lantern_blue",
    "worldessentials.tikitown.tikitown_furniture_02.cladding_low_panel",
    # record player: the Lifestyle hook gave no jukebox menu in game (user, 2026-12-06) -> static prop, accepted as is
    "community.dylan.electronics.record_player",
    # user, in game 2026-12-06 (round 6): Small Plant Crate, bar cladding low corner and post (so the whole bar cladding card)
    "community.dylan.garden.table_plant_crate", "worldessentials.tikitown.tikitown_furniture_02.cladding_",
    # Simon MD elevator doors (single player; MP untested, see note 85)
    "worldessentials.simonmd.elevator_doors",
    # TikiTown: Window Air Conditioner; every railing in Fences and Gates except the Gray Metal Stair Top Railing
    # (was "Stair Fence Sloped End") and its new stair railing (note 100), which are excluded below
    "worldessentials.tikitown.industry_window_ac", "worldessentials.tikitown.railing_",
    # user, in game 2026-12-14: "all tikitown Trash can category can be marked complete" (the 16 file-58 bins + their Reinforced versions,
    # i.e. the whole Trash Cans subcategory), and "the toilet roll holder can be marked complete"
    "worldessentials.tikitown.tt_bins_", "worldessentials.tikitown.props05_toilet_roll_holder",
    # user, in game 2026-12-14: "all mirrors, decals, posters, and art can be marked complete" (the file-57 wall art and decals,
    # tikitown_wall_decoration_05_* / tikitown_walls_decoration_09_*, and the 10 tterika mirrors). NOT the blinds, trim, fish tank.
    "worldessentials.tikitown.tikitown_wall_decoration_05_", "worldessentials.tikitown.tikitown_walls_decoration_09_",
    "worldessentials.tikitown.tterika.mirror_",
)
# (the Gray Metal Stair Top Railing and its stair railing were confirmed in game by the user, 2026-12-05: no exclusions left)
# (the desk safes, made containers in note 107, were re-confirmed with their Reinforced versions by the user, 2026-12-06)
CONFIRMED_EXCLUDE = ()


def piece_status(bid, sheet_status):
    """Resolve a single buildable's status with per-id overrides winning over the sheet default."""
    if bid and bid.startswith(CONFIRMED_ID_PREFIXES) and not bid.startswith(CONFIRMED_EXCLUDE):
        return "Completed"
    for pre in INPROGRESS_ID_PREFIXES:
        if bid and bid.startswith(pre):
            return "In Progress"
    if bid in COMPLETED_IDS:
        return "Completed"
    # every reinforced counter variant (counter_variants.py) confirmed in game (user, 2026-08-28),
    # incl. Steel Medical Counter with Shelves (Reinforced)
    if bid and bid.endswith(".reinforced"):
        return "Completed"
    for pre in COMPLETED_ID_PREFIXES:
        if bid and bid.startswith(pre):
            return "Completed"
    return sheet_status

# TikiTown source files (one per sheet; accurate where a pair exists)
TT_FILES = [
    "21_tikitown_walls_accurate.json","22_tikitown_doors.json","23_tikitown_furniture.json",
    "24_tikitown_bookshelves.json","25_tikitown_bedroom.json","26_tikitown_glass_accurate.json",
    "27_tikitown_newburbs_interiors_accurate.json","28_tikitown_newburbs_walls_accurate.json",
    "29_tikitown_garages.json","30_tikitown_shelving.json","31_tikitown_newburbs_roofs_accurate.json",
    "32_tikitown_newburbs_flags.json","33_tikitown_newburbs_doors_accurate.json",
    "34_tikitown_newburbs_windows_accurate.json",
    "35_tikitown_newburbs_trim.json",
    "36_tikitown_tterika_storage.json",
    "37_tikitown_soundproof.json",
    "38_tikitown_props14.json",
    "39_tikitown_wall_overlays.json",
    "40_tikitown_lower_walls.json",
    "41_tikitown_roof_slope_walls.json",
    "42_tikitown_garage_trim.json",
    "43_tikitown_wall_paint_cladding.json",
    "44_tikitown_wall_trim.json",
    "45_tikitown_ladders.json",
    "46_tikitown_barrel_planters.json",
    "47_tikitown_entertainment.json",
    "48_tikitown_rugs.json",
    "49_tikitown_signs.json",
    "50_tikitown_tile_floors.json",
    "51_tikitown_commercial_glass_walls.json",
    "52_tikitown_lighting.json",
    "53_tikitown_industry.json",
    "54_tikitown_railings.json",
    "55_tikitown_railings_02.json",
    "56_tikitown_bar_counters.json",   # note 114: tikitown_furniture_02 bar counters + cladding (not tested yet)
    "57_tikitown_decor_batch.json",    # note 138: posters, trim_01, LEDs, half wall, windows, props-05 (not tested yet)
    "58_tikitown_bins_raised_floors.json",   # note 139: tterika bins, raised floors, well spigot (not tested yet)
    "59_tikitown_tterika_batch.json",        # note 144: tterika mirrors, low tables, seating, blinds, frames, windows (not tested yet)
]

MOD_ID   = "TikiTownCommunityTest"
MOD_NAME = "Knox Buildworks - TikiTown + Community (TEST)"
REQUIRES = ["KnoxBuildworks","KnoxBuildworksVanillaExpanded","tikitown_tiles","UnofficialMappersCommunityTilePack",
            "RavenCreek_B42"]   # Simon MD buildables use Raven Creek's LCB42_SimonMDsTiles (2026-11-14)
TEST_TR_DIR = r"C:\Users\josep\Zomboid\Workshop\TikiTownTestBundle\Contents\mods\TikiTownTestBundle\42\media\lua\shared\Translate\EN"
UPLOAD_ROOT = r"C:\Users\josep\Zomboid\Workshop"
PROJECT_MIRROR = r"c:\Users\josep\Kiro\zomboid\tikitown\merged_test_upload"
LOG = r"c:\Users\josep\Kiro\pz_craft_loops\_mergedtest.txt"

# The sheet-number namespace is shared between TikiTown and Community sources, so a few prefixes
# collide (e.g. "35" = Dirkies counters in Community, but TikiTown's 35 is Newburbs trim). For
# TikiTown files, resolve the pack here FIRST; only fall back to the shared PACK_OF otherwise.
TT_PACK_OF = {
    "27": "TikiTown Newburbs", "28": "TikiTown Newburbs", "31": "TikiTown Newburbs",
    "32": "TikiTown Newburbs", "33": "TikiTown Newburbs", "34": "TikiTown Newburbs",
    "35": "TikiTown Newburbs",  # 35_tikitown_newburbs_trim.json (NOT Dirkies counters)
    "36": "TikiTown",           # 36_tikitown_tterika_storage.json (lockers / footlocker)
    "37": "TikiTown",           # 37_tikitown_soundproof.json (recording-studio panels; Completed)
    "38": "TikiTown",           # 38_tikitown_props14.json (rest of props-14 minus statue; In Progress)
    "39": "TikiTown",           # 39_tikitown_wall_overlays.json (lower wall overlays, 60 sheets; In Progress)
    "40": "TikiTown",           # 40_tikitown_lower_walls.json (lower walls as real walls, 60 sheets; In Progress)
    "41": "TikiTown",           # 41_tikitown_roof_slope_walls.json (gables, 63 sheets; In Progress)
    "42": "TikiTown",           # 42_tikitown_garage_trim.json (garage door frames, 63 sheets; In Progress)
    "43": "TikiTown",           # 43_tikitown_wall_paint_cladding.json (tterika paint / cladding; In Progress)
    "44": "TikiTown",           # 44_tikitown_wall_trim.json (tterika trim; In Progress)
    "45": "TikiTown",           # 45_tikitown_ladders.json (tterika ladder, ladders.py; In Progress)
    "46": "TikiTown",           # 46_tikitown_barrel_planters.json (8 barrel planters; In Progress)
    "47": "TikiTown",           # 47_tikitown_entertainment.json (poles, neon signs, bead curtain; In Progress)
    "48": "TikiTown",           # 48_tikitown_rugs.json (floral straight/corner pieces + street play 2x2; In Progress)
    "49": "TikiTown",           # 49_tikitown_signs.json (Ranger Station standing + wall sign; In Progress)
    "50": "TikiTown",           # 50_tikitown_tile_floors.json (6 tterika tile floors WE lacks; In Progress)
    "51": "TikiTown",           # 51_tikitown_commercial_glass_walls.json (tterika storefront glass + door frames; In Progress)
    "52": "TikiTown",           # 52_tikitown_lighting.json (tterika lamps, street + traffic lights; In Progress)
    "53": "TikiTown",           # 53_tikitown_industry.json (tterika vents, cabinet, wall computer, AC; In Progress)
    "54": "TikiTown",           # 54_tikitown_railings.json (tterika railings, 5 finishes; In Progress)
    "55": "TikiTown",           # 55_tikitown_railings_02.json (tikitown_railings_02 colours + wall handrail; In Progress)
    "56": "TikiTown",           # 56_tikitown_bar_counters.json (tikitown_furniture_02 bar counters + cladding; In Progress)
    "57": "TikiTown",           # 57_tikitown_decor_batch.json (note 138; In Progress)
    "58": "TikiTown",           # 58_tikitown_bins_raised_floors.json (note 139; In Progress)
    "59": "TikiTown",           # 59_tikitown_tterika_batch.json (note 144; In Progress)
}
# TikiTown sheets confirmed in-game. Newburbs trim (35) marked Completed by user (2026-08-28).
TT_COMPLETED = {"21","22","23","24","25","26","27","28","29","31","32","33","34","35",
                "30", "36",   # shelving + tterika storage confirmed (user, 2026-08-28)
                "37",         # soundproofing (all 5 pieces) confirmed (user, 2026-08-28)
                "38", "39", "40",  # props-14, wall overlays, lower walls: Completed for testing (user, 2026-08-28)
                "41", "42",        # roof slope walls, garage trim: Completed (user, 2026-11-08)
                "43", "44",        # tterika paint / cladding / trim: working in game (user, 2026-11-10)
                "45",              # tterika Rusted Iron Ladder: working in game (user, 2026-08-28)
                "46",              # barrel planters: "all of tikitown in progress is good" (user, 2026-08-28)
                "47",              # entertainment: "all of tikitown in progress can be marked complete" (user, 2026-08-28)
                "48", "49", "50", "51",   # rugs, signs, tile floors, storefront glass: same, user 2026-11-14
                "52"}              # tterika lighting: confirmed in game (user, 2026-11-14)

# TikiTown sheets that keep their KBW groups in the test bundle (see main)
TT_KEEP_GROUPS = {"22", "38", "39", "40", "41", "42",   # 22: doors in 12 type groups (naming round 2)
                  "43", "44",                             # one card per colour / trim family
                  "46",                                   # one "Barrel Planters" card (user)
                  "47",                                   # "Stripper Poles" card (user)
                  "48",                                   # one card per rug type (user, 2026-11-12)
                  "49",                                   # "Ranger Station Signs" card
                  "51",                                   # one card per frame colour + glass style
                  "52"}                                   # lamp / street-light / traffic-light cards
# Community sheets that keep their KBW groups in the test bundle, so each card reviews as it ships
# (user 2026-08-28: "the potted plants should be a single card")
COMM_KEEP_GROUPS = {"63", "64", "65", "66", "67", "68",
                    "83", "84",   # Dylan garden sheets (note 103): plant displays / potted plants / flower barrels / plant crates / raised beds cards
                    "77", "78", "79", "80",   # Dylan diorama / electronics / future room / random furniture (colour + variant cards)
                    "74", "75",   # foundation trim / column / floor / garage-door cards (community_addon_batch2.py)
                    "10",   # Knox Expansion 10_vegetation.json: one card per tree size + species (knox_vegetation.py)
                    "07",   # Simon MD decor: one card per neon colour (user 2026-11-17), posters, speakers ...
                    "88", "99b"}   # note 164: vanilla neon caps / show signs + WE's renamed strips / LED bar floors (cards are what's tested)
# Simon MD submod files confirmed in game
SIMON_COMPLETED = {"01"}          # scrap fences: all confirmed working (user, 2026-11-14)
# Simon MD test-bundle subcategories confirmed in game (user, 2026-11-17): counters (glass display counter +
# the 4 marble counter tops), garage doors, lockers, tables (glass low tables + barrel table); and every speaker
SIMON_COMPLETED_SUBCATS = {"Counters", "Garage Doors", "Lockers", "Tables",
                           "Fences", "Floors",     # + barricades, floor wedges (user, 2026-11-17)
                           "Couches", "Wardrobes"}  # wall benches with shoes, glass-front wardrobes (round 9)
# new Simon MD pieces inside an otherwise confirmed subcategory. (The 13 custom counter tops of notes 115 / 119 / 122 were
# listed here; all confirmed in game by the user, 2026-12-06, so they fall back to the confirmed Counters subcategory.)
SIMON_INPROGRESS_PREFIXES = ()
SIMON_COMPLETED_PREFIXES = ("worldessentials.simonmd.speaker_",
                            "worldessentials.simonmd.disco_ball", "worldessentials.simonmd.figure_tsargate",
                            # in-wall shelves: glass + oak, straight / corner / end / pillar, + reinforced
                            "worldessentials.simonmd.inwall_",
                            # user, in game 2026-11-17 (round 9): Retro Wave pictures + movie posters, T-800 and
                            # alien statues, wall shelves (with flowers / bonsai / empty), chalkboard, every
                            # table-top figure, glass display cabinet, military wall gun rack, wall clothes rack
                            "worldessentials.simonmd.poster_", "worldessentials.simonmd.statue_",
                            "worldessentials.simonmd.wall_shelf", "worldessentials.simonmd.chalkboard_",
                            "worldessentials.simonmd.figure_", "worldessentials.simonmd.display_cabinet_glass",
                            "worldessentials.simonmd.gun_rack_", "worldessentials.simonmd.hw_clothes_rack",
                            "worldessentials.simonmd.flowers_",    # flower buckets (round 11)
                            "worldessentials.simonmd.neon_",       # every neon colour + signs (round 17, 19)
                            "worldessentials.simonmd.bar_column_",  # bar corner shelves (round 19)
                            "worldessentials.simonmd.wine_",       # wine shelves (round 13)
                            "worldessentials.simonmd.sloped_",     # sloped-wall shelves (round 16)
                            # grey / black / navy planter boxes, potted purple rose (round 17)
                            "worldessentials.simonmd.planter_box_",
                            "worldessentials.simonmd.plant_potted_purple_rose")

def sheet_key(fname):
    return os.path.basename(fname).split("_")[0]

def generic_type(b):
    """Derive the generic object type (subcategory) from a buildable's real fields."""
    cat = (b.get("category") or "").strip()
    sub = (b.get("subcategory") or "").strip()
    ctype = (b.get("container") or {}).get("type")
    subl = sub.lower()
    if ctype == "counter" or "counter" in subl:         return "Counters"
    if cat == "Walls and Wall Finishes":                return "Walls"
    if cat == "Roofing":                                return "Roofs"
    if cat == "Stairs":                                 return "Stairs"
    # KBW Durability classes a wall-placed piece as a fence only if category is Fencing or the
    # subcategory contains "fence" ("Fencing" does not), so keep "Fences" here or test-bundle
    # fences get full wall health (450 base) instead of fence health (250 base).
    if cat in ("Fencing", "Fences & Gates"):            return "Fences"
    if cat == "Windows":                                return "Windows"
    if cat == "Doors":
        return "Garage Doors" if "garage" in subl else "Doors"
    if cat in ("Decorations", "Decorations and Landscaping"):
        return "Flags" if "flag" in subl else "Decorations"
    # Containers keep their own subcategory (Wardrobes, Pallets, Shelving...); only counter pieces
    # were caught above. Lumping all of them under "Counters" hid wardrobes and pallets there.
    if cat == "Containers":                             return sub or "Storage"
    if cat == "Furniture and Appliances":
        if "bed" in subl:   return "Beds"
        if "desk" in subl:  return "Desks"
        if "table" in subl: return "Tables"
        if "couch" in subl or "seat" in subl or "sofa" in subl: return "Couches"
        if "storage" in subl or "shelv" in subl or "bookshelf" in subl: return "Storage"
        return "Furniture"
    return cat or "Other"

def load_sources():
    """Yield (pack, status, filename, doc) for every source sheet."""
    for fn in TT_FILES:
        p = os.path.join(TT, fn)
        if not os.path.isfile(p):
            continue
        k = sheet_key(fn)
        pack = TT_PACK_OF.get(k) or PACK_OF.get(k, "TikiTown")
        status = "Completed" if k in TT_COMPLETED else "In Progress"
        yield pack, status, fn, json.load(open(p, encoding="utf-8"))
    for p in sorted(glob.glob(os.path.join(COMM, "*.json"))):
        fn = os.path.basename(p)
        k = sheet_key(fn)
        yield PACK_OF.get(k, "Community"), ("Completed" if k in COMPLETED_SHEETS else "In Progress"), fn, json.load(open(p, encoding="utf-8"))
    # Simon MD (Raven Creek's copy) submod, build_simonmd_mod.py (2026-11-14). Own pack label, so its
    # file numbers never meet the TikiTown / Community ones.
    # Knox Buildworks Expansion additions (vanilla sprites; knox_vegetation.py, 2026-11-17): own pack label
    import knox_vegetation as _kv
    for p in sorted(glob.glob(os.path.join(_kv.OUT_DIR, "*.json"))):
        # vegetation (trees, shrubs): confirmed in game (user, 2026-11-17)
        # escalator glass railings (escalator_railings.py, 2026-12-14): not tested yet
        # escalator railings confirmed in game (user, 2026-12-14)
        st = "Completed"
        yield "Knox Expansion", st, os.path.basename(p), json.load(open(p, encoding="utf-8"))
    # TEST ONLY (note 164): WE's own theatre neon strips + LED bar floors with the hand-off names / cards. The bundle runs without WE's
    # Expansion, so they are copied in here (in memory) to test the names before the WE dev ships them. Not tested in game yet.
    import vanilla_neon as _vn
    yield "Knox Expansion", "In Progress", "99b_we_neon_floors_test.json", _vn.test_bundle_document()
    import build_simonmd_mod as _sm
    for fn in _sm.SRC_FILES:
        p = os.path.join(_sm.SRC_DIR, fn)
        if os.path.isfile(p):
            yield ("Simon MD", "Completed" if sheet_key(fn) in SIMON_COMPLETED else "In Progress",
                   fn, json.load(open(p, encoding="utf-8")))

def main():
    # note 121: file 52 must match the light tile copies (it went stale once); always regenerate it
    import tikitown_lighting as _tl_fresh
    print("lighting definitions regenerated:", _tl_fresh.regenerate())
    up = os.path.join(UPLOAD_ROOT, MOD_ID)
    if os.path.isdir(up): shutil.rmtree(up)
    mod42 = os.path.join(up, "Contents", "mods", MOD_ID, "42")
    defs_dir = os.path.join(mod42, "media", "KnoxBuildworks", "definitions")
    tr_dir   = os.path.join(mod42, "media", "lua", "shared", "Translate", "EN")
    os.makedirs(defs_dir); os.makedirs(tr_dir)

    mi=[
        "name=%s"%MOD_NAME, "id=%s"%MOD_ID,
        "description=TEST bundle: every TikiTown + Community Knox Buildworks buildable, grouped by "
        "tile pack and In Progress/Completed status for in-game review. Not for release; do not run "
        "alongside the official standalone mods (duplicate ids).",
        "require=%s"%",".join(REQUIRES),
        "loadModAfter=%s"%",".join(REQUIRES),
        "versionMin=42.0", "tags=Build 42,Build",
        "tiledef=%s %d"%(_TV_PATCH_NAME, _TV_PATCH_ID),   # functional wall-mounted TV patch (v2, free id)
        "pack=%s"%SCREEN_TILESET,                          # generated wall-TV screen art
        "tiledef=%s %d"%(SCREEN_TILEDEF_NAME, SCREEN_TILEDEF_ID),
        "pack=%s"%VIEWSCREEN_PACK,                         # generated north-wall viewscreens
        "tiledef=%s %d"%(VIEWSCREEN_TILEDEF_NAME, VIEWSCREEN_TILEDEF_ID),
        "pack=%s"%FEARS_PACK,                              # generated Fears workbench orientations
        "tiledef=%s %d"%(FEARS_TILEDEF_NAME, FEARS_TILEDEF_ID),
        "pack=%s"%CASES_PACK,                              # generated military-case 2nd orientation
        "tiledef=%s %d"%(CASES_TILEDEF_NAME, CASES_TILEDEF_ID),
        "pack=%s"%ORANGE_COUCH_PACK,                       # generated orange Comfy couch ends (L couch)
        "tiledef=%s %d"%(ORANGE_COUCH_TILEDEF_NAME, ORANGE_COUCH_TILEDEF_ID),
        "pack=%s"%ICESHELL_PACK,                           # generated inert ice-machine shell (stage 1)
        "tiledef=%s %d"%(ICESHELL_TILEDEF_NAME, ICESHELL_TILEDEF_ID),
    ]
    import tikitown_wall_overlays as _two
    mi += _two.MODINFO_LINES                               # copied wall-overlay tiles (8179)
    import fuel_furnace_proto as _ffp0                      # EXPERIMENT: fuel furnace art copies (8177)
    mi += ["pack=%s" % _ffp0.TILESET, "tiledef=%s %d" % (_ffp0.TILEDEF_NAME, _ffp0.TILEDEF_ID)]
    import furnace_suite as _fs0                            # EXPERIMENT: furnace suite art + overlays (8176)
    mi += ["pack=%s" % _fs0.TILESET, "tiledef=%s %d" % (_fs0.TILEDEF_NAME, _fs0.TILEDEF_ID)]
    import fridge_doom as _fd0                              # TEST ONLY, never shipped: fridge screen image (8175)
    mi += ["pack=%s" % _fd0.TILESET, "tiledef=%s %d" % (_fd0.TILEDEF_NAME, _fd0.TILEDEF_ID)]
    import simonmd_doors_furniture as _sdf0                 # Raven Creek submod tile copies (8174)
    mi += _sdf0.modinfo_lines()
    import simonmd_elevators as _sel0                       # elevator doors: 8 tile copies (8173), 2026-11-30
    mi += _sel0.modinfo_lines()
    import simonmd_countertops as _sct1                     # marble counter-top sets for other packs' counters (8172), 2026-12
    mi += _sct1.modinfo_lines()
    import store_data as _std0                              # Dylan store copies (8170), note 92
    mi += _std0.MODINFO_LINES
    import debug_test_walls as _dbg0                        # TEST ONLY, never shipped: debug walls + floor (8171)
    mi += _dbg0.MODINFO_LINES
    open(os.path.join(mod42,"mod.info"),"w",encoding="utf-8").write("\n".join(mi)+"\n")
    _media=os.path.join(mod42,"media"); os.makedirs(_media, exist_ok=True)
    _sdf0.write_copy_assets(_media, os.path.join(os.path.dirname(mod42), "common", "media"))
    _sdf0.write_overlay_lua(os.path.join(_media, "lua", "server", "Items", _sdf0.OVERLAY_LUA_NAME))
    # elevator doors: tile copies, ride / link / menu Lua; the same tiles file holds the escalator rail copies + their depth
    _sel0.write_assets(_media, os.path.join(os.path.dirname(mod42), "common", "media"))
    _sel0.write_lua(os.path.join(_media, "lua"))
    import simonmd_countertops as _sct0                     # marble counter tops (2026-11-17)
    _sct0.write_assets(_media, os.path.join(os.path.dirname(mod42), "common", "media"))   # counter-top sets B / C3 / C4
    _sct0.write_lua(os.path.join(_media, "lua", "shared", _sct0.LUA_NAME))
    import simonmd_furniture2 as _sf20                      # Simon MD batch 2 figures (2026-11-17)
    _sf20.write_tabletop_lua(os.path.join(_media, "lua", "shared", _sf20.TABLETOP_LUA_NAME))
    _sf20.write_placement_lua(os.path.join(_media, "lua", "shared", _sf20.PLACEMENT_LUA_NAME))
    _sf20.write_neon_link_lua(os.path.join(_media, "lua", "shared", _sf20.NEON_LINK_LUA_NAME))
    import knox_vegetation as _kv0                          # BuildingCraft vegetation (2026-11-17)
    _kv0.main()
    _kv0.write_veg_lua(os.path.join(_media, "lua", "shared", _kv0.VEG_LUA))
    _kv0.write_test_shim(os.path.join(_media, "lua", "shared", _kv0.TEST_TREE_SHIM_LUA))
    write_tv_screen_assets(_media)
    write_viewscreen_assets(_media)
    # depth maps + tileGeometry load only from <mod>/common/media
    write_fears_assets(_media, os.path.join(os.path.dirname(mod42), "common", "media"))
    write_cases_assets(_media, os.path.join(os.path.dirname(mod42), "common", "media"))
    _oc_check = {}
    write_orange_couch_assets(_media, _oc_check)
    print("orange couch recolor check:", _oc_check)
    write_sofaking_depth_override(os.path.join(os.path.dirname(mod42), "common", "media"))
    # Dirkies beds / bathtub depth override (note 145)
    import dirkies_furniture_depth
    dirkies_furniture_depth.write_override(os.path.join(os.path.dirname(mod42), "common", "media"))
    # inert shell art (two-stage appliances); the test bundle also gets the fridge / freezer shells
    write_iceshell_assets(_media, os.path.join(os.path.dirname(mod42), "common", "media"), include_fridges=True)
    import store_assets as _sta0                            # Dylan store copies (neon sign, shop shelves), note 92
    _sta0.write_store_assets(_media, os.path.join(os.path.dirname(mod42), "common", "media"))
    # tikitown=True: the bundle loads after tikitown_tiles, so it also patches TikiTown sheets
    # (tterika_02 stacking + freestanding lockers)
    _write_tv_tiledef(os.path.join(_media, _TV_PATCH_NAME+".tiles"), tikitown=True)
    # runtime removal of collision flags the additive .patch.tiles merge cannot remove
    write_removal_lua(os.path.join(_media, "lua", "shared", "KBWCommunity_TileFixes.lua"), tikitown=True)
    # EXPERIMENT: our KBW stage properties (container capacities by type, multi-tile replace)
    from container_caps import write_container_caps_lua, LUA_NAME as _CC_LUA
    write_container_caps_lua(os.path.join(_media, "lua", "shared", _CC_LUA))
    # EXPERIMENT: workbench built-in tools (Tailoring Workbench needle) + bench craft menu
    import bench_tools
    bench_tools.write_assets(_media)
    # build-menu capacity text for those properties (client only)
    from container_caps import write_stage_info_lua, INFO_LUA_NAME as _SI_LUA
    write_stage_info_lua(os.path.join(_media, "lua", "client", _SI_LUA))
    # pick up / place keeps our builds' storage + name (shared: runs where the moveable action runs)
    from container_caps import write_pickup_lua, PICKUP_LUA_NAME as _PU_LUA
    write_pickup_lua(os.path.join(_media, "lua", "shared", _PU_LUA))
    # multi-tile builds pick up / smash as one piece (all tiles of a KBW group)
    from container_caps import write_multipart_lua, MULTIPART_LUA_NAME as _MP_LUA
    write_multipart_lua(os.path.join(_media, "lua", "shared", _MP_LUA))
    # Reinforced TK trash cans / dumpsters: capacity log + re-apply (note 134)
    from container_caps import write_container_enforce_lua, ENFORCE_LUA_NAME as _CE_LUA
    write_container_enforce_lua(os.path.join(_media, "lua", "shared", _CE_LUA))
    write_tv_screen_lua(os.path.join(_media, "lua", "shared", "KBWCommunity_TVScreens.lua"))
    # optional-mod hook of the Dylan record player (Lifestyle: Hobbies; the Sapph's Cooking blender hook was removed)
    import dylan_more_data as _dmd91
    _dmd91.write_optional_lua(os.path.join(_media, "lua", "shared", _dmd91.OPTIONAL_LUA_NAME))
    # fill overlays of the Black Desk Shelf Rack and the Lab Shelving (note 101)
    _dmd91.write_overlay_lua(os.path.join(_media, "lua", "server", "Items", _dmd91.OVERLAY_LUA_NAME))
    # sledgehammer destroy for our builds (vanilla blocks d_/e_/f_ sprites)
    write_destroy_lua(os.path.join(_media, "lua", "client", "KBWCommunity_Destroyable.lua"))
    # variant picker shows the base colour ("Red" / "Pink") instead of "Default" (note 136)
    import variant_default_label
    variant_default_label.write_lua(_media)
    # viewscreen image cycle (frosted -> Earth -> Mars); shared so the timed action exists server-side
    write_viewscreen_lua(os.path.join(_media, "lua", "shared", "KBWCommunity_Viewscreens.lua"))
    # counter-top appliance height (coffee makers / slicer on floor vs counter)
    write_tabletop_lua(os.path.join(_media, "lua", "shared", "KBWCommunity_TableTop.lua"))
    # TikiTown props-14 table-top pieces: same fix, own file (as shipped in the TikiTown submod)
    from kbw_tilepatch import write_tt_tabletop_lua
    write_tt_tabletop_lua(os.path.join(_media, "lua", "shared", "KBWTikiTown_TableTop.lua"))
    # ladders must hang on a wall (ladders.py); one copy covers both packs' ladders here
    from ladders import write_ladder_guard_lua, GUARD_LUA_COMMUNITY
    write_ladder_guard_lua(os.path.join(_media, "lua", "shared", GUARD_LUA_COMMUNITY))
    from kbw_tilepatch import write_gunrack_overlay_lua, GUNRACK_LUA_NAME
    write_gunrack_overlay_lua(os.path.join(_media, "lua", "server", "Items", GUNRACK_LUA_NAME))
    _sta0.write_overlay_lua(os.path.join(_media, "lua", "server", "Items", _std0.LUA_NAME))
    from kbw_tilepatch import write_pump_sink_water_lua, PUMP_WATER_LUA_NAME
    write_pump_sink_water_lua(os.path.join(_media, "lua", "server", PUMP_WATER_LUA_NAME))
    from ice_machine_ice import write_ice_lua       # ice machines -> Sapph's ice (2026-11-16)
    import wallscreen_placement                     # Wall Screen TV placement next to counters (2026-11-19)
    wallscreen_placement.write_lua(_media)
    write_ice_lua(_media)
    import electric_heating      # electric wall vents + Dirkies radiators (2026-12)
    electric_heating.write_all(_media)
    import neon_placement      # neon signs / strips next to counters and upper cabinets (2026-12)
    neon_placement.write_lua(_media)
    import light_group         # multi-tile lights (Pole Position / Show signs) switch as one (note 165)
    light_group.write_lua(_media)
    # ramp removal: WE's own files as WE ships them (2026-11-16; we_sync.WE_RAMP_FILES)
    import we_sync as _ws
    for _rel in _ws.WE_RAMP_FILES:
        _src = os.path.join(_ws.UPSTREAM, "World Essentials - Community Buildworks", *_rel.split("/"))
        _dst = os.path.join(_media, *_rel.split("/")[2:])
        os.makedirs(os.path.dirname(_dst), exist_ok=True)
        shutil.copyfile(_src, _dst)
    # local test-only Lua kept outside work/ (WE_submods/held_back/, not part of the hand-offs): copied into
    # the bundle when present
    _phun = os.path.join(os.path.dirname(_ws.WORK), "held_back", "World Essentials (base, our files only)", "42",
                         "media", "lua", "client", "Patches", "WorldEssentialsPhunInteriorsBuildRemoval_Client.lua")
    if os.path.isfile(_phun):                       # local only (not in the repo)
        _phun_dst = os.path.join(_media, "lua", "client", "Patches", os.path.basename(_phun))
        os.makedirs(os.path.dirname(_phun_dst), exist_ok=True)
        shutil.copyfile(_phun, _phun_dst)
    # World Essentials base-folder Lua from our WORK copy, so the bundle can test them without WE (2026-11-30):
    # Take Pinned batch fix (note 82) and Yoga Aids (note 83). The bundle runs without WE, so these are WE's
    # own file names: never enable the bundle together with World Essentials.
    _we_base_client = os.path.join(_ws.WORK, "World Essentials (base, our files only)", "42", "media", "lua", "client")
    for _fn in ("WorldEssentialsTakePinned.lua", "WorldEssentialsYogaAids.lua"):
        _src = os.path.join(_we_base_client, _fn)
        if os.path.isfile(_src):
            _dst = os.path.join(_media, "lua", "client", _fn)
            os.makedirs(os.path.dirname(_dst), exist_ok=True)
            shutil.copyfile(_src, _dst)
    # TikiTown wall overlays: our own copied tiles (as in the submod)
    from tikitown_wall_overlays import write_overlay_assets
    write_overlay_assets(_media, os.path.join(os.path.dirname(mod42), "common", "media"))
    # TEST ONLY: debug walls + floor (debug_test_walls.py); after the overlays, its depth lines are appended to theirs
    print("debug walls: %d tiles, %d depth assignments" % _dbg0.write_assets(
        _media, os.path.join(os.path.dirname(mod42), "common", "media")))
    # TEST ONLY: right-click "Spawn Test Structure" (38 x 38, three levels of debug walls / floors)
    import debug_test_structure as _dts
    _dts.write_lua(_media)
    # Electrical Cabinet Generator item scripts (one per facing; see tikitown_props14)
    import tikitown_props14 as _p14
    _p14.write_generator_items(_media)
    _p14.write_generator_icons(_media)
    _p14.write_generator_rotate_lua(os.path.join(_media, "lua", "shared", _p14.ROTATE_LUA_NAME))
    # two-storey wall pieces (top tile one level up) pass KBW's wall-support check
    write_multistorey_lua(os.path.join(_media, "lua", "shared", "KBWCommunity_MultiStorey.lua"))
    # wall overlays: the cursor also runs World Essentials' attachment check (no mid-build errors)
    from kbw_tilepatch import write_overlay_guard_lua
    write_overlay_guard_lua(os.path.join(_media, "lua", "shared", "KBWCommunity_OverlayGuard.lua"))
    # seating fixes for other packs' broken bed data (tterika double bed)
    write_seating_lua(os.path.join(_media, "lua", "shared", "KBWCommunity_Seating.lua"))
    # TEST ONLY: World Essentials' pole-light guard (the bundle runs without WE; tikitown_lighting.py)
    import tikitown_lighting as _tl
    _tl.write_test_pole_guard_lua(os.path.join(_media, "lua", "server", _tl.TEST_POLE_GUARD_LUA_NAME))

    merged=[]
    import name_tooltip_pass
    nt_tooltips={}
    seen=set(); dupes=0
    from collections import Counter
    cat_counts=Counter(); sub_counts=Counter()
    per_pack=Counter()
    merged_groups={}
    for pack, status, fn, doc in load_sources():
        # Source files can define their own materialGroups (e.g. the ice machine tiers). KBW only
        # resolves a group defined in the same file or by another loaded mod, so the merged file
        # must carry them, or those buildables are rejected ("references unknown material group").
        for gk, gv in (doc.get("materialGroups") or {}).items():
            if gk in merged_groups and merged_groups[gk] != gv:
                raise RuntimeError("materialGroup %s defined differently in two sources" % gk)
            merged_groups[gk]=gv
        # reinforced counters: military-crate cost, capacity 100 (counter_variants.py)
        import counter_variants
        counter_variants.add_variants(doc.setdefault("buildables", []))
        # neon signs / strips: our own wall check instead of needToBeAgainstWall (neon_placement.py, 2026-12)
        import neon_placement
        neon_placement.patch_buildables(doc["buildables"])
        for b in doc.get("buildables", []):
            bid=b.get("id")
            if bid in seen: dupes+=1; continue
            seen.add(bid)
            # per-piece status override (finer than sheet-level)
            pstatus = piece_status(bid, status)
            if pack == "Simon MD" and not bid.startswith(SIMON_INPROGRESS_PREFIXES) and (
                    generic_type(b) in SIMON_COMPLETED_SUBCATS
                    or any(bid.startswith(p) for p in SIMON_COMPLETED_PREFIXES)):
                pstatus = "Completed"
            top = "%s - %s" % (pack, pstatus)
            nb=json.loads(json.dumps(b))         # deep copy
            add_viewscreen_north_faces(nb)       # generated north-wall viewscreen art
            add_case_mirror_faces(nb)            # generated 2nd orientation for the military cases
            # name + tooltip pass, on the REAL categories (before the test regrouping below)
            name_tooltip_pass.apply([nb], nt_tooltips)
            nb["subcategory"]=generic_type(b)    # generic type as subcategory
            nb["category"]=top                   # pack + status as top-level
            # drop any group block so the test menu is a flat type list, not family groups -- except
            # sheets whose groups ARE the type entries (one card per sheet + piece type, heights /
            # variants inside: lower walls, wall overlays, cups) (user, 2026-08-28)
            if not ((pack.startswith("TikiTown") and sheet_key(fn) in TT_KEEP_GROUPS)
                    or (not pack.startswith("TikiTown") and sheet_key(fn) in COMM_KEEP_GROUPS)):
                nb.pop("group", None)
            merged.append(nb)
            cat_counts[top]+=1; sub_counts[nb["subcategory"]]+=1; per_pack[pack]+=1

    # (2026-08-28) the TEST Refrigerator (Fridge 100 / Freezer 100) experiment was dropped (user):
    # no longer needed.
    # Fridge / freezer tiers (1 tile; tiers 2-3 two-stage) -- confirmed in game (user, 2026-08-28)
    from align_appliance_costs import build_fridge_defs
    _fr, _fr_groups, _fr_tips, _fr_rep = build_fridge_defs()
    for _gk, _gv in _fr_groups.items():
        if _gk in merged_groups and merged_groups[_gk] != _gv:
            raise RuntimeError("materialGroup %s defined differently in two sources" % _gk)
        merged_groups[_gk] = _gv
    nt_tooltips.update(_fr_tips)
    for _b in _fr:
        if _b["id"] in seen:
            raise RuntimeError("duplicate buildable id %s" % _b["id"])
        seen.add(_b["id"])
        # fridge tiers, Future Room ones included: their door-screen TV works too (user, in game
        # 2026-08-28: "our new TV fridges work")
        _b["category"] = "Community - Completed"
        _b["subcategory"] = "Fridges"
        merged.append(_b); cat_counts[_b["category"]] += 1
    print("\n".join(_fr_rep))
    # hand-pump sinks (pump_sinks.py): In Progress until confirmed in game
    from pump_sinks import build_pump_sink_defs
    _ps, _ps_tips, _ps_rep = build_pump_sink_defs()
    nt_tooltips.update(_ps_tips)
    for _b in _ps:
        if _b["id"] in seen:
            raise RuntimeError("duplicate buildable id %s" % _b["id"])
        seen.add(_b["id"])
        _b["category"] = "Community - Completed"   # working in game (user, 2026-11-09)
        _b["subcategory"] = "Sinks"
        merged.append(_b); cat_counts[_b["category"]] += 1   # keeps its "Hand Pump Sinks" card
    print("\n".join(_ps_rep))
    # EXPERIMENT (user, 2026-11-12): fuel-fired furnace on B42's unused CraftLogic machine path.
    # Test bundle only (fuel_furnace_proto.py): entity + recipe script, one KBW buildable.
    import fuel_furnace_proto as _ffp
    _ffp.write_tile_assets(_media, os.path.join(os.path.dirname(mod42), "common", "media"))
    _ffp.write_scripts(_media)
    _ffp.write_ui_lua(_media)
    _ffp.write_translations(tr_dir)                # Recipes.json + Fluids.json (molten fluids)
    _b = _ffp.buildable()
    if _b["id"] in seen:
        raise RuntimeError("duplicate buildable id %s" % _b["id"])
    seen.add(_b["id"])
    merged.append(_b); cat_counts[_b["category"]] += 1
    # EXPERIMENT (user, 2026-11-13): furnace suite on Dirkies' furnace art (furnace_suite.py)
    import furnace_suite as _fs
    _fs.write_tile_assets(_media, os.path.join(os.path.dirname(mod42), "common", "media"),
                          preview_path=os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                                    "_furnace_suite_preview.png"))
    _fs.write_scripts(_media)
    _fs.write_lua(_media)
    _fs.write_translations(tr_dir)
    # TEST ONLY, never shipped (user, 2026-11-13: screenshot only): image on the Future fridge screen
    import fridge_doom as _fd
    _fd.write_assets(_media)
    _fd.write_lua(_media)
    for _b in _fs.buildables():
        if _b["id"] in seen:
            raise RuntimeError("duplicate buildable id %s" % _b["id"])
        seen.add(_b["id"])
        merged.append(_b); cat_counts[_b["category"]] += 1
    # TEST ONLY, never shipped (user, 2026-12-14): debug-colour Newburbs interior walls + floor for screenshots
    for _b in _dbg0.buildables():
        if _b["id"] in seen:
            raise RuntimeError("duplicate buildable id %s" % _b["id"])
        seen.add(_b["id"])
        merged.append(_b); cat_counts[_b["category"]] += 1
    # vanilla ladders (ladders.py): In Progress until confirmed in game
    from ladders import build_vanilla_ladder_defs
    _ld, _ld_tips, _ld_rep = build_vanilla_ladder_defs()
    nt_tooltips.update(_ld_tips)
    for _b in _ld:
        if _b["id"] in seen:
            raise RuntimeError("duplicate buildable id %s" % _b["id"])
        seen.add(_b["id"])
        # every ladder (vanilla, iron + top, caged) confirmed working in game (user, 2026-08-28)
        _b["category"] = "Community - Completed"
        _b["subcategory"] = "Ladders"
        merged.append(_b); cat_counts[_b["category"]] += 1   # keeps its "Ladders" card
    print("\n".join(_ld_rep))
    # EXPERIMENT: built-in bench tools on the configured workbenches (bench_tools.py)
    print("bench tools on: %s" % bench_tools.apply_to_buildables(merged))
    # moveable rotation for pieces whose tile pack groups the facings badly (rotation_fix.py)
    import rotation_fix
    _rot, _rot_rep = rotation_fix.build_offsets(merged, rotation_fix.load_sheets())
    rotation_fix.write_rotation_lua(os.path.join(_media, "lua", "shared", rotation_fix.LUA_NAME), _rot)
    # "Restore Window" (note 81, 2026-11-30): same generator as the TikiTown submod, from the bundle's pieces
    import window_restore
    print("window restore: %s" % (window_restore.write_window_restore_lua(os.path.join(_media, "lua"), merged,
                                                                           rotation_fix.load_sheets()),))
    print("street light bulbs: %s" % _tl.write_street_light_bulb_lua(os.path.join(_media, "lua")))
    print("rotation: fixed %d pieces (%d sprites), engine already rotates %d" % (
        _rot_rep["fixed"], len(_rot), _rot_rep["already"]))
    for _reason, _ids in sorted(_rot_rep["skipped"].items()):
        print("rotation skipped (%s): %d e.g. %s" % (_reason, len(_ids), ", ".join(_ids[:3])))
    name_tooltip_pass.split_shared_keys(merged)   # unique translationKey per distinct name
    _rt = retest_pass(merged)
    print("retest (repacked art): %d Completed pieces moved back to In Progress %s" % (sum(_rt.values()), dict(_rt)))
    from kbw_sort_order import md5_order
    md5_order(merged)                              # keeps KBW's registry sort shallow (kbw_sort_order.py)
    out_doc={"schemaVersion":1,"category":"Walls",
             "source":"MERGED TEST - all TikiTown + Community deliverables; category=<pack> - <status>, subcategory=<generic type>.",
             "materialGroups":merged_groups,
             "buildables":merged}
    import kbwve_name_fixes                         # Knox VE pieces renamed through patches (the Community submod ships the same)
    out_doc["patches"] = kbwve_name_fixes.patches()
    out_fn="90_merged_test_all.json"
    json.dump(out_doc, open(os.path.join(defs_dir,out_fn),"w",encoding="utf-8"), indent=1, ensure_ascii=False)
    json.dump({"schemaVersion":1,"definitions":["media/KnoxBuildworks/definitions/%s"%out_fn]},
              open(os.path.join(mod42,"media","KnoxBuildworks","manifest.json"),"w",encoding="utf-8"))

    _sel0.write_translations(tr_dir)                # elevator menu texts (ContextMenu.json)
    # ship the complete translation tables (same as official TikiTown mod)
    for tf in ("IG_UI.json","Tooltip.json"):
        src=os.path.join(TEST_TR_DIR, tf)
        if os.path.isfile(src): shutil.copyfile(src, os.path.join(tr_dir, tf))
    # the copied table predates newer sheets and later renames: the merged definitions are the
    # source of truth, so their displayName wins for every key they carry
    _ig_path=os.path.join(tr_dir, "IG_UI.json")
    _ig=json.load(open(_ig_path, encoding="utf-8")) if os.path.isfile(_ig_path) else {}
    _added=_changed=0
    for nb in merged:
        tk=nb.get("translationKey"); dn=nb.get("displayName")
        if not tk or not dn:
            continue
        if tk not in _ig:
            _added+=1
        elif _ig[tk]!=dn:
            _changed+=1
        _ig[tk]=dn
    # card titles of the groups we kept (definitions are the source of truth)
    for nb in merged:
        g=nb.get("group") or {}
        if g.get("translationKey") and g.get("name"):
            _ig[g["translationKey"]]=g["name"]
    import name_tooltip_pass as _ntp
    for _k, _t in _ntp.variant_label_texts(merged).items():
        _ig.setdefault(_k, _t)                       # variant picker labels (bug scan item 7)
    # "Build first: <shell name>" instead of the raw previous-stage id
    from container_caps import previous_stage_names
    _prev_names = previous_stage_names(merged)
    _ig.update(_prev_names)
    _ig.update(kbwve_name_fixes.translations())      # Knox VE pieces renamed through out_doc["patches"]
    print("build-first names: %d" % len(_prev_names))
    # container types vanilla has no title for (the Dylan Heavy Safe: "safe"), note 99
    import container_titles
    _ig.update(container_titles.missing_titles(merged))
    _ig.update(bench_tools.TRANSLATIONS["IG_UI"])
    _ig["IGUI_KBWTikiTown_RotateGenerator"] = "Rotate"   # tikitown_props14.ROTATE_LABEL_KEY
    import tikitown_props14 as _p14
    _item_names = dict(bench_tools.TRANSLATIONS["ItemName"])
    _item_names.update(_p14.GEN_ITEM_NAMES)        # Electrical Cabinet Generator items
    json.dump(_item_names, open(os.path.join(tr_dir, "ItemName.json"), "w", encoding="utf-8"),
              indent=1, ensure_ascii=False)
    json.dump(_ig, open(_ig_path, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    print("test translations: added %d, updated %d names" % (_added, _changed))
    # shared tooltip keys: never ship KBW-owned keys, generic text for ours (see tooltip_fix.py)
    from tooltip_fix import fix_file, SHARED_TEXT
    _tt_path = os.path.join(tr_dir, "Tooltip.json")
    # only our name/tooltip-pass type keys (the copied per-piece table just repeated names)
    _tt = dict(nt_tooltips)
    json.dump(_tt, open(_tt_path, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    print("tooltip fix: %s" % (fix_file(_tt_path),))

    # workshop wrapper
    wt=["version=1","id=","title=%s"%MOD_NAME,
        "description=Developer TEST bundle: all TikiTown + Community Knox buildables, grouped by tile pack and status.",
        "description=","description=Requires Knox Buildworks, KBW Vanilla Expanded, Drazion's Tilepack, and the Community Tilepack.",
        "tags=Build 42;Building;WIP","visibility=private"]
    open(os.path.join(up,"workshop.txt"),"w",encoding="utf-8").write("\n".join(wt)+"\n")
    prev=r"C:\Users\josep\Zomboid\Workshop\TikiTownTestBundle\preview.png"
    if os.path.isfile(prev): shutil.copyfile(prev, os.path.join(up,"preview.png"))

    if os.path.isdir(PROJECT_MIRROR): shutil.rmtree(PROJECT_MIRROR)
    shutil.copytree(up, PROJECT_MIRROR)

    rpt=["MERGED TEST mod -> %s"%up, "total buildables: %d"%len(merged),
         "duplicate ids skipped: %d"%dupes, "", "per pack:"]
    for p,n in sorted(per_pack.items()): rpt.append("  %5d  %s"%(n,p))
    rpt.append(""); rpt.append("top-level categories (<pack> - <status>):")
    for c,n in sorted(cat_counts.items()): rpt.append("  %5d  %s"%(n,c))
    rpt.append(""); rpt.append("subcategories (generic type):")
    for s,n in sorted(sub_counts.items()): rpt.append("  %5d  %s"%(n,s))
    open(LOG,"w",encoding="utf-8").write("\n".join(rpt))
    print("done", len(merged), "buildables")

if __name__=="__main__":
    main()
