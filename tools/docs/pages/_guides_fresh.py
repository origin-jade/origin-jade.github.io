"""Fresh regions (guides/fresh-regions): the second journey of the challenge menu.

Rules: src/fresh_regions.c, src/fresh_shops.c, data/scripts/fresh_regions.inc and the locks of
src/challenge_menu.c, pinned in _pins(); the badges of the HMs come from gamedata.field_moves.
"""
import re

from common import html as H
from gamedata import field_moves as FM
from gamedata import fresh as FR
from gamedata import hand_facts as F
from gamedata import hand_progress as P
from pages import _fresh_view as FV
from pages import _game_shared as X
from pages import _game_util as U
from pages import _items_hm as HM

PATH = FV.GUIDE
MARTS = "src/data/fresh_marts.h"

S = {
    "de": {
        "fr_lead": "Ein zweiter Spielverlauf für ein neues Spiel: Jede Region spielt sich wie ihr Original, mit neuem "
                   "Starter und den Leveln von damals.",
        "fr_sec_what": "Was ist das?",
        "fr_what": "Beim Start eines neuen Spiels wählst du im Menü „Herausforderungen“ unter {tab} den {item}. "
                   "„{a}“ ist das normale Spiel: Dein Team wächst durch alle drei Regionen mit. Bei „{b}“ fängst du in "
                   "Johto und Hoenn wieder klein an.",
        "fr_what_2": "Kanto spielt sich dann wie Feuerrot, Johto wie Heart & Soul und Hoenn wie Smaragd. Die Reihenfolge "
                     "bleibt gleich, und alles liegt in einem Spielstand.",
        "fr_what_3": "Die Wahl gilt für das ganze Spiel. Später umstellen geht nicht.",
        "fr_wiki": "So liest du dieses Wiki",
        "fr_wiki_text": "Unterscheiden sich Trainer oder Läden, haben sie zwei Reiter: „{a}“ und „{b}“. Das Wiki "
                        "merkt sich deine Wahl. Bei kleinen Unterschieden steht der Name des Spielverlaufs direkt "
                        "dabei. Steht nichts dabei, gilt die Angabe für beide.",
        "fr_sec_compare": "Die Unterschiede",
        "fr_team": "Team", "fr_team_a": "Ein Team für alle Regionen", "fr_team_b": "Neuer Starter in jeder Region",
        "fr_trainers": "Trainer und Arenaleiter",
        "fr_trainers_a": "Eigene Teams, Level steigen bis Hoenn weiter", "fr_trainers_b": "Teams und Level der "
        "Originalspiele",
        "fr_wild": "Wilde Pokémon", "fr_wild_a": "Gleiche Arten, Level passend zur Reise",
        "fr_wild_b": "Gleiche Arten, Level der Originalspiele",
        "fr_shops": "Läden", "fr_shops_a": "Großes Angebot in allen Regionen",
        "fr_shops_b": "Angebot der Originalspiele. In Johto wächst es mit deinen Orden",
        "fr_items": "Items am Boden", "fr_items_a": "In Hoenn angepasst", "fr_items_b": "In Hoenn wie in Smaragd",
        "fr_exp": "Frei wählbar: {jade} oder {normal}", "fr_exp_b": "Immer {normal}",
        "fr_cap_a": "Frei wählbar", "fr_cap_b": "Gibt es nicht", "fr_random_b": "Gesperrt",
        "fr_rematch": "Rückkämpfe", "fr_rematch_a": "Level nach Fortschritt", "fr_rematch_b": "Feste Level",
        "fr_sec_shops": "Läden und Pokébälle",
        "fr_mart": "Die Läden verkaufen, was sie in den Originalspielen verkaufen. In Johto wächst das Angebot mit deinen Johto "
                   "Orden.",
        "fr_mart_0": "Am Anfang gibt es in {cherry} nur {potion} und {antidote}.",
        "fr_mart_1": "Nach der Szene mit dem Polizisten in Prof. Linds Labor schenkt dir sein Gehilfe fünf Pokébälle. Ab dann "
                     "verkaufen die Läden auch welche.",
        "fr_mart_2": "Ab dem 1. Orden gibt es {great}. Ab dem 5. Orden gibt es {ultra}, {hyper} und {revive}.",
        "fr_mart_3": "Mehr Auswahl hat das Kaufhaus von {goldenrod}. Dort gibt es auch alle Entwicklungssteine.",
        "fr_mart_4": "Deine alten Bälle und Tränke liegen im Item-Lager auf dem PC.",
        "fr_sec_arrival": "Ankunft in Johto und Hoenn",
        "fr_arrival": "In Johto passiert es in Prof. Linds Labor, in Hoenn in Prof. Birks Labor. Bevor du deinen neuen "
                      "Starter wählst, räumt das Spiel auf:",
        "fr_what_col": "Was", "fr_where_col": "Was damit passiert",
        "fr_go_team": "Dein Team", "fr_go_team_v": "Kommt in die Boxen",
        "fr_go_items": "Items und Bälle", "fr_go_items_v": "Kommen in das Item-Lager auf dem PC",
        "fr_go_tms": "TMs", "fr_go_tms_v": "Kommen auch in das Item-Lager",
        "fr_go_hms": "VMs", "fr_go_hms_v": "Bleiben im Beutel",
        "fr_go_key": "Basis-Items", "fr_go_key_v": "Bleiben im Beutel. Nur die {rod} kommt auf den PC",
        "fr_go_money": "Geld", "fr_go_money_v": "Bleibt bei dir",
        "fr_starters": "In {elm} wählst du Endivie, Feurigel oder Karnimani, in {birch} Geckarbor, Flemmli oder Hydropi. "
                       "Alle sind auf Level 5.",
        "fr_onetype": "Spielst du mit nur einem Typ und ein Starter passt nicht dazu, liegt in dem Ball ein anderes Pokémon mit "
                      "dem richtigen Typ.",
        "fr_price": "In Kanto und Hoenn gelten auch die Preise der Originalspiele. In Johto kostet alles so viel wie bei „{a}“.",
        "fr_sell": "Beim Verkaufen bringt ein Item nie mehr, als es in einer anderen Region kostet.",
        "fr_gifts": "In Johto schenkt dir Prof. Linds Gehilfe zum Start einen Trank. Nach der Szene mit dem Polizisten "
                    "bekommst du von ihm fünf Pokébälle.",
        "fr_full": "Ist in den Boxen oder im Item-Lager kein Platz mehr, bleibt der Rest bei dir. In das Item-Lager passen "
                   "{n} verschiedene Items.",
        "fr_back": "Es ist nichts verloren. Dein altes Team holst du aus den Boxen, Items an deinem PC unter Item-Lager. "
                   "Du darfst beides benutzen, aber dann wird die neue Region sehr leicht.",
        "fr_newrod": "Eine neue {rod} gibt es nur in Hoenn.",
        "fr_sec_hms": "Welche VM geht ab welchem Orden?",
        "fr_hms_intro": "So viel brauchst du, um eine VM auf der Karte einzusetzen. Kanto ist in beiden Spielverläufen "
                        "gleich.",
        "fr_hm_col": "VM", "fr_col": "{region}: {mode}", "fr_n": "{n}. Orden ({leader})",
        "fr_fly_johto": "Nach der Szene mit dem Polizisten in Prof. Linds Labor",
        "fr_hms_teach": "Bei „{b}“ kannst du eine VM erst beibringen, wenn du sie in der Region auch einsetzen darfst. "
                        "Fliegen ist die Ausnahme: Nach dem Titel in Kanto kannst du es immer beibringen. Zum Einsetzen "
                        "musst du nichts beibringen.",
        "fr_hms_more": "Wie die VMs funktionieren und welche Pokémon passen, steht auf ihren Seiten.",
        "fr_sec_fly": "Wann darf ich fliegen?",
        "fr_fly_1": "Innerhalb einer Region brauchst du den Orden aus der Tabelle: {k} in Kanto, {j} in Johto, {h} in Hoenn.",
        "fr_fly_2": "In eine Region, deren Titel du schon hast, darfst du immer fliegen.",
        "fr_fly_3": "In Johto geht Fliegen erst, wenn die Szene mit dem Polizisten in Prof. Linds Labor vorbei ist.",
        "fr_fly_4": "Zurück in die neue Region kommst du auch ohne Orden, nach {newbark} und nach {littleroot}.",
        "fr_fly_more": "Alle Regeln stehen bei {hm}.",
        "fr_sec_travel": "Die Reise",
        "fr_travel_johto": "Nach Johto: Hol nach dem Titel in Kanto bei Prof. Eich den {gs} ab. Vor seinem Labor in {pallet} "
                           "wartet dann sein Tauboss. Sprich es an, es fliegt dich nach {newbark}. Es bleibt dort, bis du "
                           "den Titel in Johto hast.",
        "fr_travel_hoenn": "Nach Hoenn: Das geht wie im normalen Spiel. Nach dem Titel in Johto gibt dir Troy in "
                           "Prof. Eichs Labor das {ticket}, das Schiff fährt in {vermilion} und {olivine} ab.",
        "fr_travel_back": "Zurück: Aus Hoenn kommst du mit Fliegen nach Kanto und Johto.",
        "fr_league_h": "Der Weg zur Liga in Johto",
        "fr_league": "Das erste Mal musst du zu Fuß hin. Surfe von {newbark} nach Osten auf {r27}, geh durch die "
                     "{falls} und dann über {r26} nach Norden. Dafür brauchst du Surfer und Kaskade, also die Orden von "
                     "{surf} und {fall}. Aus Kanto lässt dich die Wache im Tor bei {r22} vorher nicht durch.",
        "fr_league_2": "Das {indigo} wird erst zum Flugziel, wenn du einmal im Pokémon-Center dort warst.",
        "fr_sec_limits": "Was nicht geht",
        "fr_no_random": "{name}: gesperrt. Pokémon, Items und Attacken sind die der Originalspiele.",
        "fr_no_cap": "{name}: gibt es nicht.",
        "fr_no_exp": "{name}: steht fest auf „{normal}“.",
        "fr_nuz_h": "Nuzlocke geht",
        "fr_nuz": "Kann nach einer Niederlage niemand im Team mehr kämpfen, rückt nur ein Pokémon aus der aktuellen "
                  "Region nach. Lebt dort keines mehr, bekommst du ein Rattfratz auf Level 1. Auf „{hard}“ löscht jede Niederlage den "
                  "Spielstand, wie im normalen Spiel.",
        "fr_badges_more": "Alle Zahlen für beide Spielverläufe stehen unter {link}.",
        "fr_badges_h": "Orden zählen nur in ihrer Region",
        "fr_badges": "Die Werteboni der Orden und der Gehorsam getauschter Pokémon richten sich nach den Orden der Region, "
                     "in der du bist. Ohne Orden gehorchen sie bis Level 10, mit 2 Orden bis 30, mit 4 bis 50, mit 6 bis "
                     "70 und mit 8 immer.",
    },
    "en": {
        "fr_lead": "A second journey for a new game: every region plays like its original, with a new starter and the "
                   "levels you remember.",
        "fr_sec_what": "What is it?",
        "fr_what": "When you start a new game, choose the {item} under {tab} in the challenge menu. “{a}” is the normal "
                   "game: your team grows with you through all three regions. In “{b}” you start small again in Johto and "
                   "Hoenn.",
        "fr_what_2": "Kanto then plays like FireRed, Johto like Heart & Soul and Hoenn like Emerald. The order stays the "
                     "same, and everything is in one save file.",
        "fr_what_3": "The choice is for the whole game. You cannot change it later.",
        "fr_wiki": "How to read this wiki",
        "fr_wiki_text": "Where trainers or shops differ, they have two tabs: “{a}” and “{b}”. The wiki remembers your "
                        "choice. For small differences the name of the journey is right next to them. If there is no "
                        "name, the information is the same for both.",
        "fr_sec_compare": "The differences",
        "fr_team": "Team", "fr_team_a": "One team for all regions", "fr_team_b": "A new starter in every region",
        "fr_trainers": "Trainers and Gym Leaders",
        "fr_trainers_a": "Their own teams, levels keep rising until Hoenn", "fr_trainers_b": "Teams and levels of the "
        "original games",
        "fr_wild": "Wild Pokémon", "fr_wild_a": "Same species, levels that fit the journey",
        "fr_wild_b": "Same species, levels of the original games",
        "fr_shops": "Shops", "fr_shops_a": "A large stock in every region",
        "fr_shops_b": "The stock of the original games. In Johto it grows with your Badges",
        "fr_items": "Items on the ground", "fr_items_a": "Adjusted in Hoenn", "fr_items_b": "In Hoenn as in Emerald",
        "fr_exp": "Your choice: {jade} or {normal}", "fr_exp_b": "Always {normal}",
        "fr_cap_a": "Your choice", "fr_cap_b": "Not available", "fr_random_b": "Locked",
        "fr_rematch": "Rematches", "fr_rematch_a": "Levels follow your progress", "fr_rematch_b": "Fixed levels",
        "fr_sec_shops": "Shops and Poké Balls",
        "fr_mart": "The shops sell what they sell in the original games. In Johto the stock grows with your Johto Badges.",
        "fr_mart_0": "At first {cherry} only sells {potion} and {antidote}.",
        "fr_mart_1": "After the scene with the policeman in Prof. Elm's lab his aide gives you five Poké Balls. From then on the "
                     "shops sell them too.",
        "fr_mart_2": "From Badge 1 there is {great}. From Badge 5 there are {ultra}, {hyper} and {revive}.",
        "fr_mart_3": "The Department Store of {goldenrod} has a bigger choice. All evolution stones are there too.",
        "fr_mart_4": "Your old Balls and Potions are in Item Storage on your PC.",
        "fr_sec_arrival": "Arriving in Johto and Hoenn",
        "fr_arrival": "In Johto it happens in Prof. Elm's lab, in Hoenn in Prof. Birch's lab. Before you choose your new "
                      "starter, the game clears things away:",
        "fr_what_col": "What", "fr_where_col": "What happens to it",
        "fr_go_team": "Your team", "fr_go_team_v": "Goes to the Boxes",
        "fr_go_items": "Items and Balls", "fr_go_items_v": "Go to Item Storage on the PC",
        "fr_go_tms": "TMs", "fr_go_tms_v": "Go to Item Storage as well",
        "fr_go_hms": "HMs", "fr_go_hms_v": "Stay in your Bag",
        "fr_go_key": "Key items", "fr_go_key_v": "Stay in your Bag. Only the {rod} goes to the PC",
        "fr_go_money": "Money", "fr_go_money_v": "Stays with you",
        "fr_starters": "In {elm} you choose Chikorita, Cyndaquil or Totodile, in {birch} Treecko, Torchic or Mudkip. All of "
                       "them are at level 5.",
        "fr_gifts": "In Johto Prof. Elm's aide gives you a Potion at the start. After the scene with the policeman he gives "
                    "you five Poké Balls.",
        "fr_full": "If the Boxes or Item Storage are full, the rest stays with you. Item Storage holds {n} different items.",
        "fr_back": "Nothing is lost. You can take your old team out of the Boxes, and your items out of Item Storage on your "
                   "PC. You may use both, but the new region gets very easy then.",
        "fr_newrod": "You only get a new {rod} in Hoenn.",
        "fr_sec_hms": "Which HM works from which Badge?",
        "fr_hms_intro": "This is what you need to use an HM on the map. Kanto is the same in both journeys.",
        "fr_hm_col": "HM", "fr_col": "{region}: {mode}", "fr_n": "Badge {n} ({leader})",
        "fr_fly_johto": "After the scene with the policeman in Prof. Elm's lab",
        "fr_hms_teach": "In “{b}” you can only teach an HM once you may also use it in the region. Fly is the exception: "
                        "after the Kanto title you can always teach it. To use an HM you do not have to teach it.",
        "fr_hms_more": "The pages of the HMs show how they work and which Pokémon fit.",
        "fr_sec_fly": "When may I fly?",
        "fr_fly_1": "Within a region you need the Badge from the table: {k} in Kanto, {j} in Johto, {h} in Hoenn.",
        "fr_fly_2": "You may always fly to a region whose title you have won.",
        "fr_fly_3": "In Johto you cannot fly until the scene with the policeman in Prof. Elm's lab is over.",
        "fr_fly_4": "You can get back into the new region without the Badge, to {newbark} and to {littleroot}.",
        "fr_fly_more": "All rules are listed under {hm}.",
        "fr_sec_travel": "The journey",
        "fr_travel_johto": "To Johto: after the Kanto title, pick up the {gs} from Prof. Oak. His Pidgeot then waits in front "
                           "of his lab in {pallet}. Talk to it and it flies you to {newbark}. It stays there until you win "
                           "the title in Johto.",
        "fr_travel_hoenn": "To Hoenn: this works as in the normal game. After the Johto title Steven gives you the {ticket} "
                           "in Prof. Oak's lab, and the ship leaves from {vermilion} and {olivine}.",
        "fr_travel_back": "Back: from Hoenn you get to Kanto and Johto by flying.",
        "fr_league_h": "The way to the League in Johto",
        "fr_league": "The first time you have to go there on foot. Surf east from {newbark} onto {r27}, go through {falls} "
                     "and then north along {r26}. For this you need Surf and Waterfall, so the Badges from {surf} and {fall}. "
                     "Until then the guard in the gate at {r22} does not let you through from Kanto.",
        "fr_league_2": "You can only fly to {indigo} once you have been in the Pokémon Center there.",
        "fr_sec_limits": "What is not available",
        "fr_no_random": "{name}: locked. Pokémon, items and moves are those of the original games.",
        "fr_no_cap": "{name}: not available.",
        "fr_no_exp": "{name}: fixed to “{normal}”.",
        "fr_nuz_h": "Nuzlocke works",
        "fr_nuz": "If nobody in your party can fight after a defeat, only a Pokémon from the current region steps in. If none of them is left alive, you get "
                  "a level 1 Rattata. On “{hard}” every defeat deletes the save file, as in the normal game.",
        "fr_badges_more": "All numbers for both journeys are under {link}.",
        "fr_onetype": "If you play with only one type and a starter does not fit, its ball holds another Pokémon of the right "
                      "type.",
        "fr_price": "In Kanto and Hoenn the prices are those of the original games too. In Johto everything costs as much as in “{a}”.",
        "fr_sell": "When you sell an item, you never get more for it than another region asks for it.",
        "fr_badges_h": "Badges only count in their region",
        "fr_badges": "The stat boosts from Badges and the obedience of traded Pokémon depend on the Badges of the region you "
                     "are in. Without a Badge they obey up to level 10, with 2 Badges up to 30, with 4 up to 50, with 6 up to "
                     "70 and with 8 always.",
    },
}


def _pins():
    inc, src = "data/scripts/fresh_regions.inc", "src/fresh_regions.c"
    F.require("src/challenge_menu.c", r"ITEM_MODE_JOURNEY\]\s*= LOCK_FULL")
    F.require("src/challenge_menu.c", r"IsRandomizerLockedByFresh")
    F.require(src, r"return itemId == ITEM_SUPER_ROD;")
    F.require(src, r"if \(badgeCount >= 6\)\s*return 70;\s*if \(badgeCount >= 4\)\s*return 50;\s*"
                   r"if \(badgeCount >= 2\)\s*return 30;\s*return 10;")
    F.require(src, r"&& VarGet\(VAR_JOHTO_HANDOVER\) >= 2\s*&& !FlagGet\(FLAG_IS_JOHTO_CHAMPION\);")
    F.require(src, r"&& !FlagGet\(FLAG_IS_JOHTO_CHAMPION\)\s*&& !FlagGet\(FLAG_VISITED_RECEPTION_GATE\);")
    F.require(inc, r"NewBarkTown_Lab_EventScript_FreshAideGiveBalls::[\s\S]{0,400}?ITEM_POKE_BALL, 5")
    F.require(inc, r"NewBarkTown_Lab_EventScript_TriggerAideGivePotion::[\s\S]{0,400}?ITEM_POTION")


def _compare(ctx):
    t = ctx.t
    exp = X.challenge(ctx, "TAB_DIFFICULTY", "ITEM_DIFFICULTY_EXP_SYSTEM")
    cap = X.challenge(ctx, "TAB_DIFFICULTY", "ITEM_DIFFICULTY_LEVEL_CAP")
    rnd = X.challenge(ctx, "TAB_RANDOMIZER", "ITEM_RANDOM_OFF_ON")
    jade, normal = exp.choices[0].name, exp.choices[1].name
    rows = [[t("fr_" + k), t("fr_%s_a" % k), t("fr_%s_b" % k)]
            for k in ("team", "trainers", "wild", "shops", "items", "rematch")]
    rows += [[exp.name, t("fr_exp", jade=jade, normal=normal), t("fr_exp_b", normal=normal)],
             [cap.name, t("fr_cap_a"), t("fr_cap_b")], [rnd.name, t("fr_cap_a"), t("fr_random_b")]]
    return H.table([("", "main"), FV.name(ctx, False), FV.name(ctx)], [[H.esc(c) for c in r] for r in rows])


def _arrival(ctx):
    t = ctx.t
    rod = U.item(ctx, "ITEM_SUPER_ROD")
    rows = [[H.esc(t("fr_go_" + k)), U.fmt(ctx, "fr_go_%s_v" % k, **({"rod": rod} if k == "key" else {}))]
            for k in ("team", "items", "tms", "hms", "key", "money")]
    return (H.prose(U.p(ctx, "fr_arrival")) + H.table([(t("fr_what_col"), "main"), t("fr_where_col")], rows)
            + H.prose(U.p(ctx, "fr_starters", elm=U.place(ctx, "NewBarkTown_Lab_hns"),
                          birch=U.place(ctx, "MAP_LITTLEROOT_TOWN_PROFESSOR_BIRCHS_LAB"))
                      + U.p(ctx, "fr_onetype") + U.p(ctx, "fr_gifts") + U.p(ctx, "fr_back")
                      + U.p(ctx, "fr_full", n=F.C("PC_ITEMS_COUNT", "src/player_pc.c")) + U.p(ctx, "fr_newrod", rod=rod)))


def _hm_table(ctx):
    """The HMs and the badge that allows them, both journeys side by side."""
    t = ctx.t
    a, b = FV.name(ctx, False), FV.name(ctx)
    kanto, johto, hoenn = (U.region_name(ctx, r) for r in FM.REGIONS)

    def cell(move, region, fresh=False):
        n = FM.badge(move, region, fresh)
        if n is None:
            return None
        if move == "MOVE_FLY" and region == "Johto" and not fresh:
            return H.esc(t("fr_fly_johto"))
        if not n:
            return H.esc(t("hm_now"))
        return H.esc(t("fr_n", n=n, leader=P.badges(region, ctx.lang)[n - 1].leader.name))
    rows = []
    for h in FM.hms():
        mv = HM.MOVES.by_const(h.move, ctx.lang)
        rows.append([HM.use_link(ctx, h.item, "%s %s" % (U.item_obj(ctx, h.item).name, mv.name)), cell(h.move, "Kanto"),
                     cell(h.move, "Johto"), cell(h.move, "Johto", True), cell(h.move, "Hoenn"),
                     cell(h.move, "Hoenn", True)])
    return H.table([(t("fr_hm_col"), "main"), kanto, t("fr_col", region=johto, mode=a), t("fr_col", region=johto, mode=b),
                    t("fr_col", region=hoenn, mode=a), t("fr_col", region=hoenn, mode=b)], rows)


def _leader(ctx, region, n):
    return H.esc(P.badges(region, ctx.lang)[n - 1].leader.name)


def _fly(ctx):
    names = {k: _leader(ctx, r, FM.badge("MOVE_FLY", r, True)) for k, r in zip("kjh", FM.REGIONS)}
    return H.prose(H.ul([
        U.fmt(ctx, "fr_fly_1", **names), U.fmt(ctx, "fr_fly_2"), U.fmt(ctx, "fr_fly_3"),
        U.fmt(ctx, "fr_fly_4", newbark=U.mapsec(ctx, "MAPSEC_NEW_BARK_TOWN"),
              littleroot=U.mapsec(ctx, "MAPSEC_LITTLEROOT_TOWN"))])
        + U.p(ctx, "fr_fly_more", hm=HM.use_link(ctx, "ITEM_HM02", U.item_obj(ctx, "ITEM_HM02").name + " "
                                                 + HM.MOVES.by_const("MOVE_FLY", ctx.lang).name)))


def _travel(ctx):
    newbark = U.mapsec(ctx, "MAPSEC_NEW_BARK_TOWN")
    body = H.prose(H.ul([
        U.fmt(ctx, "fr_travel_johto", gs=U.item(ctx, "ITEM_GS_BALL"), pallet=U.mapsec(ctx, "MAPSEC_PALLET_TOWN"),
              newbark=newbark),
        U.fmt(ctx, "fr_travel_hoenn", ticket=U.item(ctx, "ITEM_HOENN_TICKET"),
              vermilion=U.place(ctx, "VermilionCity_PortInside_Frlg"), olivine=U.place(ctx, "OlivineCity_PortInside_hns")),
        U.fmt(ctx, "fr_travel_back")]))
    league = H.prose(
        U.p(ctx, "fr_league", newbark=newbark, r27=U.mapsec(ctx, "MAPSEC_ROUTE_27"),
            r26=U.mapsec(ctx, "MAPSEC_ROUTE_26"), r22=U.place(ctx, "MAP_ROUTE22"),
            falls=U.mapsec(ctx, "MAPSEC_TOHJO_FALLS"),
            surf=_leader(ctx, "Johto", FM.badge("MOVE_SURF", "Johto", True)),
            fall=_leader(ctx, "Johto", FM.badge("MOVE_WATERFALL", "Johto", True)))
        + U.p(ctx, "fr_league_2", indigo=U.mapsec(ctx, "MAPSEC_INDIGO_PLATEAU")))
    return body + H.sub(ctx.t("fr_league_h"), league, id="league")


def _limits(ctx):
    t = ctx.t
    exp = X.challenge(ctx, "TAB_DIFFICULTY", "ITEM_DIFFICULTY_EXP_SYSTEM")
    nuz = X.challenge(ctx, "TAB_NUZLOCKE", "ITEM_NUZLOCKE_NUZLOCKE")

    def name(tab, item):
        return U.b(H.esc(X.challenge(ctx, tab, item).name))
    return (H.prose(H.ul([
        U.fmt(ctx, "fr_no_random", name=name("TAB_RANDOMIZER", "ITEM_RANDOM_OFF_ON")),
        U.fmt(ctx, "fr_no_cap", name=name("TAB_DIFFICULTY", "ITEM_DIFFICULTY_LEVEL_CAP")),
        U.fmt(ctx, "fr_no_exp", name=U.b(H.esc(exp.name)), normal=H.esc(exp.choices[1].name))]))
        + H.sub(t("fr_nuz_h"), H.prose(U.p(ctx, "fr_nuz", hard=H.esc(nuz.choices[3].name))), id="nuzlocke")
        + H.sub(t("fr_badges_h"), H.prose(U.p(ctx, "fr_badges") + U.p(
            ctx, "fr_badges_more", link=U.anchor_link(ctx, "guides/good-to-know", "badges", t("kn_sec_badges")))), id="badges"))


def render(ctx):
    t = ctx.t
    ctx.begin(PATH)
    _pins()
    a, b = H.esc(FV.name(ctx, False)), H.esc(FV.name(ctx))
    tab, item = FR.menu_names(ctx.lang)
    what = (H.prose(U.p(ctx, "fr_what", tab=U.quote(ctx, tab), item=H.esc(item), a=a, b=b) + U.p(ctx, "fr_what_2")
                    + U.p(ctx, "fr_what_3"))
            + H.callout(ctx, "tip", U.p(ctx, "fr_wiki_text", a=a, b=b), title=t("fr_wiki")))
    for n, items in ((0, "POKE_BALL"), (1, "GREAT_BALL"), (5, "ULTRA_BALL|HYPER_POTION|REVIVE")):
        for i in items.split("|"):
            F.require(MARTS, r"sFreshJohtoMart%d\[\] =\n\{[^}]*\bITEM_%s\b" % (n, i))
            if n and re.search(r"sFreshJohtoMart%d\[\] =\n\{[^}]*\bITEM_%s\b" % (n - 1, i), F.raw(MARTS)):
                raise F.TU.DataError("%s: %s is sold earlier, review guides/region-reset" % (MARTS, i))
    F.require(MARTS, r"sFreshMart_CherrygroveEarly\[\] =\n\{\n\s*ITEM_POTION, ITEM_ANTIDOTE,\n\s*ITEM_NONE")
    F.require("src/fresh_shops.c", r"johtoBadgeCount == 0 && VarGet\(VAR_NEWBARKTOWN_LABSTATE\) < LABSTATE_ERRAND_DONE\)")
    shops = U.p(ctx, "fr_mart") + H.ul([
        U.fmt(ctx, "fr_mart_0", cherry=U.mapsec(ctx, "MAPSEC_CHERRYGROVE_CITY"), potion=U.item(ctx, "ITEM_POTION"),
              antidote=U.item(ctx, "ITEM_ANTIDOTE")),
        U.fmt(ctx, "fr_mart_1"),
        U.fmt(ctx, "fr_mart_2", great=U.item(ctx, "ITEM_GREAT_BALL"), ultra=U.item(ctx, "ITEM_ULTRA_BALL"),
              hyper=U.item(ctx, "ITEM_HYPER_POTION"), revive=U.item(ctx, "ITEM_REVIVE")),
        U.fmt(ctx, "fr_mart_3", goldenrod=U.mapsec(ctx, "MAPSEC_GOLDENROD_CITY"))]) + U.p(ctx, "fr_mart_4") + U.p(ctx, "fr_price", a=a) + U.p(ctx, "fr_sell")
    body = [
        FV.preview_note(ctx),
        H.section(t("fr_sec_what"), what, id="what"),
        H.section(t("fr_sec_compare"), _compare(ctx), id="compare"),
        H.section(t("fr_sec_arrival"), _arrival(ctx), id="arrival"),
        H.section(t("fr_sec_shops"), H.prose(shops), id="shops"),
        H.section(t("fr_sec_hms"), _hm_table(ctx) + H.prose(U.p(ctx, "fr_hms_teach", b=b) + U.p(ctx, "fr_hms_more")),
                  id="hms", intro=H.esc(t("fr_hms_intro"))),
        H.section(t("fr_sec_fly"), _fly(ctx), id="fly"),
        H.section(t("fr_sec_travel"), _travel(ctx), id="travel"),
        H.section(t("fr_sec_limits"), _limits(ctx), id="limits"),
    ]
    ctx.end("".join(body), lead=H.esc(t("fr_lead")), description=t("fr_lead"))
