"""Good to know (guides/good-to-know): DexNav, item groups, item PC, EXP system, weather fronts.

Rules: src/dexnav.c with include/config/dexnav.h, src/item_groups.c, src/player_pc.c, src/level_scaling.c,
src/field_weather_shower.c with include/config/weather_shower.h, pinned in _pins().
"""
import re

from common import html as H
from gamedata import hand_facts as F
from gamedata import items as IT
from pages import _fresh_view as FV
from pages import _game_shared as X
from pages import _guides_know2 as K2
from pages import _game_util as U
from pages import _items_data as D

PATH = "guides/good-to-know"
DEXNAV, SHOWER = "include/config/dexnav.h", "include/config/weather_shower.h"

S = {
    "de": {
        "kn_lead": "Kurz erklärt: DexNav, Pokémon finden, Entwickeln ohne Tausch, Reisen, Beutel, Item-Lager, Erfahrung, Orden und Wetter.",
        "kn_sec_dexnav": "DexNav",
        "kn_dn_where": "Den DexNav findest du im {hideout} unter der Spielhalle von {celadon}. Besiege dort Giovanni. "
                       "Danach leuchtet im selben Raum ein Laptop. Untersuche ihn, dann steht der DexNav im Menü.",
        "kn_dn_use": "Er zeigt dir, welche Pokémon in der Gegend leben. Mit A suchst du nach einem davon. Mit R merkst du es "
                     "dir, dann startet draußen ein Druck auf R die Suche.",
        "kn_dn_sneak": "Bist du zu laut, läuft das Pokémon weg. Wie vorsichtig du sein musst, stellst du im Menü "
                       "„Herausforderungen“ unter „{name}“ ein:",
        "kn_missing_h": "Was der DexNav nicht zeigt",
        "kn_missing": "Er zeigt Pokémon im Gras, in Höhlen und beim Surfen, dazu versteckte Pokémon. Es fehlen alle, die du nur "
                      "mit {head}, {rock} oder einer Angel findest.",
        "kn_missing_2": "Der Pokédex im Spiel zählt diese Orte trotzdem mit. Ein Beispiel ist {mon} auf {route}: Der Pokédex nennt "
                        "die Route, der DexNav zeigt es dort nicht. Wie du ein Pokémon findest, steht hier im Wiki auf seiner "
                        "Seite.",
        "kn_missing_3": "Es kann auch an der Tageszeit liegen. Der DexNav zeigt nur, was gerade unterwegs ist. Pokémon, die du noch "
                        "nie gesehen hast, sind ein Fragezeichen.",
        "kn_chain_h": "Die Kette",
        "kn_chain": "Jedes gesuchte Pokémon, das du besiegst oder fängst, verlängert die Kette. Je länger sie ist, desto höher "
                    "ist das Level der nächsten Funde.",
        "kn_chain_a": "1 Level mehr je {step} Funde, höchstens {top}. Selten kommen {luck} dazu. Die Funde bleiben "
                      "unter dem stärksten Pokémon des nächsten Arenaleiters. Nach dem Titel in Hoenn fällt diese Grenze weg. "
                      "Dann ist es 1 Level mehr je {step2} Funde, höchstens {top2}, und selten kommen {luck2} dazu.",
        "kn_chain_b": "1 Level mehr je {step} Funde, höchstens {top}. Selten kommen {luck} dazu. Eine Grenze durch "
                      "Arenaleiter gibt es nicht.",
        "kn_chain_end": "Die Kette reißt ab, wenn du fliehst oder verlierst, einen anderen Kampf machst, die Karte wechselst "
                        "oder das Pokémon dich bemerkt.",
        "kn_chain_level": "Das Spiel merkt sich für die letzten {n} gesuchten Arten, wie oft du sie gefunden hast. Je öfter, "
                          "desto eher haben sie eine versteckte Fähigkeit, eine Zuchtattacke oder gute Werte.",
        "kn_sec_bag": "Gruppen im Beutel",
        "kn_bag": "Hast du zwei oder mehr davon, stehen diese Basis-Items zusammen in einem Eintrag:",
        "kn_group": "Gruppe", "kn_group_items": "Darin",
        "kn_bag_use": "Drück A auf der Gruppe und wähl das Item aus. Mit „{all}“ legst du die ganze Gruppe auf SELECT.",
        "kn_sec_pc": "Item-Lager",
        "kn_pc": "In das Item-Lager auf deinem PC passen {n} verschiedene Items. Unter „{take}“ holst du sie zurück. Mit L und "
                 "R wechselst du zwischen den Taschen, zum Beispiel Bälle oder Beeren.",
        "kn_sec_exp": "Erfahrung und Level",
        "kn_exp": "Du wählst im Menü „Herausforderungen“ unter „{name}“, wie viel Erfahrung du bekommst. Das geht auch "
                  "später an jedem PC.",
        "kn_exp_title": "Nach dem Titel in Hoenn gibt es auch bei „{jade}“ volle Erfahrung. Bis Level 100 geht es dann viel "
                        "schneller.",
        "kn_exp_fresh": "Hier gilt immer „{normal}“. Du bekommst Erfahrung wie in den Originalspielen. Umstellen geht nicht.",
        "kn_sec_weather": "Wetter",
        "kn_weather": "Durch jede Region zieht eine Regenfront und eine Sonnenfront. Triffst du auf eine davon, ändert sich "
                      "draußen das Wetter und auch im Kampf: Regen stärkt Wasser-Attacken, starke Sonne stärkt "
                      "Feuer-Attacken.",
        "kn_weather_2": "Nach ein paar Minuten ist die Front weitergezogen. Nachts gibt es keine starke Sonne. Nach heftigem "
                        "Regen bleiben kurz Pfützen stehen.",
    },
    "en": {
        "kn_lead": "Explained in short: DexNav, finding Pokémon, evolving without a trade, travelling, Bag, Item Storage, experience, Badges and weather.",
        "kn_sec_dexnav": "DexNav",
        "kn_dn_where": "You find the DexNav in the {hideout} below the Game Corner of {celadon}. Defeat Giovanni there. After "
                       "that a laptop glows in the same room. Check it and the DexNav appears in the menu.",
        "kn_dn_use": "It shows which Pokémon live nearby. Press A to look for one of them. Press R to register it, then R "
                     "alone starts the search outside.",
        "kn_dn_sneak": "If you are too loud, the Pokémon runs away. How careful you have to be is set in the challenge menu under "
                       "“{name}”:",
        "kn_missing_h": "What the DexNav does not show",
        "kn_missing": "It shows Pokémon in grass, in caves and while surfing, plus hidden Pokémon. Missing are all that you only "
                      "find with {head}, {rock} or a rod.",
        "kn_missing_2": "The Pokédex in the game counts these places anyway. One example is {mon} on {route}: the Pokédex names "
                        "the route, but the DexNav does not show it there. The page of a Pokémon in this wiki says how to find "
                        "it.",
        "kn_missing_3": "It can also be the time of day. The DexNav only shows what is around right now. Pokémon you have never "
                        "seen are a question mark.",
        "kn_chain_h": "The chain",
        "kn_chain": "Every searched Pokémon you defeat or catch adds to the chain. The longer it is, the higher the level of "
                    "the next ones.",
        "kn_chain_a": "1 level more per {step} finds, {top} at most. Rarely {luck} more are added. They stay below the "
                      "strongest Pokémon of the next Gym Leader. After the Hoenn title this limit is gone. "
                      "Then it is 1 level more per {step2} finds, {top2} at most, and rarely {luck2} more are added.",
        "kn_chain_b": "1 level more per {step} finds, {top} at most. Rarely {luck} more are added. Gym Leaders set no "
                      "limit.",
        "kn_chain_end": "The chain breaks when you run or lose, fight another battle, change the map or when the Pokémon "
                        "notices you.",
        "kn_chain_level": "The game remembers how often you found the last {n} species you searched for. The more often, the "
                          "more likely they have a Hidden Ability, an Egg Move or good stats.",
        "kn_sec_bag": "Groups in the Bag",
        "kn_bag": "Once you have two or more of them, these key items share one entry:",
        "kn_group": "Group", "kn_group_items": "Contains",
        "kn_bag_use": "Press A on the group and pick the item. “{all}” puts the whole group on SELECT.",
        "kn_sec_pc": "Item Storage",
        "kn_pc": "Item Storage on your PC holds {n} different items. Take them back with “{take}”. L and R switch between the "
                 "pockets, for example Balls or Berries.",
        "kn_sec_exp": "Experience and levels",
        "kn_exp": "In the challenge menu “{name}” sets how much experience you get. You can change it later at any PC.",
        "kn_exp_title": "After the Hoenn title “{jade}” gives full experience too. Reaching level 100 is much faster then.",
        "kn_exp_fresh": "Here it is always “{normal}”. You get experience as in the original games. This cannot be changed.",
        "kn_sec_weather": "Weather",
        "kn_weather": "A rain front and a sun front move across every region. When you meet one of them, the weather changes "
                      "outside and in battle: rain boosts Water moves, harsh sunlight boosts Fire moves.",
        "kn_weather_2": "After a few minutes the front has moved on. There is no harsh sunlight at night. After heavy rain "
                        "puddles stay for a short while.",
    },
}


for _lang in S:
    S[_lang].update(K2.S[_lang])


def _pins():
    F.require("data/maps/RocketHideout_B4F_Frlg/scripts.inc",
              r"RocketHideout_B4F_EventScript_Laptop::[\s\S]{0,500}?setflag FLAG_SYS_DEXNAV_GET")
    F.require("src/dexnav.c", r"if \(IsFreshRegionsMode\(\)\)\s*return TRUE;\s*#if IS_HNS\s*"
                              r"return FlagGet\(FLAG_IS_HOENN_CHAMPION\);")
    if re.search(r"rockSmashMonsInfo|fishingMonsInfo", F.raw("src/dexnav.c")):
        raise F.TU.DataError("src/dexnav.c reads rods or rocks now: review guides/good-to-know")
    F.require("src/pokedex_area_screen.c", r"info->rockSmashMonsInfo, fallback->rockSmashMonsInfo\), species")
    if (F.C("WEATHER_RAIN_FRONTS_PER_REGION", SHOWER), F.C("WEATHER_SUN_FRONTS_PER_REGION", SHOWER)) != (1, 1):
        raise F.TU.DataError("number of weather fronts changed: review guides/good-to-know")


def _choices(item):
    return H.ul(["%s: %s" % (U.b(H.esc(c.name)), H.esc(c.desc)) for c in item.choices])


def _string(path, name, lang):
    """Text of a "static const u8 NAME[] = _(...)" that has a German and an English branch."""
    got = re.findall(r"static const u8 %s\[\] = _\(\"([^\"]*)\"\);" % name, F.raw(path))
    if len(got) != 2:
        raise F.TU.DataError("%s: %s not found" % (path, name))
    return got[0 if lang == "de" else 1]


def _groups(ctx):
    """[(name, [item const])] of src/item_groups.c."""
    src = F.raw("src/item_groups.c")
    lists = {n: re.findall(r"ITEM_\w+", body) for n, body in
             re.findall(r"static const u16 (\w+)\[\] =\s*\{(.*?)\};", src, re.S)}
    out = []
    for de, en, arr in re.findall(r'\[ITEM_GROUP_\w+\] =\s*\{\s*#if GERMAN\s*\.name = COMPOUND_STRING\("([^"]+)"\),'
                                  r'.*?#else\s*\.name = COMPOUND_STRING\("([^"]+)"\),.*?GROUP_ITEMS\((\w+)\)', src, re.S):
        out.append((de if ctx.lang == "de" else en.title(), lists[arr]))
    if len(out) != 5:
        raise F.TU.DataError("src/item_groups.c: groups changed")
    return out


def _dexnav(ctx):
    opt = X.challenge(ctx, "TAB_FEATURES", "ITEM_FEATURES_DEXNAV")

    def c(name):
        return F.C(name, DEXNAV)
    step, top, luck = c("DEXNAV_CLASSIC_LEVEL_STEP"), c("DEXNAV_CLASSIC_LEVEL_MAX"), c("DEXNAV_CLASSIC_LUCKY_BONUS")
    chain = (U.p(ctx, "kn_chain") + FV.both(
        ctx, U.fmt(ctx, "kn_chain_a", step=c("DEXNAV_CHAIN_LEVEL_STEP"), top=c("DEXNAV_CHAIN_LEVEL_MAX"),
                   luck=c("DEXNAV_LUCKY_LEVEL_BONUS"), step2=step, top2=top, luck2=luck),
        U.fmt(ctx, "kn_chain_b", step=step, top=top, luck=luck))
        + U.p(ctx, "kn_chain_end") + U.p(ctx, "kn_chain_level", n=c("DEXNAV_SEARCH_LEVEL_SLOTS")))
    return (H.prose(U.p(ctx, "kn_dn_where", hideout=U.place(ctx, "RocketHideout_B4F_Frlg"),
                        celadon=U.mapsec(ctx, "MAPSEC_CELADON_CITY")) + U.p(ctx, "kn_dn_use")
                    + U.p(ctx, "kn_dn_sneak", name=H.esc(opt.name)) + _choices(opt))
            + H.sub(ctx.t("kn_missing_h"), H.prose(
                U.p(ctx, "kn_missing", head=U.move(ctx, "MOVE_HEADBUTT"), rock=U.move(ctx, "MOVE_ROCK_SMASH"))
                + U.p(ctx, "kn_missing_2", mon=U.species(ctx, "SPECIES_HERACROSS"), route=U.mapsec(ctx, "MAPSEC_ROUTE_42"))
                + U.p(ctx, "kn_missing_3")),
                id="dexnav-missing")
            + H.sub(ctx.t("kn_chain_h"), H.prose(chain), id="chain"))


def _bag(ctx):
    rows = [[H.esc(n), ", ".join(U.item(ctx, i) for i in items if IT.by_const(i, "de").id in D.listed_ids())]
            for n, items in _groups(ctx)]
    return (H.prose(U.p(ctx, "kn_bag")) + H.table([(ctx.t("kn_group"), "main"), ctx.t("kn_group_items")], rows)
            + H.prose(U.p(ctx, "kn_bag_use", all=H.esc(_string("src/item_menu.c", "sText_RegisterGroup", ctx.lang)))))


def _exp(ctx):
    exp = X.challenge(ctx, "TAB_DIFFICULTY", "ITEM_DIFFICULTY_EXP_SYSTEM")
    jade, normal = (H.esc(c.name) for c in exp.choices[:2])
    a, b = (H.esc(FV.name(ctx, f)) for f in (False, True))
    return (H.sub(a, H.prose(U.p(ctx, "kn_exp", name=H.esc(exp.name)) + _choices(exp) + U.p(ctx, "kn_exp_title", jade=jade)))
            + H.sub(b, H.prose(U.p(ctx, "kn_exp_fresh", normal=normal))))


def render(ctx):
    t = ctx.t
    ctx.begin(PATH)
    _pins()
    take = _string("src/player_pc.c", "sText_WithdrawItem", ctx.lang)
    body = [
        H.section(t("kn_sec_dexnav"), _dexnav(ctx), id="dexnav"),
        H.section(t("kn_sec_find"), K2.find(ctx), id="find"),
        H.section(t("kn_sec_evo"), K2.evolution(ctx), id="trade-evolution"),
        H.section(t("kn_sec_travel"), K2.travel(ctx), id="travel"),
        H.section(t("kn_sec_bag"), _bag(ctx), id="bag"),
        H.section(t("kn_sec_pc"), H.prose(U.p(ctx, "kn_pc", n=F.C("PC_ITEMS_COUNT", "src/player_pc.c"),
                                              take=H.esc(take if ctx.lang == "de" else take.title()))), id="pc"),
        H.section(t("kn_sec_exp"), _exp(ctx), id="exp"),
        H.section(t("kn_sec_badges"), K2.badges(ctx), id="badges"),
        H.section(t("kn_sec_weather"), H.prose(U.p(ctx, "kn_weather") + U.p(ctx, "kn_weather_2")), id="weather"),
    ]
    ctx.end("".join(body), lead=H.esc(t("kn_lead")), description=t("kn_lead"))
