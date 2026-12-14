"""Puzzles (guides/puzzles): the switch room under Goldenrod, the sliding puzzles of the Ruins
of Alph, the Rocket hideout in Mahogany and the caves of the Regis.

Sources: the map scripts and map.json files of the rooms, src/braille_puzzles.c,
src/data/sliding_puzzles.h and the puzzle pictures in graphics/sliding_puzzle/puzzles.
Every sentence that describes a solution is pinned with F.require, so a change in the game
stops the build.
"""
import json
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
        "pz_alph_2": "Danach lohnt sich ein zweiter Besuch: Hast du das abgebildete Pokémon im Team und "
                     "untersuchst den Sensor an der Rückwand der Kammer, öffnet sich ein Nebenraum mit "
                     "weiteren Items.",
        "pz_solution": "Lösung",
        "pz_below": "Unten",
        "pz_sensor": "Sensor",
        "pz_sensor_mon": "{mon} im Team",
        "pz_room": "Nebenraum",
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
        "pz_alph_2": "A second visit pays off: with the pictured Pokémon in your party, examine the sensor on the "
                     "back wall of the chamber and a side room with more items opens.",
        "pz_solution": "Solution",
        "pz_below": "Below",
        "pz_sensor": "Sensor",
        "pz_sensor_mon": "{mon} in your party",
        "pz_room": "Side room",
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


def render(ctx):
    t = ctx.t
    ctx.begin(PATH)
    out = []

    _check_goldenrod()
    out.append(H.section(t("pz_sec_goldenrod"), U.prose(
        ctx, "pz_gr_1", "pz_gr_2", place=U.place(ctx, "GoldenrodCity_UndergroundSwitches_hns")), id="goldenrod"))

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
        a=U.trainer(ctx, a, t("pz_grunt_f")), b=U.trainer(ctx, b)), id="rocket"))

    _check_regi()
    lines = [U.fmt(ctx, "pz_regi_rock", mon=U.species(ctx, "SPECIES_REGIROCK"), place=U.place(ctx, "DesertRuins"),
                   move=U.move(ctx, "MOVE_ROCK_SMASH")),
             U.fmt(ctx, "pz_regi_ice", mon=U.species(ctx, "SPECIES_REGICE"), place=U.place(ctx, "IslandCave")),
             U.fmt(ctx, "pz_regi_steel", mon=U.species(ctx, "SPECIES_REGISTEEL"), place=U.place(ctx, "AncientTomb"),
                   move=U.move(ctx, "MOVE_FLASH"))]
    intro = U.fmt(ctx, "pz_regi_0", legendaries=U.page(ctx, "guides/legendaries", t("pz_legendaries")))
    out.append(H.section(t("pz_sec_regi"), H.prose("<p>%s</p>" % intro + H.ul(lines)), id="regi"))

    ctx.end("".join(out), lead=H.esc(t("pz_lead")), outline=False, cls="no-tabs")
