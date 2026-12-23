"""The journey "Jede Region neu" / "Fresh Regions" (tx_Mode_FreshRegions): what the game has
there in place of the data of the continuous journey. Everything else is the same in both.

    fresh.mode_names(lang)            -> (name of the continuous journey, name of this one)
    fresh.menu_names(lang)            -> (tab, item) of the challenge menu with the choice
    fresh.trainer(const, lang)        -> Trainer with the team and items fielded in this journey
    fresh.effective_team(const, count=None, yellow=None)
                                      -> trainers.Team: original levels, no evolution by level
    fresh.only_battle(const)          -> True for a battle the continuous journey never starts
    fresh.found_item(flag)            -> None (no change), 0 (nothing there) or the item id
    fresh.gift_only(source)           -> True for a gift only this journey hands out
    fresh.mart(label)                 -> [(item id, Johto badges or None)] of a pokemart list
    fresh.price(map id, item)         -> price there
    fresh.static_level(map id, species id, level), fresh.roamer_level(species id, level)

Mirrors src/fresh_regions.c, src/fresh_shops.c and the fresh branches of src/level_scaling.c
(fingerprints: levels.MIRRORED).
"""
import functools
import re

from . import hand_facts as F
from . import hand_menus as M
from . import items as IT
from . import maps
from . import repo_path
from . import trainers as T
from . import tu as TU

PARTY_FILE = "src/data/trainers_fresh.party"
SCRIPT_FILE = "data/scripts/fresh_regions.inc"
RIVAL_VARIANTS = ("TORCHIC", "MUDKIP")      # ScrSpecial_GetHoennRivalTeam: 0 (Treecko) without the mode


# ------------------------------------------------------------------ names
@functools.lru_cache(maxsize=None)
def _menu(lang):
    names = M.choice_names("src/challenge_menu.c", "sChoices_Journey", lang)
    if len(names) != 2:
        raise TU.DataError("challenge menu: the journey has %d choices" % len(names))
    for tab in M.challenge_tabs(lang):
        for it in tab.items:
            if [c.name for c in it.choices] == names:
                return tab.name, it.name, tuple(names)
    raise TU.DataError("challenge menu: no item with the choices of sChoices_Journey")


def mode_names(lang=None):
    return _menu(TU.lang(lang))[2]


def menu_names(lang=None):
    return _menu(TU.lang(lang))[:2]


# ------------------------------------------------------------------ trainers
@functools.lru_cache(maxsize=None)
def _party_ids():
    """{trainer const: FRESH_TRAINER_* const}"""
    t = TU.load("src/fresh_regions.c")
    names = t.names("FRESH_TRAINER_")
    by_id = {tr.id: c for c, tr in T.all_trainers("de").items()}
    out = {}
    for i, tid in enumerate(t.array("sFreshPartyTrainerIds")):
        if tid not in by_id or i not in names:
            raise TU.DataError("sFreshPartyTrainerIds[%d]: unknown trainer" % i)
        out[by_id[tid]] = names[i]
    return out


@functools.lru_cache(maxsize=None)
def _parties():
    return T._build(T.parse_party(PARTY_FILE), PARTY_FILE, "de")


def has_party(const):
    return const in _party_ids()


@functools.lru_cache(maxsize=None)
def _trainer(const, lang):
    base = T.by_const(const, lang)
    fc = _party_ids().get(const)
    if base is None or fc is None:
        return base
    p = _parties().get(fc)
    if p is None:
        raise TU.DataError("%s: %s is missing" % (PARTY_FILE, fc))
    tr = T.Trainer(**dict(base.__dict__))
    tr.mons, tr.items = p.mons, p.items
    return tr


def trainer(const, lang=None):
    """CreateNPCTrainerParty: the original party of the trainer, else the one of the data."""
    F.require("src/battle_main.c", r"else if \(GetFreshTrainer\(trainerNum\) != NULL\)")
    return _trainer(const, TU.lang(lang))


@functools.lru_cache(maxsize=None)
def _kanto_levels():
    t = TU.load("src/level_scaling.c")
    lo, hi = t.need("FRLG_TRAINER_OFFSET"), t.need("FRLG_TRAINERS_END")
    table = {k: t.value(v) for k, v in t.table("sKantoOriginalTrainerLevels").items()}
    c = {k: t.need("REMAP_KANTO_" + k) for k in ("FROM_LO", "FROM_HI", "TO_LO", "TO_HI")}
    return lo, hi, table, c


def trainer_level(const, level, index, yellow=False):
    """GetFreshTrainerLevel."""
    tid = T.by_const(const).id
    lo, hi, table, c = _kanto_levels()
    if tid <= lo or tid > hi or (has_party(const) and not yellow):
        return level
    row = table.get(tid - lo) or []
    if index < len(row) and row[index]:
        return row[index]
    den = c["TO_HI"] - c["TO_LO"]
    num = (level - c["TO_LO"]) * (c["FROM_HI"] - c["FROM_LO"]) + den // 2
    orig = c["FROM_LO"] + int(num / den)        # C division rounds towards zero
    return max(2, min(100, orig))


def effective_team(const, count=None, yellow=None):
    """yellow: the Trainer with an Eevee team (trainers.yellow_teams) that replaces the party."""
    tr = yellow or trainer(const)
    party = tr.mons if count is None else tr.mons[:count]
    mons = []
    for i, m in enumerate(party):
        lv = trainer_level(const, m.level, i, yellow is not None)
        mons.append(T.EffMon(slot=i, species=m.species, level=lv, level_range=(lv, lv), data_level=m.level, mon=m))
    return T.Team(mons=mons, dynamic=False, band=None, by_step=None, region=None)


def only_battle(const):
    m = re.match(r"TRAINER_(?:MAY|BRENDAN)_\w+_(%s)$" % "|".join(RIVAL_VARIANTS), const)
    if m:
        F.require("src/fresh_regions.c", r"if \(!IsFreshRegionsMode\(\) \|\| starter == 0 \|\| starter > 3\)\n\s*return 0;")
    return bool(m)


# ------------------------------------------------------------------ items on the ground, gifts
@functools.lru_cache(maxsize=None)
def _found():
    t = TU.load("src/fresh_regions.c")
    raw = open(repo_path("src", "data", "fresh_hoenn_items.h"), encoding="utf-8").read()
    F.require("src/fresh_regions.c", r"if \(sFreshHoennItems\[i\]\.flag == flag\)\n\s*return sFreshHoennItems\[i\]\.itemId;")
    out = {}
    for flag, item in re.findall(r"^\s*\{(FLAG_\w+),\s*(ITEM_\w+)\}", raw, re.M):
        out[flag] = t.need(item)
    if not out:
        raise TU.DataError("fresh_hoenn_items.h: no rows found")
    return out


def found_item(flag):
    return _found().get(flag)


def found_flags():
    return dict(_found())


def gift_only(source):
    return source.file == SCRIPT_FILE


# ------------------------------------------------------------------ shops
@functools.lru_cache(maxsize=None)
def _shops():
    t = TU.load("src/fresh_shops.c")
    raw = open(repo_path("src", "data", "fresh_marts.h"), encoding="utf-8").read()
    rows = re.search(r"sFreshMarts\[\]\s*=\s*\{(.*?)\n\};", raw, re.S)
    marts, late = {}, {}
    for jade, fresh, flag in re.findall(r"\{\s*(\w+),\s*(\w+),\s*(\w+)\s*\}", rows.group(1)):
        marts[jade] = [x for x in t.array(fresh) if x]
        if flag != "0":
            late[jade] = flag
    johto = [[x for x in t.array(str(sym)) if x] for sym in t.array("sFreshJohtoMarts")]
    prices = {t.value(e.positional()[0]): t.value(e.positional()[1])
              for e in t.init("sFreshPrices").positional()}
    if not marts or len(johto) != 9 or not prices:
        raise TU.DataError("fresh_marts.h: marts or prices not found")
    F.require("src/fresh_shops.c", r"if \(!IsFreshRegionsMode\(\) \|\| IsHnsMap\(\)\)\n\s*return price;")
    F.require("src/fresh_shops.c", r"return gSaveBlock1Ptr->location\.mapGroup < MAP_GROUP\(MAP_LITTLEROOT_TOWN\);")
    return marts, late, johto, prices


def mart(label):
    """Fresh stock of a pokemart list, None when it is the one of the continuous journey.
    "0": the marts that go by Johto badges."""
    marts, _late, johto, _prices = _shops()
    if label in ("0", "NULL"):
        first = {}
        for n, lst in enumerate(johto):
            for iid in lst:
                first.setdefault(iid, n)
        return list(first.items())
    return [(x, None) for x in marts[label]] if label in marts else None


def late_flag(label):
    """Flag with which a mart goes back to the stock of the continuous journey."""
    return _shops()[1].get(label)


@functools.lru_cache(maxsize=None)
def _hoenn_group():
    return maps.by_id("MAP_LITTLEROOT_TOWN").group_index


def price(map_id, item):
    """GetFreshItemPrice"""
    if maps.by_id(map_id).group_index < _hoenn_group():
        return item.price
    return _shops()[3].get(item.id, item.price)


# ------------------------------------------------------------------ static encounters, gifts, roamers
@functools.lru_cache(maxsize=None)
def _levels():
    t = TU.load("src/level_scaling.c")

    def rows(table):
        out = []
        for e in t.init(table).positional():
            v = [t.value(x) for x in e.positional()]
            out.append(tuple(v + [0] * (5 - len(v))))
        return out
    return rows("sFreshStaticLevels"), rows("sFreshRoamerLevels"), t.need("MAP_UNDEFINED")


def _find(rows, undefined, num, sid, level):
    for m, sp, jade, orig, late in rows:
        if m not in (undefined, num) or (sp and sp != sid) or (jade and jade != level):
            continue
        return orig, late or None
    return level, None


def static_level(map_id, sid, level):
    """(level, level after the Johto title or None)"""
    m = maps.by_id(map_id) if map_id else None
    static, _roamers, undefined = _levels()
    return _find(static, undefined, m.map_num | (m.group_index << 8) if m else None, sid, level)


def roamer_level(sid, level):
    _static, roamers, undefined = _levels()
    return _find(roamers, undefined, None, sid, level)[0]
