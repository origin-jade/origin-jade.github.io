"""Story hints of the location pages: what a player who is stuck at a place has to do there.

HINTS[location key] = list of Hint, shown as the section "story" of the page, each with its own
anchor story-<key>. The search words are in common/searchwords.py. The code a hint relies on is
pinned with hand_facts.require: (file, script label or constant).

Markup in the texts: [p ROUTE_25] place, [i TEA] item, [s SNORLAX] Pokémon, [v CUT|Zerschneider]
section "use" of the page of an HM, [g guides/puzzles#ilex|Text] a page with an anchor. All of them
take "|text" to replace the name of the game.
"""
import re
from collections import namedtuple

from common import html as H
from gamedata import hand_facts as F
from pages import _fresh_view as FV
from pages import _game_util as U

SECTION = "story"

# title, text: (de, en); modes: None or ((de, en) continuous, (de, en) fresh regions); after: text below them
Hint = namedtuple("Hint", "key title text pins modes after", defaults=(None, None))

STRINGS = {"de": {"hint_sec": "So geht es weiter"}, "en": {"hint_sec": "How to get on"}}


def _m(name):
    return "data/maps/%s/scripts.inc" % name


FRESH = "data/scripts/fresh_regions.inc"
ARRIVAL = "data/scripts/hoenn_arrival.inc"
LEAGUE = "data/scripts/pokemon_league.inc"

HINTS = {
    # ---------------------------------------------------------------- Kanto
    "MAPSEC_PALLET_TOWN": [Hint(
        "mom", ("Mama spart für dich", "Mom saves money for you"),
        ("Mama kauft dir vom Ersparten Geschenke. Nach dem ersten Kampf gegen deinen Rivalen im Labor kannst du das Sparen "
         "zu Hause bei ihr einschalten. Dann legt sie bei jedem Preisgeld ein Viertel zusätzlich auf ihr Konto. Du "
         "verlierst nichts.\nZu den Geschenken gehören ein [i MOON_STONE] bei 15.000, [i LEFTOVERS] bei 30.000 und "
         "ein [i MASTER_BALL] bei 100.000.",
         "Mom buys you gifts with the savings. After the first battle with your rival in the lab you can ask her at home to "
         "start saving. She then puts an extra quarter of every prize money into her account. You lose nothing.\nThe gifts "
         "include a [i MOON_STONE] at 15,000, [i LEFTOVERS] at 30,000 and a [i MASTER_BALL] at 100,000."),
        [("src/battle_script_commands.c", r"u32 depositAmount = money / 4;"),
         ("src/mom_savings.c", r"\{ITEM_MOON_STONE,\s+15000,"), ("src/mom_savings.c", r"\{ITEM_LEFTOVERS,\s+30000,"),
         ("src/mom_savings.c", r"\{ITEM_MASTER_BALL,\s+100000,"),
         (_m("PalletTown_PlayersHouse_1F_Frlg"), "PalletTown_PlayersHouse_1F_EventScript_ToggleSaving")])],
    "MAPSEC_VIRIDIAN_CITY": [
        Hint("old-man", ("Der alte Mann auf der Straße", "The old man on the road"),
             ("Geh in den Markt, dort bekommst du [i OAKS_PARCEL]. Bring es zu Prof. Eich nach [p PALLET_TOWN]. Er gibt dir "
              "dafür den Pokédex. Danach ist der Weg nach Norden frei.",
              "Enter the Mart, where you are handed [i OAKS_PARCEL]. Take it to Prof. Oak in [p PALLET_TOWN]. He gives you "
              "the Pokédex. After that the way north is open."),
             [(_m("ViridianCity_Mart_Frlg"), "ITEM_OAKS_PARCEL"),
              (_m("ViridianCity_Frlg"), "ViridianCity_EventScript_SetOldManBlockingRoad")]),
        Hint("radio", ("Das Radio für das PokéCom", "The radio for the Pokégear"),
             ("Du bekommst es vom alten Mann, der dir das Fangen zeigen will. Du darfst die Vorführung auch ablehnen.",
              "You get it from the old man who wants to show you how to catch Pokémon. You may also decline the "
              "demonstration."),
             [(_m("ViridianCity_Frlg"), "ViridianCity_EventScript_GiveRadio"),
              (_m("ViridianCity_Frlg"), "ViridianCity_EventScript_TutorialDeclined")])],
    "MAPSEC_CERULEAN_CITY": [Hint(
        "exits", ("Die Ausgänge sind versperrt", "The exits are blocked"),
        ("Geh über die Nugget-Brücke ([p ROUTE_24]) und [p ROUTE_25] zu Bills Haus. Hilf Bill, dann gibt er dir "
         "das [i SS_TICKET]. Danach lässt dich der Polizist durch das ausgeraubte Haus und der Weg nach Süden ist frei.",
         "Cross Nugget Bridge ([p ROUTE_24]) and [p ROUTE_25] to Bill's house. Help Bill and he gives you the [i SS_TICKET]. "
         "After that the policeman lets you through the burgled house and the way south is open."),
        [(_m("CeruleanCity_Frlg"), "CeruleanCity_EventScript_BlockExits"),
         (_m("Route25_SeaCottage_Frlg"), "Route25_SeaCottage_EventScript_Bill")])],
    "MAPSEC_S_S_ANNE": [Hint(
        "cut", ("Zerschneider holen, bevor das Schiff ablegt", "Get Cut before the ship leaves"),
        ("Der Kapitän gibt dir [v CUT|Zerschneider]. An Bord kommst du mit dem [i SS_TICKET] von Bill. Schau dich vorher auf dem "
         "Schiff um. Sobald du die VM hast und den Hafen verlässt, legt es für immer ab.",
         "The captain gives you [v CUT|Cut]. You get on board with the [i SS_TICKET] from Bill. Explore the ship first. Once you "
         "have the HM and leave the harbour, it sails away for good."),
        [(_m("SSAnne_CaptainsOffice_Frlg"), "SSAnne_CaptainsOffice_EventScript_Captain"),
         (_m("VermilionCity_PortInside_Frlg"), "VermilionPortFrlg_EventScript_SSAnneDeparts")])],
    "MAPSEC_ROCK_TUNNEL": [Hint(
        "dark", ("Im Tunnel ist es dunkel", "The tunnel is dark"),
        ("Du kannst den Tunnel auch im Dunkeln durchqueren. Heller wird es mit [v FLASH|Blitz]. Die VM gibt dir der Gehilfe "
         "von Prof. Eich im Haus am Ostrand von [p ROUTE_2], wenn du 10 Arten hast.",
         "You can also cross the tunnel in the dark. [v FLASH|Flash] makes it brighter. Prof. Oak's aide in the house on the "
         "east side of [p ROUTE_2] gives you the HM once you have 10 species."),
        [(_m("Route2_EastBuilding_Frlg"), "Route2_EastBuilding_EventScript_Aide"),
         (_m("Route2_EastBuilding_Frlg"), "REQUIRED_SEEN_MONS")])],
    "MAPSEC_POKEMON_TOWER": [Hint(
        "ghost", ("Der Geist auf der Treppe", "The ghost on the stairs"),
        ("Dir fehlt das [i SILPH_SCOPE]. Es liegt im [p ROCKET_HIDEOUT] unter der Spielhalle von [p CELADON_CITY]. Besiege den "
         "Rüpel vor dem Poster in der Spielhalle und drück den Schalter dahinter.\nIm Versteck hat ein Rüpel auf Ebene U4 "
         "den [i LIFT_KEY]. Damit fährst du mit dem Aufzug zu Giovanni. Nach dem Kampf lässt er das Silph Scope liegen.",
         "You are missing the [i SILPH_SCOPE]. It is in the [p ROCKET_HIDEOUT] below the Game Corner of [p CELADON_CITY]. Beat "
         "the grunt in front of the poster in the Game Corner and press the switch behind it.\nIn the hideout a grunt on "
         "B4F has the [i LIFT_KEY]. With it the elevator takes you to Giovanni. He leaves the Silph Scope behind after "
         "the battle."),
        [(_m("CeladonCity_GameCorner_Frlg"), "CeladonCity_GameCorner_EventScript_Poster"),
         (_m("RocketHideout_B4F_Frlg"), "RocketHideout_B4F_EventScript_LiftKey"),
         (_m("RocketHideout_B4F_Frlg"), "RocketHideout_B4F_EventScript_SilphScope"),
         (_m("PokemonTower_6F_Frlg"), "PokemonTower_6F_EventScript_MarowakGhost")])],
    "MAPSEC_SAFFRON_CITY": [
        Hint("guards", ("Die Wächter vor der Stadt", "The guards around the city"),
             ("Du brauchst den [i TEA], denn die Wächter haben Durst. Er kommt von der alten Dame im Erdgeschoss des Wohnhauses "
              "hinter dem Pokémon-Center von [p CELADON_CITY]. Geh danach in eines der vier Torhäuser. Der Wächter trinkt "
              "den Tee und ab dann sind alle vier Tore offen.",
              "You need the [i TEA] because the guards are thirsty. The old lady on the ground floor of the mansion behind the "
              "Pokémon Center of [p CELADON_CITY] gives it to you. Then walk into one of the four gate houses. The guard "
              "drinks it and from then on all four gates are open."),
             [(_m("CeladonCity_Condominiums_1F_Frlg"), "CeladonCity_Condominiums_1F_EventScript_TeaWoman"),
              (_m("Route5_SouthEntrance_Frlg"), "Route5_SouthEntrance_EventScript_GuardDrinkTea")]),
        Hint("gym", ("Die Arena ist zu", "The Gym is closed"),
             ("Team Rocket hält die Stadt besetzt. Besiege Giovanni in der [g world/silph-co#story-silph|Silph Co.], danach "
              "ist die Arena frei.",
              "Team Rocket occupies the city. Beat Giovanni in [g world/silph-co#story-silph|Silph Co.] and the Gym is "
              "open."),
             [(_m("SilphCo_11F_Frlg"), "FLAG_HIDE_SAFFRON_ROCKETS")])],
    "MAPSEC_SILPH_CO": [Hint(
        "silph", ("Was hier zu tun ist", "What to do here"),
        ("Besiege Giovanni ganz oben auf 11F. Auf 5F liegt der [i CARD_KEY] für die verschlossenen Türen. Auf 7F "
         "schenkt dir ein Angestellter [s LAPRAS]. Der Präsident gibt dir nach dem Sieg einen [i MASTER_BALL].\nDanach ist "
         "auch die Arena von [p SAFFRON_CITY] frei.",
         "Beat Giovanni at the top on 11F. The [i CARD_KEY] for the locked doors lies on 5F. On 7F an employee gives you "
         "[s LAPRAS]. The president hands you a [i MASTER_BALL] after your win.\nAfter that the Gym of [p SAFFRON_CITY] is "
         "open too."),
        [("data/scripts/item_ball_scripts_frlg.inc", "SilphCo_5F_EventScript_ItemCardKey"),
         (_m("SilphCo_7F_Frlg"), "SilphCo_7F_EventScript_LaprasGuy"),
         (_m("SilphCo_11F_Frlg"), "SilphCo_11F_EventScript_President")])],
    "MAPSEC_ROUTE_16": [Hint(
        "fly", ("Fliegen holen", "Get Fly"),
        ("[v FLY|Fliegen] schenkt dir das Mädchen im Haus nördlich vom Tor zum Radweg. Davor steht ein Baum, du brauchst also "
         "[v CUT|Zerschneider].",
         "The girl in the house north of the Cycling Road gate gives you [v FLY|Fly]. A tree stands in the way, so you need "
         "[v CUT|Cut]."),
        [(_m("Route16_House_Frlg"), "Route16_House_EventScript_Woman")])],
    "MAPSEC_FUCHSIA_CITY": [Hint(
        "surf", ("Surfer und Stärke holen", "Get Surf and Strength"),
        ("Beides führt durch die [p KANTO_SAFARI_ZONE]. [v SURF|Surfer] bekommst du im Geheimhaus ganz hinten in der "
         "Safari-Zone. Unterwegs liegen im Westbereich die [i GOLD_TEETH]. Bring sie dem Wärter in seinem Haus in der Stadt, "
         "dafür gibt er dir [v STRENGTH|Stärke].",
         "Both lead through the [p KANTO_SAFARI_ZONE]. You get [v SURF|Surf] in the Secret House at the far end of the "
         "Safari Zone. On the way the [i GOLD_TEETH] lie in the west area. Bring them to the warden in his house in the city "
         "and he gives you [v STRENGTH|Strength]."),
        [(_m("SafariZone_SecretHouse_Frlg"), "SafariZone_SecretHouse_EventScript_Attendant"),
         (_m("FuchsiaCity_WardensHouse_Frlg"), "FuchsiaCity_WardensHouse_EventScript_Warden")])],
    "MAPSEC_INDIGO_PLATEAU": [
        Hint("after-kanto", ("Nach dem Titel in Kanto", "After the Kanto title"),
             ("Die Reise nach Johto beginnt. Du wachst zu Hause auf und Prof. Eich wartet im Labor mit dem [i GS_BALL]. Außerdem "
              "öffnet die [p CERULEAN_CAVE] und die Arenaleiter bieten Rückkämpfe an.",
              "Your journey to Johto begins. You wake up at home and Prof. Oak waits in his lab with the [i GS_BALL]. The "
              "[p CERULEAN_CAVE] opens as well and the Gym Leaders offer rematches."),
             [("data/scripts/hall_of_fame_frlg.inc", "EventScript_SetDefeatedEliteFourFlagsVars"),
              ("src/fresh_regions.c", "ScrSpecial_FreshPidgeotWaits"),
              (_m("VermilionCity_Gym_Frlg"), "VermilionCity_Gym_EventScript_LtSurgeRematch")],
             (("Du gehst zu Fuß über [p ROUTE_22], [p ROUTE_26] und [p ROUTE_27] nach Johto.",
               "You walk to Johto over [p ROUTE_22], [p ROUTE_26] and [p ROUTE_27]."),
              ("Tauboss wartet vor dem Labor von Prof. Eich und fliegt dich nach Johto.",
               "Pidgeot waits in front of Prof. Oak's lab and flies you to Johto."))),
        Hint("johto-league", ("So kommst du in die Johto Liga", "How to enter the Johto league"),
             ("Die Johto Liga steht im selben Gebäude wie die Kanto Liga. Du brauchst alle acht Johto Orden und musst Lugia "
              "oder Ho-Oh getroffen haben. Vorher findest du dort noch die Kanto Liga.\nSo kommst du zu Lugia oder Ho-Oh: "
              "Hol nach Sandra den [i MASTER_BALL] bei Prof. Lind ab. Besiege dann im Tanztheater von [p ECRUTEAK_CITY] die "
              "fünf Kimono-Girls direkt nacheinander.",
              "The Johto league is in the same building as the Kanto league. You need all eight Johto Badges and must have "
              "met Lugia or Ho-Oh. Before that the Kanto league is still there.\nThis is how you get to Lugia or Ho-Oh: "
              "collect the [i MASTER_BALL] from Prof. Elm after Clair. Then beat the five Kimono Girls in a row in the Dance "
              "Theater of [p ECRUTEAK_CITY]."),
             [(LEAGUE, "PokemonLeague_EventScript_CheckLeagueChanged"), (LEAGUE, "CountJohtoBadges"),
              (LEAGUE, "VAR_ECRUTEAK_CITY_THEATER"),
              (_m("NewBarkTown_Lab_hns"), "NewBarkTown_Lab_EventScript_ElmMasterBall"),
              (_m("EcruteakCity_Theater_hns"), "EcruteakCity_Theater_EventScript_ZukiBattle"),
              (FRESH, "ReceptionGate_EventScript_CheckFreshLeagueWalk")],
             (("Du kannst einfach hinfliegen.", "You can simply fly there."),
              ("Das erste Mal musst du zu Fuß hin. Der Weg führt von [p NEW_BARK_TOWN] über [p ROUTE_27], die "
               "[p TOHJO_FALLS] und [p ROUTE_26]. Du brauchst Surfer und Kaskade.",
               "The first time you have to walk. The way leads from [p NEW_BARK_TOWN] along [p ROUTE_27], [p TOHJO_FALLS] "
               "and [p ROUTE_26]. You need Surf and Waterfall."))),
        Hint("after-johto", ("Nach dem Titel in Johto", "After the Johto title"),
             ("Weiter geht es in Hoenn. Troy gibt dir das Hoennticket im Labor von Prof. Eich. Vorher lohnt sich noch "
              "einiges:\n* Prof. Lind ruft an und erzählt von der M.S. Aqua. Sie fährt mit dem [i SS_TICKET] von "
              "[p OLIVINE_CITY] nach [p VERMILION_CITY]. Die erste Fahrt ist eine kleine Geschichte.\n* Der [p MT_SILVER] "
              "ist offen. Silber wartet dort aber erst nach dem Titel in Hoenn.\n* Hast du Lugia oder Ho-Oh schon "
              "gefangen, erscheint jetzt auch das andere. Mehr dazu unter [g guides/legendaries#choice|Lugia oder "
              "Ho-Oh].\n* Die Liga und die Arenaleiter von Kanto bieten stärkere Rückkämpfe.",
              "Hoenn comes next. Steven gives you the Hoenn Ticket in Prof. Oak's lab. A few things are worth doing "
              "first:\n* Prof. Elm calls and tells you about the S.S. Aqua. It sails from [p OLIVINE_CITY] to "
              "[p VERMILION_CITY] with the [i SS_TICKET]. The first trip is a small story.\n* [p MT_SILVER] is open. Silver "
              "only waits there after the Hoenn title.\n* If you have already caught Lugia or Ho-Oh, the other one "
              "appears now. More under [g guides/legendaries#choice|Lugia or Ho-Oh].\n* The league and the Kanto Gym "
              "Leaders offer stronger rematches."),
             [(_m("NewBarkTown_Lab_hns"), "NewBarkTown_Lab_EventScript_ElmSSTicket"),
              (_m("OlivineCity_PortInside_hns"), "OlivinePort_EventScript_Sailor_MaidenVoyage"),
              (_m("ReceptionGate_hns"), "ReceptionGate_EventScript_BlockMtSilver"),
              (_m("MtSilver_SummitDay_hns"), "MtSilver_SummitDay_EventScript_SetSilver"),
              (_m("TinTower_RoofDay_hns"), "FLAG_CAUGHT_LUGIA"),
              (_m("WhirlIslands_LugiaChamber_hns"), "FLAG_CAUGHT_HO_OH")])],
    # ---------------------------------------------------------------- Johto
    "MAPSEC_NEW_BARK_TOWN": [Hint(
        "arrival", ("Was nach der Ankunft zu tun ist", "What to do after you arrive"),
        ("Geh in das Labor von Prof. Lind. Er nimmt den GS-Ball entgegen und lässt dich einen Johto Starter wählen. Dann "
         "schickt er dich zu Mr. Pokémon auf [p ROUTE_30]. Vorher lässt dich das Mädchen am Westausgang nicht hinaus.\nAuf "
         "dem Rückweg triffst du in [p CHERRYGROVE_CITY] deinen Rivalen. Danach wartet im Labor die Polizei.",
         "Go to Prof. Elm's lab. He takes the GS Ball and lets you choose a Johto starter. Then he sends you to Mr. Pokémon "
         "on [p ROUTE_30]. Before that the girl at the west exit will not let you leave.\nOn the way back you meet your "
         "rival in [p CHERRYGROVE_CITY]. Afterwards the police wait in the lab."),
        [(_m("NewBarkTown_Lab_hns"), "NewBarkTown_Lab_EventScript_ElmIntro"),
         (_m("NewBarkTown_hns"), "NewBarkTown_EventScript_LassBlocksExit"),
         (_m("Route30_MrPokemonsHouse_hns"), "ITEM_MYSTERY_EGG"),
         (FRESH, "NewBarkTown_Lab_EventScript_FreshRegionStart"),
         (FRESH, r"NewBarkTown_Lab_EventScript_FreshAideGiveBalls::[\s\S]{0,200}?giveitem ITEM_POKE_BALL, 5")],
        (("Du behältst Team und Items bei dir.", "You keep your team and your items with you."),
         ("Team und Items kommen auf den PC, bevor du den Starter wählst. Fünf Pokébälle bekommst du nach der Szene mit der "
          "Polizei.",
          "Your team and your items go to the PC before you choose the starter. You get five Poké Balls after the scene with "
          "the police.")))],
    "MAPSEC_ROUTE_32": [Hint(
        "blocked", ("Ein Mann schickt dich zurück", "A man sends you back"),
        ("Er lässt dich durch, wenn du in [p VIOLET_CITY] drei Dinge erledigt hast:\n* den [p SPROUT_TOWER] bis zum Weisen "
         "ganz oben\n* den Arenakampf gegen Falk\n* das Ei vom Gehilfen im Pokémon-Center\nFür das Ei brauchst du einen "
         "freien Platz im Team. Prof. Lind ruft dich nach dem Arenakampf an.",
         "He lets you pass once you have done three things in [p VIOLET_CITY]:\n* [p SPROUT_TOWER] up to the sage at the "
         "top\n* the Gym battle against Falkner\n* the egg from the aide in the Pokémon Center\nYou need a free slot in your "
         "party for the egg. Prof. Elm calls you after the Gym battle."),
        [(_m("Route32_hns"), "Route32_EventScript_BaldingMan"),
         (_m("VioletCity_PokemonCenter_hns"), "VioletCity_PokemonCenter_EventScript_Aide"),
         (_m("VioletCity_PokemonCenter_hns"), "VioletCity_PokemonCenter_EventScript_Aide_FullParty")])],
    "MAPSEC_AZALEA_TOWN": [Hint(
        "kurt", ("Kurt, die Arena und der Wald", "Kurt, the Gym and the forest"),
        ("Sprich mit Kurt in seinem Haus, er läuft zum [p SLOWPOKE_WELL]. Folge ihm und besiege dort Team Rocket. Danach ist "
         "die Arena von Kai offen. Nach dem Orden triffst du am Stadtausgang deinen Rivalen.\nIm [p ILEX_FOREST] treibst du "
         "das entlaufene Porenta zurück zum Lehrling. Wie das geht, steht unter [g guides/puzzles#ilex|Rätsel]. Als Dank "
         "gibt es [v CUT|Zerschneider], oder [i MIRACLE_SEED], wenn du die VM schon hast.",
         "Talk to Kurt in his house and he runs to the [p SLOWPOKE_WELL]. Follow him and beat Team Rocket there. After that "
         "Bugsy's Gym is open. Once you have the Badge you meet your rival at the town exit.\nIn [p ILEX_FOREST] you herd "
         "the runaway Farfetch'd back to the apprentice. The [g guides/puzzles#ilex|puzzle guide] shows how. Your reward "
         "is [v CUT|Cut], or a [i MIRACLE_SEED] if you already own the HM."),
        [(_m("AzaleaTown_KurtsHouse_hns"), "AzaleaTown_KurtsHouse_EventScript_KurtBefore"),
         (_m("IlexForest_hns"), "IlexForest_EventScript_Farfetchd_Done"),
         (_m("IlexForest_hns"), "IlexForest_EventScript_HasCut")])],
    "MAPSEC_ROUTE_36": [Hint(
        "tree", ("Der seltsame Baum im Weg", "The strange tree in the way"),
        ("Du brauchst die [i SQUIRT_BOTTLE], denn der Baum ist [s SUDOWOODO]. Besiege Bianka in der Arena von [p GOLDENROD_CITY] "
         "und hol dir danach die Kanne im Blumenladen der Stadt. Benutze sie am Baum, dann greift er an. Fang es am besten "
         "gleich, denn im hohen Gras lebt es nirgends.",
         "You need the [i SQUIRT_BOTTLE] because the tree is [s SUDOWOODO]. Beat Whitney in the Gym of [p GOLDENROD_CITY] and "
         "then pick up the bottle in the flower shop of the city. Use it on the tree and it attacks. Try to catch it right "
         "away because it does not live in the tall grass anywhere."),
        [(_m("GoldenrodCity_FlowerShop_hns"), "GoldenrodCity_FlowerShop_EventScript_GiveSquirtBottle"),
         (_m("Route36_hns"), "Route36_EventScript_SudoWoodoWater")])],
    "MAPSEC_GOLDENROD_CITY": [
        Hint("whitney", ("Bianka weint und gibt dir keinen Orden", "Whitney cries and gives you no Badge"),
             ("Geh ein paar Schritte Richtung Ausgang. Eine Arenatrainerin spricht dich an. Sprich Bianka danach noch einmal "
              "an, dann bekommst du den Orden und die Befugnis für [v STRENGTH|Stärke].",
              "Walk a few steps towards the exit. One of the Gym Trainers stops you. Talk to Whitney again afterwards and you "
              "receive the Badge and the permit for [v STRENGTH|Strength]."),
             [(_m("GoldenrodCity_Gym_hns"), "GoldenrodCity_Gym_EventScript_WhitneyCrying"),
              (_m("GoldenrodCity_Gym_hns"), "GoldenrodCity_Gym_EventScript_WhitneyBadge")]),
        Hint("radio-tower", ("Den Radioturm befreien", "Free the Radio Tower"),
             ("Das beginnt mit einem Anruf von Prof. Lind, sobald du sieben Johto Orden hast.\n* Kämpf dich im Radioturm nach "
              "oben zum falschen Direktor. Von ihm bekommst du den [i BASEMENT_KEY].\n* Öffne damit im Tunnel unter der Stadt "
              "die Tür zum Keller. Lös dort das [g guides/puzzles#goldenrod|Schalterrätsel].\n* Befrei den echten Direktor "
              "im Lager. Er gibt dir den [i CARD_KEY].\n* Damit kommst du im Radioturm auf 3F durch die Sperre und ganz oben "
              "zum Boss.",
              "It starts with a call from Prof. Elm once you hold seven Johto Badges.\n* Fight your way up the Radio Tower to "
              "the fake director. You get the [i BASEMENT_KEY] from him.\n* Open the cellar door in the tunnel below the city "
              "with it. Solve the [g guides/puzzles#goldenrod|switch puzzle] there.\n* Free the real director in the "
              "storage room. He gives you the [i CARD_KEY].\n* With it you pass the shutter on 3F of the Radio Tower and reach "
              "the boss at the top."),
             [(_m("Mahoganytown_hns"), "VAR_TRIGGER_ELM_ROCKET_CALL"),
              (_m("GoldenrodCity_RadioTower_5F_hns"), "GoldenrodCity_RadioTower_5F_EventScript_Petrel"),
              (_m("GoldenrodCity_RadioTower_5F_hns"), "ITEM_BASEMENT_KEY"),
              (_m("GoldenrodCity_UndergroundStorage_hns"), "ITEM_CARD_KEY")])],
    "MAPSEC_ECRUTEAK_CITY": [Hint(
        "surf", ("Turmruine, Tanztheater und Surfer", "Burned Tower, Dance Theater and Surf"),
        ("[v SURF|Surfer] hast du schon aus Kanto. Die Befugnis für Johto gibt dir Jens, der Arenaleiter der Stadt. Vorher "
         "musst du in die [p BURNED_TOWER]. Dort triffst du Eusin und deinen Rivalen und weckst im Keller die drei "
         "legendären Hunde.\nIm Tanztheater besiegst du einen Rocket Rüpel. Dafür schenkt dir ein Herr [i MYSTIC_WATER], "
         "oder Surfer, falls du die VM nicht hast.",
         "You already have [v SURF|Surf] from Kanto. Morty, the Gym Leader of the city, gives you the permit for Johto. Before "
         "that you have to visit the [p BURNED_TOWER]. There you meet Eusine and your rival and wake the three legendary "
         "beasts in the basement.\nIn the Dance Theater you beat a Rocket grunt. A gentleman then gives you "
         "[i MYSTIC_WATER], or Surf if you do not own the HM."),
        [(_m("EcruteakCity_Gym_hns"), "PERM_SURF"),
         (_m("BurnedTower_B1F_hns"), "BurnedTower_B1F_EventScript_ReleaseBeasts"),
         (_m("EcruteakCity_Theater_hns"), "EcruteakCity_Theater_EventScript_SurfGuyReward"),
         ("src/johto_permits.c", "JohtoSurfPermitApplies")],
        (("Bei [p NEW_BARK_TOWN] und auf [p ROUTE_26] und [p ROUTE_27] darfst du auch ohne die Befugnis surfen.",
          "At [p NEW_BARK_TOWN] and on [p ROUTE_26] and [p ROUTE_27] you may surf without the permit."),
         ("Du brauchst die Befugnis überall in Johto.", "You need the permit everywhere in Johto.")))],
    "MAPSEC_OLIVINE_CITY": [Hint(
        "jasmine", ("Jasmin ist nicht in der Arena", "Jasmine is not in the Gym"),
        ("Sie ist oben im [p OLIVINE_LIGHTHOUSE] bei dem kranken Ampharos und bittet dich um Medizin. Surfe über [p ROUTE_40] "
         "und [p ROUTE_41] nach [p CIANWOOD_CITY]. In der Apotheke bekommst du den [i SECRET_POTION]. Bring den Trank in den "
         "Leuchtturm, dann geht Jasmin zurück in ihre Arena.\nBesiege in Anemonia City auch gleich Hartwig. Vor der Arena "
         "schenkt dir seine Frau danach [v FLY|Fliegen], oder ein anderes Item, wenn du die VM schon hast.",
         "She is at the top of the [p OLIVINE_LIGHTHOUSE] with the sick Ampharos and asks you for medicine. Surf across "
         "[p ROUTE_40] and [p ROUTE_41] to [p CIANWOOD_CITY]. You get the [i SECRET_POTION] in the pharmacy. Bring it to the "
         "lighthouse and Jasmine returns to her Gym.\nBeat Chuck in Cianwood City while you are there. His wife then gives "
         "you [v FLY|Fly] in front of the Gym, or another item if you already own the HM."),
        [(_m("OlivineCity_Lighthouse_hns"), "OlivineLighthouse_EventScript_JasmineGoGetPotion"),
         (_m("CianwoodShop_hns"), "CianwoodCity_EventScript_Pharmacist"),
         (_m("CianwoodCity_hns"), "CianwoodCity_EventScript_FlytriggerHasFly")],
        (("Der Orden von Hartwig ist für das Fliegen in Johto nicht nötig.", "You do not need Chuck's Badge to fly in Johto."),
         ("Erst mit dem Orden von Hartwig darfst du zwischen den Orten in Johto fliegen.",
          "You may only fly between the places in Johto with Chuck's Badge.")))],
    "MAPSEC_LAKE_OF_RAGE": [Hint(
        "gyarados", ("Das rote Garados und Siegfried", "The red Gyarados and Lance"),
        ("Surfe zum roten [s GYARADOS] in der Mitte des Sees und kämpfe. Danach spricht dich Siegfried am Ufer an. Folge ihm in "
         "den Laden von [p MAHOGANY_TOWN]. Dort ist der Eingang zum [g world/rocket-hideout-hns#story-boss|Rocket HQ].",
         "Surf to the red [s GYARADOS] in the middle of the lake and battle it. Lance then talks to you on the shore. Follow "
         "him into the shop of [p MAHOGANY_TOWN]. It hides the entrance to the "
         "[g world/rocket-hideout-hns#story-boss|Rocket Hideout]."),
        [(_m("LakeOfRage_hns"), "LakeOfRage_EventScript_Gyarados"), (_m("LakeOfRage_hns"), "LakeOfRage_EventScript_Lance")])],
    "MAPSEC_ROCKET_HIDEOUT_HNS": [Hint(
        "boss", ("Passwörter und Generator", "Passwords and generator"),
        ("Die Passwörter für die Tür zum Boss verraten dir zwei Rüpel. Besiege sie und sprich sie danach noch einmal an.\nAm Ende "
         "schaltest du mit Siegfried den Generator aus. Dazu besiegst oder fängst du die drei [s ELECTRODE]. Dafür gibt es "
         "[v WHIRLPOOL|Whirlpool]. Danach geht es in die Arena von Norbert in [p MAHOGANY_TOWN].",
         "Two grunts tell you the passwords for the boss door. Beat them and talk to them again afterwards.\nAt the end you shut "
         "down the generator with Lance. For that you defeat or catch the three [s ELECTRODE]. Your reward is "
         "[v WHIRLPOOL|Whirlpool]. After that head for Pryce's Gym in [p MAHOGANY_TOWN]."),
        [(_m("RocketHideout_B3F_hns"), "VAR_ROCKET_PASSWORD"), (_m("RocketHideout_B2F_hns"), "SPECIES_ELECTRODE"),
         (_m("RocketHideout_B2F_hns"), "ITEM_HM_WHIRLPOOL")])],
    "MAPSEC_ICE_PATH": [Hint(
        "kimono", ("Das Kimono-Girl und Kaskade", "The Kimono Girl and Waterfall"),
        ("Das Kimono-Girl ist auf dem Eis ausgerutscht. Stell dich nördlich von ihr hin und sprich sie an. Dann schiebst du sie "
         "an und der Weg nach [p BLACKTHORN_CITY] ist frei.\n[v WATERFALL|Kaskade] liegt als Itemball im Erdgeschoss. "
         "Benutzen darfst du die Attacke in Johto erst mit dem Orden von Sandra.",
         "The Kimono Girl slipped on the ice. Stand north of her and talk to her. Then you give her a push and the way to "
         "[p BLACKTHORN_CITY] is clear.\n[v WATERFALL|Waterfall] is an item ball on the first floor. You may only use the "
         "move in Johto with Clair's Badge."),
        [(_m("IcePath_1F_hns"), "IcePath_1F_EventScript_KimonoGirlPush"),
         (_m("IcePath_1F_hns"), "IcePath_1F_EventScript_Item_HM_Waterfall"),
         (_m("DragonsDen_Shrine_hns"), "PERM_WATERFALL")])],
    "MAPSEC_BLACKTHORN_CITY": [Hint(
        "clair", ("Sandra gibt dir keinen Orden", "Clair gives you no Badge"),
        ("Geh in die [p DRAGONS_DEN] hinter der Arena und surfe zum Schrein. Der Älteste stellt dir dort Fragen. "
         "Die Antworten stehen unter [g guides/puzzles#dragon|Rätsel]. Danach bringt dir Sandra den Orden.",
         "Enter the [p DRAGONS_DEN] behind the Gym and surf to the shrine. The elder asks you some questions there. The answers "
         "are in the [g guides/puzzles#dragon|puzzle guide]. Clair then brings you the Badge."),
        [(_m("DragonsDen_Shrine_hns"), "DragonsDen_Shrine_EventScript_ElderQuiz1"),
         (_m("DragonsDen_Shrine_hns"), "SetJohtoBadge")])],
    "MAPSEC_TOHJO_FALLS": [Hint(
        "giovanni", ("Der versteckte Raum mit Giovanni", "The hidden room with Giovanni"),
        ("Die Szene startet nur, wenn [s CELEBI] an erster Stelle in deinem Team steht, volle KP hat und dir folgt. Für die "
         "Wasserfälle in der Höhle brauchst du [v WATERFALL|Kaskade].\nVon Neuborkia nach Osten führt [p ROUTE_27] nur durch "
         "diese Höhle.",
         "The scene only starts when [s CELEBI] is first in your party, at full HP and following you. You need "
         "[v WATERFALL|Waterfall] for the falls inside.\nFrom New Bark Town to the east [p ROUTE_27] only leads through this "
         "cave."),
        [("src/braille_puzzles.c", "CheckCelebi"), (FRESH, "ReceptionGate_EventScript_CheckFreshLeagueWalk")],
        (("Zu Fuß musst du hier nicht durch. Nach Kanto zurück kannst du fliegen.",
          "You do not have to pass here on foot. You can fly back to Kanto."),
         ("Auf dem ersten Weg zur Johto Liga musst du durch diese Höhle.",
          "You have to pass this cave on your first way to the Johto league.")))],
    # ---------------------------------------------------------------- Hoenn
    "MAPSEC_LITTLEROOT_TOWN": [Hint(
        "arrival", ("Ankunft in Hoenn", "Arriving in Hoenn"),
        ("Das Schiff legt auf [p ROUTE_104] an und Prof. Birk bringt dich in sein Labor in Wurzelheim. Dort bekommst du den "
         "Nationalen Pokédex. Kurz darauf ruft Troy an. Er erklärt, dass du für VMs in Hoenn Erlaubnisse brauchst.",
         "The ship docks on [p ROUTE_104] and Prof. Birch takes you to his lab in Littleroot Town. You receive the National "
         "Pokédex there. Shortly afterwards Steven calls. He explains that you need licences for HMs in Hoenn."),
        [(ARRIVAL, "Route104_EventScript_HoennArrivalScene"),
         (ARRIVAL, "LittlerootTown_ProfessorBirchsLab_EventScript_HoennWelcome"),
         (_m("Route101"), "Route101_EventScript_TroyLicenseCall"), (FRESH, "BirchsLab_EventScript_HoennFreshStart"),
         ("src/fresh_regions.c", "ScrSpecial_GetHoennRivalTeam")],
        (("Du bekommst bei der Ankunft keinen Starter und spielst mit deinem Team weiter.",
          "You do not get a starter when you arrive and go on with your team."),
         ("Du wählst im Labor [s TREECKO], [s TORCHIC] oder [s MUDKIP]. Vorher kommen dein altes Team und deine Items auf den "
          "PC. Dein Rivale hat den Starter, der gegen deinen im Vorteil ist.",
          "You choose [s TREECKO], [s TORCHIC] or [s MUDKIP] in the lab. Before that your old team and your items go to the PC. "
          "Your rival has the starter that is strong against yours.")))],
    "MAPSEC_PETALBURG_CITY": [Hint(
        "gym", ("Die Arena ist geschlossen", "The Gym is closed"),
        ("Norman kämpft erst gegen dich, wenn du die ersten vier Hoenn Orden hast. Sie kommen von Felizia, Kamillo, Walter und "
         "Flavia. Vor der Arena steht Heiko, mit ihm machst du die Fangübung. Von Norman bekommst du die Erlaubnis für "
         "[v SURF|Surfer].",
         "Norman only battles you once you hold the first four Hoenn Badges. They come from Roxanne, Brawly, Wattson and "
         "Flannery. Wally stands in front of the Gym and you do the catching lesson with him. Norman gives you the licence "
         "for [v SURF|Surf]."),
        [(_m("PetalburgCity"), "PetalburgCity_EventScript_WallyGymClosed"),
         (_m("PetalburgCity_Gym"), "PetalburgCity_Gym_EventScript_NormanHnsClosed"),
         (_m("PetalburgCity_Gym"), "LIC_SURF")])],
    "MAPSEC_RUSTBORO_CITY": [Hint(
        "devon", ("Weiter nach Faustauhaven und Graphitport City", "On to Dewford Town and Slateport City"),
        ("Mr. Brack fährt dich mit seinem Boot, sobald du die Devon-Waren zurückgeholt hast.\n* Nach dem Sieg über Felizia werden "
         "die Waren gestohlen. Verfolg den Dieb in den [p RUSTURF_TUNNEL].\n* Der Chef der Devon Corporation gibt dir dafür "
         "einen Brief für Troy.\n* Mr. Brack wohnt in der Hütte auf [p ROUTE_104]. Er bringt dich nach [p DEWFORD_TOWN].\n* "
         "Troy findest du hinten in der [p GRANITE_CAVE]. Hat er den Brief, fährt dich Mr. Brack weiter nach "
         "[p SLATEPORT_CITY].",
         "Mr. Briney takes you on his boat once you have recovered the Devon Goods.\n* After you beat Roxanne the goods are "
         "stolen. Chase the thief into [p RUSTURF_TUNNEL].\n* The president of Devon Corporation gives you a letter for "
         "Steven in return.\n* Mr. Briney lives in the cottage on [p ROUTE_104]. He takes you to [p DEWFORD_TOWN].\n* You find "
         "Steven at the back of [p GRANITE_CAVE]. Once he has the letter, Mr. Briney takes you on to [p SLATEPORT_CITY]."),
        [(_m("RusturfTunnel"), "FLAG_RECOVERED_DEVON_GOODS"),
         (_m("GraniteCave_StevensRoom"), "GraniteCave_StevensRoom_EventScript_Steven"),
         (_m("DewfordTown"), "MULTI_BRINEY_ON_DEWFORD")])],
    "MAPSEC_SLATEPORT_CITY": [Hint(
        "museum", ("Team Aqua steht vor dem Museum", "Team Aqua stands in front of the museum"),
        ("Geh zuerst in die Werft von Kapt. Brigg und sprich mit Dock. Er schickt dich mit den Devon-Waren ins Museum. Danach ist "
         "der Eingang frei. Der Eintritt kostet 50. Kapt. Brigg steht im oberen Stock.",
         "Go to Capt. Stern's shipyard first and talk to Dock. He sends you to the museum with the Devon Goods. After that the "
         "entrance is clear. Admission costs 50. Capt. Stern is upstairs."),
        [(_m("SlateportCity_SternsShipyard_1F"), "SlateportCity_SternsShipyard_1F_EventScript_Dock"),
         (_m("SlateportCity_OceanicMuseum_2F"), "FLAG_DELIVERED_DEVON_GOODS")])],
    "MAPSEC_MAUVILLE_CITY": [
        Hint("wally", ("Heiko steht vor der Arena", "Wally stands in front of the Gym"),
             ("Sprich Heiko an und nimm den Kampf an. Danach gehen er und sein Onkel und die Tür ist frei. Arenaleiter Walter "
              "gibt dir die Erlaubnis für [v ROCK_SMASH|Zertrümmerer].",
              "Talk to Wally and accept the battle. He and his uncle leave afterwards and the door is clear. Gym Leader "
              "Wattson gives you the licence for [v ROCK_SMASH|Rock Smash]."),
             [(_m("MauvilleCity"), "MauvilleCity_EventScript_Wally"), (_m("MauvilleCity_Gym"), "LIC_ROCK_SMASH")]),
        Hint("bikes", ("Die Fahrräder", "The bikes"),
             ("Radla schenkt dir das [i MACH_BIKE] und das [i ACRO_BIKE] zusammen. Sag ihm, dass du von weit her kommst. Getauscht wird "
              "nichts mehr.\n* Das Eilrad ist schnell. Es schafft schlammige Hänge und brüchige Böden, zum Beispiel in der "
              "[p GRANITE_CAVE], im [p MIRAGE_TOWER] und im [p SKY_PILLAR].\n* Mit dem Kunstrad kannst du hüpfen und über "
              "Geröllhänge fahren.\nIm Beutel stehen alle Räder zusammen unter [g guides/good-to-know#bag|Fahrrad].",
              "Rydel gives you the [i MACH_BIKE] and the [i ACRO_BIKE] together. Tell him that you came from far away. There is no "
              "swapping any more.\n* The Mach Bike is fast. It gets you up muddy slopes and over cracked floors, for example "
              "in [p GRANITE_CAVE], the [p MIRAGE_TOWER] and the [p SKY_PILLAR].\n* The Acro Bike can hop and ride over rough "
              "ledges.\nIn the Bag all bikes are listed together under [g guides/good-to-know#bag|Bike]."),
             [(_m("MauvilleCity_BikeShop"), "MauvilleCity_BikeShop_EventScript_Rydel")])],
    "MAPSEC_ROUTE_111": [Hint(
        "desert", ("In die Wüste", "Into the desert"),
        ("Du brauchst das [i GO_GOGGLES]. Du bekommst es von deinem Rivalen in [p LAVARIDGE_TOWN], gleich nachdem du Arenaleiterin "
         "Flavia besiegt hast. Auf dem Weg dorthin vertreibst du Team Magma am [p MT_CHIMNEY]. Die Seilbahn auf [p ROUTE_112] "
         "ist erst nach der Szene in den [p METEOR_FALLS|Meteorfällen] frei.",
         "You need the [i GO_GOGGLES]. Your rival hands them to you in [p LAVARIDGE_TOWN] right after you beat Gym Leader Flannery. "
         "On the way there you drive Team Magma off [p MT_CHIMNEY]. The cable car on [p ROUTE_112] only opens after the scene "
         "in [p METEOR_FALLS]."),
        [(_m("LavaridgeTown"), "LavaridgeTown_EventScript_RivalGiveGoGoggles"),
         (_m("MeteorFalls_1F_1R"), "FLAG_HIDE_ROUTE_112_TEAM_MAGMA")])],
    "MAPSEC_MIRAGE_TOWER": [Hint(
        "missing", ("Der Turm ist nicht da", "The tower is not there"),
        ("Das ist normal. Der Turm steht bei jedem Betreten der Route nur mit halber Wahrscheinlichkeit da. Verlass "
         "[p ROUTE_111] und komm wieder, bis er zu sehen ist.\nIn die Wüste kommst du nur mit dem [i GO_GOGGLES]. Im Turm brauchst "
         "du das [i MACH_BIKE] für den brüchigen Boden und [v ROCK_SMASH|Zertrümmerer].",
         "That is normal. The tower only stands there half of the times you enter the route. Leave [p ROUTE_111] and come back "
         "until you can see it.\nYou can only enter the desert with the [i GO_GOGGLES]. Inside the tower you need the [i MACH_BIKE] "
         "for the cracked floor and [v ROCK_SMASH|Rock Smash]."),
        [("src/mirage_tower.c", "SetMirageTowerVisibility"), (_m("Route111"), "Route111_OnTransition"),
         (_m("Route111"), "ITEM_GO_GOGGLES")])],
    "MAPSEC_FORTREE_CITY": [Hint(
        "kecleon", ("Etwas Unsichtbares vor der Arena", "Something invisible in front of the Gym"),
        ("Das ist [s KECLEON]. Geh auf [p ROUTE_120] östlich der Stadt zur Brücke. Dort steht Troy und schenkt dir nach einem "
         "kurzen Kampf das [i DEVON_SCOPE]. Benutz es vor der Arena, dann flieht das Kecleon.",
         "That is [s KECLEON]. Walk to the bridge on [p ROUTE_120] east of the city. Steven stands there and gives you "
         "the [i DEVON_SCOPE] after a short battle. Use it in front of the Gym and the Kecleon runs away."),
        [(_m("Route120"), "Route120_EventScript_StevenGiveDeconScope"), (_m("FortreeCity"), "FortreeCity_EventScript_Kecleon")])],
    "MAPSEC_LILYCOVE_CITY": [Hint(
        "next", ("Der Weg nach Moosbach City", "The way to Mossdeep City"),
        ("Erst musst du Team Magma und Team Aqua besiegen.\n* Geh auf den [p MT_PYRE]. Oben stiehlt Team Aqua eine Kugel und das "
         "alte Paar gibt dir das [i MAGMA_EMBLEM].\n* Damit öffnet sich am [p JAGGED_PASS] der Eingang zu "
         "[p MAGMA_HIDEOUT|Magmas Versteck]. Besiege dort Marc.\n* Sprich Kapt. Brigg vor dem Hafen von [p SLATEPORT_CITY] an. Im Hafen "
         "stiehlt Team Aqua das U-Boot.\n* Jetzt ist [p AQUA_HIDEOUT|Aquas Versteck] östlich der Stadt offen. Besiege dort "
         "den Vorstand.\nDanach ist der Weg über [p ROUTE_124] nach [p MOSSDEEP_CITY] frei.",
         "First you have to beat Team Magma and Team Aqua.\n* Climb [p MT_PYRE]. At the top Team Aqua steals an orb and the old "
         "couple gives you the [i MAGMA_EMBLEM].\n* It opens the entrance to the [p MAGMA_HIDEOUT] on [p JAGGED_PASS]. Beat Maxie "
         "there.\n* Talk to Capt. Stern in front of the harbour of [p SLATEPORT_CITY]. Team Aqua steals the submarine "
         "inside.\n* Now the [p AQUA_HIDEOUT] east of the city is open. Beat the admin there.\nAfter that the way across "
         "[p ROUTE_124] to [p MOSSDEEP_CITY] is open."),
        [(_m("MtPyre_Summit"), "MtPyre_Summit_EventScript_TeamAquaExits"),
         (_m("JaggedPass"), "JaggedPass_EventScript_OpenMagmaHideout"),
         (_m("SlateportCity"), "SlateportCity_EventScript_CaptStern"),
         (_m("SlateportCity_Harbor"), "SlateportCity_Harbor_EventScript_AquaEscapeScene"),
         (_m("AquaHideout_B2F"), "AquaHideout_B2F_EventScript_Matt")])],
    "MAPSEC_MOSSDEEP_CITY": [Hint(
        "dive", ("Taucher holen", "Get Dive"),
        ("[v DIVE|Taucher] bekommst du von Troy in seinem Haus in der Stadt.\n* Hol dir zuerst den Orden der Arena. Mit ihm kommt "
         "auch die Erlaubnis.\n* Danach greift Team Magma das Raumfahrtzentrum an. Hilf Troy dort im Doppelkampf.\n"
         "* Anschließend gibt er dir die VM.",
         "You get [v DIVE|Dive] from Steven in his house in the city.\n* Win the Badge of the Gym first. The licence comes with "
         "it.\n* Team Magma attacks the Space Center afterwards. Help Steven there in the double battle.\n* He then gives you "
         "the HM."),
        [(_m("MossdeepCity_Gym"), "LIC_DIVE"),
         (_m("MossdeepCity_StevensHouse"), "MossdeepCity_StevensHouse_EventScript_StevenGivesDive")])],
    "MAPSEC_SEAFLOOR_CAVERN": [Hint(
        "way", ("Der Weg zur Höhle", "The way to the cavern"),
        ("Du brauchst [v DIVE|Taucher]. Tauch auf [p ROUTE_128] im tiefen Wasser ab. Unten liegt der Eingang mit dem gestohlenen "
         "U-Boot. Nach der Szene mit Kyogre geht es in [g world/sootopolis-city#story-crisis|Xeneroville] weiter.",
         "You need [v DIVE|Dive]. Dive in the deep water of [p ROUTE_128]. The entrance with the stolen submarine is down there. "
         "After the scene with Kyogre go on to [g world/sootopolis-city#story-crisis|Sootopolis City]."),
        [(_m("SeafloorCavern_Room9"), "SeafloorCavern_Room9_EventScript_ArchieAwakenKyogre")])],
    "MAPSEC_SOOTOPOLIS_CITY": [
        Hint("crisis", ("In die Stadt und der Kampf der Giganten", "Into the city and the battle of the giants"),
             ("In die Stadt kommst du nur mit [v DIVE|Taucher]. Tauch auf [p ROUTE_126] ab und in der Mitte des Kraters wieder "
              "auf.\n* Sprich nach der Szene in der [p SEAFLOOR_CAVERN] hier mit Troy.\n* In der [p CAVE_OF_ORIGIN] fragt "
              "Wassili, wo Rayquaza ist. Die richtige Antwort ist Himmelturm.\n* Der [p SKY_PILLAR] steht auf "
              "[p ROUTE_131]. Weck Rayquaza auf der Spitze.\nDanach endet der Kampf und die Arena öffnet.",
              "You can only reach the city with [v DIVE|Dive]. Dive on [p ROUTE_126] and surface in the middle of the "
              "crater.\n* After the scene in the [p SEAFLOOR_CAVERN] talk to Steven here.\n* In the [p CAVE_OF_ORIGIN] Wallace "
              "asks where Rayquaza is. The right answer is Sky Pillar.\n* The [p SKY_PILLAR] stands on [p ROUTE_131]. Wake "
              "Rayquaza at the top.\nThen the fight ends and the Gym opens."),
             [(_m("CaveOfOrigin_B1F"), "CaveOfOrigin_B1F_EventScript_WheresRayquaza"),
              (_m("CaveOfOrigin_B1F"), "CaveOfOrigin_B1F_EventScript_AtSkyPillar")]),
        Hint("waterfall", ("Kaskade und der Weg zur Liga", "Waterfall and the way to the league"),
             ("[v WATERFALL|Kaskade] gibt dir Wassili vor der Arena, falls du die VM nicht schon aus Johto hast. Die Erlaubnis "
              "kommt mit dem Orden von Juan. Surfe danach von [p ROUTE_128] nach Süden und den Wasserfall hinauf nach "
              "[p EVER_GRANDE_CITY]. Durch die [p VICTORY_ROAD] erreichst du die Liga.",
              "Wallace gives you [v WATERFALL|Waterfall] in front of the Gym if you do not already have the HM from Johto. The "
              "licence comes with Juan's Badge. Then surf south from [p ROUTE_128] and up the waterfall to "
              "[p EVER_GRANDE_CITY]. The [p VICTORY_ROAD] leads to the league."),
             [(_m("SootopolisCity"), "SootopolisCity_EventScript_Wallace"), (_m("SootopolisCity"), "ITEM_HM_WATERFALL"),
              (_m("SootopolisCity_Gym_1F"), "LIC_WATERFALL")])],
    "MAPSEC_ROUTE_119": [Hint(
        "feebas", ("Barschwa finden und zu Milotic entwickeln", "Find Feebas and evolve it into Milotic"),
        ("[s FEEBAS] beißt hier nur auf sechs Wasserfeldern an. Du findest sie nur durch Ausprobieren. Einfacher geht es in der "
         "[p JOHTO_SAFARI_ZONE], dort lässt es sich in einem der Bereiche angeln.\nZu [s MILOTIC] entwickelt es sich, wenn du "
         "die [i PRISM_SCALE] benutzt. Sie wird im Kaufhaus von [p LILYCOVE_CITY] und im Laden von [p MAHOGANY_TOWN] verkauft. Hohe "
         "Schönheit durch Pokériegel funktioniert auch.",
         "[s FEEBAS] only bites on six water tiles here. You can only find them by trying. It is easier in the "
         "[p JOHTO_SAFARI_ZONE], where you can fish it up in one of the areas.\nIt evolves into [s MILOTIC] when you use "
         "the [i PRISM_SCALE]. The Department Store of [p LILYCOVE_CITY] and the shop of [p MAHOGANY_TOWN] sell it. High beauty from "
         "Pokéblocks works as well."),
        [("src/wild_encounter.c", "CheckFeebas"), ("src/data/pokemon/species_info/gen_3_families.h", "IF_MIN_BEAUTY"),
         (_m("LilycoveCity_DepartmentStore_2F"), "ITEM_PRISM_SCALE"), (_m("MahoganyTown_Shop_hns"), "ITEM_PRISM_SCALE")])],
    "MAPSEC_EVER_GRANDE_CITY": [Hint(
        "after-hoenn", ("Nach dem Titel in Hoenn", "After the Hoenn title"),
        ("Der Abspann läuft, danach geht es vor dem Labor in [p LITTLEROOT_TOWN] weiter. Neu sind:\n* die [p BATTLE_FRONTIER], mit "
         "Fliegen oder per Schiff\n* das [g guides/keyitems#fossil|zweite Fossil]\n* [g guides/legendaries#hoenn|Latios, "
         "Latias, Groudon und Kyogre]\n* [g guides/legendaries#jirachi|Jirachi] auf [p ROUTE_4] in Kanto\n* drei letzte "
         "Gegner: Troy in den [p METEOR_FALLS|Meteorfällen], Blau in der Arena von [p VIRIDIAN_CITY] und Silber auf dem "
         "[p MT_SILVER], nachdem er dich angerufen hat\n* [g guides/completion#rewards|Belohnungen] für den vollen Hoenn "
         "Pokédex",
         "The credits roll, then you continue in front of the lab in [p LITTLEROOT_TOWN]. New are:\n* the [p BATTLE_FRONTIER], by "
         "Fly or by ship\n* the [g guides/keyitems#fossil|second fossil]\n* [g guides/legendaries#hoenn|Latios, Latias, "
         "Groudon and Kyogre]\n* [g guides/legendaries#jirachi|Jirachi] on [p ROUTE_4] in Kanto\n* three final opponents: "
         "Steven in [p METEOR_FALLS], Blue in the Gym of [p VIRIDIAN_CITY] and Silver on [p MT_SILVER] after he has called "
         "you\n* [g guides/completion#rewards|rewards] for the complete Hoenn Pokédex"),
        [(_m("EverGrandeCity_HallOfFame"), "EverGrandeCity_HallOfFame_EventScript_GameClearOriginJade"),
         (_m("MeteorFalls_StevensCave"), "MeteorFalls_StevensCave_EventScript_Steven"),
         (_m("ViridianCity_Gym_Frlg"), "ViridianCity_Gym_EventScript_BlueLeader"),
         (_m("MtSilver_SummitDay_hns"), "MtSilver_SummitDay_EventScript_SetSilver"),
         (_m("Route4_Frlg"), "Route4_EventScript_WhiteRock")])],
}

_MARK = re.compile(r"\[(\w) ([^\]|]+)(?:\|([^\]]+))?\]")


def _link(ctx, kind, arg, text):
    if kind == "p":
        return U.mapsec(ctx, "MAPSEC_" + arg) if text is None else H.location_link(ctx, "MAPSEC_" + arg, text)
    if kind == "i":
        return U.item(ctx, "ITEM_" + arg)
    if kind == "s":
        return U.species(ctx, "SPECIES_" + arg)
    if kind == "v":
        from pages import _items_hm as HM
        return HM.use_link(ctx, "ITEM_HM_" + arg, text)
    if kind == "g":
        path, frag = arg.split("#")
        return U.anchor_link(ctx, path, frag, text)
    raise ValueError("pages/_hints.py: unknown mark %r" % kind)


def rich(ctx, text):
    """One paragraph with the marks as links."""
    out, pos = [], 0
    for m in _MARK.finditer(text):
        out += [H.esc(text[pos:m.start()]), _link(ctx, *m.groups())]
        pos = m.end()
    return "".join(out) + H.esc(text[pos:])


def block(ctx, text):
    """Lines as paragraphs, lines with "* " as a list."""
    out, items = [], []
    for line in text.split("\n") + [""]:
        if line.startswith("* "):
            items.append(rich(ctx, line[2:]))
            continue
        if items:
            out.append(H.ul(items))
            items = []
        if line:
            out.append("<p>%s</p>" % rich(ctx, line))
    return "".join(out)


def _pin(rel, what):
    F.require(rel, r"\b%s\b" % what if re.fullmatch(r"\w+", what) else what)


def section(ctx, loc):
    hints = HINTS.get(loc.key)
    if not hints:
        return ""
    n = 0 if ctx.lang == "de" else 1
    subs = []
    for h in hints:
        for rel, what in h.pins:
            _pin(rel, what)
        body = block(ctx, h.text[n])
        if h.modes:
            body += FV.both(ctx, *(rich(ctx, x[n]) for x in h.modes))
        subs.append(H.sub(h.title[n], H.prose(body), id="%s-%s" % (SECTION, h.key)))
    return H.section(ctx.t("hint_sec"), "".join(subs), id=SECTION)
