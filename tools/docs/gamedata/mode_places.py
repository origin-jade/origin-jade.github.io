"""Every place in the game's code that looks at the journey (tx_Mode_FreshRegions), and where the
site tells the player about it. common/modecheck.py compares this list with the code at every
build: a new place in the code, a place that is gone and a missing page or anchor are reported.

PLACES = [Place(code, text, pages, state)]
    code    [(file, function or script label)]
    text    what is different for the player (German, for the overview of the project)
    pages   ["page#anchor"] where the site says it; empty when the player does not see it
    state   "shown" | "hidden" (nothing the player sees) | "left out" (known, not on the site on purpose)
"""
import functools
import os
import re

from . import repo_path

DIRS = ("src", "data/maps", "data/scripts")
TOKEN = re.compile(r"IsFreshRegionsMode|tx_Mode_FreshRegions|\b(?:Is|Get|Has|CanTeach)Fresh\w+")


class Place:
    def __init__(self, code, text, pages=(), state="shown"):
        self.code, self.text, self.pages, self.state = tuple(code), text, tuple(pages), state


def _f(path, *names):
    return [(path, n) for n in names]


FR, LV, SH, INC = "src/fresh_regions.c", "src/level_scaling.c", "src/fresh_shops.c", "data/scripts/fresh_regions.inc"
OAK, ELM = "data/maps/PalletTown_ProfessorOaksLab_Frlg/scripts.inc", "data/maps/NewBarkTown_Lab_hns/scripts.inc"

PLACES = [
    Place(_f("src/wild_encounter.c", "ChooseWildMonLevel", "GetFreshKantoWildLevels", "GetWildMonSlotLevels")
          + _f(LV, "ScaleWildMonLevel", "ScaleWaterWildMonLevel"),
          "Wilde Pokémon haben die Level der Originalspiele. Arten, Orte, Chancen und Methoden sind gleich.",
          ["guides/region-reset#compare"], "left out"),
    Place(_f(LV, "ScaleStaticMonLevel", "GetFreshStaticLevel") + _f("src/script_pokemon_util.c", "ScrCmd_createmon"),
          "Feste Begegnungen, legendäre Pokémon, Geschenke und Preise der Spielhallen haben eigene Level. Lugia und Ho-Oh "
          "haben ein zweites nach dem Titel in Johto.",
          ["guides/legendaries#kanto", "guides/legendaries#moltres", "guides/legendaries#lugia", "guides/legendaries#fixed",
           "guides/gifts#kanto", "guides/gifts#prizes", "guides/keyitems#fossil", "world/tin-tower#special"]),
    Place(_f(LV, "GetFreshRoamerLevel") + _f("src/legendaries_oj.c", "GetLegendaryRoamerLevel", "ReviveDefeatedLegendaries"),
          "Umherstreifende Pokémon haben eigene Level.",
          ["guides/legendaries#raikou", "guides/legendaries#latias", "world/route-124#special"]),
    Place(_f(LV, "ScaleTrainerMonLevel", "GetFreshTrainerLevel", "ScaleTrainerMonSpecies") + _f(FR, "GetFreshTrainer")
          + _f("src/battle_main.c", "CreateNPCTrainerParty"),
          "Trainer haben die Teams, Level und Items der Originalspiele. Rückkämpfe haben feste Level, die Arenaleiter in Kanto "
          "richten sich nicht nach der Reihenfolge.",
          ["world/pewter-city#trainers", "world/mossdeep-city#trainers", "guides/region-reset#compare"]),
    Place(_f(LV, "ScalePartnerMonLevel"), "Partner in Doppelkämpfen haben die Level der Originalspiele.",
          ["world/mossdeep-city#trainers"]),
    Place(_f("src/yellow_start.c", "YellowStart_GetRivalParty") + _f("src/blue_kanto_team_oj.c", "BlueKanto_GetTrainer"),
          "Beim Start wie in Gelb haben die Teams des Rivalen andere Level und Items.",
          ["world/route-22#trainers", "world/indigo-plateau#trainers", "world/viridian-city#trainers"]),
    Place(_f(FR, "ScrSpecial_GetHoennRivalTeam"),
          "Der Rivale in Hoenn hat den Starter, der gegen deinen im Vorteil ist. Bei Durchgehend hat er immer dasselbe Team.",
          ["world/littleroot-town#story-arrival", "world/route-103#trainers"]),
    Place(_f(LV, "GetExpSystem") + _f("src/caps.c", "GetCurrentLevelCap") + _f("src/challenge_menu.c", "Task_ConfirmSaveYes"),
          "Das EP-System steht auf Normal, es gibt keine Levelcap und keinen Zufallsmodus.",
          ["guides/region-reset#limits", "guides/good-to-know#exp", "game/start#faq-randomizer"]),
    Place(_f("src/challenge_menu.c", "DrawDescription", "GetFreshDescription"),
          "Das Menü beschreibt Zufallsmodus und Nuzlocke anders.",
          ["guides/region-reset#limits", "guides/region-reset#nuzlocke"]),
    Place(_f("src/nuzlocke.c", "NuzlockeRefillPartyAfterWhiteOut") + _f("src/pokemon_storage_system.c", "GetFirstAliveBoxPokemon")
          + _f(FR, "ScrSpecial_FreshNuzlockeRuleApplies", "GetFreshJourneyRegion", "IsFreshJourneyMon"),
          "Nach einer Niederlage rückt nur ein Pokémon aus der aktuellen Region nach.",
          ["guides/region-reset#nuzlocke", "game/start#faq-nuzlocke"]),
    Place(_f("src/battle_script_commands.c", "ComputeCaptureOdds"),
          "Ab welchem Level wilde Pokémon ohne Orden schwerer zu fangen sind.", ["guides/good-to-know#catch-level"]),
    Place(_f("src/battle_util.c", "BufferObedienceLevel", "GetAttackerObedienceForAction")
          + _f(FR, "GetFreshObedienceLevel", "GetFreshCurrentObedienceLevel"),
          "Bis zu welchem Level getauschte Pokémon gehorchen.",
          ["guides/good-to-know#obedience", "guides/region-reset#badges"]),
    Place(_f("src/battle_util.c", "ShouldGetStatBadgeBoost") + _f(FR, "HasFreshStatBadge"),
          "Welche Orden im Kampf Werteboni geben.", ["guides/good-to-know#badge-boosts", "guides/region-reset#badges"]),
    Place(_f("src/dexnav.c", "DexNavUsesClassicChainLevels"),
          "Die Fangkette im DexNav gibt von Anfang an die Level von Smaragd.", ["guides/good-to-know#chain"]),
    Place(_f("src/field_control_avatar.c", "GetInteractedBackgroundEventScript") + _f("src/item_ball.c", "GetItemBallIdFromTemplate")
          + _f("src/item_use.c", "IsHiddenItemPlaceEmpty") + _f(FR, "GetFreshFoundItem"),
          "Itembälle und versteckte Items in Hoenn sind die von Smaragd.",
          ["world/route-124#items", "world/sky-pillar#items", "guides/region-reset#compare"]),
    Place(_f("src/field_move.c", "IsFieldMoveUnlocked_Flash", "IsFieldMoveUnlocked_Fly") + _f("src/region_map.c", "IsFlyMapsecOpen")
          + _f(FR, "IsFreshFlashUnlocked", "IsFreshFlyUnlocked", "IsFreshFlyTargetOpen", "HasFreshFlyBadge"),
          "Blitz und Fliegen brauchen in Johto und Hoenn einen Orden, Flugziele sind bis dahin gesperrt.",
          ["guides/region-reset#hms", "guides/region-reset#fly", "data/items/hm02#use", "data/items/hm05#use",
           "guides/good-to-know#travel"]),
    Place(_f("src/item_use.c", "Task_ShowTMHMContainedMessage") + _f(FR, "CanTeachFreshHm"),
          "Eine VM lässt sich erst beibringen, wenn sie in der Region eingesetzt werden darf.",
          ["guides/region-reset#hms", "data/items/hm03#use"]),
    Place(_f("src/johto_permits.c", "JohtoPermitsApply", "JohtoSurfPermitApplies"),
          "Zwischen Neuborkia und Route 26 gelten die Erlaubnisse von Johto.",
          ["guides/region-reset#league", "data/items/hm03#use"]),
    Place(_f("src/shop.c", "SetShopItemsForSale") + _f(SH, "GetFreshMartItems"),
          "Die Läden haben das Angebot der Originalspiele, in Johto wächst es mit den Orden.",
          ["world/cherrygrove-city#shops", "world/lilycove-city#shops", "guides/region-reset#shops", "data/items/poke-ball#places"]),
    Place(_f("src/item.c", "GetItemPrice", "GetItemSellPrice") + _f(SH, "GetFreshItemPrice", "GetFreshItemSellValue"),
          "In Kanto und Hoenn gelten die Preise der Originalspiele. Beim Verkaufen zählt der niedrigere Preis.",
          ["data/items/index#main", "data/items/thunder-stone#places", "guides/region-reset#shops", "guides/good-to-know#stones"]),
    Place(_f(FR, "FreshRegionTransfer", "IsFreshTransferItem") + _f(INC, "NewBarkTown_Lab_EventScript_FreshRegionStart"),
          "Team, Items und Superangel kommen bei der Ankunft auf den PC.",
          ["guides/region-reset#arrival", "guides/keyitems#tools", "world/new-bark-town#story-arrival"]),
    Place(_f(FR, "ScrSpecial_FreshPidgeotWaits") + _f(
              OAK, "PalletTown_ProfessorOaksLab_EventScript_GiveGsBall", "PalletTown_ProfessorOaksLab_EventScript_GsBallMission",
              "PalletTown_ProfessorOaksLab_EventScript_GsBallReminder"),
          "Nach Johto bringt dich Prof. Eichs Tauboss statt des Wegs über Route 22.",
          ["guides/region-reset#travel", "game/start#faq-johto", "world/index#order"]),
    Place(_f(FR, "ScrSpecial_FreshLeagueWalkPending"),
          "Die Wache im Tor bei Route 22 lässt dich erst durch, wenn du zu Fuß bei der Liga warst.",
          ["guides/region-reset#league"]),
    Place(_f(ELM, "NewBarkTown_Lab_EventScript_ElmChoosePokemon", "NewBarkTown_Lab_EventScript_PoliceYes",
             "NewBarkTown_Lab_EventScript_TriggerAideGiveBalls") + _f(INC, "NewBarkTown_Lab_EventScript_FreshErrand"),
          "Prof. Linds Gehilfe schenkt einen Trank und fünf Pokébälle, Prof. Lind erklärt das Fliegen anders.",
          ["guides/region-reset#arrival", "world/new-bark-town#items"]),
    Place(_f(INC, "VioletCity_Gym_EventScript_FreshFlash", "DewfordTown_Gym_EventScript_FreshFlash",
             "FortreeCity_Gym_EventScript_FreshFly"),
          "Falk, Kamillo und Wibke sagen dir, dass du jetzt Blitz oder Fliegen einsetzen darfst.",
          ["guides/region-reset#hms"]),
    Place(_f("data/maps/GraniteCave_1F/scripts.inc", "GraniteCave_1F_EventScript_Hiker"),
          "Der Wanderer in der Granithöhle gibt dir VM05, wenn sie dir fehlt.", ["data/items/hm05#places", "world/granite-cave#items"]),
    Place(_f(INC, "Route119_EventScript_FreshGiveFlyHM"),
          "Der Rivale auf Route 119 gibt dir VM02, wenn sie dir fehlt.", ["data/items/hm02#places", "world/route-119#items"]),
    Place(_f("data/maps/Route124_DivingTreasureHuntersHouse/scripts.inc",
             "Route124_DivingTreasureHuntersHouse_EventScript_ShardTradeBoard")
          + _f(INC, "Route124_DivingTreasureHuntersHouse_EventScript_FreshStone"),
          "Der Schatzsucher auf Route 124 gibt für drei der Splitter andere Items.",
          ["world/route-124#items", "guides/good-to-know#stones", "data/items/sun-stone#places"]),
    Place(_f(INC, "BirchsLab_EventScript_HoennFreshStart", "Common_EventScript_FreshRegionShowHoennStarters")
          + _f("data/scripts/hoenn_arrival.inc", "LittlerootTown_ProfessorBirchsLab_EventScript_HoennWelcome"),
          "Bei der Ankunft in Hoenn wählst du einen Starter. Durchgehend gibt es ihn erst nach dem Titel.",
          ["guides/gifts#starter", "world/littleroot-town#special", "world/littleroot-town#story-arrival"]),
    Place(_f("src/scrcmd.c", "GetStarterPreviewBall", "ScrCmd_showmonpic"),
          "Mit der Ein-Typ-Herausforderung liegen auch bei Prof. Lind und Prof. Birk passende Starter.",
          ["guides/region-reset#arrival"]),
    Place(_f("src/new_game.c", "SetDefaultChallengeSettings") + _f("src/debug.c", "SetFreshRegionsJourney")
          + _f(LV, "IsFreshRegionsMode") + _f(FR, "ScrSpecial_IsFreshRegionsMode", "GetFreshRegion", "GetFreshCurrentRegion",
                                               "HasFreshBadge", "IsFreshRegionDone"),
          "Voreinstellung, Testmenü und Hilfsfunktionen.", (), "hidden"),
]


@functools.lru_cache(maxsize=None)
def in_code():
    """{(file, function or label): first line} of the places that look at the journey."""
    out = {}
    for d in DIRS:
        for root, _dirs, files in os.walk(repo_path(*d.split("/"))):
            for f in files:
                if not f.endswith((".c", ".inc")) or (d == "data/maps" and f != "scripts.inc"):
                    continue
                path = os.path.join(root, f)
                with open(path, encoding="utf-8", errors="replace") as fh:
                    text = fh.read()
                if not TOKEN.search(text):
                    continue
                rel, here = os.path.relpath(path, repo_path()).replace(os.sep, "/"), "?"
                for n, line in enumerate(text.split("\n"), 1):
                    m = re.match(r"(\w+)::?" if f.endswith(".inc") else
                                 r"(?!typedef|else|return)[A-Za-z_][^=;]*?(\w+)\s*\([^;]*$", line)
                    if m:
                        here = m.group(1)
                    if TOKEN.search(line) and not line.lstrip().startswith(("//", "@", "*")):
                        out.setdefault((rel, here), n)
    return out


def problems():
    """New and vanished places."""
    listed = [c for p in PLACES for c in p.code]
    code = in_code()
    out = ["gamedata/mode_places.py: %s %s listed twice" % c for c in sorted({c for c in listed if listed.count(c) > 1})]
    out += ["the journey changes something new in %s (%s, line %d): put it on the site and into gamedata/mode_places.py"
            % (c[0], c[1], code[c]) for c in sorted(set(code) - set(listed))]
    out += ["gamedata/mode_places.py: %s %s no longer looks at the journey" % c for c in sorted(set(listed) - set(code))]
    return out
