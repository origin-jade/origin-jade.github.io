"""Getting started & FAQ (game/start): the first steps of a new game and the questions
players ask most.

The questions and sentence frames are hand-written; every name, number and rule in the
answers comes from the loaders, and each rule is pinned to the source with
hand_facts.require() or a loader check: region changes (gamedata.hand_progress),
Pokédex rewards and Trainer Card stars (gamedata.hand_completion), rematches
(gamedata.trainers, gamedata.levels), the clock (src/rtc.c, src/new_game.c), shiny odds
(gamedata.wild_shiny), Day Cares (gamedata.hand_breeding), the menus (gamedata.hand_menus).
"""
import glob
import re

from common import html as H
from gamedata import fresh as FR
from gamedata import hand_breeding as B
from gamedata import hand_completion as HC
from gamedata import hand_facts as F
from gamedata import hand_progress as P
from gamedata import levels
from gamedata import repo_path
from gamedata import wild_shiny as WS
from pages import _fresh_view as FV
from pages import _game_util as U
from pages import _game_shared as X

PATH = "game/start"

S = {
    "de": {
        "st_keywords": "erste schritte faq fragen hilfe einstieg johto hoenn ticket gs-ball uhr spielstand",
        "st_lead": "Der schnelle Einstieg in Pokémon Origin Jade: was dich in der ersten Spielstunde erwartet – und "
                   "Antworten auf die Fragen, die unterwegs am häufigsten aufkommen.",
        "st_sec_first": "Die ersten Schritte",
        "st_step_rules": "{b} Zuerst wählst du auf dem Figurenrad deine Spielfigur: {chars}. Nach dem Namen "
                         "erscheint das Menü „Herausforderungen“. Mit „{recommended}“ spielst du mit den empfohlenen "
                         "Regeln. Wenn du nichts weiter änderst, sind Nuzlocke, Zufallsmodus und alle Erschwernisse aus. "
                         "Was die Einträge bedeuten, erklärt das Menü selbst.",
        "st_step_journey": "{b} Im selben Menü entscheidest du dich unter „{item}“. Bei „{a}“ spielst du mit einem Team "
                           "durch alle drei Regionen. Bei „{f}“ fängst du in jeder Region mit einem neuen Starter an. "
                           "Später wechseln geht nicht. Mehr dazu: {guide}.",
        "st_b_journey": "Spielverlauf wählen.",
        "st_step_home": "{b} Du startest in {pallet}. Mama gibt dir das PokéCom und die Turbotreter; im Beutel liegen "
                        "schon der {share} (eingeschaltet) und der {gb}.",
        "st_step_oak": "{b} Von Prof. Eich bekommst du dein erstes Pokémon und den Pokédex. Spielst du mit "
                       "Nuzlocke-Regeln, gelten sie ab diesem Moment.",
        "st_step_radio": "{b} In {viridian} schaltet dir der alte Mann, der das Fangen vorführt, das Radio im PokéCom "
                         "frei.",
        "st_step_go": "{b} Ab jetzt läuft Kanto wie gewohnt: acht Orden, dann die Pokémon-Liga. Danach geht es nach "
                      "Johto und zuletzt nach Hoenn.",
        "st_b_rules": "Regeln wählen.", "st_b_home": "Zu Hause.", "st_b_oak": "Im Labor.",
        "st_b_radio": "Radio abholen.", "st_b_go": "Losziehen.",
        "st_tips_title": "Gut zu wissen",
        "st_tip_hm": "VMs musst du niemandem beibringen: Die VM im Beutel und ein Pokémon im Team, das die Attacke "
                     "lernen könnte, reichen.",
        "st_tip_levels": "Gegner haben feste Level, sie richten sich nicht nach deinem Team.",
        "st_tip_levels_a": "Die Level steigen bis zum Ende in Hoenn weiter. Es lohnt sich, das ganze Team mitzuziehen.",
        "st_tip_levels_b": "Die Level sind die der Originalspiele und fangen in jeder Region wieder unten an.",
        "st_tip_pc": "Die Regeln aus dem Menü „Herausforderungen“ kannst du an jedem PC ansehen und viele davon "
                     "nachträglich lockern.",
        "st_sec_faq": "Häufige Fragen",
        "st_g_story": "Geschichte und Regionen",
        "st_g_play": "Spielablauf",
        "st_g_pokemon": "Pokémon",
        "st_g_settings": "Regeln und Uhr",
        "st_g_tech": "Spielstand",

        "st_q_order": "In welcher Reihenfolge spiele ich die Regionen?",
        "st_a_order": "Kanto, dann Johto, dann Hoenn – alles in einem Spielstand. Jede Region hat eigene Orden, eine "
                      "eigene Liga und einen eigenen Titel. Der Abspann läuft nach dem ersten Titel in Hoenn.",
        "st_q_johto": "Die Wache am Tor von Route 22 lässt mich nicht nach Johto – warum?",
        "st_a_johto": "Dir fehlt der {gs_ball}. Du bekommst ihn nach dem Titel in Kanto von Prof. Eich in seinem Labor in "
                      "{oak_lab}.",
        "st_a_johto_a": "Mit dem {gs_ball} lässt dich die Wache im Tor am Ende von {route22} durch. Von dort geht es über "
                        "{route26} nach {elm_town}, wo Prof. Lind den {gs_ball} entgegennimmt.",
        "st_a_johto_b": "Zu Fuß geht es hier nicht nach Johto. Mit dem {gs_ball} wartet vor Prof. Eichs Labor sein Tauboss. "
                        "Sprich es an, es fliegt dich nach {elm_town}.",
        "st_a_johto_2": "Bis dahin sagt die Wache nur: {closed}",
        "st_q_hoenn": "Ich bin Champ von Johto, komme aber nicht nach Hoenn – was fehlt?",
        "st_a_hoenn": "Dir fehlt das {ticket}. Geh nach dem Titel in Prof. Eichs Labor in {oak_lab}: Dort wartet {troy} und gibt es dir. Das Schiff nach Hoenn fährt in {vermilion} und {olivine} ab. Die erste Fahrt endet auf {route104}, danach geht es zu Prof. Birk nach {birch}.",
        "st_a_hoenn_2": "Ohne Ticket sagt der Matrose: {no_ticket} Spätere Fahrten gehen direkt nach {slateport} "
                        "oder {lilycove}, sobald du dort warst.",
        "st_q_tickets": "Die Schiffe fahren nicht zur Insel von Deoxys – wie komme ich hin?",
        "st_a_tickets": "Du brauchst das {aurora}. Professor Eich gibt es dir in seinem Labor in {oak_lab}, sobald du alle Pokémon des Hoenn-Pokédex gefangen hast. Mit dem Ticket im Beutel bieten die Schiffe die {birth} als Ziel an.",
        "st_a_tickets_2": "{eon}, {mystic} und {oldmap} bekommst du im Spiel nicht. Die {frontier} erscheint im "
                          "Fahrplan erst nach dem Titel in Hoenn.",
        "st_q_map": "Wie wechsle ich auf der Karte zwischen den Regionen?",
        "st_a_map": "Die Karte im PokéCom zeigt Kanto und Johto zusammen. Sobald du in Hoenn warst, wechselst du mit Select zur Hoenn-Karte und zurück – oder indem du am unteren Rand weiter nach unten bzw. auf der Hoenn-Karte am oberen Rand weiter nach oben gehst.",
        "st_q_rival_hoenn": "Wer ist mein Rivale in Hoenn?",
        "st_a_rival_hoenn": "Maike – oder Brix, wenn du selbst Maike spielst.",
        "st_a_more_legend": "Der ganze Weg steht unter {legendaries}.",
        "st_q_leaders": "Die Arena von Vertania City ist zu, und in Fuchsania City steht jemand anderes – was ist da los?",
        "st_a_leaders": "In {fuchsia} übernimmt {janine} die Arena von {koga}, sobald du alle acht Johto-Orden hast und den Kampf gegen {hooh} oder {lugia} hinter dir hast. Du kannst sie beliebig oft herausfordern; einen Orden gibt es nicht, dafür einmalig die TM {jab}.",
        "st_a_leaders_2": "Die Arena in {viridian} bleibt nach dem Kampf gegen {giovanni} geschlossen, bis du Champ von Hoenn bist. Danach wartet dort {blue} allein auf dich – mit seinem letzten und stärksten Team. Nach dem ersten Sieg gibt er dir die TM {trick}; für jeden weiteren Kampf meldet er sich per Anruf.",
        "st_q_regions": "Wo sind Sinjoh und die Alola-Inseln aus Heart & Soul?",
        "st_a_regions": "Sie sind in Origin Jade nicht zugänglich, weil sie nicht zur Geschichte der Reise durch Kanto, Johto und Hoenn passen.",
        "st_q_suicune": "Suicune läuft mir immer wieder davon – wo kann ich es fangen?",
        "st_a_suicune": "Das gehört zur Geschichte: Du triffst {suicune} mehrmals, bevor es sich zum Kampf stellt. Fangen kannst du es erst im {tintower} (Erdgeschoss), nachdem du die Kimono-Girls besiegt hast.",
        "st_q_stars": "Was bedeuten die Sterne auf dem Trainerpass?",
        "st_a_stars": "Es gibt je einen Stern für den Titel in Kanto, Johto und Hoenn und einen für den Sieg über "
                      "{red}.",

        "st_q_rematch": "Wie funktionieren Rückkämpfe?",
        "st_a_rematch": "Über das PokéCom. Besiegte Trainer tragen sich ein und rufen an, sobald du in ihrer Region "
                        "{badges} Orden hast. Einen {seeker} gibt es nicht. Die Arenaleiter von Kanto forderst du "
                        "nach dem Titel in Kanto direkt in ihrer Arena erneut heraus.",
        "st_a_rematch_2": "Wenn dich die Anrufe stören, schalte sie in den Optionen unter „{opt}“ ab.",
        "st_q_share": "Was macht der EP-Teiler?",
        "st_a_share": "Der {share} liegt ab Spielstart eingeschaltet im Beutel. Ist er an, geht die Hälfte der "
                      "Erfahrung an die Pokémon, die gekämpft haben, die andere Hälfte wird auf das ganze Team "
                      "verteilt. Die Erfahrung wird also geteilt, nicht verdoppelt. Benutze ihn im Beutel, um ihn "
                      "aus- oder einzuschalten.",
        "st_q_hm": "Muss ich VM-Attacken beibringen?",
        "st_a_hm": "Nein. Es reicht, wenn die VM im Beutel liegt und ein Pokémon im Team die Attacke lernen könnte. Dazu "
                   "brauchst du den passenden Orden der Region. Welcher das ist, zeigt die Tabelle unter {guide}.",
        "st_a_hm_3": "Die VMs aus Kanto behältst du. Wer dir in Johto eine VM schenken würde, die du schon hast, gibt dir "
                     "ein anderes Item.",
        "st_a_hm_2": "Mit manchen Herausforderungen – etwa Nuzlocke, Teamlimit oder nur einem Typ – darf das erste "
                     "Pokémon im Team die Feldattacke auch dann einsetzen, wenn es sie nicht lernen kann.",
        "st_q_levels": "Warum sind die Pokémon in Johto und Hoenn so stark?",
        "st_a_levels": "Weil du Johto nach Kanto und Hoenn zuletzt spielst, schließen die Level dort an: Jede Region "
                       "beginnt etwa da, wo die vorige aufhört. Die Level sind fest und hängen nicht von deinem Team "
                       "ab. Zum Ausgleich gibt es je nach Region unterschiedlich viel Erfahrung. Alles dazu unter "
                       "{levels}.",
        "st_q_dex": "Wo bekomme ich die Belohnungen für den Pokédex?",
        "st_a_dex": "Bei Prof. Eich in seinem Labor in {oak_lab}. Sprich ihn an, wenn ein Regional-Pokédex "
                    "vollständig ist: {rewards}. Gezählt werden gefangene Pokémon.",
        "st_dex_row": "{region} ({n} Pokémon): {item}",
        "st_a_dex_2": "Welche Pokémon dazugehören, steht unter {completion}.",

        "st_q_daycare": "Wo sind die Pensionen?",
        "st_a_daycare": "Jede Region hat ihre eigene: {places}. Mit dem ersten Ei aus einer Pension bekommst du den "
                        "{oval}.",
        "st_a_daycare_2": "Mehr zur Zucht unter {breeding}.",
        "st_daycare_row": "{place} ({region})",
        "st_q_legend": "Ich habe ein legendäres Pokémon besiegt – ist es weg?",
        "st_a_legend": "Nein. Besiegte legendäre Pokémon kommen nach jedem Liga-Sieg zurück, geflohene nach {days} "
                       "Tageswechseln. Nur gefangen kommen sie nicht wieder.",
        "st_a_legend_2": "Wo sie zu finden sind, steht unter {legendaries}.",
        "st_q_shiny": "Wie hoch ist die Chance auf ein schillerndes Pokémon?",
        "st_a_shiny": "Normalerweise 1 zu {odds}. Im Menü „Herausforderungen“ lässt sie sich unter „{opt}“ erhöhen "
                      "({choices}). Der {charm} gibt {rolls} zusätzliche Versuche; du bekommst ihn von Prof. Eich "
                      "für den vollständigen Johto-Pokédex.",
        "st_a_shiny_2": "Mehr dazu unter {shiny}.",
        "st_q_mints": "Wo bekomme ich Minzen, um das Wesen zu ändern?",
        "st_a_mints": "Das hängt von der Einstellung „{opt}“ im Menü „Herausforderungen“ ab:",

        "st_q_time": "Wann ist Tag und wann Nacht?",
        "st_a_time": "Tag ist {d}, Nacht {n}. Vielerorts erscheinen nachts andere wilde Pokémon als am Tag.",
        "st_q_clock": "Die Uhr läuft nicht richtig – was kann ich tun?",
        "st_a_clock": "Stell im Menü „Herausforderungen“ unter „{rtc}“ auf „{fake}“ um; das geht auch später an jedem "
                      "PC. Die simulierte Uhr läuft nur, während du spielst. Ihr Tempo wählst du unter „{speed}“:",
        "st_a_clock_2": "Meldet die echte Uhr beim Start eines neuen Spiels einen Fehler, wählt das Spiel die "
                        "simulierte Uhr von selbst vor.",
        "st_a_clock_3": "Die Uhrzeit stellst du an der Wanduhr in deinem Zimmer. Das geht später an jeder Wanduhr noch einmal. "
                        "Mit L und R änderst du den Wochentag.",
        "st_q_nuzlocke": "Wann beginnen und enden die Nuzlocke-Regeln?",
        "st_a_nuzlocke": "Sie beginnen, sobald du bei Prof. Eich den Pokédex bekommst, und enden mit dem ersten "
                         "Titel in Hoenn. Die Stufen im Spiel:",
        "st_nuz_after": "Ist nach einer Niederlage niemand im Team mehr kampffähig, rückt ein Pokémon aus den Boxen nach:",
        "st_nuz_a": "Das erste lebende Pokémon aus den Boxen. Lebt keines mehr, bekommst du ein Rattfratz auf Level 1.",
        "st_nuz_b": "Nur ein Pokémon aus der Region, in der du gerade bist. Lebt dort keines mehr, bekommst du ein Rattfratz "
                    "auf Level 1.",
        "st_q_random": "Stimmen diese Seiten auch mit Zufallsmodus?",
        "st_a_random": "Nein. Alle Seiten zeigen das Spiel ohne Zufallsmodus.",
        "st_a_random_a": "Welche Pokémon im Zufallsmodus vorkommen, wählst du beim neuen Spiel unter „{pool}“. Später "
                         "ändern geht nicht:",
        "st_a_random_b": "Den Zufallsmodus gibt es hier nicht, er ist gesperrt.",
        "st_q_change": "Kann ich die Regeln nach dem Start noch ändern?",
        "st_a_change": "Ja, die meisten, an jedem PC unter {pc}. Die Grundregeln und die Einstellungen zu Uhr und "
                       "Shiny-Chance lassen sich frei ändern. Nuzlocke, Zufallsmodus, Schwierigkeit und Sonderregeln lassen "
                       "sich fast alle nur noch lockern. Fest bleiben {locked}.",

        "st_q_saves": "Kann ich meinen alten Spielstand weiterspielen?",
        "st_a_saves": "Ja, wenn er aus Version 0.9.1 oder neuer ist. Speichere vor dem Update im Spiel. Ein Savestate des "
                      "Emulators passt nicht zur neuen Version.",
        "st_a_saves_2": "Ältere Spielstände lassen sich nicht laden, dann brauchst du ein neues Spiel. „{fresh}“ gibt es "
                        "auch nur mit einem neuen Spiel.",
    },
    "en": {
        "st_keywords": "getting started faq questions help johto hoenn ticket gs ball clock save file",
        "st_lead": "The quick way into Pokémon Origin Jade: what to expect in your first hour – and answers to the "
                   "questions that come up most on the way.",
        "st_sec_first": "The first steps",
        "st_step_rules": "{b} First you choose your character on the character wheel: {chars}. After the name the "
                         "challenge menu comes up. “{recommended}” gives you the recommended rules. If you change nothing "
                         "else, Nuzlocke, the randomizer and every handicap are off. The menu itself explains what the "
                         "entries mean.",
        "st_step_journey": "{b} In the same menu you decide under “{item}”. In “{a}” you play all three regions with one "
                           "team. In “{f}” you start every region with a new starter. You cannot switch later. More about "
                           "it: {guide}.",
        "st_b_journey": "Choose your journey.",
        "st_step_home": "{b} You start in {pallet}. Mom gives you the Pokégear and the Running Shoes; the {share} "
                        "(switched on) and the {gb} are already in your Bag.",
        "st_step_oak": "{b} Prof. Oak gives you your first Pokémon and the Pokédex. If you play with Nuzlocke rules, "
                       "they apply from this moment.",
        "st_step_radio": "{b} In {viridian} the old man who shows you how to catch Pokémon unlocks the radio on your "
                         "Pokégear.",
        "st_step_go": "{b} From here Kanto runs as you know it: eight Badges, then the Pokémon League. After that you "
                      "go to Johto and finally to Hoenn.",
        "st_b_rules": "Choose your rules.", "st_b_home": "At home.", "st_b_oak": "At the lab.",
        "st_b_radio": "Pick up the radio.", "st_b_go": "Set off.",
        "st_tips_title": "Good to know",
        "st_tip_hm": "You never have to teach an HM: the HM in your Bag and a Pokémon in your party that could learn "
                     "the move are enough.",
        "st_tip_levels": "Opponents have fixed levels, they do not follow your team.",
        "st_tip_levels_a": "The levels keep climbing until the end in Hoenn. It pays to raise the whole team.",
        "st_tip_levels_b": "The levels are those of the original games and start low again in every region.",
        "st_tip_pc": "You can look at the rules of the challenge menu on any PC, and relax many of them later.",
        "st_sec_faq": "Frequently asked questions",
        "st_g_story": "Story and regions",
        "st_g_play": "Gameplay",
        "st_g_pokemon": "Pokémon",
        "st_g_settings": "Rules and clock",
        "st_g_tech": "Save file",

        "st_q_order": "In which order do I play the regions?",
        "st_a_order": "Kanto, then Johto, then Hoenn – all in one save file. Every region has its own Badges, its "
                      "own League and its own title. The credits roll after the first title in Hoenn.",
        "st_q_johto": "The guard at the Route 22 gate will not let me through to Johto – why?",
        "st_a_johto": "You need the {gs_ball}. Prof. Oak gives it to you in his lab in {oak_lab} after the title in Kanto.",
        "st_a_johto_a": "With the {gs_ball} the guard in the gate at the end of {route22} lets you through. From there "
                        "{route26} leads to {elm_town}, where Prof. Elm takes the {gs_ball}.",
        "st_a_johto_b": "You cannot walk to Johto here. With the {gs_ball}, Prof. Oak's Pidgeot waits in front of his lab. "
                        "Talk to it and it flies you to {elm_town}.",
        "st_a_johto_2": "Until then the guard only says: {closed}",
        "st_q_hoenn": "I am Champion of Johto but cannot travel to Hoenn – what is missing?",
        "st_a_hoenn": "You are missing the {ticket}. After the title, go to Prof. Oak's lab in {oak_lab}: {troy} is waiting there and gives it to you. The ship to Hoenn leaves from {vermilion} and {olivine}. The first crossing ends on {route104}; from there you go to Prof. Birch in {birch}.",
        "st_a_hoenn_2": "Without a ticket the sailor says: {no_ticket} Later crossings go straight to {slateport} "
                        "or {lilycove} once you have been there.",
        "st_q_tickets": "The ships do not sail to Deoxys' island – how do I get there?",
        "st_a_tickets": "You need the {aurora}. Professor Oak gives it to you in his lab in {oak_lab} once you have caught every Pokémon of the Hoenn Pokédex. With the ticket in your Bag the ships offer {birth} as a destination.",
        "st_a_tickets_2": "You cannot get the {eon}, the {mystic} or the {oldmap} in the game. The {frontier} only "
                          "appears on the timetable after the title in Hoenn.",
        "st_q_map": "How do I switch between the regions on the map?",
        "st_a_map": "The PokéGear map shows Kanto and Johto together. Once you have been to Hoenn, press Select to switch to the Hoenn map and back – or move further down at the bottom edge, and further up at the top edge of the Hoenn map.",
        "st_q_rival_hoenn": "Who is my rival in Hoenn?",
        "st_a_rival_hoenn": "May – or Brendan if you play as May yourself.",
        "st_a_more_legend": "The whole way is described under {legendaries}.",
        "st_q_leaders": "The Viridian City Gym is closed and someone else is in the Fuchsia City Gym – what happened?",
        "st_a_leaders": "In {fuchsia}, {janine} takes over the Gym from {koga} once you have all eight Johto Badges and the battle against {hooh} or {lugia} is behind you. You can challenge her as often as you like; there is no Badge, but once the TM {jab}.",
        "st_a_leaders_2": "The Gym in {viridian} stays closed after the battle against {giovanni} until you are Champion of Hoenn. Then {blue} waits there alone – with his last and strongest team. After the first win he gives you the TM {trick}; he calls you for every further battle.",
        "st_q_regions": "Where are Sinjoh and the Alola islands from Heart & Soul?",
        "st_a_regions": "They cannot be visited in Origin Jade because they do not fit the story of the journey through Kanto, Johto and Hoenn.",
        "st_q_suicune": "Suicune keeps running away from me – where can I catch it?",
        "st_a_suicune": "That is part of the story: you meet {suicune} several times before it stays to battle. You can only catch it in the {tintower} (ground floor), after you have defeated the Kimono Girls.",
        "st_q_stars": "What do the stars on the Trainer Card mean?",
        "st_a_stars": "There is one star each for the title in Kanto, Johto and Hoenn, and one for beating {red}.",

        "st_q_rematch": "How do rematches work?",
        "st_a_rematch": "Through the Pokégear. Trainers you beat register themselves and call once you have {badges} "
                        "Badges in their region. There is no {seeker}. The Kanto Gym Leaders can be challenged again "
                        "right in their Gyms after the title in Kanto.",
        "st_a_rematch_2": "If the calls bother you, turn them off in the options under “{opt}”.",
        "st_q_share": "What does the Exp. Share do?",
        "st_a_share": "The {share} is in your Bag, switched on, from the start. While it is on, half of the "
                      "experience goes to the Pokémon that fought and the other half is spread over the whole "
                      "party. So experience is shared, not doubled. Use it in the Bag to turn it off or on.",
        "st_q_hm": "Do I have to teach HM moves?",
        "st_a_hm": "No. It is enough to have the HM in your Bag and a Pokémon in your party that could learn the move. You "
                   "also need the right Badge of the region. The table under {guide} shows which one.",
        "st_a_hm_3": "You keep the HMs from Kanto. People in Johto who would hand you an HM you already own give you another "
                     "item instead.",
        "st_a_hm_2": "With some challenges – Nuzlocke, a party limit or a single type, for example – the first "
                     "Pokémon in your party may use the field move even if it cannot learn it.",
        "st_q_levels": "Why are the Pokémon in Johto and Hoenn so strong?",
        "st_a_levels": "Because you play Johto after Kanto and Hoenn last, the levels there carry on: each region "
                       "starts roughly where the one before ends. The levels are fixed and do not depend on your "
                       "team. To balance that, each region gives a different amount of experience. Everything about "
                       "it is under {levels}.",
        "st_q_dex": "Where do I get the Pokédex rewards?",
        "st_a_dex": "From Prof. Oak at his lab in {oak_lab}. Talk to him when a regional Pokédex is complete: "
                    "{rewards}. Caught Pokémon are what counts.",
        "st_dex_row": "{region} ({n} Pokémon): {item}",
        "st_a_dex_2": "Which Pokémon belong to each is listed under {completion}.",

        "st_q_daycare": "Where are the Day Cares?",
        "st_a_daycare": "Every region has its own: {places}. With the first Egg from a Day Care you get the {oval}.",
        "st_a_daycare_2": "More about breeding under {breeding}.",
        "st_daycare_row": "{place} ({region})",
        "st_q_legend": "I knocked out a legendary Pokémon – is it gone?",
        "st_a_legend": "No. Legendary Pokémon you knocked out come back after every League victory, ones that fled "
                       "after {days} changes of day. Only caught ones never return.",
        "st_a_legend_2": "Where to find them is listed under {legendaries}.",
        "st_q_shiny": "What are the odds of a Shiny Pokémon?",
        "st_a_shiny": "Normally 1 in {odds}. In the challenge menu you can raise them under “{opt}” ({choices}). "
                      "The {charm} gives {rolls} extra tries; Prof. Oak gives it to you for the complete Johto "
                      "Pokédex.",
        "st_a_shiny_2": "More under {shiny}.",
        "st_q_mints": "Where do I get Mints to change a nature?",
        "st_a_mints": "That depends on the setting “{opt}” in the challenge menu:",

        "st_q_time": "When is it day and when is it night?",
        "st_a_time": "Day is {d}, night is {n}. In many places different wild Pokémon appear at night.",
        "st_q_clock": "The clock does not run properly – what can I do?",
        "st_a_clock": "Switch “{rtc}” in the challenge menu to “{fake}”; that also works later on any PC. The "
                      "simulated clock only runs while you play. You choose its speed under “{speed}”:",
        "st_a_clock_2": "If the real clock reports an error when a new game starts, the game selects the simulated "
                        "clock by itself.",
        "st_a_clock_3": "You set the time at the wall clock in your room. You can do that again later at any wall clock. L and R "
                        "change the weekday.",
        "st_q_nuzlocke": "When do the Nuzlocke rules start and end?",
        "st_a_nuzlocke": "They start as soon as Prof. Oak gives you the Pokédex and end with the first title in "
                         "Hoenn. The levels in the game:",
        "st_nuz_after": "If nobody in your party can fight after a defeat, a Pokémon from the Boxes steps in:",
        "st_nuz_a": "The first living Pokémon from the Boxes. If none is left, you get a level 1 Rattata.",
        "st_nuz_b": "Only a Pokémon from the region you are in. If none of them is left, you get a level 1 Rattata.",
        "st_q_random": "Are these pages right with the randomizer on?",
        "st_a_random": "No. All pages describe the game without the randomizer.",
        "st_a_random_a": "Which Pokémon the randomizer uses is set under “{pool}” when you start a new game. You cannot "
                         "change it later:",
        "st_a_random_b": "There is no randomizer here, it is locked.",
        "st_q_change": "Can I still change the rules after starting?",
        "st_a_change": "Yes, most of them, on any PC under {pc}. The basic rules and the settings for the clock and the "
                       "shiny odds can be changed freely. Nuzlocke, the randomizer, difficulty and special rules can almost "
                       "all only be relaxed. {locked} stay as they are.",

        "st_q_saves": "Can I keep playing my old save file?",
        "st_a_saves": "Yes, if it is from version 0.9.1 or newer. Save inside the game before you update. A savestate of "
                      "the emulator does not fit the new version.",
        "st_a_saves_2": "Older save files cannot be loaded, then you need a new game. “{fresh}” also needs a new game.",
    },
}

OPTION_CALLS = "Anrufe"
DEX_KINDS = {"HasAllKantoMons": ("Kanto", "kanto"), "HasAllJohotoMons": ("Johto", "johto"),
             "HasAllHoennMons": ("Hoenn", "hoenn")}


def _characters(lang):
    """Names of the playable characters in the order of the selection (gPlayerCharacterInfo,
    src/player_character.c; the English names are written in capitals there)."""
    import re
    src = F.raw("src/player_character.c")
    pairs = re.findall(r'#if GERMAN\s*\.name = COMPOUND_STRING\("([^"]+)"\),\s*#else\s*'
                       r'\.name = COMPOUND_STRING\("([^"]+)"\),', src)
    if len(pairs) < 2:
        raise F.TU.DataError("src/player_character.c: character names not found")
    return [de if lang == "de" else en.title() for de, en in pairs]


def _pins():
    F.require("data/maps/Route25_SeaCottage_Frlg/scripts.inc",
              r"giveitem_msg Route25_SeaCottage_Text_ReceivedSSTicketFromBill, ITEM_SS_TICKET")
    F.require("src/data/items.h", r"// Origin Jade: not obtainable, kept so the item ids don't shift.\n\s*\[ITEM_VS_SEEKER\]")
    F.require("src/save.c", r"status = SAVE_STATUS_OUTDATED;")
    F.require("src/new_game.c", r"if \(RtcGetErrorStatus\(\) & RTC_ERR_FLAG_MASK\)\n\s*"
                                r"gSaveblock3\.challengeSettings\.tx_Features_RTCType = 1;")
    F.require("data/scripts/cable_club.inc", r"setvar VAR_DISTRIBUTE_EON_TICKET, 0")
    F.require("src/field_specials.c", r"if \(!VarGet\(VAR_DISTRIBUTE_EON_TICKET\)\)")
    for p in glob.glob(repo_path("data", "maps", "*", "scripts.inc")):
        with open(p, encoding="utf-8") as f:
            if re.search(r"^\s*giveitem\w*\s+ITEM_(EON_TICKET|MYSTIC_TICKET|OLD_SEA_MAP|VS_SEEKER)\b", f.read(), re.M):
                raise F.TU.DataError("%s gives an event ticket or the Vs. Seeker: review the FAQ" % p)
    F.require("src/legendaries_oj.c", r"//   knocked out: back after every league win")
    F.require("src/legendaries_oj.c", r"//   caught: never again")
    lab = "data/maps/PalletTown_ProfessorOaksLab_Frlg/scripts.inc"
    F.require(lab, r"setflag FLAG_START_NUZLOCKE")
    home = "data/maps/PalletTown_PlayersHouse_1F_Frlg/scripts.inc"
    F.require(home, r"setflag FLAG_SYS_POKENAV_GET\n\tsetflag FLAG_HAS_MATCH_CALL")
    F.require(home, r"setflag FLAG_RECEIVED_RUNNING_SHOES")
    F.require("data/maps/ViridianCity_Frlg/scripts.inc", r"setflag FLAG_ENABLE_RADIO")
    F.require("data/scripts/new_game.inc", r"^\tadditem ITEM_EXP_SHARE$")
    F.require("data/scripts/new_game.inc", r"^\tadditem ITEM_GB_PLAYER$")
    F.require("data/scripts/new_game.inc", r"^\tsetflag FLAG_EXP_SHARE_ENABLED$")
    F.require("src/wallclock.c", r"if \(JOY_NEW\(R_BUTTON\)\)\s*\{\s*tWeekday =")
    F.require("data/scripts/players_house.inc", r"PlayersHouse_2F_Text_SetClockQuestion, MSGBOX_YESNO")
    F.require("data/maps/IlexForest_hns/scripts.inc", r"IlexForest_EventScript_HasCut::")
    F.require("src/battle_script_commands.c", r"\*exp = SAFE_DIV\(calculatedExp / 2, viaSentIn\);")
    F.require("src/scrcmd.c", r"CheckBagHasItem\(itemId, 1\)")
    F.require("data/scripts/day_care.inc", r"call_if_unset FLAG_RECEIVED_OVAL_CHARM, DayCare_EventScript_GiveOvalCharm")
    F.require("src/oak_speech_hns.c", r"static void Task_NewGameHnsSpeech_ChallengeMenu\(u8 taskId\)[\s\S]*?"
                                      r"static void Task_NewGameHnsSpeech_WhatsYourName\(u8 taskId\)")
    HC.check_mirror()


def _choice_list(item):
    return H.ul(["%s – %s" % (U.b(H.esc(c.name)), H.esc(c.desc)) for c in item.choices])


def _first(ctx):
    t = ctx.t
    mode = X.challenge(ctx, "TAB_MODE", "ITEM_MODE_GAMEMODE")

    def b(key):
        return U.b(H.esc(t(key)))
    steps = H.steps([
        U.fmt(ctx, "st_step_rules", b=b("st_b_rules"), recommended=H.esc(mode.choices[0].name),
              chars=U.join(ctx, [H.esc(n) for n in _characters(ctx.lang)], "or"),
              settings=U.page(ctx, "game/settings")),
        U.fmt(ctx, "st_step_journey", b=b("st_b_journey"), item=H.esc(FR.menu_names(ctx.lang)[1]), a=H.esc(FV.name(ctx, False)),
              f=H.esc(FV.name(ctx)), guide=FV.guide_link(ctx)),
        U.fmt(ctx, "st_step_home", b=b("st_b_home"), pallet=U.place(ctx, "PalletTown_PlayersHouse_1F_Frlg"),
              share=U.item(ctx, "ITEM_EXP_SHARE"), gb=U.item(ctx, "ITEM_GB_PLAYER")),
        U.fmt(ctx, "st_step_oak", b=b("st_b_oak")),
        U.fmt(ctx, "st_step_radio", b=b("st_b_radio"), viridian=U.place(ctx, "ViridianCity_Frlg")),
        U.fmt(ctx, "st_step_go", b=b("st_b_go")),
    ])
    tips = H.callout(ctx, "tip", H.ul([U.fmt(ctx, "st_tip_hm"), U.fmt(ctx, "st_tip_pc"), U.fmt(ctx, "st_tip_levels")])
                     + FV.both(ctx, U.fmt(ctx, "st_tip_levels_a"), U.fmt(ctx, "st_tip_levels_b")), title=t("st_tips_title"))
    return steps + tips


def _faq(ctx):
    t = ctx.t
    lang = ctx.lang
    k2j, j2h = P.kanto_to_johto(lang), P.johto_to_hoenn(lang)
    lab = U.place(ctx, "PalletTown_ProfessorOaksLab_Frlg")
    ticket = U.item(ctx, "ITEM_HOENN_TICKET")
    gs, elm = U.item(ctx, "ITEM_GS_BALL"), U.place(ctx, "NewBarkTown_Lab_hns")
    vermilion, olivine = U.place(ctx, "VermilionCity_PortInside_Frlg"), U.place(ctx, "OlivineCity_PortInside_hns")
    slateport, lilycove = U.place(ctx, "MAP_SLATEPORT_CITY_HARBOR"), U.place(ctx, "MAP_LILYCOVE_CITY_HARBOR")
    troy = H.esc(j2h["troy"])
    settings_link = U.page(ctx, "game/settings")

    def more(key, path, name):
        """A closing sentence that links another page; left out while that page does not exist."""
        return U.p(ctx, key, **{name: U.page(ctx, path)}) if ctx.url(path) else ""

    # ---- story and regions
    story = [
        ("johto", t("st_q_johto"),
         U.p(ctx, "st_a_johto", oak_lab=lab, gs_ball=gs)
         + FV.both(ctx, U.fmt(ctx, "st_a_johto_a", gs_ball=gs, route22=U.place(ctx, "MAP_ROUTE22"),
                              route26=U.place(ctx, "MAP_ROUTE26NORTH_HNS"), elm_town=elm)
                   + " " + U.fmt(ctx, "st_a_johto_2", closed=U.quote(ctx, k2j["gate_closed"])),
                   U.fmt(ctx, "st_a_johto_b", gs_ball=gs, elm_town=elm))),
        ("hoenn", t("st_q_hoenn"),
         U.p(ctx, "st_a_hoenn", oak_lab=lab, troy=troy, ticket=ticket, vermilion=vermilion, olivine=olivine,
             route104=U.place(ctx, "MAP_ROUTE104"), birch=U.place(ctx, "MAP_LITTLEROOT_TOWN_PROFESSOR_BIRCHS_LAB"))
         + U.p(ctx, "st_a_hoenn_2", no_ticket=U.quote(ctx, j2h["no_ticket"]), slateport=slateport, lilycove=lilycove)),
        ("deoxys", t("st_q_tickets"),
         U.p(ctx, "st_a_tickets", aurora=U.item(ctx, "ITEM_AURORA_TICKET"), oak_lab=lab,
             birth=U.mapsec(ctx, "MAPSEC_BIRTH_ISLAND"))
         + more("st_a_more_legend", "guides/legendaries", "legendaries")),
    ]
    if not any(const == "ITEM_AURORA_TICKET" for _check, const, _ in HC.oak_rewards()):
        raise F.TU.DataError("the Aurora Ticket is no longer a Pokédex reward: review the FAQ")

    # the gyms of Viridian City and Fuchsia City change hands (data/scripts/pokemon_league.inc)
    F.require("data/scripts/pokemon_league.inc",
              r"PokemonLeague_EventScript_CheckLeagueChanged::\s*specialvar VAR_RESULT, CountJohtoBadges\s*"
              r"goto_if_lt VAR_RESULT, 8, \w+\s*goto_if_lt VAR_ECRUTEAK_CITY_THEATER, 8,")
    for d in ("TinTower_RoofDay_hns", "WhirlIslands_LugiaChamber_hns"):
        F.require("data/maps/%s/scripts.inc" % d, r"setvar VAR_ECRUTEAK_CITY_THEATER, 8")
    F.require("data/maps/FuchsiaCity_Gym_Frlg/scripts.inc",
              r"goto_if_eq VAR_RESULT, TRUE, FuchsiaCity_Gym_EventScript_SetJanineLeader")
    F.require("data/maps/FuchsiaCity_Gym_Frlg/scripts.inc", r"FLAG_GOT_TM_POISON_JAB_FROM_JANINE")
    # Viridian City: closed after Giovanni until the Hoenn title, then Blue's final battle
    viridian_gym = "data/maps/ViridianCity_Gym_Frlg/scripts.inc"
    F.require(viridian_gym, r"goto_if_eq VAR_RESULT, 2, ViridianCity_Gym_EventScript_SetBlueLeader")
    F.require(viridian_gym, r"goto_if_unset FLAG_IS_HOENN_CHAMPION, ViridianCity_Gym_EventScript_BlueClosed")
    F.require(viridian_gym, r"trainerbattle_no_intro TRAINER_BLUE_FINAL_HNS")
    F.require(viridian_gym, r"specialvar VAR_RESULT, IsBossRematchReady")
    F.require(viridian_gym, r"giveitem ITEM_TM_TRICK_ROOM")
    F.require("data/maps/ViridianCity_Frlg/scripts.inc", r"ViridianCity_EventScript_GymClosed::")
    story.append(("gyms", t("st_q_leaders"),
                  U.p(ctx, "st_a_leaders", fuchsia=U.place(ctx, "FuchsiaCity_Gym_Frlg"),
                      hooh=U.species(ctx, "SPECIES_HO_OH"), lugia=U.species(ctx, "SPECIES_LUGIA"),
                      koga=U.trainer(ctx, "TRAINER_LEADER_KOGA"), janine=U.trainer(ctx, "TRAINER_JANINE_HNS"),
                      jab=U.move(ctx, "MOVE_POISON_JAB"))
                  + U.p(ctx, "st_a_leaders_2", viridian=U.place(ctx, "ViridianCity_Gym_Frlg"),
                        giovanni=U.trainer(ctx, "TRAINER_LEADER_GIOVANNI"),
                        blue=U.trainer(ctx, "TRAINER_BLUE_FINAL_HNS"), trick=U.move(ctx, "MOVE_TRICK_ROOM"))))
    from gamedata import maps as _maps
    if not (_maps.locked_mapsec("MAPSEC_MELEMELE_ISLAND") and _maps.locked_mapsec("MAPSEC_SINJOH_RUINS")):
        raise F.TU.DataError("Sinjoh or Alola is no longer closed: review the FAQ")
    story.append(("sinjoh", t("st_q_regions"), U.p(ctx, "st_a_regions")))
    stars = HC.stars()
    # map switch and Hoenn rival as the code handles them
    F.require("src/region_map.c", r"if \(hoennKnown && JOY_NEW\(SELECT_BUTTON\)\)")
    F.require("src/region_map.c", r"JOY_HELD\(DPAD_DOWN\) && sRegionMap->cursorPosY >= MAPCURSOR_Y_MAX")
    F.require("src/region_map.c", r"JOY_HELD\(DPAD_UP\) && sRegionMap->cursorPosY <= MAPCURSOR_Y_MIN")
    story.append(("map", t("st_q_map"), U.p(ctx, "st_a_map")))
    F.require("src/player_character.c",
              r"bool8 IsHoennRivalBrendan\(void\)\s*\{\s*return GetPlayerCharacter\(\) == PLAYER_CHARACTER_MAY;")

    # ---- gameplay
    rewards = []
    for check, const, _flag in HC.oak_rewards():
        region, kind = DEX_KINDS[check]
        rewards.append(U.fmt(ctx, "st_dex_row", region=H.esc(U.region_name(ctx, region)),
                             n=len(HC.dex_required(kind, lang)), item=U.item(ctx, const)))
    if len(rewards) != 3:
        raise F.TU.DataError("Pokédex rewards changed: review the FAQ")
    play = [
        ("rematch", t("st_q_rematch"),
         U.p(ctx, "st_a_rematch", badges=F.C("OW_REMATCH_BADGE_COUNT"), seeker=H.esc(U.item_obj(ctx, "ITEM_VS_SEEKER").name))
         + U.p(ctx, "st_a_rematch_2",
               opt=H.esc(X.option(ctx, OPTION_CALLS).name))),
        ("exp-share", t("st_q_share"), U.p(ctx, "st_a_share", share=U.item(ctx, "ITEM_EXP_SHARE"))),
        ("hm", t("st_q_hm"), U.p(ctx, "st_a_hm", guide=FV.guide_link(ctx, frag="hms")) + U.p(ctx, "st_a_hm_3") + U.p(ctx, "st_a_hm_2")),
        ("pokedex-rewards", t("st_q_dex"), U.p(ctx, "st_a_dex", oak_lab=lab, rewards="; ".join(rewards))
         + more("st_a_dex_2", "guides/completion", "completion")),
    ]

    # ---- Pokémon
    daycares = B.daycares(lang)
    if sorted(m.region for m in daycares) != ["Hoenn", "Johto", "Kanto"]:
        raise F.TU.DataError("Day Cares changed: review the FAQ")
    places = U.join(ctx, [U.fmt(ctx, "st_daycare_row", place=U.place(ctx, m), region=H.esc(U.region_name(ctx, m.region)))
                          for m in daycares])
    shiny_opt = X.challenge(ctx, "TAB_FEATURES", "ITEM_FEATURES_SHINY_CHANCE")
    odds = WS.odds_table()
    if [65536 // o for o in odds] != [int(c.name) for c in shiny_opt.choices]:
        raise F.TU.DataError("shiny odds and the menu choices differ: review the FAQ")
    if not any(check == "HasAllJohotoMons" and const == "ITEM_SHINY_CHARM" for check, const, _ in HC.oak_rewards()):
        raise F.TU.DataError("the Shiny Charm is no longer the Johto Pokédex reward: review the FAQ")
    mints = X.challenge(ctx, "TAB_MODE", "ITEM_MODE_MINTS")
    pokemon = [
        ("legendary", t("st_q_legend"), U.p(ctx, "st_a_legend", days=F.C("FLEE_COOLDOWN_DAYS", "src/legendaries_oj.c"))
         + more("st_a_legend_2", "guides/legendaries", "legendaries")),
        ("suicune", t("st_q_suicune"), U.p(ctx, "st_a_suicune", suicune=U.species(ctx, "SPECIES_SUICUNE"),
                                           tintower=U.place(ctx, "TinTower_1F_hns"))
         + more("st_a_more_legend", "guides/legendaries", "legendaries")),
        ("mints", t("st_q_mints"), U.p(ctx, "st_a_mints", opt=H.esc(mints.name)) + _choice_list(mints)),
    ]

    # ---- rules and clock
    hours = [H.esc(X.hours_text(ctx, h)) for h in X.day_hours()]
    rtc = X.challenge(ctx, "TAB_FEATURES", "ITEM_FEATURES_RTC_TYPE")
    speed = X.challenge(ctx, "TAB_FEATURES", "ITEM_FEATURES_RTC_SPEED")
    nuz = X.challenge(ctx, "TAB_NUZLOCKE", "ITEM_NUZLOCKE_NUZLOCKE")
    pc_entry = X.pc_entry(ctx)
    F.require("src/nuzlocke.c", r"NuzlockeRefillParty\(IsFreshRegionsMode\(\)\);")
    pool = X.challenge(ctx, "TAB_RANDOMIZER", "ITEM_RANDOM_POOL")
    candy = X.challenge(ctx, "TAB_DIFFICULTY", "ITEM_DIFFICULTY_RARE_CANDY")
    locks = set(re.findall(r"\+ (ITEM_\w+)\]\s*= LOCK_FULL", F.raw("src/challenge_menu.c")))
    if locks != {"ITEM_MODE_JOURNEY", "ITEM_RANDOM_POOL", "ITEM_DIFFICULTY_RARE_CANDY"}:
        raise F.TU.DataError("rules that cannot be changed: %s, review the FAQ" % sorted(locks))
    settings = [
        ("rules", t("st_q_change"), U.p(ctx, "st_a_change", pc=U.quote(ctx, pc_entry), settings=settings_link,
                                         locked=U.join(ctx, [U.quote(ctx, x) for x in (FR.menu_names(lang)[1], pool.name,
                                                                                      candy.name)]))),
        ("clock", t("st_q_clock"), U.p(ctx, "st_a_clock", rtc=H.esc(rtc.name), fake=H.esc(rtc.choices[1].name),
                                       speed=H.esc(speed.name)) + _choice_list(speed) + U.p(ctx, "st_a_clock_3") + U.p(ctx, "st_a_clock_2")),
        ("nuzlocke", t("st_q_nuzlocke"), U.p(ctx, "st_a_nuzlocke") + _choice_list(nuz)
         + U.p(ctx, "st_nuz_after") + FV.both(ctx, U.fmt(ctx, "st_nuz_a"), U.fmt(ctx, "st_nuz_b"))),
        ("randomizer", t("st_q_random"), U.p(ctx, "st_a_random") + FV.both(
            ctx, U.fmt(ctx, "st_a_random_a", pool=H.esc(pool.name)) + " " + " ".join(
                "%s: %s" % (U.b(H.esc(c.name)), H.esc(c.desc)) for c in pool.choices), U.fmt(ctx, "st_a_random_b"))),
        ("saves", t("st_q_saves"), U.p(ctx, "st_a_saves") + U.p(ctx, "st_a_saves_2", fresh=H.esc(FV.name(ctx)))),
    ]

    groups = (("story", story), ("play", play), ("pokemon", pokemon), ("settings", settings))
    return "".join(H.sub(t("st_g_" + key), U.faq(items), id="faq-" + key) for key, items in groups)


def render(ctx):
    t = ctx.t
    ctx.begin(PATH)
    _pins()
    ctx.todo("game/start: which emulators run the game's real-time clock correctly is not something the "
             "source says; the FAQ only explains the simulated clock.")
    body = [
        H.section(t("st_sec_first"), _first(ctx), id="first"),
        H.section(t("st_sec_faq"), _faq(ctx), id="faq"),
    ]
    ctx.end("".join(body), lead=H.esc(t("st_lead")), description=t("st_lead"))
