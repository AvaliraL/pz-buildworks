# -*- coding: utf-8 -*-
"""Reinforced counters (2026-11-02): a second version of every counter with the Dirkies military
crate's cost and capacity 100.

Applied at build time by build_community_mod.py, build_tikitown_mod.py and
build_merged_test_mod.py (sources untouched). For every buildable whose displayName contains
"Counter" and that has a stage container, add `<id>.reinforced`:
  * requirements + construction = the military crate's, read from its own definition
    (community.dirkies.containers.furniture_storage_ddd_01_4.crate) so they stay in sync;
  * stage container: same type, capacity 100 (KBW sets it on the built object; proven with the
    crate and the ice machines). Multi-tile counters get 100 per tile;
  * same art, allowSpriteReuse on both; joins the base's group at the next free level.
"""
import os, json, copy

CRATE_SRC = r"c:\Users\josep\Kiro\zomboid\communitytilepack\deliverables\40_community_dirkies_containers.json"
CRATE_ID = "community.dirkies.containers.furniture_storage_ddd_01_4.crate"
SUFFIX = ".reinforced"
CAPACITY = 100

_CRATE = None


def crate_stage():
    global _CRATE
    if _CRATE is None:
        d = json.load(open(CRATE_SRC, encoding="utf-8"))
        b = next(x for x in d["buildables"] if x["id"] == CRATE_ID)
        _CRATE = b["stages"][0]
    return _CRATE


def _final_name(b):
    """The name the piece ships with (name_tooltip_pass runs after us; use its result so e.g. the
    mislabelled 'Industrial Steel Counter' -> Fire Extinguisher Cabinet is not treated as a
    counter, and corner pieces get distinct names)."""
    import name_tooltip_pass
    return name_tooltip_pass.fix_name(b) or b.get("displayName") or ""


MATCH_WORDS = ("Counter", "Upper Cabinet", "Wall Cupboard")   # counters + upper cabinets (2026-11-02)


OPT_IN_TAG = "reinforce"   # any container tagged this also gets a reinforced version (2026-08-28)


# Bookshelves (user, 2026-11-09): every bookshelf / bookcase, in-wall ones included, also gets a
# reinforced version (capacity 100, military-crate cost). By final name or by id (the Dirkies
# "<colour> Wall Shelf" pieces are in-wall bookcases: id ..._bookcase_wall). The secret-entrance
# bookshelves are doors, not storage furniture: excluded.
BOOK_WORDS = ("Bookshelf", "Bookcase", "Bookstore Shelf")
BOOK_ID_WORDS = ("bookcase", "bookshelf", "bookshelves")
BOOK_EXCLUDE = ("Secret",)


def _is_bookshelf(b, name):
    if any(w in name for w in BOOK_EXCLUDE):
        return False
    bid = (b.get("id") or "").lower()
    return any(w in name for w in BOOK_WORDS) or any(w in bid for w in BOOK_ID_WORDS)


def _is_counter(b):
    name = _final_name(b)
    wanted = (any(w in name for w in MATCH_WORDS) or OPT_IN_TAG in (b.get("tags") or [])
              or _is_bookshelf(b, name))
    return (wanted and not b.get("id", "").endswith(SUFFIX)
            and any(st.get("container") is not None for st in b.get("stages") or []))


def _reinforced_name(name):
    if name.endswith(")"):
        return name[:-1] + ", Reinforced)"
    return name + " (Reinforced)"


# Cost rule (user, 2026-08-28): a METAL base piece costs HALF its reinforced version. Many cost more
# (kbwve.extended.metal = 3 sheet metal + 2 pipes + 4 screws vs the crate's 2 small sheets + 2 sheets
# + 1 scrap). So the base of every reinforced pair whose cost is metal gets the crate's materials and
# consumables halved (rounded up, at least 1) plus the crate's tools; it keeps its own skills,
# knowledge gate and construction. Wood bases are unchanged.
METAL_ITEMS = {"Base.SheetMetal", "Base.SmallSheetMetal", "Base.MetalPipe", "Base.MetalBar", "Base.ScrapMetal",
               "Base.WeldingRods", "Base.BlowTorch"}


def is_metal_cost(req):
    if "metal" in (req.get("materials") or "").lower():
        return True
    return any(set(r.get("items") or []) & METAL_ITEMS for r in req.get("inputs") or [] if r.get("role") != "tool")


def half_crate_requirements(base_req, reinforced_req=None):
    """`reinforced_req` (default: the crate's) at half (rounded up, min 1); tools unchanged.
    Keeps the base's own skills + knowledge."""
    src = reinforced_req or crate_stage()["requirements"]
    rows = []
    for r in src.get("inputs", []):
        r = copy.deepcopy(r)
        if r.get("role") != "tool":
            f = "uses" if "uses" in r else "amount"
            if f in r:
                r[f] = max(1, -(-int(r[f]) // 2))
        rows.append(r)
    out = {"inputs": rows}
    for k in ("skills", "knowledge"):
        if base_req.get(k):
            out[k] = copy.deepcopy(base_req[k])
    return out


HALVE_LOG = []   # (id, before_inputs, after_inputs) for audits

# WE declined the half-cost recipe for these (update 6371434639292603896); keep their original
# `materials: kbwve.extended.metal` cost to match WE (user, honour WE's choice).
HALVE_EXCLUDE = {
    "community.dirkies.containers.location_community_medical_ddd_01_10",
    "community.dylan.containers.DylansRandomFurniture03_34",
    "community.dylan.containers.DylansRandomFurniture03_45",
    "community.tk.containers.fixtures_counters_tk_01_0",
    # Simon MD furniture (user, 2026-11-16): keep the Building Menu addon's own recipes
    "worldessentials.simonmd.locker_military_green",
    "worldessentials.simonmd.display_counter_glass",
    "worldessentials.simonmd.display_cabinet_glass",
    "worldessentials.simonmd.gun_rack_wall",
    # TK trash cans + dumpsters (note 134, user 2026-12-06): Reinforced versions added, base cost unchanged (shipped pieces)
    "community.tk.containers.trash_containers_tk_01_0", "community.tk.containers.trash_containers_tk_01_2",
    "community.tk.containers.trash_containers_tk_01_4", "community.tk.containers.trash_containers_tk_01_6",
    "community.tk.containers.trash_containers_tk_01_8", "community.tk.containers.trash_containers_tk_01_10",
    "community.tk.containers.dumpster_green", "community.tk.containers.dumpster_brown",
}


# TK trash cans + dumpsters (note 134, user report 2026-12-06): their Reinforced versions keep the
# BASE's own construction (time, timedAction, sounds, category, xp) instead of the crate's fixed
# time 50 (the dumpsters build in 100, the cans in 75; at 50 they felt instant), and name the
# tile's real container type ("bin") in `kbwcbContainerCapacity`, so the capacity is also set by
# the actual container type and logged ("[KBWCommunity] ContainerCapacities <id>: N container(s)").
# Every other reinforced piece is unchanged (all of them use the crate's 50).
BASE_CONSTRUCTION_IDS = {i + SUFFIX for i in HALVE_EXCLUDE if i.startswith("community.tk.containers.")
                         and ("trash_containers_tk_01_" in i or "dumpster_" in i)}
BIN_TYPE = "bin"
# The 8 BASE pieces get the same capacity mechanism (note 134, user report 2026-12-12: the base Green Dumpster's
# build menu says 40 per tile, the built one holds the tile's 30). Knox's own stage `container.capacity` does
# not reach these IsoThumpable builds (the Reinforced ones showed bin=30 at onCreate although their stage says
# 100), so each base stage also carries `kbwcbContainerCapacity = {bin: <its own container.capacity>}` and the
# onCreate callback. Nothing else on the base changes (cost, construction, ids, names stay as WE ships them).
BASE_CAPACITY_IDS = {i[:-len(SUFFIX)] for i in BASE_CONSTRUCTION_IDS}
CALLBACK_ON_CREATE = "KBWCommunityContainers.OnCreate"
# (2026-12-14) new trash cans / dumpsters opt in by tag instead of an id list (TikiTown file 58): the same
# capacity callback on the base and the Reinforced version, and the Reinforced one keeps the base's construction.
BIN_TAG = "bin-capacity"


def _bin_tagged(b):
    return BIN_TAG in (b.get("tags") or [])


def enforce_base_capacity(buildables):
    """Give the TK base stages (and BIN_TAG pieces) the onCreate capacity callback (in place). Returns ids changed."""
    done = []
    for b in buildables:
        if b.get("id") not in BASE_CAPACITY_IDS and not (_bin_tagged(b) and not b.get("id", "").endswith(SUFFIX)):
            continue
        for st in b.get("stages") or []:
            cap = (st.get("container") or {}).get("capacity")
            if cap is None:
                continue
            st["kbwcbContainerCapacity"] = {BIN_TYPE: cap}
            st["callbacks"] = dict(st.get("callbacks") or {}, onCreate=CALLBACK_ON_CREATE)
            done.append(b["id"])
    return done


def _cost_str(req):
    parts = []
    for r in (req or {}).get("inputs") or []:
        if r.get("role") == "tool":
            continue
        what = ",".join(x.split(".")[-1] for x in (r.get("items") or r.get("tags") or [r.get("id")]))
        parts.append("%s x%s" % (what, r.get("uses", r.get("amount", 1))))
    return "; ".join(parts)


def halve_metal_bases(buildables):
    """Apply the half-cost rule to every metal base that has a reinforced sibling: it costs half
    the sibling's (actual) cost. Returns ids."""
    by_id = {b.get("id"): b for b in buildables}
    done = []
    for b in buildables:
        bid = b.get("id") or ""
        sib = by_id.get(bid + SUFFIX)
        if bid.endswith(SUFFIX) or sib is None or bid in HALVE_EXCLUDE:
            continue
        sst = sib.get("stages") or []
        for i, st in enumerate(b.get("stages") or []):
            req = st.get("requirements") or {}
            if not is_metal_cost(req) or not sst:
                continue
            rreq = (sst[i] if i < len(sst) else sst[0]).get("requirements")
            new = half_crate_requirements(req, rreq)
            HALVE_LOG.append((bid, _cost_str(req), _cost_str(new)))
            st["requirements"] = new
            done.append(bid)
    return done


def add_variants(buildables):
    """Insert a reinforced sibling after each counter in `buildables` (in place). Returns count."""
    try:
        return _add_variants(buildables)
    finally:
        halve_metal_bases(buildables)
        enforce_base_capacity(buildables)


def _add_variants(buildables):
    crate = crate_stage()
    existing = {b.get("id") for b in buildables}
    max_level = {}
    for b in buildables:
        g = b.get("group") or {}
        if g.get("id"):
            max_level[g["id"]] = max(max_level.get(g["id"], 0), int(g.get("level") or 1))
    out, added = [], 0
    for b in buildables:
        out.append(b)
        if not _is_counter(b) or (b["id"] + SUFFIX) in existing:
            continue
        v = copy.deepcopy(b)
        v["id"] = b["id"] + SUFFIX
        if v.get("translationKey"):
            v["translationKey"] = v["translationKey"] + "_reinforced"
        v["displayName"] = _reinforced_name(_final_name(b))
        v["allowSpriteReuse"] = True
        b["allowSpriteReuse"] = True         # both definitions share the art
        for st in b.get("stages") or []:
            st["allowSpriteReuse"] = True
        v["material"], v["materialTags"] = "Metal", ["Metal"]
        g = v.get("group")
        if g and g.get("id"):
            max_level[g["id"]] += 1
            g["level"] = max_level[g["id"]]
        v.pop("construction", None)          # the crate's construction lives on its stage
        for st in v.get("stages") or []:
            st["allowSpriteReuse"] = True
            st["requirements"] = copy.deepcopy(crate["requirements"])
            st["construction"] = copy.deepcopy(crate["construction"])
            if v["id"] in BASE_CONSTRUCTION_IDS or _bin_tagged(b):
                merged = dict(b.get("construction") or {})
                merged.update((b.get("stages") or [{}])[0].get("construction") or {})
                if merged:
                    st["construction"] = copy.deepcopy(merged)
                st["kbwcbContainerCapacity"] = {BIN_TYPE: CAPACITY}
                # note 134: Knox calls this for every built tile (KBWCommunity_ContainerEnforce.lua)
                st["callbacks"] = dict(st.get("callbacks") or {}, onCreate=CALLBACK_ON_CREATE)
            if st.get("container") is not None:
                st["container"] = dict(st["container"], capacity=CAPACITY)
        out.append(v)
        added += 1
    buildables[:] = out
    return added
