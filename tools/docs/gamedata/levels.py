"""Python mirror of the runtime level rules (src/level_scaling.c, LEVEL_REMAP == TRUE).

The ROM does not use the levels written in the data for Johto and Hoenn: it
remaps them on the fly (include/config/level_remap.h). Every level the site
shows goes through these functions. Each one names the C function it mirrors;
check_mirror() fails the build when those functions or their tables change,
so the docs cannot drift silently.

    levels.remap_region("MAP_VIOLET_CITY_GYM_HNS")       -> "JOHTO"   (GetRemapRegion)
    levels.remap_level("JOHTO", 8, "MAPSEC_VIOLET_CITY")  -> 47       (RemapLevel)
    levels.trainer_level(map_id, "TRAINER_CLASS_LEADER_HNS", 8) -> 47 (RemapTrainerLevel)
    levels.wild_level(map_id, 3)                          -> ...      (ScaleWildMonLevel)
    levels.static_level(level)                            -> level    (ScaleStaticMonLevel)
    levels.partner_level(map_id, level)                   -> ...      (ScalePartnerMonLevel)
    levels.band_steps()   -> [BandStep(step, region, badges, title, player_level, reachable, game_step, titles)]
                             (30 table entries; the game never is at 9 and 19, see reachable_steps())
    levels.apply_band(level, ace, step, low, high)        -> int      (ApplyRematchLevelBand)
    levels.phone_band(), levels.leader_band()             -> (low, high) offsets to P
    levels.band_party(eff_levels, eff_ace, band)          -> [(step, [levels])] for all 30 steps
    levels.scale_species(species_id, level, trainer_id, party_index, map_id, phone_rematch=False)
                                                          -> species id (ScaleTrainerMonSpecies)
    levels.trainer_evo_hash(trainer_id, party_index, step) (TrainerEvoHash)
    levels.exp_percent(map_id, receiver_level, opponent_level, has_badge3) (GetRemapExpPercent)
"""
import functools
import hashlib
import os
import re

from . import repo_path
from . import tu as TU
from . import maps

SRC = "src/level_scaling.c"
KANTO, JOHTO, HOENN, NONE = "KANTO", "JOHTO", "HOENN", "NONE"
STEPS_PER_REGION = 10  # REMATCH_BAND_STEPS_PER_REGION: badges 0-8, title

# The mirrored C functions, their exact signatures and a fingerprint of their
# bodies (comments and whitespace removed). If the C side changes, the build
# stops here: review this module against the new C code, then update the hash.
MIRRORED = {
    (SRC, "static bool32 IsFrlgKantoMap(void)"): "c93d641d2cae",
    (SRC, "static enum RemapRegion GetRemapRegion(void)"): "214925abe5e1",
    (SRC, "static u8 RemapLevel(enum RemapRegion region, u8 level)"): "3dbcfc1b2f4c",
    (SRC, "static u8 RemapTrainerLevel(const struct Trainer *trainer, u8 level)"): "89604e2ec8ca",
    (SRC, "static u32 GetRematchProgressStep(void)"): "207bb163dfc5",
    (SRC, "static u8 ApplyRematchLevelBand(u8 level, u8 ace, s32 low, s32 high)"): "edb2bfc296db",
    (SRC, "u32 GetRemapExpPercent(u8 receiverLevel, u8 opponentLevel, u32 faintedBattler)"): "9ecb2a3da243",
    (SRC, "u8 ScaleWildMonLevel(u8 level)"): "3382df961627",
    (SRC, "u8 ScaleStaticMonLevel(u16 species, u8 level)"): "0e5cd47dc4b1",
    (SRC, "u8 CapFieldMonLevel(u16 species, u8 level)"): "708948c459a7",
    (SRC, "static const struct MapLevelRemap *FindMapLevelRemap(const struct MapLevelRemap *table, u16 map, u8 level)"): "97227b47b0eb",
    (SRC, "static u8 MapRemapLevel(const struct MapLevelRemap *row, s32 level)"): "f16aac50a450",
    (SRC, "static bool32 IsMapRemapExcludedClass(u32 trainerClass)"): "c8218d6bf94c",
    (SRC, "static s32 GetMapProgressAce(const struct MapLevelRemap *row, s32 newAce)"): "45acde739841",
    (SRC, "static u8 ApplyMapTrainerRemap(const struct Trainer *trainer, u8 level, u8 ace)"): "e759a4dee0fd",
    (SRC, "static u8 ApplyMapWildRemap(u16 map, u8 level)"): "4cf6cfac0251",
    ("src/caps.c", "u32 GetLeaderAceForStep(u32 step)"): "8cf7c27d2e82",
    ("src/caps.c", "u32 GetNextLeaderAceLevel(void)"): "a6f87e140f36",
    (SRC, "static u32 TrainerEvoHash(u16 trainerId, u8 partyIndex, u8 step)"): "2082056e35a7",
    (SRC, "u16 ScaleTrainerMonSpecies(u16 species, u8 scaledLevel, u16 trainerId, u8 partyIndex)"): "b38c0226047e",
    (SRC, "u8 ScaleTrainerMonLevel(const struct Trainer *trainer, u16 trainerId, u8 level, u8 partyMaxLevel)"): "5313d90abe0c",
    (SRC, "u8 ScalePartnerMonLevel(u8 level, u8 partyMaxLevel)"): "10e5ac21b81b",
    ("src/battle_setup.c", "bool32 IsNormalPhoneRematchBattle(u16 trainerId)"): "1e48591c4ace",
    ("src/battle_setup.c", "bool32 IsLeaderRematchBattle(u16 trainerId)"): "ae6db75612ee",
    ("src/battle_setup.c", "u32 GetLeagueRematchRoom(u16 trainerId)"): "7ac0a4cc50e6",
}
# Every REMAP_*/REMATCH_*/LEADER_REMATCH_* constant of include/config/level_remap.h
# this module reads. A new constant there fails check_mirror() until it is handled.
CONSUMED = {
    "LEVEL_REMAP", "REMATCH_LEVEL_BAND",
    "REMAP_KANTO_FROM_LO", "REMAP_KANTO_FROM_HI", "REMAP_KANTO_TO_LO", "REMAP_KANTO_TO_HI",
    "REMAP_JOHTO_FROM_LO", "REMAP_JOHTO_FROM_HI", "REMAP_JOHTO_TO_LO", "REMAP_JOHTO_TO_HI",
    "REMAP_HOENN_FROM_LO", "REMAP_HOENN_FROM_HI", "REMAP_HOENN_TO_LO", "REMAP_HOENN_TO_HI",
    "REMAP_JOHTO_ENTRY_MIN",
    "REMATCH_BAND_BELOW", "REMATCH_BAND_ABOVE", "LEADER_REMATCH_BAND_LOW", "LEADER_REMATCH_BAND_HIGH",
    "REMATCH_BAND_PLAYER_LEVELS",
    "REMAP_EXP_KANTO_FULL_UNTIL", "REMAP_EXP_KANTO_STEP", "REMAP_EXP_KANTO_PERCENT",
    "REMAP_EXP_JOHTO_PERCENT", "REMAP_EXP_HOENN_PERCENT",
    "REMAP_EXP_CATCHUP_FROM", "REMAP_EXP_CATCHUP_STEP", "REMAP_EXP_CATCHUP_MAX",
    "REMAP_EXP_TARGET_NEXT_ACE", "REMAP_EXP_BRAKE_FROM", "REMAP_EXP_BRAKE_PERCENTS", "REMAP_EXP_MAX_PERCENT",
    "REMAP_EXP_FOE_BRAKE_FROM", "REMAP_EXP_FOE_BRAKE_STEP", "REMAP_EXP_FOE_BRAKE_MIN", "REMAP_EXP_SOFT_BELOW",
    # 0 (off): the per battle level up cap does not change any level the docs show
    "REMAP_EXP_LEVEL_UP_CAP",
    # the level table per map, the field cap and Kanto's leaders by badges (trainer_levels, wild_level)
    "MAP_LEVEL_REMAP", "REMAP_FIELD_LEVEL_CAP",
}
JOHTO_ENTRY_MAPSECS = ("MAPSEC_ROUTE_26", "MAPSEC_ROUTE_27", "MAPSEC_TOHJO_FALLS")  # IsJohtoEntryMapsec
HOENN_REMAP_EXTRA = ("MAPSEC_SOUTHERN_ISLAND", "MAPSEC_FARAWAY_ISLAND", "MAPSEC_BIRTH_ISLAND",
                     "MAPSEC_BATTLE_FRONTIER", "MAPSEC_NAVEL_ROCK")  # GetRemapRegion


class MirrorError(RuntimeError):
    pass


def _t():
    return TU.load(SRC)


def C(name):
    """A constant of level_scaling.c's TU (configs included)."""
    return _t().need(name)


def _function_body(src, signature):
    i = src.find(signature)
    if i < 0:
        return None
    j = src.index("{", i)
    depth = 0
    for k in range(j, len(src)):
        if src[k] == "{":
            depth += 1
        elif src[k] == "}":
            depth -= 1
            if depth == 0:
                return src[j:k + 1]
    return None


def fingerprint(body):
    body = re.sub(r"//[^\n]*", "", body)
    body = re.sub(r"/\*.*?\*/", "", body, flags=re.S)
    body = re.sub(r"\s+", "", body)
    return hashlib.sha1(body.encode()).hexdigest()[:12]


def current_fingerprints():
    """{(file, signature): fingerprint or None} of the mirrored C functions (first definition)."""
    srcs, out = {}, {}
    for f, sig in MIRRORED:
        if f not in srcs:
            srcs[f] = open(repo_path(f), encoding="utf-8").read()
        body = _function_body(srcs[f], sig)
        out[(f, sig)] = fingerprint(body) if body else None
    return out


@functools.lru_cache(maxsize=None)
def check_mirror():
    """Raise MirrorError when the mirrored C code or its constants changed."""
    problems = []
    for key, fp in current_fingerprints().items():
        if fp is None:
            problems.append("function missing or signature changed: %s: %s" % key)
        elif fp != MIRRORED[key]:
            problems.append("function body changed (fingerprint %s, mirrored %s): %s: %s"
                            % ((fp, MIRRORED[key]) + key))
    cfg = open(repo_path("include", "config", "level_remap.h"), encoding="utf-8").read()
    defined = set(re.findall(r"#define\s+((?:REMAP|REMATCH|LEADER_REMATCH|LEVEL_REMAP|MAP_LEVEL_REMAP)\w*)", cfg))
    for name in sorted(defined - CONSUMED):
        problems.append("new constant in include/config/level_remap.h not handled: %s" % name)
    for name in sorted(CONSUMED - defined):
        problems.append("constant gone from include/config/level_remap.h: %s" % name)
    t = _t()
    for table in ("sJohtoCorridors", "sRematchBandPlayerLevels", "sTrainerEvoLevels", "sTrainerEvoExcluded"):
        if not t.has_symbol(table):
            problems.append("table missing: %s" % table)
    if C("LEVEL_REMAP") != 1:
        problems.append("LEVEL_REMAP is not TRUE: the docs mirror the fixed-level rules only")
    for flag in ("MAP_LEVEL_REMAP", "REMAP_FIELD_LEVEL_CAP", "KANTO_LEADERS_BY_BADGES", "REMAP_EXP_TARGET_NEXT_ACE"):
        if C(flag) != 1:
            problems.append("%s is not TRUE: the docs mirror it as TRUE" % flag)
    if C("REMAP_EXP_LEVEL_UP_CAP") != 0:
        problems.append("REMAP_EXP_LEVEL_UP_CAP is on: the docs mirror it as off")
    if len(band_player_levels()) != 3 * STEPS_PER_REGION:
        problems.append("REMATCH_BAND_PLAYER_LEVELS must have 30 entries")
    if problems:
        raise MirrorError("src/level_scaling.c and tools/docs/gamedata/levels.py differ:\n  "
                          + "\n  ".join(problems))
    return True


# ------------------------------------------------------------------ tables
@functools.lru_cache(maxsize=None)
def johto_corridor_mapsecs():
    t = _t()
    return [t.value(e.positional()[0]) for e in t.init("sJohtoCorridors").positional()]


@functools.lru_cache(maxsize=None)
def band_player_levels():
    return _t().array("sRematchBandPlayerLevels")


@functools.lru_cache(maxsize=None)
def trainer_evo_levels():
    t = _t()
    return {t.value(e.positional()[0]): t.value(e.positional()[1]) for e in t.init("sTrainerEvoLevels").positional()}


@functools.lru_cache(maxsize=None)
def trainer_evo_excluded():
    return set(_t().array("sTrainerEvoExcluded"))


# ------------------------------------------------------------------ regions
def is_frlg_kanto_map(map_id):
    """IsFrlgKantoMap: Kanto map section and a map group from MAP_LITTLEROOT_TOWN's on."""
    m = maps.by_id(map_id)
    v = m.mapsec_num
    if v is None or not (C("KANTO_MAPSEC_START") <= v <= C("KANTO_MAPSEC_END")):
        return False
    return m.group_index >= maps.by_id("MAP_LITTLEROOT_TOWN").group_index


def remap_region(map_id):
    """GetRemapRegion() for a battle on map_id."""
    if is_frlg_kanto_map(map_id):
        return KANTO
    m = maps.by_id(map_id)
    if m.mapsec_num in johto_corridor_mapsecs():          # FindCorridor(&sJohtoRules, ...)
        return JOHTO
    if maps.is_hoenn_mapsec(m.mapsec) or m.mapsec in HOENN_REMAP_EXTRA:
        return HOENN
    return NONE


def reader_region(map_id):
    """Region for statements to the reader: maps.Map.region for Kanto/Johto/Hoenn, else the
    level rule's region (GetRemapRegion), else "Sonder"."""
    m = maps.by_id(map_id)
    if m.region in ("Kanto", "Johto", "Hoenn"):
        return m.region
    return {KANTO: "Kanto", JOHTO: "Johto", HOENN: "Hoenn"}.get(remap_region(map_id), "Sonder")


def scaling_rules_region(map_id):
    """GetScalingRules() region for ScaleTrainerMonSpecies (no title flags needed:
    under LEVEL_REMAP the Kanto branch is handled by the caller)."""
    if is_frlg_kanto_map(map_id):
        return KANTO
    m = maps.by_id(map_id)
    if m.mapsec_num in johto_corridor_mapsecs():
        return JOHTO
    if maps.is_hoenn_mapsec(m.mapsec):
        return HOENN
    return NONE


# ------------------------------------------------------------------ levels
def _round_div(num, den):
    # C: (num >= 0 ? (num + den / 2) / den : -((-num + den / 2) / den)), integer division
    return (num + den // 2) // den if num >= 0 else -((-num + den // 2) // den)


def remap_level(region, level, mapsec=None):
    """RemapLevel(region, level); mapsec is the battle's map section (Johto entry rule)."""
    if region == KANTO:
        lo, hi, tlo, thi = C("REMAP_KANTO_FROM_LO"), C("REMAP_KANTO_FROM_HI"), C("REMAP_KANTO_TO_LO"), C("REMAP_KANTO_TO_HI")
    elif region == JOHTO:
        if mapsec in JOHTO_ENTRY_MAPSECS:
            return max(level, C("REMAP_JOHTO_ENTRY_MIN"))
        lo, hi, tlo, thi = C("REMAP_JOHTO_FROM_LO"), C("REMAP_JOHTO_FROM_HI"), C("REMAP_JOHTO_TO_LO"), C("REMAP_JOHTO_TO_HI")
    elif region == HOENN:
        lo, hi, tlo, thi = C("REMAP_HOENN_FROM_LO"), C("REMAP_HOENN_FROM_HI"), C("REMAP_HOENN_TO_LO"), C("REMAP_HOENN_TO_HI")
    else:
        return level
    if region == JOHTO and level > hi:
        # above the story range: fromHi..MAX_LEVEL -> toHi..MAX_LEVEL
        lo, tlo, hi, thi = hi, thi, C("MAX_LEVEL"), C("MAX_LEVEL")
    res = tlo + _round_div((level - lo) * (thi - tlo), hi - lo)
    return max(2, min(C("MAX_LEVEL"), res))


def trainer_level(map_id, trainer_class, level):
    """RemapTrainerLevel(trainer, level) for a battle on map_id (class: TRAINER_CLASS_* name)."""
    region = remap_region(map_id)
    mapsec = maps.by_id(map_id).mapsec
    if region == KANTO:
        if trainer_class == "TRAINER_CLASS_LEADER_KANTO_HNS":
            return remap_level(JOHTO, level, mapsec)
        return level
    if region in (JOHTO, HOENN):
        return remap_level(region, level, mapsec)
    return level


def wild_level(map_id, level):
    """ScaleWildMonLevel(level): Kanto keeps the JSON level, the rest is remapped; then the map's
    row of the level table and the cap at the next leader's ace (a player in the map's section)."""
    region = remap_region(map_id)
    if region != KANTO:
        level = remap_level(region, level, maps.by_id(map_id).mapsec)
    return map_wild_level(map_id, level)


@functools.lru_cache(maxsize=None)
def scripted_wild_exceptions():
    """Scripted Pokémon that do go through ScaleWildMonLevel although the rest keeps its level
    (ScaleStaticMonLevel): [(species const, data level, effective level, map id, source file)].
    Read from the C calls "SPECIES_X, [IS_HNS ? ]ScaleWildMonLevel(N)"; the map is the one whose
    scripts.inc calls the special (both are Petalburg events: StartWallyTutorialBattle,
    LoadWallyZigzagoon)."""
    import re
    from . import repo_path
    out = []
    for src, special in (("src/battle_setup.c", "StartWallyTutorialBattle"),
                         ("src/field_specials.c", "LoadWallyZigzagoon")):
        text = open(repo_path(src), encoding="utf-8").read()
        body = text[text.index("void %s(void)" % special):]
        body = body[:body.index("\n}\n")]
        m = re.search(r"(SPECIES_\w+),\s*(?:IS_HNS\s*\?\s*)?ScaleWildMonLevel\((\d+)\)", body)
        if not m:
            continue
        mid = None
        for x in sorted(maps.all_maps().values(), key=lambda x: (x.group_index, x.map_num)):
            p = repo_path("data", "maps", x.dir, "scripts.inc")
            if os.path.exists(p) and re.search(r"special\s+%s\b" % special, open(p, encoding="utf-8").read()):
                mid = x.id
                break
        if mid:
            out.append((m.group(1), int(m.group(2)), wild_level(mid, int(m.group(2))), mid, src))
    return out


def static_level(level):
    """ScaleStaticMonLevel(species, level): scripted encounters, gifts and roamers keep their level,
    at most the next leader's ace (CapFieldMonLevel). The docs show the script level: a player on
    the story path meets them there, one who comes early can meet them lower."""
    return level


def partner_level(map_id, level):
    """ScalePartnerMonLevel(level, partyMaxLevel) = RemapLevel(GetRemapRegion(), level)."""
    return remap_level(remap_region(map_id), level, maps.by_id(map_id).mapsec)


# ------------------------------------------------------------------ rematch band
# GetRematchProgressStep / GetBandBadgeStep: before the Kanto title the step is the
# number of Kanto badges (0-8, more than 8 count as 8); with the Kanto title it is
# 10 + Johto badges (10-18); with the Johto title 20 + Hoenn badges (20-28); with the
# Hoenn title 29. Indexes 9 and 19 of sRematchBandPlayerLevels ("title" in the table's
# comment) are never returned by the game: winning a title moves straight on to the
# next region's count. The list keeps 30 entries so that a step number is its index;
# the two unused ones carry reachable=False and game_step 10 / 20.
UNREACHABLE_STEPS = (9, 19)
# First step at which the title of each region is held (Kanto, Johto, Hoenn).
TITLE_STEPS = (10, 20, 29)


class BandStep:
    def __init__(self, step, region, badges, title, player_level, reachable=True, game_step=None, titles=0):
        self.step = step                    # 0..29 (index into sRematchBandPlayerLevels)
        self.region = region                # "Kanto" | "Johto" | "Hoenn": the region whose badges count
        self.badges = badges                # 0..8 badges of that region (8 also for more); None on a title entry
        self.title = title                  # True: the table's title entry of the region (9, 19, 29)
        self.player_level = player_level    # P the game uses in that situation
        self.reachable = reachable          # False: GetRematchProgressStep never returns this step (9, 19)
        self.game_step = step if game_step is None else game_step   # what the game returns in that situation
        self.titles = titles                # titles held at this step (0-3)

    def __repr__(self):
        return "BandStep(%d %s %s P=%d)" % (self.step, self.region, "title" if self.title else self.badges,
                                            self.player_level)


def game_step(step):
    """The step GetRematchProgressStep returns in the situation of table index `step`
    (9 -> 10 and 19 -> 20: holding a title means counting the next region's badges)."""
    return step + 1 if step in UNREACHABLE_STEPS else step


def reachable_steps():
    """The 28 step numbers the game can be at, in order."""
    return [s for s in range(3 * STEPS_PER_REGION) if s not in UNREACHABLE_STEPS]


def band_steps():
    """The 30 entries of sRematchBandPlayerLevels as progress steps (see above);
    player_level is the P of game_step. Pages iterate reachable_steps()."""
    out = []
    pl = band_player_levels()
    for r, region in enumerate(("Kanto", "Johto", "Hoenn")):
        for i in range(STEPS_PER_REGION):
            step = r * STEPS_PER_REGION + i
            title = i == STEPS_PER_REGION - 1
            g = game_step(step)
            out.append(BandStep(step, region, None if title else i, title, pl[g],
                                reachable=step not in UNREACHABLE_STEPS, game_step=g,
                                titles=sum(1 for t in TITLE_STEPS if g >= t)))
    return out


def phone_band():
    """Offsets of the phone rematch band: (-REMATCH_BAND_BELOW, -REMATCH_BAND_ABOVE)."""
    return (-C("REMATCH_BAND_BELOW"), -C("REMATCH_BAND_ABOVE"))


def leader_band():
    """Offsets of the Kanto leader rematch band: (LEADER_REMATCH_BAND_LOW, LEADER_REMATCH_BAND_HIGH)."""
    return (C("LEADER_REMATCH_BAND_LOW"), C("LEADER_REMATCH_BAND_HIGH"))


LEAGUE_ROOMS = ("LEAGUE_ROOM_1", "LEAGUE_ROOM_2", "LEAGUE_ROOM_3", "LEAGUE_ROOM_4", "LEAGUE_ROOM_CHAMPION")


def league_room_band(room):
    """Offsets of a league rematch (sLeagueRoomOffsets): the ace is exactly P + the offset
    of the room, "LEAGUE_ROOM_1" .. "LEAGUE_ROOM_4" or "LEAGUE_ROOM_CHAMPION"."""
    name = "LEAGUE_CHAMPION_OFFSET" if room == "LEAGUE_ROOM_CHAMPION" else room + "_OFFSET"
    off = _signed(C(name))
    return (off, off)


def _signed(v):
    """Constants like (-4) come back as unsigned 32 bit values."""
    return v - (1 << 32) if v >= (1 << 31) else v


def apply_band(level, ace, step, low, high):
    """ApplyRematchLevelBand(level, ace, low, high) at progress step `step`
    (level, ace: the fixed levels after RemapTrainerLevel)."""
    p = band_player_levels()[game_step(step)]
    target = min(max(ace, p + low), p + high)
    return max(2, min(C("MAX_LEVEL"), target - (ace - level)))


def band_party(eff_levels, eff_ace, band):
    """[(BandStep, [level per party slot])] for all 30 steps."""
    low, high = band
    return [(s, [apply_band(lv, eff_ace, s.step, low, high) for lv in eff_levels]) for s in band_steps()]


def band_range(eff_levels, eff_ace, band, steps=None):
    """(lowest, highest) level of each party slot over the given steps (default: all)."""
    rows = band_party(eff_levels, eff_ace, band)
    if steps is not None:
        rows = [r for r in rows if r[0].step in steps]
    return [(min(r[1][i] for r in rows), max(r[1][i] for r in rows)) for i in range(len(eff_levels))]


# ------------------------------------------------------------------ species
def trainer_evo_hash(trainer_id, party_index, step):
    """TrainerEvoHash (lowbias32), u32 arithmetic."""
    h = (trainer_id | (party_index << 16) | (step << 24)) & 0xFFFFFFFF
    h ^= h >> 16
    h = (h * 0x7FEB352D) & 0xFFFFFFFF
    h ^= h >> 15
    h = (h * 0x846CA68B) & 0xFFFFFFFF
    h ^= h >> 16
    return h


def _rules(region):
    pre = {KANTO: "KANTO", JOHTO: "JOHTO", HOENN: "HOENN"}[region]
    return dict(evolve=C(pre + "_SCALING_TRAINER_EVOLVE") == 1,
                other=C(pre + "_SCALING_EVO_OTHER_LEVEL"), skip=C(pre + "_SCALING_EVO_SKIP_PERCENT"),
                # evoSkipMaxOver: only sHoennRules sets it
                max_over=C("HOENN_SCALING_EVO_SKIP_MAX_OVER") if region == HOENN else 0,
                enabled=C(pre + "_LEVEL_SCALING") == 1)


def scale_species(species_id, scaled_level, trainer_id, party_index, map_id, phone_rematch=False):
    """ScaleTrainerMonSpecies(species, scaledLevel, trainerId, partyIndex) on map_id.

    phone_rematch: IsNormalPhoneRematchBattle(trainerId) (a trainerbattle_rematch of a
    normal gRematchTable row). Kanto keeps the written species except for those."""
    from . import species as SP
    t = _t()
    region = scaling_rules_region(map_id)
    if region == KANTO and not phone_rematch:
        return species_id
    if region == NONE:
        return species_id
    rules = _rules(region)
    if not rules["enabled"] or not rules["evolve"]:
        return species_id
    evo_levels = trainer_evo_levels()
    excluded = trainer_evo_excluded()
    lvl_methods = (t.const("EVO_LEVEL"), t.const("EVO_LEVEL_BATTLE_ONLY"))
    other_methods = (t.const("EVO_ITEM"), t.const("EVO_TRADE"))
    for step in range(2):
        sp = SP.by_id(species_id)
        if sp is None or not sp.evolutions:
            break
        cands = []
        min_thr = 0xFF
        for e in sp.evolutions:
            if len(cands) >= 8:
                break
            if e.target in excluded:
                continue
            method = t.const(e.method) if isinstance(e.method, str) else e.method
            if method in lvl_methods:
                thr = e.param if e.param else evo_levels.get(e.target, rules["other"])
            elif method in other_methods:
                thr = evo_levels.get(e.target, rules["other"])
            else:
                continue
            if scaled_level < thr:
                continue
            min_thr = min(min_thr, thr)
            if e.target not in cands:
                cands.append(e.target)
        if not cands:
            break
        h = trainer_evo_hash(trainer_id, party_index, step)
        if (h & 0xFFFF) % 100 < rules["skip"] and (rules["max_over"] == 0
                                                   or scaled_level < min_thr + rules["max_over"]):
            break
        species_id = cands[(h >> 16) % len(cands)]
    return species_id


# ------------------------------------------------------------------ level table per map, leader aces
# MAP_LEVEL_REMAP (src/data/level_remap_maps.h, generated by the balancing simulation) and the
# level cap tables of src/caps.c (GetLeaderAceForStep, GetNextLeaderAceLevel).
MAP_TABLE = "src/data/level_remap_maps.h"
CAPS = "src/caps.c"
MAP_REMAP_FIXED = 0xFF


class MapRow:
    def __init__(self, map_id, src_lo, src_hi, dst_lo, dst_hi, story, earliest, section):
        self.map_id, self.src_lo, self.src_hi, self.dst_lo, self.dst_hi = map_id, src_lo, src_hi, dst_lo, dst_hi
        self.story, self.earliest = story, earliest
        self.section = section      # progress step of the row's story section (from the "K0", "J3" ... column)

    def __repr__(self):
        return "MapRow(%s %d-%d -> %d-%d story %s sect %s)" % (self.map_id, self.src_lo, self.src_hi, self.dst_lo,
                                                              self.dst_hi, self.story, self.section)


def _section_step(code):
    """"K0".."K8", "J0".., "H0".. -> progress step (badge before the section); "KP", "JP": after
    the region's title (the first step that holds it)."""
    if code[1] == "P":
        return {"K": TITLE_STEPS[0], "J": TITLE_STEPS[1], "H": TITLE_STEPS[2]}[code[0]]
    return {"K": 0, "J": 10, "H": 20}[code[0]] + int(code[1:])


@functools.lru_cache(maxsize=None)
def _map_tables():
    text = open(repo_path(MAP_TABLE), encoding="utf-8").read()
    out = {}
    for name in ("sTrainerMapRemaps", "sWildMapRemaps"):
        body = re.search(r"static const struct MapLevelRemap %s\[\] =\s*\{(.*?)\n\};" % name, text, re.S)
        if not body:
            raise MirrorError("%s: table %s missing" % (MAP_TABLE, name))
        rows = []
        for m in re.finditer(r"\{\s*(MAP_\w+),\s*(\d+),\s*(\d+),\s*(\d+),\s*(\d+),\s*(0x[0-9A-Fa-f]+|\d+),\s*"
                             r"(0x[0-9A-Fa-f]+|\d+)\s*\},\s*//\s*([KJH][\dP])\b", body.group(1)):
            rows.append(MapRow(m.group(1), *(int(m.group(i), 0) for i in range(2, 8)), section=_section_step(m.group(8))))
        if "MAP_UNDEFINED" not in body.group(1):
            raise MirrorError("%s: %s has no MAP_UNDEFINED end row" % (MAP_TABLE, name))
        n_rows = len(re.findall(r"\{\s*MAP_(?!UNDEFINED)\w+,", body.group(1)))
        if n_rows != len(rows):
            raise MirrorError("%s: %s has rows the docs cannot read (%d of %d)" % (MAP_TABLE, name, len(rows), n_rows))
        out[name] = rows
    curve = re.search(r"static const u8 sMapCurveStart\[\] =\s*\{([^}]*)\}", text)
    if not curve:
        raise MirrorError("%s: sMapCurveStart missing" % MAP_TABLE)
    out["curve"] = [int(x) for x in re.findall(r"\d+", curve.group(1))]
    return out


@functools.lru_cache(maxsize=None)
def _cap_tables():
    text = open(repo_path(CAPS), encoding="utf-8").read()
    out = {}
    for name in ("sLevelCapTable_Normal", "sJohtoLevelCapTable_Normal", "sHoennLevelCapTable_Normal"):
        body = re.search(r"static const u8 %s\[\] =\s*\{(.*?)\};" % name, text, re.S)
        if not body:
            raise MirrorError("%s: %s missing" % (CAPS, name))
        vals = [int(v) for v in re.findall(r"\[\d\]\s*=\s*(\d+)", body.group(1))]
        if len(vals) != 9:
            raise MirrorError("%s: %s needs 9 entries" % (CAPS, name))
        out[name] = vals
    return out


def leader_ace_for_step(step):
    """GetLeaderAceForStep(step): the next leader's ace at a progress step, 100 after the Hoenn title."""
    t = _cap_tables()
    badges = min(step % 10, 8)
    if step >= 29:
        return C("MAX_LEVEL")
    if step >= 20:
        return t["sHoennLevelCapTable_Normal"][badges]
    if step >= 10:
        return t["sJohtoLevelCapTable_Normal"][badges]
    return t["sLevelCapTable_Normal"][badges]


def _find_row(rows, map_id, level):
    """FindMapLevelRemap: the row whose source span holds level, else the nearest (first on a tie)."""
    best, best_d = None, 0
    for r in rows:
        if r.map_id != map_id:
            continue
        d = r.src_lo - level if level < r.src_lo else (level - r.src_hi if level > r.src_hi else 0)
        if best is None or d < best_d:
            best, best_d = r, d
    return best


def _c_div(num, den):
    """C integer division (towards zero)."""
    q = abs(num) // abs(den)
    return q if (num >= 0) == (den > 0) else -q


def map_remap_level(row, level):
    """MapRemapLevel(row, level)."""
    if row.src_hi == row.src_lo:
        res = _c_div(row.dst_lo + row.dst_hi + 1, 2) + (level - row.src_lo)
    else:
        num = (level - row.src_lo) * (row.dst_hi - row.dst_lo)
        den = row.src_hi - row.src_lo
        res = row.dst_lo + (_c_div(num + _c_div(den, 2), den) if num >= 0 else -_c_div(-num + _c_div(den, 2), den))
    return max(2, min(C("MAX_LEVEL"), res))


MAP_REMAP_EXCLUDED = ("TRAINER_CLASS_LEADER", "TRAINER_CLASS_ELITE_FOUR", "TRAINER_CLASS_CHAMPION",
                      "TRAINER_CLASS_LEADER_HNS", "TRAINER_CLASS_LEADER_KANTO_HNS", "TRAINER_CLASS_ELITE_FOUR_HNS",
                      "TRAINER_CLASS_CHAMPION_HNS", "TRAINER_CLASS_LEADER_FRLG", "TRAINER_CLASS_ELITE_FOUR_FRLG",
                      "TRAINER_CLASS_CHAMPION_FRLG")   # IsMapRemapExcludedClass


def trainer_row(map_id, ace):
    return _find_row(_map_tables()["sTrainerMapRemaps"], map_id, ace)


def trainer_section(map_id):
    """Progress step of the story section the map's trainers belong to (None: no row)."""
    rows = [r for r in _map_tables()["sTrainerMapRemaps"] if r.map_id == map_id]
    return min(r.section for r in rows) if rows else None


def trainer_levels(map_id, trainer_class, data_levels, step=None):
    """ScaleTrainerMonLevel for a normal battle (no level band) on map_id: the region remap
    (RemapTrainerLevel), then the map's row (ApplyMapTrainerRemap with GetMapProgressAce) and the
    cap at the next leader's ace. step: the progress step of the player; default the row's story
    step (fixed rows: the row's section), the way a player on the story path meets the trainer.
    Kanto's gym leaders (TRAINER_CLASS_LEADER_FRLG) go by badges: kanto_leader_levels()."""
    if not data_levels:
        return []
    party_max = max(data_levels)
    eff = [trainer_level(map_id, trainer_class, lv) for lv in data_levels]
    ace = trainer_level(map_id, trainer_class, party_max)
    new_ace = ace
    row = None if trainer_class in MAP_REMAP_EXCLUDED else trainer_row(map_id, ace)
    if row is not None:
        new_ace = map_remap_level(row, ace)
        s = step
        if row.story != MAP_REMAP_FIXED:
            if s is None:
                s = row.story
            last = (row.story // 10) * 10 + 8
            s = max(row.earliest, min(s, last))
            curve = _map_tables()["curve"]
            new_ace += curve[s] - curve[row.story]
            new_ace = min(new_ace, leader_ace_for_step(s))
        elif s is None:
            s = row.section
        # no trainer above the ace of the next leader (GetNextLeaderAceLevel at that step)
        new_ace = min(new_ace, leader_ace_for_step(s))
    elif step is not None and trainer_class not in MAP_REMAP_EXCLUDED:
        new_ace = min(new_ace, leader_ace_for_step(step))
    return [max(2, min(C("MAX_LEVEL"), lv + new_ace - ace)) for lv in eff]


# Kanto's leaders by badges (KANTO_LEADERS_BY_BADGES): the badge counts at which each gym can be
# fought. Brock to Erika and Giovanni have their place in the story; Koga, Sabrina and Blaine come
# in any order (config/level_remap.h).
KANTO_LEADER_BADGES = {
    "MAP_PEWTER_CITY_GYM": (0,), "MAP_CERULEAN_CITY_GYM": (1,), "MAP_VERMILION_CITY_GYM": (2,),
    "MAP_CELADON_CITY_GYM": (3,), "MAP_FUCHSIA_CITY_GYM": (4, 5, 6), "MAP_SAFFRON_CITY_GYM": (4, 5, 6),
    "MAP_CINNABAR_ISLAND_GYM": (4, 5, 6), "MAP_VIRIDIAN_CITY_GYM": (7,),
}


def kanto_leader_levels(data_levels, badges):
    """ScaleTrainerMonLevel for TRAINER_CLASS_LEADER_FRLG before the Kanto title: the leader fought
    with `badges` Kanto badges has the ace of the badges-th leader, the rest keeps its distance."""
    party_max = max(data_levels)
    top = leader_ace_for_step(badges)
    return [max(2, min(C("MAX_LEVEL"), lv + top - party_max)) for lv in data_levels]


def wild_section(map_id):
    rows = [r for r in _map_tables()["sWildMapRemaps"] if r.map_id == map_id]
    return min(r.section for r in rows) if rows else None


def map_wild_level(map_id, level):
    """ApplyMapWildRemap(map, level) and CapFieldMonLevel for a player in the map's story section."""
    row = _find_row(_map_tables()["sWildMapRemaps"], map_id, level)
    if row is None:
        return level
    return min(map_remap_level(row, level), leader_ace_for_step(row.section))


# ------------------------------------------------------------------ experience
def exp_percent(map_id, receiver_level, opponent_level, has_badge3=True, step=None, band_trainer=False):
    """GetRemapExpPercent(receiverLevel, opponentLevel, faintedBattler) on map_id at progress
    step `step` (default: the step of the map's trainer section, else 0). has_badge3 is unused
    since the Kanto badge rule is gone. band_trainer: the foe is a rematch with a level band."""
    if step is None:
        step = trainer_section(map_id) or 0
    if band_trainer:
        region = (KANTO, JOHTO, HOENN)[min(step // STEPS_PER_REGION, 2)]
    else:
        region = remap_region(map_id)
    if region == KANTO:
        pct = 100
        if receiver_level > C("REMAP_EXP_KANTO_FULL_UNTIL"):
            pct -= C("REMAP_EXP_KANTO_STEP") * (receiver_level - C("REMAP_EXP_KANTO_FULL_UNTIL"))
        pct = max(pct, C("REMAP_EXP_KANTO_PERCENT"))
    elif region == JOHTO:
        pct = C("REMAP_EXP_JOHTO_PERCENT")
    else:
        pct = C("REMAP_EXP_HOENN_PERCENT")
    if receiver_level + C("REMAP_EXP_SOFT_BELOW") < opponent_level and pct < 100:
        pct = 100
    diff = band_player_levels()[step] - receiver_level
    if diff >= C("REMAP_EXP_CATCHUP_FROM"):
        factor = min(100 + C("REMAP_EXP_CATCHUP_STEP") * (diff - C("REMAP_EXP_CATCHUP_FROM") + 1),
                     C("REMAP_EXP_CATCHUP_MAX"))
        pct = pct * factor // 100
    brake = 100
    brakes = _t().array("sTargetBrakePercents")
    diff = receiver_level - leader_ace_for_step(step) - C("REMAP_EXP_BRAKE_FROM")
    if diff >= 0:
        brake = brakes[min(diff, len(brakes) - 1)]
    diff = receiver_level - opponent_level
    if diff > C("REMAP_EXP_FOE_BRAKE_FROM"):
        foe = max(100 - C("REMAP_EXP_FOE_BRAKE_STEP") * (diff - C("REMAP_EXP_FOE_BRAKE_FROM")),
                  C("REMAP_EXP_FOE_BRAKE_MIN"))
        brake = min(brake, foe)
    pct = pct * brake // 100
    return max(1, min(C("REMAP_EXP_MAX_PERCENT"), pct))
