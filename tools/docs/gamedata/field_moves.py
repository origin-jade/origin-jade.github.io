"""HMs on the map: from which badge a field move may be used, per region and journey.

    field_moves.hms()            -> [Hm(number, item const, move const)] in the order of the HMs
    field_moves.badge(move, region, fresh) -> badge number (1-8), 0 = right away (the badge is
                                    from a region played earlier), None = no use in this region
    field_moves.examples(move, region, count) -> [species const] of wild Pokémon that can learn
                                    the move and live on the way to the badge

Mirrors src/field_move.c (Kanto: badge flags), the permits and licences the gym scripts hand
out (hand_progress.badges) and, for "fresh regions", src/fresh_regions.c. All three are pinned.
"""
import collections
import functools
import json
import re

from . import encounters, levels, maps, moves, repo_path, species as SP
from . import hand_facts as F
from . import hand_progress as P
from . import tu as TU

Hm = collections.namedtuple("Hm", "number item move")
REGIONS = ("Kanto", "Johto", "Hoenn")
SCRIPTS = {"MOVE_CUT": "EventScript_CutTree", "MOVE_ROCK_SMASH": "EventScript_RockSmash",
           "MOVE_STRENGTH": "EventScript_StrengthBoulder", "MOVE_WHIRLPOOL": "EventScript_Whirlpool"}
WHIRLPOOL_BADGE = 7
_FUNCTION = {"MOVE_CUT": "Cut", "MOVE_FLASH": "Flash", "MOVE_ROCK_SMASH": "RockSmash", "MOVE_STRENGTH": "Strength",
             "MOVE_SURF": "Surf", "MOVE_FLY": "Fly", "MOVE_DIVE": "Dive", "MOVE_WATERFALL": "Waterfall"}


def hms():
    return [Hm(num, "ITEM_HM%02d" % num, moves.by_id(mid).const) for kind, num, mid in moves.tm_hm_moves()
            if kind == "HM"]


@functools.lru_cache(maxsize=None)
def _rules():
    src = F.raw("src/field_move.c")
    out = {}
    for move, name in _FUNCTION.items():
        m = re.search(r"static bool32 IsFieldMoveUnlocked_%s\(void\)\n\{(.*?)\n\}" % name, src, re.S)
        if not m:
            raise TU.DataError("src/field_move.c: IsFieldMoveUnlocked_%s not found" % name)
        k = re.search(r"if \(KantoRulesApply\(\)\)\s*return FlagGet\(FLAG_BADGE0(\d)_GET\);", m.group(1))
        out[move] = (int(k.group(1)) if k else None, m.group(1))
    return out


@functools.lru_cache(maxsize=None)
def check():
    """Rules the pages state in words."""
    fm, fr = "src/field_move.c", "src/fresh_regions.c"
    F.require(fm, r"if \(JohtoPermitsApply\(\) && VarGet\(VAR_NEWBARKTOWN_LABSTATE\) < 5\)\s*return FALSE;\s*"
                  r"return FlagGet\(FLAG_BADGE05_GET\);")
    F.require(fm, r"return FlagGet\(FLAG_BADGE01_GET\);\s*if \(IS_HNS\)\s*return FlagGet\(FLAG_BADGE01_GET\);")
    F.require(fr, r"return HasFreshBadge\(region, region == REGION_HOENN \? 1 : 0\);")
    F.require(fr, r"\{\[REGION_KANTO\] = 2, \[REGION_JOHTO\] = 4, \[REGION_HOENN\] = 5\}")
    F.require(fr, r"return state >= 1 && state < 5;")
    F.require(fr, r"return IsFreshRegionDone\(REGION_KANTO\) \|\| HasFreshFlyBadge\(region\);")
    F.require(fr, r"if \(move == MOVE_FLY && IsFreshRegionDone\(REGION_KANTO\)\)\s*return TRUE;")
    F.require(fr, r"if \(IsFreshRegionDone\(region\) \|\| HasFreshFlyBadge\(region\)\)\s*return TRUE;")
    F.require(fr, r"case MAPSEC_NEW_BARK_TOWN:\s*return VarGet\(VAR_NEWBARKTOWN_LABSTATE\) >= 5;\s*"
                  r"case MAPSEC_LITTLEROOT_TOWN:\s*return VarGet\(VAR_HOENN_ARRIVAL_STATE\) >= 3;\s*"
                  r"case MAPSEC_DEWFORD_TOWN:[^;]*;\s*case MAPSEC_SLATEPORT_CITY:[^;]*;\s*default:\s*return FALSE;")
    F.require(fr, r"return !FlagGet\(FLAG_JOHTO_ARRIVAL_DONE\) \|\| FlagGet\(FLAG_VISITED_INDIGO_PLATEAU\);")
    F.require("src/johto_permits.c", r"if \(IsJohtoArrivalCorridor\(mapSecId\) && !IsFreshRegionsMode\(\)\)\s*return FALSE;")
    F.require("src/johto_permits.c", r"return JohtoPermitsApply\(\) && gMapHeader\.regionMapSectionId != MAPSEC_NEW_BARK_TOWN;")
    F.require("src/item_use.c", r"if \(IsFreshRegionsMode\(\) && !CanTeachFreshHm\(")
    hns = "data/scripts/field_move_scripts_hns.inc"
    F.require(hns, r"EventScript_Whirlpool::\s*lockall\s*@[^\n]*\s*setvar VAR_0x8004, %d\s*special CheckJohtoBadge"
              % (WHIRLPOOL_BADGE - 1))
    F.require(hns, r"@checkpartymove MOVE_WHIRLPOOL")
    F.require("src/scrcmd.c", r"if \(itemId != ITEM_NONE && CheckBagHasItem\(itemId, 1\)\)")
    F.require("src/party_menu.c", r"CheckBagHasItem\(ITEM_HM02, 1\)\s*&& IsFieldMoveUnlocked\(FIELD_MOVE_FLY\)")
    F.require("src/party_menu.c", r"CheckBagHasItem\(ITEM_HM05, 1\)\s*&& IsFieldMoveUnlocked\(FIELD_MOVE_FLASH\)")
    F.require("src/overworld.c", r"FlagClear\(FLAG_SYS_USE_STRENGTH\);")
    F.require("src/field_control_avatar.c", r"if \(input->pressedBButton && TrySetupDiveEmergeScript\(\) == TRUE\)")


@functools.lru_cache(maxsize=None)
def _used():
    """{(move const, region)} of the moves that have a use somewhere in the region."""
    from . import wild_maps
    world, tilesets, layouts = wild_maps._world(), wild_maps._tilesets(), wild_maps._layouts()
    falls = wild_maps._behaviors().preds["IsWaterfall"]
    out = {(mv, r) for mv in ("MOVE_FLY", "MOVE_SURF") for r in REGIONS}
    for m in maps.all_maps(active_only=True).values():
        if maps.locked_mapsec(m.mapsec):
            continue
        scripts = {o.get("script") for o in m.data.get("object_events") or ()}
        out |= {(mv, m.region) for mv, s in SCRIPTS.items() if s in scripts}
        if m.data.get("requires_flash"):
            out.add(("MOVE_FLASH", m.region))
        if any(c.get("direction") == "dive" for c in m.data.get("connections") or ()):
            out.add(("MOVE_DIVE", m.region))
        layout = layouts.get(m.data.get("layout"))
        if ("MOVE_WATERFALL", m.region) not in out and layout:
            try:
                grid = world.Grid(layout, tilesets)
            except OSError:
                continue
            if any(grid.behavior_of_metatile(b & 0x3FF) in falls for b in grid.blocks):
                out.add(("MOVE_WATERFALL", m.region))
    return out


def badge(move, region, fresh=False):
    check()
    if (move, region) not in _used():
        return None
    if move == "MOVE_WHIRLPOOL":
        return WHIRLPOOL_BADGE
    if move == "MOVE_FLASH" and region != "Kanto":
        return {"Johto": 1, "Hoenn": 2}[region] if fresh else 0
    if region == "Kanto":
        return _rules()[move][0]
    if move == "MOVE_FLY":
        return {"Johto": 5, "Hoenn": 6}[region] if fresh else 0
    for b in P.badges(region):
        if b.permit and b.permit.const == move:
            return b.n
    raise TU.DataError("%s: no badge in %s grants it" % (move, region))


def _family(sp):
    while SP.evolves_from(sp.id):
        sp = SP.evolves_from(sp.id)[0][0]
    return sp.id


@functools.lru_cache(maxsize=None)
def examples(move, region, count=3):
    """One per family, in the order of the journey; water Pokémon also from the first two rods."""
    from pages._battles_data import map_rank
    def place(mapsec):
        return map_rank(next(m.id for m in maps.all_maps(active_only=True).values() if m.mapsec == mapsec))[0]
    limit = max(map_rank(b.map.id)[0] for b in P.badges(region)[:badge(move, region, True) or 1])
    if region == "Hoenn":           # the ship lands behind Littleroot Town and its routes
        limit = max(limit, place("MAPSEC_ROUTE_103"))
    if move == "MOVE_FLASH":        # the first dark cave may lie behind the badge
        dark = [map_rank(m.id)[0] for m in maps.all_maps(active_only=True).values()
                if m.region == region and m.data.get("requires_flash")]
        limit = max(limit, min(dark))
    areas = ("land", "old_rod", "good_rod") if move in ("MOVE_SURF", "MOVE_WATERFALL", "MOVE_DIVE") else ("land",)
    able = {sp.id for sp in moves.learners(moves.by_const(move).id)["teachable"]}
    found = {}
    for mid in encounters.map_ids():
        m = maps.by_id(mid)
        if m.region != region or maps.locked_mapsec(m.mapsec) or map_rank(mid)[0] > limit \
                or m.mapsec in levels.JOHTO_ENTRY_MAPSECS:      # "fresh regions" gets there last
            continue
        for _times, tabs in encounters.time_groups(mid):
            for row in (r for a in areas for r in tabs[a]):
                if row.species in able and row.pct >= 10:
                    key = map_rank(mid), row.species
                    found[row.species] = min(found.get(row.species, key), key)
    out = {}
    for s in sorted(found, key=found.get):
        out.setdefault(_family(SP.by_id(s)), SP.by_id(s).const)
    return list(out.values())[:count]
