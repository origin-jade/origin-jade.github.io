"""Section "Using it on the map" of the HM pages (data/items/hm01 ...): what the move does
there, how to use it and from which badge, for both journeys (gamedata.field_moves)."""
from common import html as H
from gamedata import field_moves as FM
from gamedata import hand_facts as F
from gamedata import hand_progress as P
from gamedata import moves as MOVES
from pages import _fresh_view as FV
from pages import _game_util as U

SECTION = "use"
MENU_MOVES = ("MOVE_FLY", "MOVE_FLASH")
CORRIDOR = ("MOVE_ROCK_SMASH", "MOVE_SURF", "MOVE_WATERFALL")   # moves with a use on Route 26/27 or in Tohjo Falls
ELM_LAB = "NewBarkTown_Lab_hns"

STRINGS = {
    "de": {
        "hm_sec": "Einsatz auf der Karte",
        "hm_need": "Du brauchst nur die VM im Beutel und ein Pokémon im Team, das {move} lernen kann. Beibringen musst "
                   "du die Attacke nicht. {all}",
        "hm_all": "Alle Pokémon, die {move} lernen",
        "hm_menu": "So geht es: Öffne das Menü, wähle Pokémon und dann ein Pokémon, das {move} lernen kann. Der Eintrag "
                   "{move} erscheint erst, wenn du die Attacke hier einsetzen darfst.",
        "hm_do_cut": "Fällt kleine Bäume, die den Weg versperren. Stell dich vor den Baum und drücke A.",
        "hm_do_fly": "Bringt dich im Freien zu einem Ort, den du schon besucht hast.",
        "hm_do_surf": "Trägt dich über das Wasser. Stell dich ans Ufer und drücke A.",
        "hm_do_strength": "Schiebt große Felsen. Stell dich vor den Felsen und drücke A. Danach kannst du Felsen schieben, "
                          "bis du das Gebiet verlässt.",
        "hm_do_flash": "Macht dunkle Höhlen hell.",
        "hm_do_rock_smash": "Zertrümmert brüchige Felsen. Stell dich vor den Felsen und drücke A. Manchmal steckt ein "
                            "wildes Pokémon darin.",
        "hm_do_waterfall": "Bringt dich Wasserfälle hinauf. Surfe von unten an den Wasserfall und drücke A.",
        "hm_do_whirlpool": "Bringt dich über Strudel im Wasser. Surfe an den Strudel und drücke A.",
        "hm_do_dive": "Lässt dich an dunklen Stellen im Meer abtauchen. Surfe auf die Stelle und drücke A. Unter Wasser "
                      "kommst du an hellen Stellen mit B wieder nach oben.",
        "hm_need_whirlpool": "Dafür zählt nur der Orden. Eine VM im Beutel oder ein passendes Pokémon verlangt das Spiel "
                             "hier nicht. {all}",
        "hm_col_ex": "Zum Beispiel mit",
        "hm_badge": "Ab dem {n}. Orden ({leader}, {place})",
        "hm_now": "Sofort",
        "hm_lab": "Prof. Linds Labor",
        "hm_fly_johto": "Sobald die Szene mit dem Polizisten in {lab} vorbei ist",
        "hm_fly_johto_f": "Nach der Szene mit dem Polizisten in {lab} nach Kanto und {town}. Ab dem 5. Orden "
                          "({leader}, {place}) auch in die anderen besuchten Orte in Johto",
        "hm_fly_hoenn_f": "Sofort nach Kanto, Johto und {town}. Ab dem 6. Orden ({leader}, {place}) auch in die anderen "
                          "besuchten Orte in Hoenn",
        "hm_permit": "In Johto und Hoenn bekommst du mit diesem Orden auch die Befugnis oder Erlaubnis für {move}. "
                     "Ohne sie geht die Attacke dort nicht, auch wenn du sie in Kanto schon benutzt hast.",
        "hm_corridor": "In diesen Gebieten reichen bei „{a}“ deine Orden aus Kanto: {places}. Bei „{b}“ "
                       "zählen sie zu Johto.",
        "hm_giovanni": "In Kanto gibt dir erst {giovanni} die VM.",
        "hm_icepath": "Die VM findest du erst in Johto. Den Wasserfall in Kanto kannst du also erst danach hinauf.",
        "hm_teach_h": "Beibringen",
        "hm_teach": "Bei „{a}“ kannst du die VM jederzeit beibringen.",
        "hm_teach_f": "Bei „{b}“ geht das erst, wenn du {move} in der Region, in der du gerade bist, auch einsetzen "
                      "darfst.",
        "hm_teach_fly": "Bei „{b}“ geht das in Kanto ab dem 3. Orden und nach dem Titel in Kanto überall.",
        "hm_teach_any": "Du kannst die VM jederzeit beibringen, in beiden Spielverläufen.",
        "hm_where_h": "Flugziele",
        "hm_where": "Du kannst zu jeder Stadt fliegen, die du schon besucht hast, und zu einigen Pokémon-Centern an den "
                    "Routen. Warst du schon in Hoenn, wechselst du auf der Flugkarte mit Select zwischen der Karte von "
                    "Hoenn und der von Kanto und Johto.",
        "hm_where_cave": "In Häusern und Höhlen geht Fliegen nicht.",
        "hm_where_done": "Bei „{b}“ sind Regionen mit Titel ganz offen. In der aktuellen Region brauchst du den Orden aus "
                         "der Tabelle.",
        "hm_where_boat": "Auch ohne diesen Orden kommst du zurück nach {newbark}, nach {littleroot} und dorthin, wo das "
                         "Boot von Mr. Brack liegt ({dewford} oder {slateport}).",
        "hm_where_indigo": "Das {indigo} ist nach deiner Ankunft in Johto erst wieder ein Ziel, wenn du zu Fuß dort warst.",
        "hm_challenge": "Mit manchen Herausforderungen wie Nuzlocke oder nur einem Typ darf das erste Pokémon im Team die "
                        "Attacke auch dann einsetzen, wenn es sie nicht lernen kann.",
        "hm_link_move": "Außerhalb von Kämpfen: {hm} zeigt, was {move} auf der Karte macht und ab welchem Orden es geht.",
        "hm_col_use": "Auf der Karte",
        "hm_link_use": "Einsatz und Orden",
        "hm_tms_intro": "Jede VM hat eine eigene Seite. Dort steht, was sie auf der Karte macht und ab welchem Orden sie "
                        "geht.",
    },
    "en": {
        "hm_sec": "Using it on the map",
        "hm_need": "All you need is the HM in your Bag and a Pokémon in your party that can learn {move}. You do not have "
                   "to teach the move. {all}",
        "hm_all": "All Pokémon that learn {move}",
        "hm_menu": "How to use it: open the menu, choose Pokémon and then a Pokémon that can learn {move}. The entry "
                   "{move} only appears once you may use the move here.",
        "hm_do_cut": "Cuts down small trees that block the way. Stand in front of the tree and press A.",
        "hm_do_fly": "Takes you to a place you have already visited. It only works outdoors.",
        "hm_do_surf": "Carries you across water. Stand at the edge of the water and press A.",
        "hm_do_strength": "Pushes big boulders. Stand in front of the boulder and press A. After that you can push "
                          "boulders until you leave the area.",
        "hm_do_flash": "Lights up dark caves.",
        "hm_do_rock_smash": "Smashes cracked rocks. Stand in front of the rock and press A. Sometimes a wild Pokémon "
                            "is hiding in it.",
        "hm_do_waterfall": "Takes you up waterfalls. Surf to the foot of the waterfall and press A.",
        "hm_do_whirlpool": "Takes you across whirlpools. Surf up to the whirlpool and press A.",
        "hm_do_dive": "Lets you go underwater at dark spots in the sea. Surf onto the spot and press A. Below the surface, "
                      "press B at a bright spot to come up again.",
        "hm_need_whirlpool": "Only the Badge counts for this. The game asks neither for the HM in your Bag nor for a "
                             "Pokémon that can learn the move. {all}",
        "hm_col_ex": "For example with",
        "hm_badge": "From Badge {n} ({leader}, {place})",
        "hm_now": "Right away",
        "hm_lab": "Prof. Elm's lab",
        "hm_fly_johto": "As soon as the scene with the policeman in {lab} is over",
        "hm_fly_johto_f": "After the scene with the policeman in {lab} to Kanto and {town}. From Badge 5 ({leader}, "
                          "{place}) also to the other places you visited in Johto",
        "hm_fly_hoenn_f": "Right away to Kanto, Johto and {town}. From Badge 6 ({leader}, {place}) also to the other "
                          "places you visited in Hoenn",
        "hm_permit": "In Johto and Hoenn this Badge also brings the permit or licence for {move}. Without it the move "
                     "does not work there, even if you already used it in Kanto.",
        "hm_corridor": "In “{a}” your Kanto Badges are enough in these places: {places}. In “{b}” they "
                       "count as Johto.",
        "hm_giovanni": "In Kanto you only get the HM from {giovanni}.",
        "hm_icepath": "You only find the HM in Johto. So the waterfall in Kanto has to wait until after that.",
        "hm_teach_h": "Teaching it",
        "hm_teach": "In “{a}” you can teach the HM at any time.",
        "hm_teach_f": "In “{b}” you can teach it once you may also use {move} in the region you are in.",
        "hm_teach_fly": "In “{b}” you can teach it in Kanto from Badge 3, and anywhere after the Kanto title.",
        "hm_teach_any": "You can teach the HM at any time, in both journeys.",
        "hm_where_h": "Where you can fly",
        "hm_where": "You can fly to every town you have visited and to some Pokémon Centers on the routes. Once you have "
                    "been to Hoenn, press Select on the fly map to switch between the map of Hoenn and the map of Kanto "
                    "and Johto.",
        "hm_where_cave": "You cannot fly inside buildings and caves.",
        "hm_where_done": "In “{b}” every region whose title you have won is fully open. In the region you are playing you "
                         "need the Badge from the table.",
        "hm_where_boat": "Even without that Badge you can get back to {newbark}, to {littleroot} and to the place where "
                         "Mr. Briney's boat is ({dewford} or {slateport}).",
        "hm_where_indigo": "After you arrive in Johto, {indigo} is only open again once you have been there on foot.",
        "hm_challenge": "With some challenges, such as Nuzlocke or a single type, the first Pokémon in your party may use "
                        "the move even if it cannot learn it.",
        "hm_link_move": "Outside of battle: {hm} shows what {move} does on the map and from which Badge it works.",
        "hm_col_use": "On the map",
        "hm_link_use": "Use and Badges",
        "hm_tms_intro": "Every HM has its own page. It shows what the HM does on the map and from which Badge it works.",
    },
}


def by_move(move_const):
    return next((h for h in FM.hms() if h.move == move_const), None)


def use_url(ctx, item_const):
    return "%s#%s" % (ctx.url_for("item", item_const), SECTION) if ctx.has("item", item_const) else None


def use_link(ctx, item_const, text):
    url = use_url(ctx, item_const)
    return '<a href="%s">%s</a>' % (url, H.esc(text)) if url else H.esc(text)


def move_note(ctx, mv, hm_title):
    """The line on the page of a move that is an HM."""
    hm = by_move(mv.const)
    if not hm:
        return ""
    return H.callout(ctx, "tip", U.p(ctx, "hm_link_move", hm=use_link(ctx, hm.item, hm_title), move=H.esc(mv.name)))


def _badge_text(ctx, region, n, key="hm_badge", **kw):
    b = P.badges(region, ctx.lang)[n - 1]
    return U.fmt(ctx, key, n=n, leader=H.esc(b.leader.name), place=U.place(ctx, b.fight_map or b.map), **kw)


def _cell(ctx, move, region, fresh):
    n = FM.badge(move, region, fresh)
    if move == "MOVE_FLY" and region == "Johto":
        lab = U.place(ctx, ELM_LAB, ctx.t("hm_lab"))
        if not fresh:
            return U.fmt(ctx, "hm_fly_johto", lab=lab)
        return _badge_text(ctx, region, n, "hm_fly_johto_f", lab=lab, town=U.mapsec(ctx, "MAPSEC_NEW_BARK_TOWN"))
    if move == "MOVE_FLY" and region == "Hoenn" and fresh:
        return _badge_text(ctx, region, n, "hm_fly_hoenn_f", town=U.mapsec(ctx, "MAPSEC_LITTLEROOT_TOWN"))
    return _badge_text(ctx, region, n) if n else H.esc(ctx.t("hm_now"))


def table(ctx, move):
    a, b = FV.name(ctx, False), FV.name(ctx)
    rows = []
    for region in FM.REGIONS:
        if FM.badge(move, region) is None:
            continue
        ex = U.join(ctx, [U.species(ctx, c) for c in FM.examples(move, region)], "or")
        rows.append([H.esc(U.region_name(ctx, region)), _cell(ctx, move, region, False),
                     _cell(ctx, move, region, True), ex or None])
    return H.table([(ctx.ui("region"), "main"), a, b, ctx.t("hm_col_ex")], rows)


def section(ctx, it, mv):
    t = ctx.t
    move = mv.const
    a, b = H.esc(FV.name(ctx, False)), FV.guide_link(ctx)
    url = ctx.url_for("move", move)
    every = '<a href="%s#teach">%s</a>' % (url, H.esc(t("hm_all", move=mv.name))) + "."
    name = H.esc(mv.name)
    text = [U.p(ctx, "hm_do_" + move[5:].lower())]
    if move in MENU_MOVES:
        text.append(U.p(ctx, "hm_menu", move=name))
    whirl = move == "MOVE_WHIRLPOOL"
    text.append(U.p(ctx, "hm_need_whirlpool" if whirl else "hm_need", move=name, all=every))
    notes = []
    if move in CORRIDOR:
        places = ["MAPSEC_ROUTE_26", "MAPSEC_ROUTE_27", "MAPSEC_TOHJO_FALLS"]
        if move == "MOVE_SURF":
            F.require("src/johto_permits.c", r"JohtoPermitsApply\(\) && gMapHeader\.regionMapSectionId != MAPSEC_NEW_BARK_TOWN;")
            places.insert(0, "MAPSEC_NEW_BARK_TOWN")
        notes.append(U.fmt(ctx, "hm_corridor", a=a, b=b, places=", ".join(U.mapsec(ctx, x) for x in places)))
    if move not in MENU_MOVES and not whirl:
        notes.insert(0, U.fmt(ctx, "hm_permit", move=name))
    if move == "MOVE_ROCK_SMASH":
        notes.append(U.fmt(ctx, "hm_giovanni", giovanni=U.trainer(ctx, "TRAINER_LEADER_GIOVANNI")))
    if move == "MOVE_WATERFALL":
        notes.append(H.esc(t("hm_icepath")))
    if not whirl:
        notes.append(H.esc(t("hm_challenge")))
    body = H.prose("".join(text)) + table(ctx, move) + (H.prose(H.ul(notes)) if notes else "")
    if move == "MOVE_FLY":
        body += H.sub(t("hm_where_h"), H.prose(H.ul([
            H.esc(t("hm_where")), H.esc(t("hm_where_cave")), U.fmt(ctx, "hm_where_done", b=b),
            U.fmt(ctx, "hm_where_boat", newbark=U.mapsec(ctx, "MAPSEC_NEW_BARK_TOWN"),
                  littleroot=U.mapsec(ctx, "MAPSEC_LITTLEROOT_TOWN"), dewford=U.mapsec(ctx, "MAPSEC_DEWFORD_TOWN"),
                  slateport=U.mapsec(ctx, "MAPSEC_SLATEPORT_CITY")),
            U.fmt(ctx, "hm_where_indigo", indigo=U.mapsec(ctx, "MAPSEC_INDIGO_PLATEAU"))])), id="targets")
    if whirl:
        teach = H.esc(t("hm_teach_any"))
    else:
        teach = "%s %s" % (U.fmt(ctx, "hm_teach", a=a),
                           U.fmt(ctx, "hm_teach_fly" if move == "MOVE_FLY" else "hm_teach_f", b=b, move=name))
    body += H.sub(t("hm_teach_h"), H.prose("<p>%s</p>" % teach), id="teach")
    return H.section(t("hm_sec"), body, id=SECTION)
