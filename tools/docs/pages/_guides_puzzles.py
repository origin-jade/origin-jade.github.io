"""Puzzles (guides/puzzles): the switch room under Goldenrod, the sliding puzzles of the Ruins
of Alph, the Rocket hideout in Mahogany and the caves of the Regis.

Sources: the map scripts and map.json files of the rooms, src/braille_puzzles.c,
src/data/sliding_puzzles.h and the puzzle pictures in graphics/sliding_puzzle/puzzles.
Every sentence that describes a solution is pinned with F.require, so a change in the game
stops the build.
"""
import json
from collections import deque
import os
import re

from common import html as H
from gamedata import hand_facts as F, repo_path
from pages import _game_util as U

PATH = "guides/puzzles"

S = {
    "de": {
        "pz_lead": "Die Lösungen der Rätsel, an denen man in Origin Jade hängen bleiben kann.",
        "pz_sec_goldenrod": "Schalter im Untergrund von Dukatia City",
        "pz_gr_1": "Im Schalterraum von {place} öffnen drei Schalter an der oberen Wand den Weg. Drück sie von "
                   "links nach rechts: zuerst den linken, dann den mittleren, zuletzt den rechten.",
        "pz_gr_2": "Hast du dich vertan, verlass den Raum und komm wieder herein. Dann sind alle Schalter wieder "
                   "aus. Ist das Rätsel einmal gelöst, bleibt der Weg offen.",
        "pz_sec_alph": "Schiebepuzzles in den Alph-Ruinen",
        "pz_alph_1": "In den vier Kammern der {place} liegt je ein Schiebepuzzle. Ist das Bild fertig, öffnet "
                     "sich ein Loch im Boden, und unten wartet eine Belohnung.",
        "pz_alph_2": "Außerdem sitzt an der Rückwand jeder Kammer ein Sensor. Hast du das abgebildete Pokémon "
                     "dabei und untersuchst ihn, öffnet sich eine Geheimtür zu einem Nebenraum mit weiteren "
                     "Items. Das Pokémon muss nur irgendwo im Team sein, nicht an erster Stelle, und das "
                     "Puzzle muss dafür nicht gelöst sein.",
        "pz_solution": "Lösung",
        "pz_below": "Unten",
        "pz_sensor": "Sensor",
        "pz_sensor_mon": "{mon} irgendwo im Team",
        "pz_room": "Hinter der Geheimtür",
        "pz_sec_rocket": "Rocket-Versteck",
        "pz_rh_1": "Im ersten Untergeschoss ({place}) schlagen die Statuen Alarm, wenn du an ihnen "
                   "vorbeigehst. Einer der Computer dort ist ein Schalter, der sie abschaltet.",
        "pz_rh_2": "Die Tür im dritten Untergeschoss braucht zwei Passwörter. Besiege dort {a} und {b} und sprich "
                   "beide danach noch einmal an. Erst dann verraten sie das Passwort.",
        "pz_sec_regi": "Regirock, Regice und Registeel",
        "pz_regi_0": "Zuerst müssen die drei Höhlen offen sein. Das steht bei {legendaries}.",
        "pz_regi_rock": "{mon} in {place}: Stell dich mittig vor die Inschrift, geh zwei Felder nach links und "
                        "zwei nach unten und setz dort {move} ein.",
        "pz_regi_ice": "{mon} in {place}: Lies die Inschrift. Lauf dann direkt an der Wand entlang einmal ganz "
                       "um die Höhle und stell dich wieder mittig vor die Inschrift. Ein Schritt neben den Weg, "
                       "und du musst die Inschrift erneut lesen.",
        "pz_regi_steel": "{mon} in {place}: Stell dich mittig vor die Inschrift, geh vier Felder nach unten in "
                         "die Mitte der Höhle und setz dort {move} ein.",
        "pz_legendaries": "Legendäre Pokémon",
        "pz_grunt_f": "die Rüpelin",
        "pz_sec_ilex": "Porenta im Steineichenwald",
        "pz_ilex_1": "Das {mon} im {place} versperrt einen schmalen Gang und läuft vor dir weg. So bringst du es "
                     "zurück zum Lehrling:",
        "pz_ilex_s1": "Sprich es von unten an (1). Es läuft nach oben weg.",
        "pz_ilex_s2": "Geh ihm nach und sprich es von oben an (2). Es läuft zurück zu seinem Startplatz.",
        "pz_ilex_s3": "Jetzt stehst du oberhalb. Sprich es dort von oben an (3). Es läuft nach links unten.",
        "pz_ilex_s4": "Sprich es dort von unten an (4). Es läuft zum Lehrling.",
        "pz_ilex_2": "Ist es woandershin gelaufen, sprich es von oben an. So kommt es wieder zum Startplatz zurück.",
        "pz_sec_radio": "Quiz im Radioturm",
        "pz_radio_1": "Die Dame am Empfang des Radioturms in {place} stellt fünf Fragen. Wer alle richtig beantwortet, bekommt "
                      "den {item}. Die richtigen Antworten:",
        "pz_yes": "Ja",
        "pz_no": "Nein",
        "pz_sec_dragon": "Prüfung im Drachenschrein",
        "pz_dragon_1": "Im Schrein der {place} prüft dich der Älteste mit fünf Fragen. Beantwortest du alle ohne "
                       "Fehler, ist das {mon}, das er dir danach schenkt, schillernd und kann {move} (siehe {gifts}). "
                       "Richtig sind:",
        "pz_or": "{a} oder {b}",
        "pz_gifts": "Geschenke",
        "pz_red": "Rot",
        "pz_blue": "Blau",
        "pz_cap_ilex": "Rot: hier stehen und Porenta ansprechen, in der Reihenfolge 1 bis 4. Blau: wo Porenta dabei steht.",
        "pz_cap_gr": "Die Schalter in der Reihenfolge 1, 2, 3.",
        "pz_cap_rh1": "Rot: die Computer mit dem Schalter.",
        "pz_cap_rh3": "Rot: die beiden Rüpel mit den Passwörtern. Blau: die Tür.",
        "pz_cap_rock": "Rot 1: vor der Inschrift. Rot 2: hier {move} einsetzen.",
        "pz_cap_ice": "Gelb: die Felder der Runde, die du laufen musst. Rot: Start und Ziel vor der Inschrift.",
        "pz_cap_steel": "Rot 1: vor der Inschrift. Rot 2: hier {move} einsetzen.",
        "pz_sec_vermilion": "Mülleimer in der Arena von Orania City",
        "pz_vm_1": "In der Arena von {place} öffnen zwei Schalter in den Mülleimern die Stromschranke. Der erste "
                   "liegt in einem zufälligen Eimer. Der zweite liegt immer in einem direkt angrenzenden Eimer: oben, "
                   "unten, links oder rechts davon. Greifst du beim zweiten daneben, werden beide neu versteckt.",
        "pz_sec_saffron": "Teleporter in der Arena von Saffronia City",
        "pz_sf_1": "In der Arena von {place} bringen dich Teleporter von Raum zu Raum. Der kürzeste Weg zu "
                   "{leader} führt über {n} Teleporter.",
        "pz_cap_sf": "Rot: die Teleporter in dieser Reihenfolge betreten. Blau: {leader}.",
        "pz_sec_seafoam": "Strömung in den Seeschauminseln",
        "pz_sf2_1": "Auf den unteren Ebenen von {place} reißt dich die Strömung mit. Schieb auf der Ebene darüber "
                    "mit {strength} zwei Felsbrocken in die Löcher. Sie fallen ins Wasser darunter, und sobald zwei "
                    "Brocken dort liegen, hört die Strömung auf.",
        "pz_sec_mansion": "Statuen in der Pokémon-Villa",
        "pz_ms_1": "Die Statuen in {place} sind Schalter. Jeder Druck öffnet einen Teil der Türen und schließt die "
                   "anderen, auf allen Etagen zugleich. Probier an jeder Tür, die zu ist, die nächste Statue.",
        "pz_ms_2": "Der {skey} liegt im Keller. Ohne ihn bleibt die Arena auf der {island} zu.",
        "pz_cap_ms": "Keller. Rot: der {skey}. Blau: die Statuen.",
        "pz_sec_cinnabar": "Quiz in der Arena der Zinnoberinsel",
        "pz_cb_1": "In der Arena der {place} stehen Quizautomaten vor den Türen. Die richtigen Antworten:",
        "pz_sec_mauville": "Schranken in der Arena von Malvenfroh City",
        "pz_mv_1": "In der Arena von {place} schalten die Schalter am Boden die Stromschranken um. Jeder Tritt "
                   "öffnet die geschlossenen und schließt die offenen. Stell dich auf einen Schalter, sobald eine "
                   "Schranke den Weg versperrt.",
        "pz_sec_newmauville": "Neu Malvenfroh",
        "pz_nm_1": "In {place} öffnen der blaue und der grüne Schalter jeweils andere Schranken. Der rote Schalter "
                   "ganz hinten schaltet den Generator ab.",
        "pz_sec_ship": "Schiffswrack",
        "pz_sh_1": "Den {storage} findest du im Kapitänsbüro. Er öffnet den Lagerraum im Untergeschoss.",
        "pz_sh_2": "Unter Wasser liegt ein verstecktes Deck mit sechs Räumen ({place}). Die Räume 3 und 5 sind offen. "
                   "Die Schlüssel liegen versteckt im Boden und öffnen jeweils den Raum mit derselben Nummer. In Raum 2 "
                   "liegt der {scanner}.",
        "pz_cap_sh": "Rot: der Schlüssel für den Raum mit dieser Nummer. Blau: der {scanner}.",
        "pz_sec_sootopolis": "Eis in der Arena von Xeneroville",
        "pz_so_1": "In der Arena von {place} bricht das Eis, wenn du ein Feld zweimal betrittst. Lauf über jedes "
                   "Eisfeld genau einmal, dann öffnet sich die Treppe.",
        "pz_sec_skypillar": "Himmelturm",
        "pz_sp_1": "Über die rissigen Böden der {place} kommst du nur mit dem {bike}. Fahr schnell darüber, sonst "
                   "fällst du ein Stockwerk tiefer.",
    },
    "en": {
        "pz_lead": "Solutions to the puzzles you can get stuck on in Origin Jade.",
        "pz_sec_goldenrod": "Switches under Goldenrod City",
        "pz_gr_1": "In the switch room of {place}, three switches on the top wall open the way. Press them from "
                   "left to right: the left one first, then the middle one, the right one last.",
        "pz_gr_2": "If you get it wrong, leave the room and come back in. All switches are off again. Once the "
                   "puzzle is solved, the way stays open.",
        "pz_sec_alph": "Sliding puzzles in the Ruins of Alph",
        "pz_alph_1": "Each of the four chambers of {place} holds a sliding puzzle. Once the picture is complete, "
                     "a hole opens in the floor and a reward waits below.",
        "pz_alph_2": "There is also a sensor on the back wall of each chamber. Examine it with the pictured "
                     "Pokémon in your party and a secret door to a side room with more items opens. The Pokémon "
                     "can be anywhere in your party, it does not have to lead, and the puzzle does not have to "
                     "be solved for this.",
        "pz_solution": "Solution",
        "pz_below": "Below",
        "pz_sensor": "Sensor",
        "pz_sensor_mon": "{mon} anywhere in your party",
        "pz_room": "Behind the secret door",
        "pz_sec_rocket": "Rocket hideout",
        "pz_rh_1": "On the first basement floor ({place}), the statues sound the alarm when you walk past them. "
                   "One of the computers there is a switch that turns them off.",
        "pz_rh_2": "The door on the third basement floor needs two passwords. Defeat {a} and {b} there and talk to "
                   "both of them again afterwards. Only then do they give away the password.",
        "pz_sec_regi": "Regirock, Regice and Registeel",
        "pz_regi_0": "First the three caves have to be open. See {legendaries}.",
        "pz_regi_rock": "{mon} in {place}: stand in the middle in front of the inscription, go two steps left and "
                        "two steps down and use {move} there.",
        "pz_regi_ice": "{mon} in {place}: read the inscription. Then walk right along the wall once all the way "
                       "around the cave and stand in the middle in front of the inscription again. One step off "
                       "the path and you have to read the inscription again.",
        "pz_regi_steel": "{mon} in {place}: stand in the middle in front of the inscription, go four steps down "
                         "into the middle of the cave and use {move} there.",
        "pz_legendaries": "Legendary Pokémon",
        "pz_grunt_f": "the female Grunt",
        "pz_sec_ilex": "Farfetch'd in Ilex Forest",
        "pz_ilex_1": "The {mon} in {place} blocks a narrow path and runs away from you. This is how you get it "
                     "back to the apprentice:",
        "pz_ilex_s1": "Talk to it from below (1). It runs off upwards.",
        "pz_ilex_s2": "Follow it and talk to it from above (2). It runs back to its starting spot.",
        "pz_ilex_s3": "Now you are above it. Talk to it from above there (3). It runs down and to the left.",
        "pz_ilex_s4": "Talk to it from below there (4). It runs to the apprentice.",
        "pz_ilex_2": "If it ran off somewhere else, talk to it from above. That way it comes back to its starting spot.",
        "pz_sec_radio": "Radio Tower quiz",
        "pz_radio_1": "The receptionist of the Radio Tower in {place} asks five questions. Answer all of them correctly and you get "
                      "the {item}. The right answers:",
        "pz_yes": "Yes",
        "pz_no": "No",
        "pz_sec_dragon": "The test in the Dragon Shrine",
        "pz_dragon_1": "In the shrine of {place} the elder tests you with five questions. Answer all of them without "
                       "a mistake and the {mon} he gives you afterwards is shiny and knows {move} (see {gifts}). "
                       "The right answers:",
        "pz_or": "{a} or {b}",
        "pz_gifts": "Gifts",
        "pz_red": "Red",
        "pz_blue": "Blue",
        "pz_cap_ilex": "Red: stand here and talk to Farfetch'd, in the order 1 to 4. Blue: where Farfetch'd stands.",
        "pz_cap_gr": "The switches in the order 1, 2, 3.",
        "pz_cap_rh1": "Red: the computers with the switch.",
        "pz_cap_rh3": "Red: the two Grunts with the passwords. Blue: the door.",
        "pz_cap_rock": "Red 1: in front of the inscription. Red 2: use {move} here.",
        "pz_cap_ice": "Yellow: the fields of the lap you have to walk. Red: start and finish in front of the inscription.",
        "pz_cap_steel": "Red 1: in front of the inscription. Red 2: use {move} here.",
        "pz_sec_vermilion": "Trash cans in the Vermilion City Gym",
        "pz_vm_1": "In the Gym of {place}, two switches hidden in the trash cans open the electric barrier. The first "
                   "one is in a random can. The second one is always in a can right next to it: above, below, left or "
                   "right of it. If you pick the wrong can for the second, both are hidden again.",
        "pz_sec_saffron": "Teleporters in the Saffron City Gym",
        "pz_sf_1": "In the Gym of {place}, teleporters take you from room to room. The shortest way to {leader} uses "
                   "{n} teleporters.",
        "pz_cap_sf": "Red: step on the teleporters in this order. Blue: {leader}.",
        "pz_sec_seafoam": "The current in the Seafoam Islands",
        "pz_sf2_1": "On the lower floors of {place} the current sweeps you away. On the floor above, push two "
                    "boulders into the holes with {strength}. They fall into the water below, and once two boulders "
                    "lie there the current stops.",
        "pz_sec_mansion": "Statues in the Pokémon Mansion",
        "pz_ms_1": "The statues in the {place} are switches. Each press opens some of the doors and closes the "
                   "others, on all floors at once. When a door is closed, try the next statue.",
        "pz_ms_2": "The {skey} lies in the basement. Without it the Gym on {island} stays locked.",
        "pz_cap_ms": "Basement. Red: the {skey}. Blue: the statues.",
        "pz_sec_cinnabar": "Quiz in the Cinnabar Island Gym",
        "pz_cb_1": "In the Gym on {place}, quiz machines stand in front of the doors. The right answers:",
        "pz_sec_mauville": "Barriers in the Mauville City Gym",
        "pz_mv_1": "In the Gym of {place}, the switches on the floor flip the electric barriers. Each step on one "
                   "opens the closed barriers and closes the open ones. Step on a switch whenever a barrier blocks "
                   "your way.",
        "pz_sec_newmauville": "New Mauville",
        "pz_nm_1": "In {place} the blue and the green switch each open different barriers. The red switch at the "
                   "far end turns the generator off.",
        "pz_sec_ship": "Abandoned Ship",
        "pz_sh_1": "The {storage} is in the captain's office. It opens the storage room on the lower deck.",
        "pz_sh_2": "Under water there is a hidden deck with six rooms ({place}). Rooms 3 and 5 are open. The keys "
                   "lie hidden in the floor and each opens the room with the same number. Room 2 holds the {scanner}.",
        "pz_cap_sh": "Red: the key for the room with this number. Blue: the {scanner}.",
        "pz_sec_sootopolis": "Ice in the Sootopolis City Gym",
        "pz_so_1": "In the Gym of {place} the ice breaks when you step on a tile twice. Walk over every ice tile "
                   "exactly once and the stairs open.",
        "pz_sec_skypillar": "Sky Pillar",
        "pz_sp_1": "You can only cross the cracked floors of {place} on the {bike}. Ride over them fast, or you "
                   "fall down a floor.",
    },
}

GR = "data/maps/GoldenrodCity_UndergroundSwitches_hns/"
ALPH = "data/maps/RuinsOfAlph_PuzzleAndRewardChambers_hns/"
ALPH_B1F = "data/maps/RuinsOfAlph_B1F_hns/"
RH1 = "data/maps/RocketHideout_B1F_hns/"
RH3 = "data/maps/RocketHideout_B3F_hns/"
BRAILLE = "src/braille_puzzles.c"
# (script name in the chamber file, picture folder, constant of the puzzle)
ALPH_PUZZLES = (("Kabuto", "kabuto", "SLIDING_PUZZLE_KABUTO"), ("Omanyte", "omanyte", "SLIDING_PUZZLE_OMANYTE"),
                ("Aerodactyl", "aerodactyl", "SLIDING_PUZZLE_AERODACTYL"), ("Hooh", "ho_oh", "SLIDING_PUZZLE_HO_OH"))
_DONE = set()


def _json(rel):
    return json.loads(F.raw(rel))


def _label(rel, name):
    """Body of a script label (up to the next label)."""
    m = F.require(rel, r"^%s::[^\n]*\n((?:(?![A-Za-z_]\w*::).*\n)*)" % re.escape(name))
    return m.group(1)


def _check_goldenrod():
    """Left, middle, right: panel 3 sits left, panel 1 right; 3 then 2 then 1 solves it."""
    m = _json(GR + "map.json")
    xs = {}
    for e in m["bg_events"]:
        s = e.get("script", "")
        mm = re.match(r"GoldenrodCity_UndergroundSwitches_EventScript_Panel(\d)$", s)
        if mm:
            xs[int(mm.group(1))] = (e["x"], e["y"])
    if sorted(xs) != [1, 2, 3] or not (xs[3][0] < xs[2][0] < xs[1][0]) or len({y for _, y in xs.values()}) != 1:
        raise ValueError("puzzles: the switches under Goldenrod moved, review the page")
    p = "GoldenrodCity_UndergroundSwitches_EventScript_"
    if "clearflag FLAG_GOLDENROD_SWITCH_ORDER" not in _label(GR + "scripts.inc", p + "Panel3Activate"):
        raise ValueError("puzzles: switch 3 no longer starts the order")
    b2 = _label(GR + "scripts.inc", p + "Panel2Activate")
    if not re.search(r"goto_if_set FLAG_GOLDENROD_SWITCH_1, \w+Wrong\n\tgoto_if_set FLAG_GOLDENROD_SWITCH_3, \w+Correct", b2):
        raise ValueError("puzzles: switch 2 logic changed")
    if "setflag FLAG_GOLDENROD_SWITCH_ORDER" not in _label(GR + "scripts.inc", p + "Panel2ActivateCorrect"):
        raise ValueError("puzzles: switch 2 logic changed")
    b1 = _label(GR + "scripts.inc", p + "Panel1Activate")
    if "goto_if_set FLAG_GOLDENROD_SWITCH_ORDER, %sPanel1ActivateCorrect" % p not in b1:
        raise ValueError("puzzles: switch 1 logic changed")
    if "setflag FLAG_COMPLETED_SWITCHES" not in _label(GR + "scripts.inc", p + "Panel1ActivateCorrect"):
        raise ValueError("puzzles: switch 1 no longer solves the room")
    load = _label(GR + "scripts.inc", "GoldenrodUnderground1_OnLoad")
    for k in ("call_if_set FLAG_COMPLETED_SWITCHES", "clearflag FLAG_GOLDENROD_SWITCH_1",
              "clearflag FLAG_GOLDENROD_SWITCH_2", "clearflag FLAG_GOLDENROD_SWITCH_3"):
        if k not in load:
            raise ValueError("puzzles: the switch room no longer resets on entry")


def _finditem(rel, label):
    return F.require(rel, r"^%s::\n\tfinditem (ITEM_\w+)" % re.escape(label)).group(1)


def _alph(name):
    """(reward below, Pokémon for the sensor, [items of the side room]) of one chamber."""
    sc = ALPH + "scripts.inc"
    succ = _label(sc, "RuinsOfAlph_PuzzleAndRewardChambers_MapScript_%sSuccess" % name)
    flag = re.search(r"clearflag (FLAG_ITEM_\w+)", succ).group(1)
    if "warphole MAP_RUINS_OF_ALPH_B1F_HNS" not in succ:
        raise ValueError("puzzles: the %s puzzle no longer drops into B1F" % name)
    below = None
    for e in _json(ALPH_B1F + "map.json")["object_events"]:
        if e.get("flag") == flag:
            below = _finditem(ALPH_B1F + "scripts.inc", e["script"])
    if below is None:
        raise ValueError("puzzles: reward of the %s puzzle not found" % name)
    chk = _label(sc, "RuinsOfAlph_PuzzleAndRewardChambers_EventScript_Check%s" % name)
    mon = re.search(r"checkspecies (SPECIES_\w+)\n", chk).group(1)
    # the page says: anywhere in the party, puzzle not needed
    if "COMPLETED" in chk or "OPEN_PARTY_SCREEN" in chk:
        raise ValueError("puzzles: the %s sensor now needs more than the Pokémon in the party" % name)
    F.require("src/scrcmd.c", r"bool8 Scrcmd_checkspecies\(struct ScriptContext \*ctx\)\n\{\n(?:.*\n){1,5}"
                              r"\s*gSpecialVar_Result = CheckPartyHasSpecies\(givenSpecies\);")
    door = re.search(r"setmetatile (\d+), (\d+),", _label(sc, "RuinsOfAlph_PuzzleAndRewardChambers_MapScript_%sDoor" % name))
    dx, dy = int(door.group(1)), int(door.group(2))
    m = _json(ALPH + "map.json")
    warps = m["warp_events"]
    src = [w for w in warps if (w["x"], w["y"]) == (dx, dy)]
    if len(src) != 1 or src[0]["dest_map"] != "MAP_RUINS_OF_ALPH_PUZZLE_AND_REWARD_CHAMBERS_HNS":
        raise ValueError("puzzles: door of the %s chamber not found" % name)
    to = warps[int(src[0]["dest_warp_id"])]
    room = []
    for e in m["object_events"]:
        if abs(e["x"] - to["x"]) <= 3 and to["y"] - 6 <= e["y"] < to["y"] and e.get("script", "").startswith("RuinsOfAlph_EventScript_Item_"):
            room.append(_finditem(sc, e["script"]))
    if len(room) != 4:
        raise ValueError("puzzles: the side room of the %s chamber has %d items" % (name, len(room)))
    return below, mon, room


def _picture(ctx, folder, const):
    """The finished picture of a sliding puzzle (the solved layout uses the tiles in order)."""
    rel = "assets/puzzles/%s.png" % folder
    if (ctx.lang, rel) not in _DONE:
        _DONE.add((ctx.lang, rel))
        F.require("src/data/sliding_puzzles.h", r"\[%s\]\s*=\s*\{\s*\{\s*\w+,\s*\w+,\s*\w+,\s*\w+,\s*\w+,\s*\w+\}" % const)
        F.require("src/data/sliding_puzzles.h",
                  r"\[SLIDING_PUZZLE_SOLVED\] =\s*\{\s*\{__, 1, 2, 3, 4,__\},\s*\{__, 5, 6, 7, 8,__\},\s*"
                  r"\{__, 9,10,11,12,__\},\s*\{__,13,14,15,16,__\},")
        F.require("spritesheet_rules.mk", r"\$\(SLIDINGPUZZLESDIR\)/%s/tiles\.4bpp: %%\.4bpp: %%\.png\n\t\$\(GFX\) \$< \$@ -mwidth 4 -mheight 4" % folder)
        from PIL import Image
        from gamedata import maprender
        src = Image.open(repo_path("graphics/sliding_puzzle/puzzles/%s/tiles.png" % folder))
        if src.size != (128, 128) or src.mode != "P":
            raise ValueError("puzzles: picture of %s changed" % folder)
        bg = Image.new("RGB", src.size, (58, 44, 30))
        # colour 0 is the transparent colour of the tiles (point() would map the palette, not the pixels)
        mask = Image.new("L", src.size)
        mask.putdata([0 if i == 0 else 255 for i in src.getdata()])
        bg.paste(src.convert("RGB"), (0, 0), mask)
        im = bg.resize((256, 256), Image.NEAREST)
        os.makedirs(os.path.dirname(ctx._path(rel)), exist_ok=True)
        maprender.save_png(im, ctx._path(rel))
        ctx.written_assets.add(rel)
    return ctx.asset("puzzles", folder)


def _check_rocket():
    b1 = _label(RH1 + "scripts.inc", "RocketHideout_B1F_EventScript_Switch")
    if b1.count("setvar VAR_ROCKET_HIDEOUT_STATUE_") != 5:
        raise ValueError("puzzles: the statue switch of the Rocket hideout changed")
    sc = RH3 + "scripts.inc"
    F.require(sc, r"goto_if_eq VAR_ROCKET_PASSWORD, 2, RocketHideout_B3F_EventScript_OpenDoor")
    out = []
    for label, tr in (("GruntF5", "TRAINER_GRUNT_29_HNS"), ("Eto", "TRAINER_ETO_2_HNS")):
        body = _label(sc, "RocketHideout_B3F_EventScript_" + label)
        # trainerbattle_single without a follow-up: the lines after it run when you talk again
        if not re.match(r"\ttrainerbattle_single %s, .*\n\tmsgbox .*\n\tgoto_if_unset FLAG_GOT_PASSWORD_\w+, "
                        r"RocketHideout_B3F_EventScript_IncrementPassword" % tr, body):
            raise ValueError("puzzles: password grunt %s changed" % label)
        out.append(tr)
    return out


def _check_regi():
    F.require(BRAILLE, r"ShouldDoBrailleRegirockEffect\(void\)\n\{\n(?:.*\n){1,6}?\s*if \(gSaveBlock1Ptr->pos\.x == 6 && gSaveBlock1Ptr->pos\.y == 23\)")
    F.require(BRAILLE, r"ShouldDoBrailleRegisteelEffect\(void\)\n\{\n(?:.*\n){1,6}?\s*if \(gSaveBlock1Ptr->pos\.x == 8 && gSaveBlock1Ptr->pos\.y == 25\)")
    F.require(BRAILLE, r"if \(gSaveBlock1Ptr->pos\.x == 8 && gSaveBlock1Ptr->pos\.y == 21\)\n\s*return TRUE;")
    F.require(BRAILLE, r"FlagSet\(FLAG_TEMP_REGICE_PUZZLE_FAILED\);")
    # the inscription sits on x 7 to 9, the middle field in front of it is (8, 21)
    for d in ("DesertRuins", "AncientTomb", "IslandCave"):
        F.require("data/maps/%s/scripts.inc" % d, r"setmetatile 8, 20, METATILE_Cave_SealedChamberBraille_Mid")
    F.require("src/fldeff_rocksmash.c", r"ShouldDoBrailleRegirockEffect\(\)")
    F.require("src/fldeff_flash.c", r"ShouldDoBrailleRegisteelEffect\(\)")


ILEX = "data/maps/IlexForest_hns/"
RADIO = "data/maps/GoldenrodCity_RadioTower_1F_hns/"
SHRINE = "data/maps/DragonsDen_Shrine_hns/"


def _check_ilex():
    sc = ILEX + "scripts.inc"
    p = "IlexForest_EventScript_Farfetchd_"
    if "goto_if_eq VAR_FACING, DIR_SOUTH, %s1B" % p not in _label(sc, p + "1A"):
        raise ValueError("puzzles: Farfetch'd 1 changed")
    b = _label(sc, p + "1B")
    if "setvar VAR_ILEX_FOREST_FARFETCHD, 1" not in b or "setobjectxyperm LOCALID_ILEX_FOREST_FARFETCHD_1, 33, 51" not in b:
        raise ValueError("puzzles: Farfetch'd 1 changed")
    start = [e for e in _json(ILEX + "map.json")["object_events"] if e.get("script") == p + "1A"]
    if len(start) != 1 or not (start[0]["x"] > 33 and start[0]["y"] < 51):
        raise ValueError("puzzles: Farfetch'd no longer walks down and left")
    lv = _label(sc, p + "Leave")
    if not lv.startswith("\tgoto_if_eq VAR_FACING, DIR_EAST, %sReturn\n\tgoto_if_eq VAR_FACING, DIR_SOUTH, %sReturn\n" % (p, p)) \
            or "setvar VAR_ILEX_FOREST_FARFETCHD, 2" not in lv:
        raise ValueError("puzzles: Farfetch'd leaving changed")
    # from above: 2 and 4 go back to 1, 3 goes to 4 and from there to 1
    for n, to in ((2, 1), (3, 4), (4, 1)):
        a = _label(sc, "%s%dA" % (p, n))
        if "goto_if_eq VAR_FACING, DIR_SOUTH, %s%dB" % (p, n) not in a:
            raise ValueError("puzzles: Farfetch'd %d changed" % n)
        if "addobject LOCALID_ILEX_FOREST_FARFETCHD_%d" % to not in _label(sc, "%s%dB" % (p, n)):
            raise ValueError("puzzles: Farfetch'd %d changed" % n)


def _game_text(ctx, rel, label):
    s = F.inc_string(rel, label, ctx.lang)
    if ctx.lang == "en":
        from gamedata import namestyle
        s = re.sub(r"\b[A-Z][A-Zé'’]+\b", lambda m: namestyle.title(m.group(0)), s)
    return s


def _radio(ctx):
    sc = RADIO + "scripts.inc"
    out = []
    for n in range(1, 6):
        body = _label(sc, "RadioTower1F_EventScript_ReceptionQuiz%d" % n)
        m = re.match(r"\tmsgbox (RadioTower1F_Text_QuizQuestion%d), MSGBOX_YESNO\n\tgoto_if_eq VAR_RESULT, (TRUE|FALSE), "
                     r"RadioTower1F_EventScript_Reception(?:Quiz%d|GivePrize)\n" % (n, n + 1), body)
        if not m:
            raise ValueError("puzzles: radio quiz question %d changed" % n)
        q = re.sub(r"^.*(?:Frage \d|Question \d|letzte Frage|final question):\s*", "", _game_text(ctx, sc, m.group(1)))
        out.append("%s %s" % (U.quote(ctx, q), U.b(H.esc(ctx.t("pz_yes" if m.group(2) == "TRUE" else "pz_no")))))
    prize = re.search(r"giveitem (ITEM_\w+)", _label(sc, "RadioTower1F_EventScript_ReceptionGivePrize")).group(1)
    return prize, out


def _dragon(ctx):
    sc = SHRINE + "scripts.inc"
    menus = F.raw("src/data/script_menu.h")
    out = []
    for n in range(1, 6):
        body = _label(sc, "DragonsDen_Shrine_EventScript_ElderQuiz%d" % n)
        m = re.match(r"\tmessage (DragonsDen_Shrine_Text_Question%d)\n\tmultichoice \d+, \d+, (MULTI_ELDERQUIIZ%d), FALSE\n"
                     r"\tswitch VAR_RESULT\n((?:\tcase \d+, \w+\n)+)\tcase MULTI_B_PRESSED" % (n, n), body)
        if not m:
            raise ValueError("puzzles: dragon quiz question %d changed" % n)
        lst = re.search(r"\[%s\]\s*= MULTICHOICE\((\w+)\)" % m.group(2), menus).group(1)
        opts = re.findall(r"\{(gText_\w+)\}", re.search(r"%s\[\] =\s*\{(.*?)\};" % lst, menus, re.S).group(1))
        right = [int(c) for c in re.findall(r"case (\d+),", m.group(3))]
        names = [U.b(H.esc(F.c_string("src/strings.c", opts[i], ctx.lang))) for i in right]
        ans = names[0] if len(names) == 1 else U.fmt(ctx, "pz_or", a=names[0], b=names[1])
        if len(names) > 2:
            raise ValueError("puzzles: dragon quiz question %d has more answers" % n)
        out.append("%s %s" % (U.quote(ctx, _game_text(ctx, sc, m.group(1))), ans))
    F.require(sc, r"DragonsDen_Shrine_EventScript_ElderWrong::\n.*\n\taddvar VAR_DRAGONS_DEN_QUIZ, 1")
    F.require(sc, r"goto_if_eq VAR_DRAGONS_DEN_QUIZ, 0, DragonsDen_Shrine_EventScript_ElderGiveSpecialDratini")
    F.require(sc, r"DragonsDen_Shrine_EventScript_ElderGiveSpecialDratini::\n(?:.*\n){1,6}\tgivenamedmon 4")
    F.require("src/scrcmd.c", r"case 4: // DRATINI[^\n]*\n(?:.*\n){1,20}\s*personality = MakeShinyPidWithNature")
    F.require("src/scrcmd.c", r"if \(giftId == 4\)\n\s*\{\n\s*u16 move = MOVE_EXTREME_SPEED;")
    return out


# ------------------------------------------------------------------ pictures
def _fig(ctx, name, img, caption):
    from gamedata import puzzlemap as PM
    url = PM.save(ctx, name, img)
    return '<figure class="pz-fig">%s<figcaption>%s</figcaption></figure>' % (
        H.img(url, img.width // 2, img.height // 2, None, ""), caption)


def _obj(map_dir, script):
    es = [e for e in _json("data/maps/%s/map.json" % map_dir)["object_events"] if e.get("script") == script]
    if len(es) != 1:
        raise ValueError("puzzles: %s not found once in %s" % (script, map_dir))
    return es[0]["x"], es[0]["y"]


def _bgs(map_dir, script):
    return [(e["x"], e["y"]) for e in _json("data/maps/%s/map.json" % map_dir).get("bg_events", [])
            if e.get("script") == script]


def _regice_path():
    body = F.require(BRAILLE, r"sRegicePathCoords\[\]\[2\] =\s*\{(.*?)\};", re.M | re.S).group(1)
    return [(int(x), int(y)) for x, y in re.findall(r"\{\s*(\d+),\s*(\d+)\s*\}", body)]


def _ilex_route():
    """The way to solve the Farfetch'd puzzle, searched on the map: walls, people, the Cut tree
    (Cut is the reward) and Farfetch'd itself block the way. Returns [(bird x, y, player x, y,
    facing)] from the forest entrance to Farfetch'd walking home."""
    from gamedata import puzzlemap as PM
    sc = ILEX + "scripts.inc"
    p = "IlexForest_EventScript_Farfetchd_"
    m = _json(ILEX + "map.json")
    grid = PM.collision("IlexForest_hns")
    h, w = len(grid), len(grid[0])
    pos, block = {}, set()
    for e in m["object_events"]:
        sm = re.match(p + r"(\d)A$", e.get("script", ""))
        if sm:
            pos[int(sm.group(1))] = (e["x"], e["y"])
        elif "CUTTABLE_TREE" in e["graphics_id"] or not e["graphics_id"].startswith("OBJ_EVENT_GFX_MON_BASE"):
            # people and the tree; the ones only shown later (Kurt, the kimono girl) stay out
            if e.get("flag") not in ("FLAG_HIDE_CELEBI", "FLAG_HIDE_ILEX_FOREST_KIMONO"):
                block.add((e["x"], e["y"]))
    xy = re.search(r"setobjectxyperm LOCALID_ILEX_FOREST_FARFETCHD_1, (\d+), (\d+)", _label(sc, p + "1B"))
    pos["L"] = (int(xy.group(1)), int(xy.group(2)))
    step = {}
    for n in (1, 2, 3, 4):
        a = re.search(r"addobject LOCALID_ILEX_FOREST_FARFETCHD_(\d)", _label(sc, "%s%dA" % (p, n)))
        step[(n, False)] = int(a.group(1))
        step[(n, True)] = "L" if n == 1 else int(re.search(r"addobject LOCALID_ILEX_FOREST_FARFETCHD_(\d)",
                                                         _label(sc, "%s%dB" % (p, n))).group(1))
    entry = [x for x in m["warp_events"] if x["dest_map"] == "MAP_GATE_AZALEA_TOWN_ILEX_FOREST_HNS"][0]

    def reach(start, bird):
        stop = block | {bird}
        seen = {start}
        q = deque([start])
        while q:
            a, b = q.popleft()
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                n = (a + dx, b + dy)
                if 0 <= n[0] < w and 0 <= n[1] < h and not grid[n[1]][n[0]] and n not in stop and n not in seen:
                    seen.add(n)
                    q.append(n)
        return seen

    first = (1, (entry["x"], entry["y"] - 1))
    prev = {first: None}
    q = deque([first])
    while q:
        st, me = q.popleft()
        if st == "DONE":
            out, k = [], (st, me)
            while prev[k]:
                k, move = prev[k]
                out.append(move)
            return out[::-1]
        r = reach(me, pos[st])
        bx, by = pos[st]
        for dx, dy, face in ((0, -1, "S"), (0, 1, "N"), (-1, 0, "E"), (1, 0, "W")):
            t = (bx + dx, by + dy)
            if t not in r:
                continue
            if st == "L":
                nst = 1 if face in ("E", "S") else "DONE"
            else:
                nst = step[(st, face == "S")]
            if (nst, t) not in prev:
                prev[(nst, t)] = ((st, me), (bx, by, t[0], t[1], face))
                q.append((nst, t))
    raise ValueError("puzzles: the Farfetch'd puzzle has no solution on the map")


# ------------------------------------------------------------------ checks on the map itself
def _near(r, x, y):
    return any(q in r for q in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)))


def _walk_goldenrod():
    """Walk the switch room: every switch is reachable with all walls shut, the storage door is
    not, and once the room is solved (the walls of GoldenrodUnderground1_ClearTheWay) it is."""
    from gamedata import puzzlemap as PM
    sc = GR + "scripts.inc"
    md = "GoldenrodCity_UndergroundSwitches_hns"
    grid = PM.collision(md)
    walls = {}
    for n in range(1, 7):
        tiles = [(int(x), int(y)) for x, y in re.findall(r"setmetatile (\d+), (\d+),",
                                                         _label(sc, "GoldenrodCity_UndergroundSwitches_EventScript_CreateWall%d" % n))]
        # the wall shuts the blocks that the map itself leaves open
        walls[n] = {(x, y) for x, y in tiles if not grid[y][x]}
        if not walls[n]:
            raise ValueError("puzzles: wall %d under Goldenrod blocks nothing" % n)
    ws = PM.warps(md)
    entry = [w for w in ws if w["dest_map"] == "MAP_GOLDENROD_CITY_UNDERGROUND_TUNNEL_HNS"]
    goal = [w for w in ws if w["dest_map"] == "MAP_GOLDENROD_CITY_UNDERGROUND_STORAGE_HNS"]
    if len(entry) != 1 or len(goal) != 1:
        raise ValueError("puzzles: doors of the switch room changed")
    start = (entry[0]["x"], entry[0]["y"] + 1)
    gxy = (goal[0]["x"], goal[0]["y"])
    shut = set().union(*walls.values())
    r = PM.reach(md, start, shut, grid)
    for x, y in _bgs(md, "GoldenrodCity_UndergroundSwitches_EventScript_Panel1") + \
            _bgs(md, "GoldenrodCity_UndergroundSwitches_EventScript_Panel2") + \
            _bgs(md, "GoldenrodCity_UndergroundSwitches_EventScript_Panel3"):
        if not _near(r, x, y):
            raise ValueError("puzzles: switch at %d,%d under Goldenrod cannot be reached" % (x, y))
    if gxy in r:
        raise ValueError("puzzles: the storage door under Goldenrod is open without the switches")
    clear = _label(sc, "GoldenrodUnderground1_ClearTheWay")
    made = {int(n) for n in re.findall(r"EventScript_CreateWall(\d)", clear)}
    r = PM.reach(md, start, set().union(*(walls[n] for n in made)), grid)
    if gxy not in r:
        raise ValueError("puzzles: the solved switch room does not lead to the storage")


def _walk_regi():
    """The fields the page names can be walked to from the cave entrance; the Regice lap is a
    closed ring of walkable fields."""
    from gamedata import puzzlemap as PM
    for md, fields in (("DesertRuins", [(8, 21), (6, 21), (6, 23)]), ("AncientTomb", [(8, 21), (8, 25)]),
                       ("IslandCave", [(8, 21)] + _regice_path())):
        w = PM.warps(md)[0]
        r = PM.reach(md, (w["x"], w["y"]), PM.objects(md))
        for f in fields:
            if f not in r:
                raise ValueError("puzzles: %s: field %s cannot be reached" % (md, f))
    lap = set(_regice_path())
    for x, y in lap:
        if sum((q in lap) for q in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1))) != 2:
            raise ValueError("puzzles: the Regice lap is no closed ring at %d,%d" % (x, y))
    if (8, 21) not in lap:
        raise ValueError("puzzles: the Regice lap does not pass the inscription")


def _walk_rocket():
    """The switch computers on B1F and the two password Grunts on B3F can be reached from the
    way the player comes in."""
    from gamedata import puzzlemap as PM
    md = "RocketHideout_B1F_hns"
    w = [x for x in PM.warps(md) if x["dest_map"] == "MAP_MAHOGANY_TOWN_SHOP_HNS"][0]
    r = PM.reach(md, (w["x"], w["y"]), PM.objects(md))
    for x, y in _bgs(md, "RocketHideout_B1F_EventScript_Switch"):
        if not _near(r, x, y):
            raise ValueError("puzzles: the switch at %d,%d in the Rocket hideout cannot be reached" % (x, y))
    md = "RocketHideout_B3F_hns"
    grunts = [_obj(md, "RocketHideout_B3F_EventScript_GruntF5"), _obj(md, "RocketHideout_B3F_EventScript_Eto")]
    objs = PM.objects(md)
    for w in PM.warps(md):
        r = PM.reach(md, (w["x"], w["y"]), objs)
        if all(_near(r, x, y) for x, y in grunts):
            return
    raise ValueError("puzzles: the password Grunts in the Rocket hideout cannot both be reached")


def _pics_johto(ctx):
    from gamedata import puzzlemap as PM
    t = ctx.t
    R, B = PM.MARK, PM.MARK2
    pics = {}
    _walk_goldenrod()
    _walk_regi()
    _walk_rocket()
    route = _ilex_route()
    # the page text describes exactly this way: below, above, above, below
    if [f for _, _, _, _, f in route] != ["N", "S", "S", "N"]:
        raise ValueError("puzzles: the way to solve the Farfetch'd puzzle changed: %s" % route)
    birds = []
    for bx, by, _, _, _ in route:
        if (bx, by) not in birds:
            birds.append((bx, by))
    marks = [(x, y, "", B) for x, y in birds] + [(px, py, i + 1, R) for i, (_, _, px, py, _) in enumerate(route)]
    xs = [x for x, _ in birds] + [px for _, _, px, _, _ in route]
    ys = [y for _, y in birds] + [py for _, _, _, py, _ in route]
    pics["ilex"] = _fig(ctx, "ilex", PM.draw("IlexForest_hns", marks,
                                             crop=(min(xs) - 3, min(ys) - 2, max(xs) + 3, max(ys) + 2)),
                        H.esc(t("pz_cap_ilex")))
    sw = {int(re.search(r"Panel(\d)$", e["script"]).group(1)): (e["x"], e["y"])
          for e in _json(GR + "map.json")["bg_events"] if re.search(r"Panel\d$", e.get("script", ""))}
    pics["goldenrod"] = _fig(ctx, "goldenrod", PM.draw("GoldenrodCity_UndergroundSwitches_hns", [
        (sw[3][0], sw[3][1], 1, R), (sw[2][0], sw[2][1], 2, R), (sw[1][0], sw[1][1], 3, R)], crop=(0, 0, 35, 17)),
        H.esc(t("pz_cap_gr")))
    pcs = _bgs("RocketHideout_B1F_hns", "RocketHideout_B1F_EventScript_Switch")
    if not pcs:
        raise ValueError("puzzles: Rocket hideout switch missing")
    pics["rocket1"] = _fig(ctx, "rocket-b1f", PM.draw("RocketHideout_B1F_hns", [(x, y, "", R) for x, y in pcs],
                                                       crop=(20, 0, 48, 22)), H.esc(t("pz_cap_rh1")))
    g1 = _obj("RocketHideout_B3F_hns", "RocketHideout_B3F_EventScript_GruntF5")
    g2 = _obj("RocketHideout_B3F_hns", "RocketHideout_B3F_EventScript_Eto")
    door = re.search(r"setmetatile (\d+), (\d+),", _label(RH3 + "scripts.inc", "RocketHideout_B3F_EventScript_OpenDoor"))
    pics["rocket3"] = _fig(ctx, "rocket-b3f", PM.draw("RocketHideout_B3F_hns", [
        (g1[0], g1[1], 1, R), (g2[0], g2[1], 2, R), (int(door.group(1)), int(door.group(2)), "", B)]),
        H.esc(t("pz_cap_rh3")))
    rs = U.move(ctx, "MOVE_ROCK_SMASH")
    fl = U.move(ctx, "MOVE_FLASH")
    pics["rock"] = _fig(ctx, "regirock", PM.draw("DesertRuins", [(8, 21, 1, R), (6, 23, 2, R)],
                                                 path=[(8, 21), (6, 21), (6, 23)], crop=(1, 15, 15, 29)),
                        U.fmt(ctx, "pz_cap_rock", move=rs))
    lap = _regice_path()
    if len(lap) != 36:
        raise ValueError("puzzles: the Regice lap has %d fields" % len(lap))
    pics["ice"] = _fig(ctx, "regice", PM.draw("IslandCave", [(8, 21, "", R)], tiles=lap,
                                              crop=(1, 15, 15, 32)), H.esc(t("pz_cap_ice")))
    pics["steel"] = _fig(ctx, "registeel", PM.draw("AncientTomb", [(8, 21, 1, R), (8, 25, 2, R)],
                                                   path=[(8, 21), (8, 25)], crop=(1, 15, 15, 29)),
                         U.fmt(ctx, "pz_cap_steel", move=fl))
    return pics


# ------------------------------------------------------------------ Kanto and Hoenn
def _yes_no_quiz(ctx, rel, label_fmt, n):
    """Questions of a YES/NO quiz whose script jumps to ...Correct / ...Incorrect."""
    out = []
    for i in range(1, n + 1):
        body = _label(rel, label_fmt % i)
        m = re.search(r"\tmsgbox (\w+), MSGBOX_YESNO\n\tgoto_if_eq VAR_RESULT, YES, \w+?(Correct|Incorrect)\n", body)
        if not m:
            raise ValueError("puzzles: quiz %s changed" % (label_fmt % i))
        yes = m.group(2) == "Correct"
        out.append("%s %s" % (U.quote(ctx, _game_text(ctx, rel, m.group(1))),
                              U.b(H.esc(ctx.t("pz_yes" if yes else "pz_no")))))
    return out


def _kanto_hoenn(ctx):
    from gamedata import puzzlemap as PM
    t = ctx.t
    R, B = PM.MARK, PM.MARK2
    secs = {}

    # Vermilion: the first switch random, the second one next to it (+-1, +-5 in a 5 x 3 grid)
    fs = "src/field_specials.c"
    F.require(fs, r"void SetVermilionTrashCans\(void\)\n\{\n\s*u16 idx = \(Random\(\) % 15\) \+ 1;")
    body = F.require(fs, r"void SetVermilionTrashCans\(void\)\n\{\n((?:.*\n)*?)\}\n").group(1)
    if set(re.findall(r"gSpecialVar_0x8005 ([+-])= (\d+);", body)) != {("+", "1"), ("-", "1"), ("+", "5"), ("-", "5")}:
        raise ValueError("puzzles: Vermilion trash cans changed")
    vg = "data/maps/VermilionCity_Gym_Frlg/scripts.inc"
    if "special SetVermilionTrashCans" not in _label(vg, "VermilionCity_Gym_EventScript_TrySwitchTwo"):
        raise ValueError("puzzles: Vermilion trash cans no longer reset")
    secs["vermilion"] = U.prose(ctx, "pz_vm_1", place=U.place(ctx, "VermilionCity_Gym_Frlg"))

    # Saffron: computed route over the teleporters
    sab = _obj("SaffronCity_Gym_Frlg", "SaffronCity_Gym_EventScript_Sabrina")
    entry = _json("data/maps/SaffronCity_Gym_Frlg/map.json")["warp_events"][0]
    route = PM.teleport_route("SaffronCity_Gym_Frlg", "MAP_SAFFRON_CITY_GYM", (entry["x"] + 1, entry["y"] - 1),
                              (sab[0], sab[1] + 1))
    leader = U.trainer(ctx, "TRAINER_LEADER_SABRINA")
    img = PM.draw("SaffronCity_Gym_Frlg", [(x, y, i + 1, R) for i, (x, y, _, _) in enumerate(route)]
                  + [(sab[0], sab[1], "", B)])
    secs["saffron"] = U.prose(ctx, "pz_sf_1", place=U.place(ctx, "SaffronCity_Gym_Frlg"), leader=leader,
                              n=len(route)) + _fig(ctx, "saffron-gym", img, U.fmt(ctx, "pz_cap_sf", leader=leader))

    # Seafoam: two boulders in each pool stop the current
    for fl in ("B3F", "B4F"):
        F.require("data/maps/SeafoamIslands_%s_Frlg/scripts.inc" % fl,
                  r"call_if_eq NUM_BOULDERS_PRESENT, 2, SeafoamIslands_%s_EventScript_StoppedCurrent" % fl)
    secs["seafoam"] = U.prose(ctx, "pz_sf2_1", place=U.place(ctx, "SeafoamIslands_B3F_Frlg"),
                              strength=U.move(ctx, "MOVE_STRENGTH"))

    # Pokémon Mansion: one switch state for all floors, the Secret Key in the basement
    for fl in ("1F", "2F", "3F", "B1F"):
        F.require("data/maps/PokemonMansion_%s_Frlg/scripts.inc" % fl,
                  r"call_if_set FLAG_POKEMON_MANSION_SWITCH_STATE, PokemonMansion_EventScript_PressSwitch_%s" % fl)
    F.require("data/maps/CinnabarIsland_Frlg/scripts.inc",
              r"goto_if_set FLAG_HIDE_POKEMON_MANSION_B1F_SECRET_KEY, CinnabarIsland_EventScript_UnlockGym")
    keypos = [(e["x"], e["y"]) for e in _json("data/maps/PokemonMansion_B1F_Frlg/map.json")["object_events"]
              if e.get("flag") == "FLAG_HIDE_POKEMON_MANSION_B1F_SECRET_KEY"]
    statues = _bgs("PokemonMansion_B1F_Frlg", "PokemonMansion_B1F_EventScript_Statue")
    if len(keypos) != 1 or not statues:
        raise ValueError("puzzles: Pokémon Mansion basement changed")
    key = U.item(ctx, "ITEM_SECRET_KEY")
    img = PM.draw("PokemonMansion_B1F_Frlg", [(keypos[0][0], keypos[0][1], "", R)] + [(x, y, "", B) for x, y in statues])
    secs["mansion"] = (U.prose(ctx, "pz_ms_1", "pz_ms_2", place=U.place(ctx, "PokemonMansion_1F_Frlg"), skey=key,
                               island=U.place(ctx, "CinnabarIsland_Frlg"))
                       + _fig(ctx, "mansion-b1f", img, U.fmt(ctx, "pz_cap_ms", skey=key)))

    # Cinnabar: the six quiz machines
    qs = _yes_no_quiz(ctx, "data/maps/CinnabarIsland_Gym_Frlg/scripts.inc", "CinnabarIsland_Gym_EventScript_Quiz%d", 6)
    secs["cinnabar"] = H.prose(U.p(ctx, "pz_cb_1", place=U.place(ctx, "CinnabarIsland_Frlg")) + H.ul(qs))

    # Mauville Gym and New Mauville
    for n in range(1, 5):
        F.require("data/maps/MauvilleCity_Gym/scripts.inc",
                  r"MauvilleCity_Gym_EventScript_Switch%dPressed::\n(?:.*\n){0,2}\tspecial MauvilleGymPressSwitch" % n)
    secs["mauville"] = U.prose(ctx, "pz_mv_1", place=U.place(ctx, "MauvilleCity_Gym"))
    nm = "data/maps/NewMauville_Inside/scripts.inc"
    if "setvar VAR_NEW_MAUVILLE_STATE, 2" not in _label(nm, "NewMauville_Inside_EventScript_RedButton"):
        raise ValueError("puzzles: New Mauville red button changed")
    secs["newmauville"] = U.prose(ctx, "pz_nm_1", place=U.place(ctx, "NewMauville_Inside"))

    # Abandoned Ship: storage key, then the hidden deck
    F.require("data/maps/AbandonedShip_CaptainsOffice/map.json", r'"trainer_sight_or_berry_tree_id": "ITEM_STORAGE_KEY"')
    F.require("data/maps/AbandonedShip_Corridors_B1F/scripts.inc", r"checkitem ITEM_STORAGE_KEY")
    cor = F.raw("data/maps/AbandonedShip_HiddenFloorCorridors/scripts.inc")
    if sorted(set(re.findall(r"checkitem ITEM_KEY_TO_ROOM_(\d)", cor))) != ["1", "2", "4", "6"]:
        raise ValueError("puzzles: the locked rooms of the Abandoned Ship changed")
    rooms = _json("data/maps/AbandonedShip_HiddenFloorRooms/map.json")
    keys = [(e["x"], e["y"], re.search(r"(\d)$", e["item"]).group(1)) for e in rooms.get("bg_events", [])
            if e.get("type") == "hidden_item" and e.get("item", "").startswith("ITEM_KEY_TO_ROOM_")]
    scan = [(e["x"], e["y"]) for e in rooms["object_events"] if e.get("trainer_sight_or_berry_tree_id") == "ITEM_SCANNER"]
    if len(keys) != 4 or len(scan) != 1:
        raise ValueError("puzzles: keys of the Abandoned Ship changed")
    scanner = U.item(ctx, "ITEM_SCANNER")
    img = PM.draw("AbandonedShip_HiddenFloorRooms", [(x, y, n, R) for x, y, n in keys] + [(scan[0][0], scan[0][1], "", B)])
    secs["ship"] = (U.prose(ctx, "pz_sh_1", "pz_sh_2", storage=U.item(ctx, "ITEM_STORAGE_KEY"),
                            scanner=scanner,
                            place=U.place(ctx, "AbandonedShip_HiddenFloorRooms"))
                    + _fig(ctx, "abandoned-ship", img, U.fmt(ctx, "pz_cap_sh", scanner=scanner)))

    # Sootopolis and Sky Pillar
    F.require("data/maps/SootopolisCity_Gym_1F/scripts.inc", r"special SetSootopolisGymCrackedIceMetatiles")
    secs["sootopolis"] = U.prose(ctx, "pz_so_1", place=U.place(ctx, "SootopolisCity_Gym_1F"))
    secs["skypillar"] = U.prose(ctx, "pz_sp_1", place=U.place(ctx, "SkyPillar_3F"), bike=U.item(ctx, "ITEM_MACH_BIKE"))
    return secs


def render(ctx):
    t = ctx.t
    ctx.begin(PATH)
    out = []
    pics = _pics_johto(ctx)

    _check_ilex()
    out.append(H.section(t("pz_sec_ilex"), U.prose(
        ctx, "pz_ilex_1", mon=U.species(ctx, "SPECIES_FARFETCHD"), place=U.place(ctx, "IlexForest_hns"))
        + H.steps([U.fmt(ctx, k) for k in ("pz_ilex_s1", "pz_ilex_s2", "pz_ilex_s3", "pz_ilex_s4")])
        + U.prose(ctx, "pz_ilex_2") + pics["ilex"], id="ilex"))

    _check_goldenrod()
    out.append(H.section(t("pz_sec_goldenrod"), U.prose(
        ctx, "pz_gr_1", "pz_gr_2", place=U.place(ctx, "GoldenrodCity_UndergroundSwitches_hns")) + pics["goldenrod"],
        id="goldenrod"))

    prize, qs = _radio(ctx)
    out.append(H.section(t("pz_sec_radio"), H.prose(
        U.p(ctx, "pz_radio_1", place=U.place(ctx, "GoldenrodCity_RadioTower_1F_hns"), item=U.item(ctx, prize))
        + H.ul(qs)), id="radio"))

    cards = []
    for name, folder, const in ALPH_PUZZLES:
        below, mon, room = _alph(name)
        sp = U.sp_obj(ctx, mon)
        pic = H.plate(H.img(_picture(ctx, folder, const), 128, 128, "px", sp.name), H.esc(t("pz_solution")))
        rows = [(t("pz_below"), U.item(ctx, below)),
                (t("pz_sensor"), U.fmt(ctx, "pz_sensor_mon", mon=U.species(ctx, mon))),
                (t("pz_room"), U.join(ctx, [U.item(ctx, c) for c in room]))]
        info = "".join("<p>%s: %s</p>" % (U.b(H.esc(k)), v) for k, v in rows)
        cards.append(H.card(pic + info, title=sp.name))
    out.append(H.section(t("pz_sec_alph"),
                         U.prose(ctx, "pz_alph_1", "pz_alph_2",
                                 place=U.place(ctx, "RuinsOfAlph_PuzzleAndRewardChambers_hns")) + H.grid(cards, "m"),
                         id="alph"))

    a, b = _check_rocket()
    out.append(H.section(t("pz_sec_rocket"), U.prose(
        ctx, "pz_rh_1", "pz_rh_2", place=U.place(ctx, "RocketHideout_B1F_hns"),
        a=U.trainer(ctx, a, t("pz_grunt_f")), b=U.trainer(ctx, b)) + pics["rocket1"] + pics["rocket3"], id="rocket"))

    qs = _dragon(ctx)
    out.append(H.section(t("pz_sec_dragon"), H.prose(
        U.p(ctx, "pz_dragon_1", place=U.place(ctx, "DragonsDen_Shrine_hns"), mon=U.species(ctx, "SPECIES_DRATINI"),
            move=U.move(ctx, "MOVE_EXTREME_SPEED"), gifts=U.page(ctx, "guides/gifts", t("pz_gifts")))
        + H.ul(qs)), id="dragon"))

    _check_regi()
    lines = [U.fmt(ctx, "pz_regi_rock", mon=U.species(ctx, "SPECIES_REGIROCK"), place=U.place(ctx, "DesertRuins"),
                   move=U.move(ctx, "MOVE_ROCK_SMASH")),
             U.fmt(ctx, "pz_regi_ice", mon=U.species(ctx, "SPECIES_REGICE"), place=U.place(ctx, "IslandCave")),
             U.fmt(ctx, "pz_regi_steel", mon=U.species(ctx, "SPECIES_REGISTEEL"), place=U.place(ctx, "AncientTomb"),
                   move=U.move(ctx, "MOVE_FLASH"))]
    intro = U.fmt(ctx, "pz_regi_0", legendaries=U.page(ctx, "guides/legendaries", t("pz_legendaries")))
    out.append(H.section(t("pz_sec_regi"), H.prose("<p>%s</p>" % intro + H.ul(lines))
                         + pics["rock"] + pics["ice"] + pics["steel"], id="regi"))
    for key, body in _kanto_hoenn(ctx).items():
        out.append(H.section(t("pz_sec_" + key), body, id=key))

    # in the order the player meets them
    order = ("alph", "ilex", "radio", "rocket", "goldenrod", "dragon",
             "vermilion", "saffron", "seafoam", "mansion", "cinnabar",
             "mauville", "newmauville", "ship", "regi", "sootopolis", "skypillar")
    out.sort(key=lambda sec: order.index(re.search(r'id="([\w-]+)"', sec).group(1)))
    ctx.end("".join(out), lead=H.esc(t("pz_lead")), outline=False, cls="no-tabs")
