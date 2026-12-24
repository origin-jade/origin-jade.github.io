"""Where every item comes from, per item (language neutral).

Built from the same data the location pages show (pages._world_data.items_of), so an
item page and the pages of its places always agree.

    places(fresh)   -> {item id: [Place]} in travel order; fresh: in the journey "fresh regions"
    Place           loc (location key), map_id, kind "ball" | "hidden" | "gift" | "bought" |
                    "berry" | "shop", qty (per find), count (how often on that map),
                    price ((currency, amount) for "bought", int for "shop"), badges (Johto
                    badges a shop needs, or None), underfoot, not_ball
    held()          -> {item id: ([Species] always, [Species] common, [Species] rare)}
    held_chances()  -> ((common %, rare %), (common %, rare %) with a boosting lead)
    pickup()        -> {item id: [10 percentages]} (gamedata.dex_pickup)
    smash()         -> {item id: percent per smashed rock}
    trainer_items() -> item ids held by a trainer's Pokémon or used by a trainer
    listed_ids()    -> ids of the items that get a page
"""
import functools
import re

from gamedata import maps
from gamedata import dex_pickup, fresh as FR, items as IT, locations as LOC, repo_path, species as SP, trainers
from gamedata import trainers_items as TI

from pages import _world_data as D


class Place:
    def __init__(self, **kw):
        self.qty, self.count, self.price, self.badges, self.threshold = 1, 1, None, None, None
        self.underfoot = self.not_ball = False
        self.__dict__.update(kw)


@functools.lru_cache(maxsize=None)
def places(fresh=False):
    out = {}

    def add(iid, **kw):
        out.setdefault(iid, []).append(Place(**kw))
    for loc in LOC.all_locations():
        d = D.items_of(loc.key, fresh)
        for mid, s, n in d.found:
            add(s.item, loc=loc.key, map_id=mid, kind=s.kind, qty=s.amount or 1, count=n,
                underfoot=s.kind == "hidden" and s.detail == "underfoot",
                not_ball=s.kind == "ball" and s.detail == "object")
        for mid, s, _n in d.gifts:
            add(s.item, loc=loc.key, map_id=mid, kind="gift", qty=s.amount or 1)
        for mid, s, price in d.bought:
            add(s.item, loc=loc.key, map_id=mid, kind="bought", qty=s.amount or 1, price=price)
        for mid, iid, given in d.swaps:
            add(iid, loc=loc.key, map_id=mid, kind="swap", price=given)
        for iid, n in d.berries:
            add(iid, loc=loc.key, map_id=None, kind="berry", count=n)
        for mid, srcs in d.shops:
            for s in srcs:
                add(s.item, loc=loc.key, map_id=mid, kind="shop", price=s.price, badges=s.detail or None)
    for mid, iid, cost in bp_shops():
        key = LOC.key_of_map(mid)
        if key:
            # no building: where exactly the clerk stands is left to the player
            add(iid, loc=key, map_id=None, kind="bp", price=("bp", cost))
    home = LOC.key_of_map(maps.by_dir("PalletTown_PlayersHouse_1F_Frlg", "de").id)
    for iid, threshold, cost in mom_gifts():
        add(iid, loc=home, map_id=None, kind="mom", price=cost, threshold=threshold)
    return out


@functools.lru_cache(maxsize=None)
def mom_gifts():
    """[(item id, savings needed or None, price or None)] of what Mom buys from the player's
    savings (src/mom_savings.c): the fixed list in order, then the berries she buys at random.
    Decorations are left out."""
    import re
    from gamedata import repo_path
    src = open(repo_path("src", "mom_savings.c"), encoding="utf-8").read()
    if not re.search(r"call PalletTown_PlayersHouse_1F_EventScript_MomSavingsMenu",
                     open(repo_path("data", "maps", "PalletTown_PlayersHouse_1F_Frlg", "scripts.inc"),
                          encoding="utf-8").read()):
        raise ValueError("Mom's savings: the menu is no longer offered at home")
    seq = re.search(r"sMomGifts_Sequential\[\]\s*=\s*\{(.*?)\n\};", src, re.S)
    ber = re.search(r"sMomGifts_Berries\[\]\s*=\s*\{(.*?)\n\};", src, re.S)
    if not seq or not ber:
        raise ValueError("Mom's savings: gift lists not found")
    out = []
    for const, threshold, cost, deco in re.findall(r"\{\s*(\w+)\s*,\s*(\d+)\s*,\s*(\d+)\s*,\s*(TRUE|FALSE)\s*\}",
                                                   seq.group(1)):
        it = IT.by_const(const, "de") if deco == "FALSE" else None
        if it is not None:
            out.append((it.id, int(threshold), int(cost)))
    for const in re.findall(r"ITEM_\w+", ber.group(1)):
        it = IT.by_const(const, "de")
        if it is not None:
            out.append((it.id, None, None))
    return out


@functools.lru_cache(maxsize=None)
def bp_shops():
    """[(map id, item id, Battle Points)] of the clerks that trade items for Battle Points:
    a script of an active map calls a CreateBP...Shop special (src/shop.c), whose list is in
    src/data/battle_frontier/battle_frontier_exchange_corner.h. Decorations are left out."""
    import json
    import os
    import re
    from gamedata import maps, repo_path
    lists = {}
    src = open(repo_path("src", "data", "battle_frontier", "battle_frontier_exchange_corner.h"),
               encoding="utf-8").read()
    for name, body in re.findall(r"static const struct BPShopEntry (?:UNUSED )?(\w+)\[\]\s*=\s*\{(.*?)\n\};",
                                 src, re.S):
        lists[name] = [(c, int(n)) for c, n in re.findall(r"\{\s*(ITEM_\w+)\s*,\s*(\d+)\s*\}", body)
                       if c != "ITEM_NONE"]
    shop = open(repo_path("src", "shop.c"), encoding="utf-8").read()
    specials = dict(re.findall(r"void (CreateBP\w+)\(void\)\s*\{\s*CreateBPShopCommon\(\w+,\s*(\w+)\);", shop))
    if not lists or not specials:
        raise ValueError("Battle Point shops: lists or specials not found")
    out, seen = [], set()
    for m in maps.all_maps(active_only=True).values():
        path = repo_path("data", "maps", m.dir, "scripts.inc")
        if not os.path.isfile(path):
            continue
        text = open(path, encoding="utf-8").read()
        if "special CreateBP" not in text:
            continue
        used = json.dumps(m.data)
        for label, body in re.findall(r"^(\w+)::\n(.*?)(?=^\w+::|\Z)", text, re.M | re.S):
            if '"%s"' % label not in used:
                continue                    # no person on the map runs this script
            for sp in re.findall(r"special (CreateBP\w+)", body):
                for const, cost in lists.get(specials.get(sp), ()):
                    it = IT.by_const(const, "de")
                    if it is not None and (m.id, it.id) not in seen:
                        seen.add((m.id, it.id))
                        out.append((m.id, it.id, cost))
    return out


@functools.lru_cache(maxsize=None)
def held():
    out = {}
    for sp in sorted(SP.all_species("de").values(), key=lambda s: (s.natdex or 9999, s.id)):
        if sp.held_common and sp.held_common == sp.held_rare:
            out.setdefault(sp.held_common, ([], [], []))[0].append(sp.const)
            continue
        for slot, it in ((1, sp.held_common), (2, sp.held_rare)):
            if it:
                out.setdefault(it, ([], [], []))[slot].append(sp.const)
    return out


@functools.lru_cache(maxsize=None)
def held_chances():
    """SetWildMonHeldItem (src/pokemon.c): no item below chanceNoItem, the common item below
    chanceNotRare, else the rare one; the first number of each pair applies when the lead
    Pokémon boosts held items."""
    src = open(repo_path("src", "pokemon.c"), encoding="utf-8").read()
    body = src[src.index("void SetWildMonHeldItem(void)"):]
    a = re.search(r"chanceNoItem\s*=\s*itemHeldBoost\s*\?\s*(\d+)\s*:\s*(\d+)", body)
    b = re.search(r"chanceNotRare\s*=\s*itemHeldBoost\s*\?\s*(\d+)\s*:\s*(\d+)", body)
    no_b, no_n, nr_b, nr_n = int(a.group(1)), int(a.group(2)), int(b.group(1)), int(b.group(2))
    return (nr_n - no_n, 100 - nr_n), (nr_b - no_b, 100 - nr_b)


@functools.lru_cache(maxsize=None)
def pickup():
    return {iid: pct for iid, pct in dex_pickup.pickup_table()}


@functools.lru_cache(maxsize=None)
def smash():
    out = {}
    for iid, lst in TI.sources().items():
        for s in lst:
            if s.kind == "random" and "Smash" in s.detail[1]:
                out[iid] = s.detail[0]
    return out


@functools.lru_cache(maxsize=None)
def trainer_items():
    out = set()
    alls = trainers.all_trainers()          # and their teams in "fresh regions"
    for tr in list(alls.values()) + [FR.trainer(c) for c in alls]:
        out.update(x for x in (tr.items or ()) if x)
        out.update(m.item for m in tr.mons if m.item)
    return frozenset(out)


@functools.lru_cache(maxsize=None)
def listed_ids():
    alls = IT.all_items("de")
    ids = set(places()) | set(places(True)) | set(held()) | set(pickup()) | set(smash()) | trainer_items()
    ids |= {i for i, it in alls.items() if it.tm}
    return frozenset(i for i in ids if i in alls)
