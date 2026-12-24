"""Sections of guides/good-to-know: finding Pokémon, evolving without a trade, travelling between regions."""
import re

from common import html as H
from gamedata import encounters as E
from gamedata import fresh as FR
from gamedata import hand_facts as F
from gamedata import hand_progress as HP
from gamedata import items as IT
from gamedata import locations as LOC
from gamedata import locations_services as LS
from gamedata import maps
from gamedata import species as SP
from gamedata import wild_maps as WM
from pages import _fresh_view as FV
from pages import _game_shared as X
from pages import _game_util as U

S = {
    "de": {
        "kn_sec_find": "Pokémon finden",
        "kn_region_h": "Pokémon aus anderen Regionen",
        "kn_region": "Pokémon einer Region tauchen erst auf, wenn die Geschichte dort angekommen ist. Das gilt für wilde "
                     "Pokémon, für Einträge im Pokédex und für Eier. In Kanto findest du also noch keine Pokémon aus Johto "
                     "oder Hoenn.",
        "kn_region_2": "Babys und spätere Entwicklungen aus dem Kanto Pokédex sind schon in Kanto möglich, zum Beispiel {a} "
                       "oder {b}. Mit eingeschaltetem Randomizer gilt die Regel nicht.",
        "kn_head_h": "Kopfnuss an Bäumen",
        "kn_head": "Stoß die kleinen Bäume mit {head} an, dann fallen manchmal Pokémon heraus.",
        "kn_head_k": "{region}: Du brauchst den Orden von {leader}. Ein Camper auf {route6} bringt die Attacke bei. "
                     "Solche Bäume stehen hier: {places}.",
        "kn_head_j": "{region}: Du brauchst den Orden von {leader}. Ein Mann im {ilex} bringt die Attacke bei. "
                     "Welche Pokémon herausfallen, steht auf der Seite des Ortes.",
        "kn_time_h": "Tag, Nacht und Wochentage",
        "kn_time": "Nacht ist von {begin} bis {end} Uhr. Davon und vom Wochentag hängt einiges ab:",
        "kn_time_wild": "In Kanto und Johto erscheinen nachts andere wilde Pokémon.",
        "kn_time_eevee": "{eevee} mit hoher Freundschaft wird nachts zu {umbreon} und sonst zu {espeon}.",
        "kn_time_bug": "Das Käferturnier im {park} findet dienstags, donnerstags und samstags statt.",
        "kn_time_egg": "Das {egg} gibt es einmal pro Woche neu. Die Woche beginnt am Montag.",
        "kn_time_egg_l": "Seltsame Ei",
        "kn_time_legend": "Geflohene legendäre Pokémon kommen nach {days} Tagen zurück.",
        "kn_time_clock": "Wie du die Uhr stellst, steht unter {clock}.",
        "kn_time_clock_l": "Häufige Fragen",
        "kn_sec_evo": "Entwickeln ohne Tausch",
        "kn_evo": "Tauschen ist nicht nötig. Diese Pokémon entwickeln sich mit einem Level oder mit einem Item. Das Item benutzt "
                  "du wie einen Entwicklungsstein.",
        "kn_evo_from": "Pokémon", "kn_evo_to": "wird zu", "kn_evo_how": "So geht es",
        "kn_evo_use": "{item} benutzen",
        "kn_stones_h": "Steine und Tausch-Items kaufen",
        "kn_stones": "Entwicklungssteine verkauft in jeder Region ein Kaufhaus. Die Auswahl ist in beiden Spielverläufen gleich.",
        "kn_stones_k": "{city}, 3S: alle Entwicklungssteine, dazu {items}",
        "kn_stones_j": "{city}, 1S: alle Entwicklungssteine",
        "kn_stones_m": "Laden von {city}: {items} und mehr, sobald das Rocket HQ unter dem Laden geräumt ist",
        "kn_stones_h2": "{city}, 1S: alle Entwicklungssteine, dazu {items}",
        "kn_stones_price": "{stones} kosten in Kanto und Hoenn bei „{b}“ {new} statt {old}.",
        "kn_stones_swap": "{route}: Der Schatzsucher im Haus tauscht Splitter gegen andere Items.",
        "kn_stones_swap_1": "{given} gegen {got}",
        "kn_sec_badges": "Was Orden im Kampf bringen",
        "kn_badges": "Orden schalten nicht nur VMs frei. Einige machen dein Team im Kampf stärker, getauschte Pokémon gehorchen "
                     "bis zu einem höheren Level und starke wilde Pokémon lassen sich leichter fangen.",
        "kn_boost_h": "Werteboni",
        "kn_boost": "Jeder dieser Orden gibt deinem Team im Kampf 10 % auf den Wert.",
        "kn_boost_a": "Es zählen die Orden von Kanto, und zwar in allen drei Regionen: {atk} (Angriff), {spe} (Initiative), {def_} "
                      "(Verteidigung) und {spc} (Spezialwerte).",
        "kn_boost_b": "Es zählen die Orden der Region, in der du bist: der 1. (Angriff), der 3. (Initiative), der 5. (Verteidigung, "
                      "in Johto der 6.) und der 7. (Spezialwerte). Hast du den Titel der Region, zählen auch die Orden der anderen "
                      "Regionen.",
        "kn_obey_h": "Gehorsam getauschter Pokémon",
        "kn_obey": "Eigene Pokémon gehorchen immer. Getauschte gehorchen bis zu dem Level in der Tabelle.",
        "kn_obey_a": "Bis zum Titel in Kanto zählen die Orden von Kanto, danach die von Johto. Nach dem Titel in Johto gehorchen alle.",
        "kn_obey_b": "Es zählen die Orden der Region, in der du bist. Mit dem Titel der Region gehorchen dort alle.",
        "kn_obey_n": "Orden", "kn_obey_all": "alle Level", "kn_obey_k": "{mode}: Kanto", "kn_obey_j": "{mode}: Johto",
        "kn_obey_hoenn": "{mode}: Hoenn", "kn_obey_r": "{mode}: jede Region",
        "kn_catch_h": "Starke Pokémon fangen",
        "kn_catch": "Liegt ein wildes Pokémon über dem Level in der Tabelle, ist es schwerer zu fangen. Es zählen die Orden der "
                    "Region, in der du bist. Für legendäre Pokémon gilt das nicht.",
        "kn_sec_travel": "Reisen zwischen den Regionen",
        "kn_travel": "Zwischen den Regionen reist du mit {fly}.",
        "kn_travel_fly": "Fliegen",
        "kn_travel_a": "In Johto geht das nach der Szene mit dem Polizisten in Prof. Linds Labor, in Hoenn sofort.",
        "kn_travel_b": "Regionen mit gewonnener Liga stehen dir ganz offen. In der neuen Region brauchst du für die meisten Orte "
                       "den Orden von {chuck} (Johto) oder {winona} (Hoenn). Vom Johto Starter bis zur Szene mit dem "
                       "Polizisten in Prof. Linds Labor geht Fliegen gar nicht.",
        "kn_travel_map": "Mit Select wechselst du auf der Flugkarte zwischen Kanto/Johto und Hoenn, sobald du einmal dort warst.",
        "kn_travel_ship": "Schiffe fahren von {vermilion} und {olivine} nach Hoenn. Zurück kommst du mit Fliegen.",
        "kn_travel_train": "Zwischen {goldenrod} und {saffron} fährt der Magnetzug. Dafür brauchst du den {ticket}. Den gewinnst du "
                           "beim {quiz} im Radioturm von Dukatia City.",
        "kn_travel_quiz": "Quiz",
    },
    "en": {
        "kn_sec_find": "Finding Pokémon",
        "kn_region_h": "Pokémon of other regions",
        "kn_region": "Pokémon of a region only show up once the story has reached it. That applies to wild Pokémon, to entries "
                     "in the Pokédex and to eggs. So you do not find Pokémon of Johto or Hoenn in Kanto yet.",
        "kn_region_2": "Babies and later evolutions of the Kanto Pokédex are possible in Kanto already, for example {a} or {b}. "
                       "The rule is off while a randomizer option is on.",
        "kn_head_h": "Headbutt on trees",
        "kn_head": "Use {head} on the small trees and sometimes a Pokémon drops out.",
        "kn_head_k": "{region}: you need the Badge of {leader}. A camper on {route6} teaches the move. You find these trees "
                     "here: {places}.",
        "kn_head_j": "{region}: you need the Badge of {leader}. A man in {ilex} teaches the move. The page of a place shows "
                     "which Pokémon drop out there.",
        "kn_time_h": "Day, night and weekdays",
        "kn_time": "Night lasts from {begin}:00 to {end}:00. A few things depend on it and on the weekday:",
        "kn_time_wild": "Different wild Pokémon appear at night in Kanto and Johto.",
        "kn_time_eevee": "{eevee} with high friendship evolves into {umbreon} at night and into {espeon} otherwise.",
        "kn_time_bug": "The Bug-Catching Contest in the {park} takes place on Tuesday, Thursday and Saturday.",
        "kn_time_egg": "The {egg} is available again once a week. The week starts on Monday.",
        "kn_time_egg_l": "Odd Egg",
        "kn_time_legend": "Legendary Pokémon that fled come back after {days} days.",
        "kn_time_clock": "How to set the clock is explained in the {clock}.",
        "kn_time_clock_l": "questions and answers",
        "kn_sec_evo": "Evolving without a trade",
        "kn_evo": "No trading needed. These Pokémon evolve at a level or with an item. You use the item like an evolution stone.",
        "kn_evo_from": "Pokémon", "kn_evo_to": "evolves into", "kn_evo_how": "How",
        "kn_evo_use": "Use {item}",
        "kn_stones_h": "Buying stones and trade items",
        "kn_stones": "Every region has a department store with evolution stones. The stock is the same in both journeys.",
        "kn_stones_k": "{city}, 4F: all evolution stones, plus {items}",
        "kn_stones_j": "{city}, 2F: all evolution stones",
        "kn_stones_m": "Shop of {city}: {items} and more, once the Rocket Hideout below the shop is cleared",
        "kn_stones_h2": "{city}, 2F: all evolution stones, plus {items}",
        "kn_stones_price": "In “{b}” {stones} cost {new} instead of {old} in Kanto and Hoenn.",
        "kn_stones_swap": "{route}: the treasure hunter in the house trades shards for other items.",
        "kn_stones_swap_1": "{given} for {got}",
        "kn_sec_badges": "What Badges do in battle",
        "kn_badges": "Badges do more than unlock HMs. Some make your team stronger in battle, traded Pokémon obey up to a higher "
                     "level, and strong wild Pokémon become easier to catch.",
        "kn_boost_h": "Stat boosts",
        "kn_boost": "Each of these Badges gives your team 10% on the stat in battle.",
        "kn_boost_a": "The Badges of Kanto count, in all three regions: {atk} (Attack), {spe} (Speed), {def_} (Defense) and {spc} "
                      "(both Special stats).",
        "kn_boost_b": "The Badges of the region you are in count: the 1st (Attack), the 3rd (Speed), the 5th (Defense, in Johto the "
                      "6th) and the 7th (both Special stats). Once you have the title of the region, the Badges of the other regions "
                      "count too.",
        "kn_obey_h": "Obedience of traded Pokémon",
        "kn_obey": "Your own Pokémon always obey. Traded ones obey up to the level in the table.",
        "kn_obey_a": "Until the Kanto title the Badges of Kanto count, after it those of Johto. After the Johto title every Pokémon "
                     "obeys.",
        "kn_obey_b": "The Badges of the region you are in count. With the title of the region every Pokémon obeys there.",
        "kn_obey_n": "Badges", "kn_obey_all": "every level", "kn_obey_k": "{mode}: Kanto", "kn_obey_j": "{mode}: Johto",
        "kn_obey_hoenn": "{mode}: Hoenn", "kn_obey_r": "{mode}: every region",
        "kn_catch_h": "Catching strong Pokémon",
        "kn_catch": "A wild Pokémon above the level in the table is harder to catch. The Badges of the region you are in count. "
                    "This does not apply to legendary Pokémon.",
        "kn_sec_travel": "Travelling between the regions",
        "kn_travel": "You travel between the regions with {fly}.",
        "kn_travel_fly": "Fly",
        "kn_travel_a": "In Johto it works after the scene with the policeman in Prof. Elm's lab, in Hoenn right away.",
        "kn_travel_b": "Regions whose league you have won are fully open. In the new region you need the Badge of {chuck} (Johto) "
                       "or {winona} (Hoenn) for most places. From the Johto starter until the scene with the policeman in Prof. "
                       "Elm's lab you cannot fly at all.",
        "kn_travel_map": "Press Select on the fly map to switch between Kanto/Johto and Hoenn once you have been there.",
        "kn_travel_ship": "Ships sail from {vermilion} and {olivine} to Hoenn. You get back with Fly.",
        "kn_travel_train": "The Magnet Train runs between {goldenrod} and {saffron}. You need the {ticket} for it. You win it in "
                           "the {quiz} at the Radio Tower of Goldenrod City.",
        "kn_travel_quiz": "quiz",
    },
}

CELADON = "data/maps/CeladonCity_DepartmentStore_4F_Frlg/scripts.inc"
GOLDENROD = "data/maps/GoldenrodCity_DepartmentStore_2F_hns/scripts.inc"
LILYCOVE = "data/maps/LilycoveCity_DepartmentStore_2F/scripts.inc"
MAHOGANY = "data/maps/MahoganyTown_Shop_hns/scripts.inc"
STONES = ("FIRE", "WATER", "THUNDER", "LEAF", "MOON", "SUN", "SHINY", "DUSK", "DAWN", "ICE")


def _headbutt(ctx):
    F.require("src/field_move.c", r"return FlagGet\(FLAG_BADGE03_GET\);\s*#if IS_HNS\s*return FlagGet\(FLAG_GET_HEADBUTT\);")
    F.require("data/maps/AzaleaTown_Gym_hns/scripts.inc", r"setflag FLAG_GET_HEADBUTT")
    F.require("data/maps/Route6_Frlg/scripts.inc", r"move_tutor MOVE_HEADBUTT")
    F.require("data/maps/IlexForest_hns/map.json", r"IlexForest_EventScript_HeadbuttMoveTutor")
    time = E.times()[0][0]
    places = [l.key for l in LOC.in_region("kanto")
              if any(WM.field_spots(m).trees and E.table(m, "rock_smash", time) for m in l.content_ids)]
    if len(places) < 8:
        raise F.TU.DataError("Headbutt trees in Kanto not found: review guides/good-to-know")
    return U.p(ctx, "kn_head", head=U.move(ctx, "MOVE_HEADBUTT")) + H.ul([
        U.fmt(ctx, "kn_head_k", region=U.b(U.region_name(ctx, "Kanto")), leader=U.trainer(ctx, "TRAINER_LEADER_LT_SURGE"),
              route6=U.mapsec(ctx, "MAPSEC_ROUTE_6"), places=U.join(ctx, [U.mapsec(ctx, k) for k in places])),
        U.fmt(ctx, "kn_head_j", region=U.b(U.region_name(ctx, "Johto")), leader=U.trainer(ctx, "TRAINER_BUGSY_1_HNS"),
              ilex=U.mapsec(ctx, "MAPSEC_ILEX_FOREST"))])


def _time(ctx):
    begin, end = X.day_hours()[3]
    F.require("data/maps/Gate_NationalPark_hns/scripts.inc",
              r"VAR_RESULT, WEEKDAY_TUE, .*\n.*VAR_RESULT, WEEKDAY_THU, .*\n.*VAR_RESULT, WEEKDAY_SAT, ")
    return U.p(ctx, "kn_time", begin=begin, end=end) + H.ul([
        H.esc(ctx.t("kn_time_wild")),
        U.fmt(ctx, "kn_time_eevee", eevee=U.species(ctx, "SPECIES_EEVEE"), umbreon=U.species(ctx, "SPECIES_UMBREON"),
              espeon=U.species(ctx, "SPECIES_ESPEON")),
        U.fmt(ctx, "kn_time_bug", park=U.mapsec(ctx, "MAPSEC_NATIONAL_PARK")),
        U.fmt(ctx, "kn_time_egg", egg=U.anchor_link(ctx, "guides/breeding", "odd-egg", ctx.t("kn_time_egg_l"))),
        U.fmt(ctx, "kn_time_legend", days=F.C("FLEE_COOLDOWN_DAYS", "src/legendaries_oj.c"))]) + U.p(
        ctx, "kn_time_clock", clock=U.anchor_link(ctx, "game/start", "faq-clock", ctx.t("kn_time_clock_l")))


def find(ctx):
    F.require("src/region_rule_oj.c", r"IsKantoDexSpecies\(eggSpecies\) \|\| IsAnyRandomizerOptionOn\(\)")
    region = U.p(ctx, "kn_region") + U.p(ctx, "kn_region_2", a=U.species(ctx, "SPECIES_PICHU"),
                                         b=U.species(ctx, "SPECIES_CROBAT"))
    return (H.sub(ctx.t("kn_region_h"), H.prose(region), id="region-rule")
            + H.sub(ctx.t("kn_head_h"), H.prose(_headbutt(ctx)), id="headbutt")
            + H.sub(ctx.t("kn_time_h"), H.prose(_time(ctx)), id="time"))


def _trade_rows(ctx):
    """Every evolution by trade with the way that needs none."""
    from gamedata import items as IT
    rows = []
    for sid in SP.all_species(ctx.lang):
        sp = SP.by_id(sid, ctx.lang)
        if not ctx.has("species", sp.const):
            continue
        for target in dict.fromkeys(e.target for e in sp.evolutions if e.method == "EVO_TRADE"):
            dst = SP.by_id(target, ctx.lang)
            if dst is None or not ctx.has("species", dst.const):
                continue
            ways = []
            for e in sp.evolutions:
                if e.target != target or e.conditions:
                    continue
                if e.method == "EVO_LEVEL" and e.param:
                    ways.append(H.esc(ctx.level(e.param)))
                elif e.method == "EVO_ITEM":
                    ways.append(U.fmt(ctx, "kn_evo_use", item=U.item(ctx, IT.by_id(e.param, ctx.lang))))
            if not ways:
                raise F.TU.DataError("%s needs a trade: review guides/good-to-know" % sp.const)
            rows.append([U.species(ctx, sp, icon=True), U.species(ctx, dst, icon=True), U.join(ctx, ways, "or")])
    return rows


def _shop(ctx, key, city, path, items=()):
    for i in [s + "_STONE" for s in STONES] * (key != "kn_stones_m") + list(items):
        F.require(path, r"\.2byte ITEM_%s$" % i)
    return U.fmt(ctx, key, city=U.mapsec(ctx, city), items=", ".join(U.item(ctx, "ITEM_" + i) for i in items))


def evolution(ctx):
    F.require(MAHOGANY, r"MahoganyTown_Shop_EventScript_Granny")
    fresh = F.raw("src/data/fresh_marts.h")
    if any(x in fresh for x in ("CeladonCity_DepartmentStore_4F", "LilycoveCity_DepartmentStore_2F", "MahoganyTown_Pokemart")) \
            or not all("ITEM_%s_STONE" % s in fresh for s in STONES):
        raise F.TU.DataError("evolution stones differ between the journeys: review guides/good-to-know")
    stones = U.p(ctx, "kn_stones") + H.ul([
        _shop(ctx, "kn_stones_k", "MAPSEC_CELADON_CITY", CELADON, ["KINGS_ROCK", "METAL_COAT", "DRAGON_SCALE"]),
        _shop(ctx, "kn_stones_j", "MAPSEC_GOLDENROD_CITY", GOLDENROD),
        _shop(ctx, "kn_stones_m", "MAPSEC_MAHOGANY_TOWN", MAHOGANY,
              ["UP_GRADE", "DUBIOUS_DISC", "PROTECTOR", "ELECTIRIZER", "MAGMARIZER", "PRISM_SCALE"]),
        _shop(ctx, "kn_stones_h2", "MAPSEC_LILYCOVE_CITY", LILYCOVE,
              ["REAPER_CLOTH", "DEEP_SEA_TOOTH", "DEEP_SEA_SCALE", "PRISM_SCALE"])])
    swaps = [(IT.by_id(g, ctx.lang), IT.by_id(a, ctx.lang), IT.by_id(b, ctx.lang)) for m, g, a, b in LS.swaps()
             if maps.by_id(m).mapsec == "MAPSEC_ROUTE_124"]
    if len(swaps) != 4:
        raise F.TU.DataError("trades on Route 124 changed: review guides/good-to-know")
    stones += U.p(ctx, "kn_stones_swap", route=U.mapsec(ctx, "MAPSEC_ROUTE_124")) + FV.both(ctx, *(
        ", ".join(U.fmt(ctx, "kn_stones_swap_1", given=H.item_link(ctx, row[0]), got=H.item_link(ctx, row[i])) for row in swaps)
        for i in (1, 2)))
    cheap = [IT.by_const("ITEM_%s_STONE" % s, ctx.lang) for s in STONES]
    cheap = [x for x in cheap if FR.price("MAP_LILYCOVE_CITY", x) != x.price]
    new, old = {FR.price("MAP_LILYCOVE_CITY", x) for x in cheap}, {x.price for x in cheap}
    if len(new) != 1 or len(old) != 1:
        raise F.TU.DataError("prices of the evolution stones changed: review guides/good-to-know")
    stones += U.p(ctx, "kn_stones_price", stones=U.join(ctx, [H.item_link(ctx, x) for x in cheap]), b=H.esc(FV.name(ctx)),
                  new=H.esc(ctx.money(new.pop())), old=H.esc(ctx.money(old.pop())))
    return (H.prose(U.p(ctx, "kn_evo"))
            + H.table([(ctx.t("kn_evo_from"), "main"), ctx.t("kn_evo_to"), ctx.t("kn_evo_how")], _trade_rows(ctx))
            + H.sub(ctx.t("kn_stones_h"), H.prose(stones), id="stones"))


def _levels(path, name):
    m = re.search(r"\b%s\[[^\]]*\](?:\[[^\]]*\])?\s*=\s*\{([^}]*)\}" % name, F.raw(path))
    return [int(x) for x in re.findall(r"\d+", re.sub(r"//.*", "", m.group(1)))]


def badges(ctx):
    """Stat boosts, obedience and catching (src/battle_util.c, src/battle_script_commands.c)."""
    util, cmd, fresh = "src/battle_util.c", "src/battle_script_commands.c", "src/fresh_regions.c"
    F.require("include/config/battle.h", r"#define B_BADGE_BOOST\s+GEN_3\b")
    F.require("include/config/battle.h", r"#define B_OBEDIENCE_MECHANICS\s+GEN_7\b")
    F.require("include/config/battle.h", r"#ifdef POKEMON_HNS\n#define B_FLAG_BADGE_BOOST_DEFENSE\s+FLAG_BADGE06_GET")
    for stat, n in (("ATTACK", 1), ("SPEED", 3), ("SPATK", 7), ("SPDEF", 7)):
        F.require("include/config/battle.h", r"#define B_FLAG_BADGE_BOOST_%s\s+FLAG_BADGE0%d_GET" % (stat, n))
    F.require(fresh, r"index = \(region == REGION_JOHTO\) \? 5 : 4;")
    F.require(fresh, r"badgeCount >= NUM_BADGES_CAPPED\)\s*return FRESH_OBEYS_ALL;\s*if \(badgeCount >= 6\)\s*return 70;\s*"
                     r"if \(badgeCount >= 4\)\s*return 50;\s*if \(badgeCount >= 2\)\s*return 30;\s*return 10;")
    F.require(util, r"if \(FlagGet\(FLAG_IS_JOHTO_CHAMPION\) && !IsFreshRegionsMode\(\)\)\s*return OBEYS;")
    F.require(cmd, r"if \(IsFreshRegionsMode\(\)\)\s*badgeLevel = sBadgeLevel;")
    F.require(cmd, r"if \(isLegendary\)\s*badgeCount = NUM_BADGES_CAPPED;")
    t, a, b = ctx.t, FV.name(ctx, False), FV.name(ctx)
    leader = lambda n: H.esc(HP.badges("Kanto", ctx.lang)[n - 1].leader.name)
    boost = U.p(ctx, "kn_boost") + FV.both(
        ctx, U.fmt(ctx, "kn_boost_a", atk=leader(1), spe=leader(3), def_=leader(6), spc=leader(7)), U.fmt(ctx, "kn_boost_b"))
    kanto, johto = _levels(util, "sKantoObedienceLevels"), _levels(util, "sJohtoObedienceLevels")
    new = [10, 10, 30, 30, 50, 50, 70, 70, None]
    lv = lambda x: H.esc(ctx.level(x) if x else t("kn_obey_all"))
    obey = H.table([(t("kn_obey_n"), "num"), t("kn_obey_k", mode=a), t("kn_obey_j", mode=a), t("kn_obey_r", mode=b)],
                   [[str(n), lv(kanto[n]), lv(johto[n]), lv(new[n])] for n in range(9)])
    ck, cj, ch = (_levels(cmd, n) for n in ("sBadgeLevel", "sBadgeLevelJohto", "sBadgeLevelHoenn"))
    catch = H.table([(t("kn_obey_n"), "num"), t("kn_obey_k", mode=a), t("kn_obey_j", mode=a), t("kn_obey_hoenn", mode=a),
                     t("kn_obey_r", mode=b)],
                    [[str(n)] + [lv(x[n] if n < 8 else None) for x in (ck, cj, ch, ck)] for n in range(9)])
    return (H.prose(U.p(ctx, "kn_badges")) + H.sub(t("kn_boost_h"), H.prose(boost), id="badge-boosts")
            + H.sub(t("kn_obey_h"), H.prose(U.p(ctx, "kn_obey")) + obey + H.prose(FV.both(
                ctx, U.fmt(ctx, "kn_obey_a"), U.fmt(ctx, "kn_obey_b"))), id="obedience")
            + H.sub(t("kn_catch_h"), H.prose(U.p(ctx, "kn_catch")) + catch, id="catch-level"))


def travel(ctx):
    F.require("data/maps/GoldenrodCity_TrainStation_hns/scripts.inc",
              r"GoldenrodCity_TrainStation_EventScript_Attendant::\n\tlock\n\tfaceplayer\n\tcheckitem ITEM_PASS")
    F.require("data/maps/GoldenrodCity_RadioTower_1F_hns/scripts.inc", r"ITEM_PASS")
    F.require("data/scripts/hoenn_arrival.inc", r"SHIP_PORT_OLIVINE, ")
    F.require("data/scripts/hoenn_arrival.inc", r"SHIP_PORT_VERMILION, ")
    from pages import _items_hm as HM
    return H.prose(
        U.p(ctx, "kn_travel", fly=HM.use_link(ctx, "ITEM_HM_FLY", ctx.t("kn_travel_fly")))
        + FV.both(ctx, U.fmt(ctx, "kn_travel_a"), U.fmt(ctx, "kn_travel_b", chuck=U.trainer(ctx, "TRAINER_CHUCK_1_HNS"),
                                                      winona=U.trainer(ctx, "TRAINER_WINONA_1")))
        + H.ul([U.fmt(ctx, "kn_travel_map"),
                U.fmt(ctx, "kn_travel_ship", vermilion=U.mapsec(ctx, "MAPSEC_VERMILION_CITY"),
                      olivine=U.mapsec(ctx, "MAPSEC_OLIVINE_CITY")),
                U.fmt(ctx, "kn_travel_train", goldenrod=U.mapsec(ctx, "MAPSEC_GOLDENROD_CITY"),
                      saffron=U.mapsec(ctx, "MAPSEC_SAFFRON_CITY"), ticket=U.item(ctx, "ITEM_PASS"),
                      quiz=U.anchor_link(ctx, "guides/puzzles", "radio", ctx.t("kn_travel_quiz")))]))
