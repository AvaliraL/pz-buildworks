# -*- coding: utf-8 -*-
"""Export our tile-sheet work into the git repo (c:\\Users\\josep\\Kiro\\pz-buildworks).

The repo replaces zipped hand-offs to the World Essentials dev: he gets a GitHub compare link.

  python export_repo.py --baseline   # we/ <- zomboid/WE_submods/upstream (WE's shipped version)
  python export_repo.py              # we/ <- zomboid/WE_submods/work, plus src/ and notes/

History model: commit the baseline whenever WE updates (after _refresh_upstream.py), then commit
our work on top. Each hand-off = compare link between the baseline tag and our commit.
Mirrors trees: files removed on our side are removed from the repo too.
"""
import os, sys, shutil, filecmp

K = r"c:\Users\josep\Kiro"
REPO = os.path.join(K, "pz-buildworks")
P = os.path.join(K, "pz_craft_loops")
SUBMODS = ["World Essentials - Community Buildworks", "World Essentials - TikiTown Buildworks",
           "World Essentials (base, our files only)",
           "World Essentials - Raven Creek Buildworks"]
# Raven Creek Buildworks (2026-11-15, was "Simon MD Buildworks"): gated on RavenCreek_B42. WE had
# merged its 12 fences into Knox Buildworks Expansion (35_simonmd_fencing.json) with no gate; the
# hand-off asks to move them back into this submod (same ids) and drop file 35 + its keys there.
EXPANSION = "World Essentials - Knox Buildworks Expansion (our files only)"
# (2026-11-24) WE's 2026-11-24 update merged Raven Creek Buildworks INTO Knox Buildworks Expansion
# (raven_02..09 definitions, KBWRavenCreek pack / tiles / Lua, no RavenCreek_B42 gate) instead of
# shipping it as its own submod. Until we decide whether to follow that layout, our separate submod
# is not exported (the baseline drops it, as WE doesn't ship it).
HELD = {"World Essentials - Raven Creek Buildworks"}

SRC_SCRIPTS = [
    "build_community_mod.py", "build_tikitown_mod.py", "build_merged_test_mod.py", "kbw_tilepatch.py",
    "we_sync.py", "we_dylan.py", "tooltip_fix.py", "name_tooltip_pass.py", "we_bug_pass.py",
    "_vendor_we_dylan.py", "_refresh_upstream.py", "_refresh_upstream_keep_work.py", "_takepinned_mp_mock.py", "_glass_depth_audit.py", "_run_all.py", "patch_we_tooltips.py",
    "_audit_faces.py", "classify_wall_pieces.py", "gen_wall_full.py", "export_repo.py",
    "align_appliance_costs.py", "counter_variants.py", "container_caps.py", "rotation_fix.py",
    # sheet generators + bench tools (deliverables are built from these)
    "dirkies_couches.py", "dirkies_bedroom.py", "dirkies_stairs.py", "tikitown_tterika_storage.py",
    "bench_tools.py", "we_inventory.py", "apply_catpass.py", "tikitown_soundproof.py",
    "tikitown_props14.py", "tikitown_wall_overlays.py", "tikitown_wall_extras.py",
    "slope_pairing.py", "tikitown_naming_pass.py", "kbw_sort_depth_check.py", "recipe_check.py",
    "sheet_coverage.py", "tikitown_corner_fix.py", "tikitown_plaster_fix.py", "_we_collision_check.py",
    "tikitown_wall_detailing.py", "kbw_sort_order.py", "pump_sinks.py", "tile_coverage_inventory.py",
    "ladders.py", "dirkies_decor_house.py", "dirkies_window_decor.py", "dirkies_medical.py",
    "tikitown_barrel_planters.py", "dylan_gun_racks.py", "dylan_future_room_extras.py",
    "tikitown_entertainment.py", "tikitown_rugs.py", "tikitown_signs.py", "tikitown_tile_floors.py",
    "tikitown_commercial_glass_walls.py", "tikitown_lighting.py", "tikitown_industry.py", "tterika_railings.py", "tikitown_railings_more.py",
    "build_simonmd_mod.py", "simonmd_fencing.py", "simonmd_doors_furniture.py", "ice_machine_ice.py", "electric_heating.py", "_electric_heating_test.py", "simonmd_barricades.py", "simonmd_countertops.py", "simonmd_countertop_variants.json", "_countertop_scan.py", "simonmd_furniture2.py", "shelf_relayout.py", "knox_vegetation.py", "map_buildmenu_addons.py", "buildingcraft_b42_inventory.py",
    "container_capacity_audit.py", "fix_container_caps_to_tile.py",
    "blackwood_props.py", "monitoring_tvs.py", "vehicle_ramps.py", "we_update_check.py",
    "_refresh_upstream_keep_work.py", "wallscreen_placement.py",
    "community_addon_batch2.py", "dirkies_radiators.py",
    "dylan_more_sheets.py", "dylan_more_data.py", "_dylan_electronics_test.py",
    "store_sheets.py", "store_data.py", "store_assets.py", "garden_sheets.py",
    # 2026-12-06 round (notes 78-131). tikitown_xc3_neon.py is NOT listed: it holds two faction names (the withdrawn emblem signs);
    # export_repo writes a content-free stub in its place (XC3_STUB) so the exported builders still import.
    "tikitown_bar_counters.py", "tikitown_bar_cladding.py", "simonmd_custom_tops.py", "simonmd_elevators.py",
    "neon_placement.py", "window_restore.py", "container_titles.py",
    "_seam_fix.py", "_n124_port.py", "_n124_test.py", "_n118_test.py", "_n118_port.py", "_n113_comp.py",
    "_note112_test.py", "_note121_test.py", "_street_light_bulbs_test.py", "_neon_placement_test.py",
    "_test_elevator_mock.py", "_lua_check.py", "_wallobject_solid_audit.py", "_verify95.py", "_audit99.py",
    "_p101_bbox.py", "_we_yoga_aids_test.py", "_we_own_diff.py", "_countertop_lua_test.py", "knox_vegetation.py",
    "fix_inwall_bookshelf_passthrough.py",
    "we_grid_allowlist.py", "corner_trim.py", "_scanC_fix135_test.py", "variant_default_label.py", "_variant_default_label_test.py",     # note 135 (bug scan C-1 / C-2 / C-3)
    "escalator_railings.py", "_escalator_map_scan.py",                          # note 137
    "tikitown_decor_batch.py", "_tiki_batch_scan.py",                           # note 138
    "dirkies_furniture_more.py", "_bed_solve.py", "_dirkies_twin_check.py",     # note 140
    "dirkies_walls_windows.py",                                                  # note 141
    "tterika_batch.py", "_sheet_cover.py", "_group_summary.py",                  # note 144
    "dirkies_furniture_depth.py", "_depth_seam85.py", "_seam_scan85.py",         # note 145
    "_fix145b_verify.py", "_bt_overlay_check.py",                                # note 146
    "debug_test_walls.py", "_debug_walls_verify.py",                             # test bundle only (debug walls)
    "debug_test_structure.py", "_struct_spawner_test.py", "_struct_join_check.py", "_struct_syntax.py",   # test structure
    "_esc_floor_check.py", "_esc_depth_view.py", "_led_check.py", "_fix147_verify.py",                    # note 147
    "_trellis_stack.py", "_trellis_stack2.py",                                   # note 146 correction
    "tt_polish_copies.py", "_tt_round_scan.py", "_fix152_view.py", "_fix152_verify.py", "_fix151_verify.py",
    "_bt_sign_scan.py", "_bt_sign_px.py", "_bt_rack_view.py", "_fix149_verify.py",   # notes 149-152
    "_bt_sign_raise.py", "_fishtank_scan.py", "_tt_inprog_scan.py", "_tt_bins_scan.py", "_fix154_verify.py",   # note 154
    "_poster_props_scan.py", "_poster_patch_check.py", "_wall_host_props.py", "_poster_compare.py",           # note 155
    "_trim_props_scan.py", "_wall_kind_overlay_scan.py", "_fix156_verify.py",                                   # note 156
    "_wall_replace_scan.py", "_nonsolid_wall_scan.py", "_nonsolid_detail.py", "_nonsolid_detail2.py",          # note 156 follow-up
    "_door_trim_check.py", "_door_trim_view.py", "_we_wallattach_scan.py", "_fix157_verify.py",               # note 157
    "_fishtank_depth_probe.py",                                                                                # note 158
    "tt_centre_copies.py", "_wallart_overhang_scan.py", "_wallart_clip_scan.py", "_wallart_centre_scan.py", "_wallart_overlap_scan.py",
    "_wallart_centre_list.py", "_poster_list.py", "_poster_edge_view.py", "_fix159_verify.py",                # note 159
    "tt_trim_ends.py", "_trim_ends_check.py", "_trim_end_art.py", "_fix160_verify.py",                         # note 160
    "_trim_end_slope.py",                                                                                       # note 160 swap
    "tt_trim_depth.py", "_trim_footprint_check.py", "_fix163_verify.py",                                       # note 163
    "vanilla_neon.py", "_vanilla_neon_scan.py", "_vanilla_neon_summary.py", "_vanilla_neon_sheet.py", "_vanilla_neon_colours.py",
    "_vanilla_neon_shapes.py", "_vanilla_sign_props.py", "_we_neon_strip_scan.py", "_we_neon_strip_def.py", "_we_bc_lights.py",
    "_we_sign_uses.py", "_kve_neon_scan.py", "_kve_neon_defs.py", "_pole_position_view.py", "_pole_position_view2.py",
    "_find_neon_history.py", "_fix164_verify.py", "_led_floor_scan.py", "_led_floor_where.py", "_bundle_we_neon_check.py",  # note 164
    "light_group.py", "_light_group_test.py",                                                                   # note 165
    "led_floor_lights.py", "_led_floor_tex.py", "_round166_scan.py", "_floor_scrap_scan.py", "_neon_on_scan.py",
    "_crown_end_view.py", "_fishtank_px_view.py", "_fishtank_nw_view.py", "_fix166_verify.py", "_fix166b_check.py",
    "_fix166c_verify.py", "theatre_neon_copies.py", "_theatre_strip_gap.py", "_fix166d_verify.py",            # note 166
    "_fix166e_check.py", "_fix166f_verify.py", "_strip_def_diff.py", "_handoff166_scope.py", "_inprogress_list.py",
    "kbwve_name_fixes.py", "_walk_sign_view.py", "_fix167_verify.py",                                          # note 167
    "textured_walls.py", "_textured_walls_zoom.py", "_textured_seam_check.py",                                 # test bundle only
    "economy_computers_suggestion.py", "_computer_scan.py", "_multipart_level_test.py",                         # note 168
    "_we_pulled_check.py", "_we_pulled_detail.py", "_reconcile_we_2026_12_30.py", "_new_since_last_merge.py",
    "dirkies_fm_copies.py", "_fm_join_view.py", "_fm_alpha_view.py", "_deck_solve.py", "_dh_check.py", "_fix148_verify.py",  # note 148

]
XC3_STUB = '''"""Stub. The generator for the withdrawn emblem neon signs is not part of the public repo (it names two
game factions). ENABLED False means it builds nothing, which is what the shipped build does too."""
ENABLED = False
SIGNS = ()
SIGN_NAME = {}


def tile_defs():
    return [], []


def sprite(sign, face):
    raise KeyError(sign)
'''
FACTION_A, FACTION_B = "Kev" + "es", "Agn" + "us"      # spelled in two parts so this file does not carry them
NAME_RE = FACTION_A + "|" + FACTION_B
TIKI_SRC = [  # build_tikitown_mod.SRC_FILES
    "21_tikitown_walls_accurate.json", "22_tikitown_doors.json", "23_tikitown_furniture.json",
    "24_tikitown_bookshelves.json", "25_tikitown_bedroom.json", "26_tikitown_glass_accurate.json",
    "27_tikitown_newburbs_interiors_accurate.json", "28_tikitown_newburbs_walls_accurate.json",
    "29_tikitown_garages.json", "30_tikitown_shelving.json", "31_tikitown_newburbs_roofs_accurate.json",
    "32_tikitown_newburbs_flags.json", "33_tikitown_newburbs_doors_accurate.json",
    "34_tikitown_newburbs_windows_accurate.json",
    # 35-42 were missing from the mirror until 2026-11-08
    "35_tikitown_newburbs_trim.json", "36_tikitown_tterika_storage.json", "37_tikitown_soundproof.json",
    "38_tikitown_props14.json", "39_tikitown_wall_overlays.json", "40_tikitown_lower_walls.json",
    "41_tikitown_roof_slope_walls.json", "42_tikitown_garage_trim.json",
    "43_tikitown_wall_paint_cladding.json", "44_tikitown_wall_trim.json",
    "45_tikitown_ladders.json", "46_tikitown_barrel_planters.json", "47_tikitown_entertainment.json",
    "48_tikitown_rugs.json", "49_tikitown_signs.json", "50_tikitown_tile_floors.json",
    "51_tikitown_commercial_glass_walls.json", "52_tikitown_lighting.json", "53_tikitown_industry.json", "54_tikitown_railings.json", "55_tikitown_railings_02.json", "56_tikitown_bar_counters.json",
    "57_tikitown_decor_batch.json", "58_tikitown_bins_raised_floors.json", "59_tikitown_tterika_batch.json",
]


def mirror(src, dst, keep=lambda rel: True):
    """Make dst an exact copy of src (filtered by keep). Returns (added, changed, removed)."""
    a = c = r = 0
    want = {}
    for d, _, fs in os.walk(src):
        for f in fs:
            rel = os.path.relpath(os.path.join(d, f), src)
            if keep(rel):
                want[rel] = os.path.join(d, f)
    have = set()
    if os.path.isdir(dst):
        for d, _, fs in os.walk(dst):
            for f in fs:
                have.add(os.path.relpath(os.path.join(d, f), dst))
    for rel in have - set(want):
        os.remove(os.path.join(dst, rel)); r += 1
    for rel, s in want.items():
        t = os.path.join(dst, rel)
        if os.path.isfile(t) and filecmp.cmp(s, t, shallow=False):
            continue
        c += os.path.isfile(t); a += not os.path.isfile(t)
        os.makedirs(os.path.dirname(t), exist_ok=True)
        shutil.copy2(s, t)
    for d, ds, fs in sorted(os.walk(dst, topdown=False), reverse=False):   # prune empty dirs
        if d != dst and not os.listdir(d):
            os.rmdir(d)
    return a, c, r


def _json_style(raw):
    """Find a json.dumps style that reproduces `raw` (bytes) exactly, or None."""
    import json
    try:
        text = raw.decode("utf-8-sig")
        data = json.loads(text)
    except Exception:
        return None
    bom = raw.startswith(b"\xef\xbb\xbf")
    nl = "\r\n" if "\r\n" in text else "\n"
    for indent in (1, 2, 4, "\t", None):
        for ascii_ in (False, True):
            for seps in (None, (",", ":")):
                body = json.dumps(data, indent=indent, ensure_ascii=ascii_, separators=seps)
                for tail in ("", nl):
                    cand = body.replace("\n", nl) + tail
                    if cand == text:
                        return (indent, ascii_, seps, nl, tail, bom)
    return None


def match_we_format(we_dir, baseline_dir):
    """Rewrite each changed JSON in we_dir in the exact formatting of its baseline file, so a
    compare shows only real changes. Only when the style reproduces the baseline byte for byte."""
    import json
    done, skipped = 0, []
    for d, _, fs in os.walk(we_dir):
        for f in fs:
            if not f.endswith(".json"):
                continue
            p = os.path.join(d, f)
            q = os.path.join(baseline_dir, os.path.relpath(p, we_dir))
            if not os.path.isfile(q):
                continue
            style = _json_style(open(q, "rb").read())
            if style is None:
                skipped.append(os.path.relpath(p, we_dir)); continue
            indent, ascii_, seps, nl, tail, bom = style
            data = json.loads(open(p, "rb").read().decode("utf-8-sig"))
            # (2026-11-14) WE ships the definitions in its own buildable order, not our md5 order, so
            # a compare listed every line of an unchanged file. Follow the baseline's order (ids WE
            # has keep WE's position; new ids follow in our order): data-neutral.
            base = json.loads(open(q, "rb").read().decode("utf-8-sig"))
            if (isinstance(data, dict) and isinstance(base, dict) and isinstance(data.get("buildables"), list)
                    and isinstance(base.get("buildables"), list)):
                ours = {b.get("id"): b for b in data["buildables"]}
                pos = [b.get("id") for b in base["buildables"]]
                known = set(pos)
                data["buildables"] = ([ours[i] for i in pos if i in ours]
                                      + [b for b in data["buildables"] if b.get("id") not in known])
            elif (isinstance(data, dict) and isinstance(base, dict) and data and base
                  and all(isinstance(v, str) for v in data.values())
                  and all(isinstance(v, str) for v in base.values())):
                # flat translation tables (IG_UI / Tooltip): WE's key order, then our new keys
                data = dict([(kk, data[kk]) for kk in base if kk in data]
                            + [(kk, v) for kk, v in data.items() if kk not in base])
            out = json.dumps(data, indent=indent, ensure_ascii=ascii_, separators=seps).replace("\n", nl) + tail
            raw = (b"\xef\xbb\xbf" if bom else b"") + out.encode("utf-8")
            if raw != open(p, "rb").read():
                open(p, "wb").write(raw); done += 1
    return done, skipped


TEXT_EXT = (".lua", ".txt", ".md", ".info")


def match_we_newlines(we_dir, baseline_dir):
    """(2026-11-16) WE ships some of our Lua with CRLF line endings; ours are LF. The repo keeps bytes
    as they are (.gitattributes `* -text`), so a compare showed every line of such a file as changed.
    Rewrite each text file in we_dir with the line endings of its baseline copy: data-neutral."""
    done = 0
    for d, _, fs in os.walk(we_dir):
        for f in fs:
            if not f.endswith(TEXT_EXT):
                continue
            p = os.path.join(d, f)
            q = os.path.join(baseline_dir, os.path.relpath(p, we_dir))
            if not os.path.isfile(q):
                continue
            base, raw = open(q, "rb").read(), open(p, "rb").read()
            want = b"\r\n" if b"\r\n" in base else b"\n"
            norm = raw.replace(b"\r\n", b"\n")
            out = norm.replace(b"\n", want) if want == b"\r\n" else norm
            if out != raw:
                open(p, "wb").write(out); done += 1
    return done


def sanitize_notes(text):
    """Public copy of the hand-off notes without the two faction names (withdrawn emblem signs, note 123):
    drop the whole note 123 section, rename the headings that carry the names, drop other lines with them."""
    import re
    out, skip = [], False
    for ln in text.split("\n"):
        if ln.startswith("### "):
            skip = ln.startswith("### 123.")
        if skip:
            continue
        if re.search(NAME_RE + "|Xeno" + "blade", ln):
            if ln.startswith("### "):
                ln = ln.replace(", " + FACTION_B + " greener", "").replace(FACTION_A + " / " + FACTION_B + " signs removed", "Emblem signs removed")
                if re.search(NAME_RE, ln):
                    continue
            else:
                continue
        out.append(ln)
    return "\n".join(out)


def mirror_files(src_dir, names, dst):
    tmp = {n for n in names if os.path.isfile(os.path.join(src_dir, n))}
    return mirror(src_dir, dst, keep=lambda rel: rel in tmp)


def main():
    baseline = "--baseline" in sys.argv
    root = os.path.join(K, "zomboid", "WE_submods", "upstream" if baseline else "work")
    out = []
    for s in SUBMODS:
        if s in HELD and not baseline:
            out.append(("we/" + s + " (held, not exported)", (0, 0, 0)))
            continue
        if os.path.isdir(os.path.join(root, s)):
            out.append(("we/" + s, mirror(os.path.join(root, s), os.path.join(REPO, "we", s))))
        elif baseline and os.path.isdir(os.path.join(REPO, "we", s)):
            # (2026-11-23) A submod WE does not ship (Raven Creek) must not stay in the baseline as
            # our own earlier export: the compare then hid the whole submod from the dev. Remove it.
            out.append(("we/" + s + " (not shipped by WE, removed)",
                        mirror(os.path.join(root, s), os.path.join(REPO, "we", s))))
    # Knox Buildworks Expansion: since the 2026-11-10 baseline, upstream/ tracks WE's copies of the
    # files there that concern us (WorldEssentialsKnoxTikitown.lua, the merged component recipes),
    # so the folder is mirrored like the others in both modes. (Before, only files differing from
    # upstream were kept, which would now show the merged recipes as deleted.)
    if os.path.isdir(os.path.join(root, EXPANSION)):
        out.append(("we/" + EXPANSION, mirror(os.path.join(root, EXPANSION), os.path.join(REPO, "we", EXPANSION))))
    if not baseline:
        up = os.path.join(K, "zomboid", "WE_submods", "upstream")
        for s in SUBMODS:
            if os.path.isdir(os.path.join(REPO, "we", s)):
                n, skipped = match_we_format(os.path.join(REPO, "we", s), os.path.join(up, s))
                print("%-40s reformatted %d JSON to WE's style; style unknown for %d: %s"
                      % ("we/" + s, n, len(skipped), skipped[:5]))
                print("%-40s matched WE's line endings in %d text files"
                      % ("we/" + s, match_we_newlines(os.path.join(REPO, "we", s), os.path.join(up, s))))
        out.append(("src/pz_craft_loops", mirror_files(P, SRC_SCRIPTS, os.path.join(REPO, "src", "pz_craft_loops"))))
        ct = os.path.join(K, "zomboid", "communitytilepack")
        out.append(("src/communitytilepack/deliverables", mirror(os.path.join(ct, "deliverables"), os.path.join(REPO, "src", "communitytilepack", "deliverables"))))
        out.append(("src/communitytilepack/vendor_we", mirror(os.path.join(ct, "vendor_we"), os.path.join(REPO, "src", "communitytilepack", "vendor_we"))))
        ct_docs = [f for f in os.listdir(ct) if f.endswith((".md", ".csv"))]
        out.append(("src/communitytilepack (docs)", mirror_files(ct, ct_docs, os.path.join(REPO, "src", "communitytilepack", "docs"))))
        tk = os.path.join(K, "zomboid", "tikitown")
        tk_files = TIKI_SRC + [f for f in os.listdir(tk) if f.endswith(".md") or f == "WALL_SHEET_INDEX_REFERENCE.txt"]
        out.append(("src/tikitown", mirror_files(tk, tk_files, os.path.join(REPO, "src", "tikitown"))))
        sm = os.path.join(K, "zomboid", "simonmd")       # Simon MD submod sources (2026-11-14)
        if os.path.isdir(sm):
            sm_files = [f for f in os.listdir(sm) if f.endswith((".json", ".md"))]
            out.append(("src/simonmd", mirror_files(sm, sm_files, os.path.join(REPO, "src", "simonmd"))))
        kx = os.path.join(K, "zomboid", "knox_expansion")   # vegetation source + its key list (2026-11-18)
        if os.path.isdir(kx):
            out.append(("src/knox_expansion", mirror_files(kx, [f for f in os.listdir(kx) if f.endswith(".json")],
                                                           os.path.join(REPO, "src", "knox_expansion"))))
        notes = os.path.join(REPO, "notes")
        os.makedirs(notes, exist_ok=True)
        for s in (os.path.join(K, "zomboid", "WE_submods", "BUG_PASS_2026-11-01.md"),
                  os.path.join(K, "zomboid", "WE_submods", "HANDOFF_INVENTORY.md"),
                  os.path.join(K, "zomboid", "WE_submods", "HANDOFF_NOTES.md"),
                  os.path.join(K, "zomboid", "WE_submods", "UPSTREAM_VERSION.txt"),
                  os.path.join(K, ".kiro", "steering", "we-submods-workflow.md"),
                  os.path.join(K, ".kiro", "steering", "pz-kahlua-lua.md"),
                  # 2026-11-08 hand-off: component recipes + spray paint, and two bug reports
                  os.path.join(K, "zomboid", "worldessentials", "HANDOFF_KnoxComponentRecipes_WE.md"),
                  os.path.join(K, "zomboid", "worldessentials", "WorldEssentials_KnoxComponentRecipes_Recipes_EN.json"),
                  os.path.join(K, "zomboid", "worldessentials", "DEV_BUG_REPORT_ZVirusVaccine_dependency.md"),
                  os.path.join(K, "zomboid", "knoxbuildworks", "DEV_BUG_REPORT_registry_sort_overflow.md"),
                  # 2026-11-10 hand-off: previous notes archived, KBW redraw bug report
                  os.path.join(K, "zomboid", "WE_submods", "HANDOFF_NOTES_2026-11-08.md"),
                  os.path.join(K, "zomboid", "knoxbuildworks", "DEV_BUG_REPORT_attached_sprite_redraw.md"),
                  # 2026-11-16 hand-off: Bushmaster Auto Manual loot spawns (base-folder patch)
                  os.path.join(K, "zomboid", "worldessentials", "HANDOFF_BushmasterManualDistribution.md")):
            if os.path.isfile(s):
                d = os.path.join(notes, os.path.basename(s))
                if os.path.basename(s) == "HANDOFF_NOTES.md":
                    open(d, "w", encoding="utf-8", newline="").write(
                        sanitize_notes(open(s, encoding="utf-8", newline="").read()))
                else:
                    shutil.copy2(s, d)
        # stub in place of the faction-name generator (see XC3_STUB)
        open(os.path.join(REPO, "src", "pz_craft_loops", "tikitown_xc3_neon.py"), "w", encoding="utf-8", newline="\n").write(XC3_STUB)
    for name, (a, c, r) in out:
        print("%-40s added %4d  changed %4d  removed %4d" % (name, a, c, r))


if __name__ == "__main__":
    main()
