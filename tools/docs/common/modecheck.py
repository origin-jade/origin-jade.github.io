"""Build check: the game has two journeys, does the site show both wherever they differ?

After a full build the data of both journeys is compared once more from the loaders, and the
written pages are read again:
  * places: items and trades, shops, trainers' teams, gifts and static encounters. A section must
    name the second journey exactly when the game has a difference there.
  * items: the table of places and the price on the page of every item.
  * Pokédex pages: levels of gifts, static encounters and roamers.
  * the code: gamedata/mode_places.py (new places in the game, missing pages and anchors).
Levels of wild Pokémon are not compared: the site leaves them out on purpose. That species, rates
and methods are the same is pinned below.
"""
import os
import re

from gamedata import fresh as FR
from gamedata import hand_facts as F
from gamedata import items as IT
from gamedata import locations as LOC
from gamedata import mode_places
from gamedata import species as SP
from gamedata import trainers as T

SECTION = re.compile(r'<section class="sec" id="([\w-]+)"')


class Pages:
    def __init__(self, ctx, out):
        self.ctx, self.out, self.cache = ctx, out, {}

    def html(self, path):
        if path not in self.cache:
            f = os.path.join(self.out, self.ctx.lang, *(path + ".html").split("/"))
            self.cache[path] = open(f, encoding="utf-8").read() if os.path.isfile(f) else None
        return self.cache[path]

    def section(self, path, id):
        """HTML of a section of the page, None when the page or the section is missing."""
        doc = self.html(path)
        marks = [(m.group(1), m.start()) for m in SECTION.finditer(doc or "")]
        for i, (sid, start) in enumerate(marks):
            if sid == id:
                return doc[start:marks[i + 1][1] if i + 1 < len(marks) else doc.index("</main>")]
        return None


def _found(d):
    return [(m, s.kind, s.item, s.amount, n) for m, s, n in d.found] + [(m, "gift", s.item, s.amount) for m, s, _n in d.gifts] \
        + [(m, s.item, p) for m, s, p in d.bought] + list(d.swaps) + list(d.berries)


def _shops(d):
    return [(m, sorted((s.item, s.price, s.detail or 0) for s in lst)) for m, lst in d.shops]


def _mon(m):
    x = m.mon
    return (m.species, tuple(m.level_range), x.item, tuple(x.moves or ()))


def _team_differs(D, b):
    if b.fresh:
        return True
    yellow = [[[(m.species, m.item, tuple(m.moves), lv) for m, lv in zip(tr.mons, (x.level for x in team.mons))]
               for tr, team in teams] for teams in _yellow(b)]
    if yellow[0] != yellow[1]:
        return True
    tr, new = T.by_const(b.const), FR.trainer(b.const)
    if b.mode in ("leader", "phone"):
        a = T.effective_team(tr, b.map_id, b.mode, steps=b.steps)
    else:
        a = T.effective_team(tr, b.map_id, "normal", count=T.party_count(tr, b.command))
    c = FR.effective_team(b.const, T.party_count(new, b.command))
    return [_mon(x) for x in a.mons] != [_mon(x) for x in c.mons] or list(tr.items or ()) != list(new.items or ())


def _yellow(b):
    """[(Trainer, team)] of the Yellow start, per journey."""
    a = [(tr, T.effective_team(tr, b.map_id, "normal")) for _v, tr in T.yellow_teams(b.const)]
    c = [(tr, FR.effective_team(b.const, None, tr)) for _v, tr in T.yellow_teams(b.const, None, True)]
    return a, c


def _levels(e):
    if e.kind in ("trade", "egg") or not e.levels:
        return False
    if e.kind == "roamer":
        return any(FR.roamer_level(e.species, x) != x for x in e.levels)
    return any(FR.static_level(e.map_id, e.species, x)[0] != x for x in e.levels)


def check(ctx, out):
    """-> problems"""
    from pages import _items_data as ID
    from pages import _pokedex_data as PD
    from pages import _world_data as D
    F.require("src/wild_encounter.c", r"GetFreshKantoWildLevels\(")
    if re.search(r"IsFresh\w+\([^\n]*\)[^;{]*\{?[^;]*(?:species|encounterRate)\s*=", F.raw("src/wild_encounter.c")):
        return ["src/wild_encounter.c: the journey seems to change more than levels, review common/modecheck.py"]
    other, mark = FR.mode_names(ctx.lang)
    marks = (mark, ctx.ui("fresh_only", mode=other))        # both names, or "only" the first one
    pages, probs = Pages(ctx, out), []
    n = 0

    def expect(path, sec, differs, what):
        nonlocal n
        n += 1
        html = pages.section(path, sec)
        shown = bool(html) and any(x in html for x in marks)
        if differs and not shown:
            probs.append("%s/%s.html#%s: the journeys differ (%s), the page shows only one" % (ctx.lang, path, sec, what))
        elif shown and not differs:
            probs.append("%s/%s.html#%s: names “%s”, but the game has no difference (%s)" % (ctx.lang, path, sec, mark, what))

    def page_of(e):
        return re.sub(r"^%s/|\.html$" % ctx.lang, "", e.url)

    battles, statics = D.battles_by_location(), D.statics_by_location(ctx.lang)
    for loc in LOC.all_locations():
        if ("location", loc.key) not in ctx.entries:
            continue
        path = page_of(ctx.entries[("location", loc.key)])
        a, b = D.items_of(loc.key), D.items_of(loc.key, True)
        expect(path, "items", _found(a) != _found(b), "items")
        expect(path, "shops", _shops(a) != _shops(b), "shops")
        expect(path, "trainers", any(_team_differs(D, x) for x in battles.get(loc.key, ())), "trainers")
        birch = any(e.species == SP.by_const("SPECIES_TREECKO").id for e, _m in statics.get(loc.key, ()))
        expect(path, "special", birch or any(_levels(e) for e, _m in statics.get(loc.key, ())), "special Pokémon")

    here, there = ID.places(False), ID.places(True)
    for (kind, const), e in ctx.entries.items():
        path = page_of(e)
        if kind == "item":
            it = IT.by_const(const, ctx.lang)
            row = lambda p: (p.loc, p.map_id, p.kind, p.qty, p.count, p.price, p.badges)
            expect(path, "places", [row(p) for p in here.get(it.id, ())] != [row(p) for p in there.get(it.id, ())], "places")
        elif kind == "species":
            sp = SP.by_const(const, ctx.lang)
            if any(_levels(x) for x in PD.specials(ctx.lang).get(sp.id, ())):
                n += 1
                if mark not in (pages.html(path) or ""):
                    probs.append("%s/%s.html: a level differs between the journeys, the page shows only one" % (ctx.lang, path))

    probs += mode_places.problems()
    for p in mode_places.PLACES:
        for target in p.pages:
            path, frag = target.split("#")
            if 'id="%s"' % frag not in (pages.html(path) or ""):
                probs.append("gamedata/mode_places.py: %s/%s is missing" % (ctx.lang, target))
    ctx.mode_checks = n
    return probs
