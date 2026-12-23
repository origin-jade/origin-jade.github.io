"""Search words of the sections: what players type when they look for a passage of a guide or
a question of the FAQ, kept next to each other for all long-form pages.

    WORDS[page path][section id] = (words de, words en)

None: the section gets no result of its own because its parts already have one. Every page
listed here goes into the search section by section (common/search.py, section_entries); a
section without an entry is a build warning, an entry without its section an error.
"""

_HM_USE = ("vm hm einsetzen benutzen geht nicht funktioniert nicht ab wann welcher orden orden erlaubnis befugnis "
           "feldattacke außerhalb kampf",
           "hm use field move not working cant use cannot use when which badge badge permit licence license outside battle")
_HM_TEACH = ("vm beibringen lernen lehren kann nicht beibringen welches pokémon", "hm teach learn cant teach cannot teach")


def _hm(use, teach, targets=None):
    """Sections of the page of an HM (pages/_items_hm.py)."""
    def words(a, b):
        return tuple("%s %s" % x for x in zip(a, b))
    out = {"use": words(use, _HM_USE), "teach": words(teach, _HM_TEACH), "move": None, "places": None}
    if targets:
        out["targets"] = targets
    return out


WORDS = {
    "data/items/hm01": _hm(
        ("zerschneider zerschneiden baum bäume busch fällen", "cut tree trees bush chop"),
        ("zerschneider", "cut")),
    "data/items/hm02": _hm(
        ("fliegen fliegt nicht flug kann nicht fliegen fliegen geht nicht wann fliegen ab wann darf ich polizist lind "
         "labor schnellreise",
         "fly flying cannot fly cant fly fly not working when can i fly policeman officer elm lab fast travel"),
        ("fliegen", "fly"),
        ("wohin fliegen flugziele flugkarte ziel gesperrt stadt fehlt indigo plateau neuborkia wurzelheim andere region "
         "zurück nach kanto", "where fly destinations fly map town missing locked indigo plateau new bark littleroot "
         "other region back to kanto")),
    "data/items/hm03": _hm(
        ("surfer surfen wasser meer see übers wasser", "surf surfing water sea lake cross water"),
        ("surfer surfen", "surf")),
    "data/items/hm04": _hm(
        ("stärke felsen schieben felsblock brocken", "strength boulder boulders push move rock"),
        ("stärke", "strength")),
    "data/items/hm05": _hm(
        ("blitz dunkle höhle dunkel licht hell felstunnel", "flash dark cave light rock tunnel see nothing"),
        ("blitz", "flash")),
    "data/items/hm06": _hm(
        ("zertrümmerer zertrümmern felsen stein kaputt", "rock smash break rocks smashing"),
        ("zertrümmerer", "rock smash")),
    "data/items/hm07": _hm(
        ("kaskade wasserfall hinauf hoch", "waterfall climb up"),
        ("kaskade", "waterfall")),
    "data/items/hm08": _hm(
        ("whirlpool strudel route 41 strudelinseln drachenhöhle", "whirlpool whirlpools route 41 whirl islands dragons den"),
        ("whirlpool", "whirlpool")),
    "data/items/hm09": _hm(
        ("taucher tauchen unterwasser abtauchen auftauchen", "dive diving underwater surface resurface"),
        ("taucher tauchen", "dive")),
    "guides/good-to-know": {
        "dexnav": (
            "dexnav wo bekommen laptop suche suchen anschleichen schleichen rocket versteck",
            "dexnav where get laptop search searching sneak sneaking rocket hideout"),
        "dexnav-missing": (
            "dexnav zeigt nicht an fehlt findet nicht pokémon kopfnuss bäume angeln zertrümmern skaraborn pokédex gebiet",
            "dexnav does not show missing cannot find pokemon headbutt trees fishing rock smash heracross pokedex area"),
        "chain": (
            "kette chain reißt ab level suchlevel versteckte fähigkeit zuchtattacke",
            "chain chaining break breaks level search level hidden ability egg move"),
        "bag": (
            "beutel gruppen gruppe rad räder fahrrad weg angeln schlüssel schlüsselbund tickets pins select",
            "bag groups group bike bikes gone rods keys key ring tickets charms select"),
        "pc": (
            "item lager pc items lagern voll platz nehmen ablegen 200",
            "item storage pc store items full space withdraw deposit 200"),
        "exp": (
            "ep erfahrung ep system jade normal leveln grinden zu wenig ep level 100",
            "exp experience exp system jade normal leveling grinding less exp level 100"),
        "weather": (
            "wetter regen regnet sonne front pfützen starke sonne",
            "weather rain raining sun front puddles harsh sunlight"),
    },
    "guides/fresh-regions": {
        "what": (
            "jede region neu region neu modus spielverlauf durchgehend neustart reset von vorne originalspiele "
            "originallevel umstellen wechseln ändern",
            "fresh regions mode journey continuous restart reset start over original games original levels switch change"),
        "compare": (
            "unterschied unterschiede vergleich durchgehend normal läden level trainer teams",
            "difference differences compare comparison continuous normal shops levels trainers teams"),
        "arrival": (
            "team weg items weg pokémon verschwunden neuer starter pc boxen item lager superangel tms behalten "
            "zurückholen ankunft",
            "team gone items gone pokemon missing new starter pc boxes item storage super rod tms keep get back "
            "arrival"),
        "hms": (
            "vm vms tabelle orden befugnis erlaubnis surfen surfer fliegen zerschneider beibringen geht nicht ab wann",
            "hm hms table badge badges permit licence surf fly cut teach not working when"),
        "fly": (
            "fliegen kann nicht fliegen gesperrt neue region orden hartwig wibke major bob",
            "fly cannot fly cant fly locked new region badge chuck winona lt surge"),
        "travel": (
            "tauboss reise nach johto nach hoenn neuborkia fußweg gesperrt schiff zurück",
            "pidgeot travel to johto to hoenn new bark town road closed ship back"),
        "league": (
            "tor gesperrt wache johto liga indigo plateau route 26 route 27 tohjo fälle zu fuß",
            "gate closed guard johto league indigo plateau route 26 route 27 tohjo falls on foot"),
        "limits": (
            "zufallsmodus randomizer levelcap level cap ep system gesperrt geht nicht",
            "randomizer level cap exp system locked not available"),
        "nuzlocke": (
            "nuzlocke rattfratz niederlage ersatz friedhof",
            "nuzlocke rattata defeat replacement cemetery"),
        "badges": (
            "gehorsam gehorcht nicht getauschte pokémon ordenbonus werte",
            "obedience obey disobey traded pokemon badge boost stats"),
    },
    "game/start": {
        "first": (
            "anfang beginn start neues spiel regeln empfohlen einstellungen tipps anfänger",
            "beginning start new game rules recommended settings tips beginner"),
        "faq": None,
        "faq-story": None,
        "faq-play": None,
        "faq-pokemon": None,
        "faq-settings": None,
        "faq-johto": (
            "nach johto kommen reisen wechseln nach der liga top vier champ postgame gs ball wache "
            "wächter tor erlaubnis von kanto",
            "get to johto from kanto travel after the league elite four champion beat postgame gs ball "
            "guard gate permission"),
        "faq-hoenn": (
            "nach hoenn kommen reisen wechseln schiff boot fähre hafen matrose ticket troy nach der johto "
            "liga",
            "get to hoenn from johto travel ship boat ferry harbor port sailor ticket steven after the "
            "johto league"),
        "faq-deoxys": (
            "deoxys auroraticket entstehungsinsel schiff insel",
            "deoxys aurora ticket birth island ship"),
        "faq-gyms": (
            "arena geschlossen zu blau giovanni janina koga fuchsania vertania letzte arena",
            "gym closed locked blue giovanni janine koga fuchsia viridian last gym"),
        "faq-sinjoh": (
            "sinjoh alola inseln arceus heart soul hns",
            "sinjoh alola islands arceus heart soul hns"),
        "faq-map": (
            "karte map region wechseln select pokécom fliegen flugkarte",
            "map switch region select pokegear fly"),
        "faq-rematch": (
            "rückkampf rückkämpfe rematch nochmal kämpfen revanche kampffahnder trainer anrufe "
            "arenaleiter erneut leveln grinden",
            "rematch rematches battle again vs seeker trainer calls gym leader level up grind grinding"),
        "faq-exp-share": (
            "ep teiler exp share erfahrung ausschalten einschalten ganzes team",
            "exp share experience turn off on whole party exp all"),
        "faq-hm": (
            "vm vms attacke beibringen lernen surfen surfer zerschneider fliegen stärke zertrümmerer "
            "kaskade blitz taucher whirlpool feldattacke geht nicht funktioniert nicht erlaubnis befugnis "
            "orden neue region hm",
            "hm hms move teach learn surf cut fly strength rock smash waterfall flash dive whirlpool "
            "field move not working cant use badge permit permission license new region"),
        "faq-pokedex-rewards": (
            "belohnung pokédex vollständig komplett schillerpin ep pin shiny charm",
            "reward pokedex complete shiny charm exp charm"),
        "faq-legendary": (
            "legendäre besiegt getötet geflohen weggelaufen weg verschwunden respawn kommt wieder zurück "
            "aus versehen",
            "legendary defeated killed knocked out fainted fled ran away gone respawn come back return "
            "reset accidentally"),
        "faq-suicune": (
            "suicune flieht rennt weg läuft davon verloren verschwunden nächste begegnung anemonia eusin "
            "wo fangen",
            "suicune runs away ran off flees lost track next encounter cianwood eusine where catch"),
        "faq-mints": (
            "minze minzen wesen natur ändern nature mint",
            "mint mints nature change"),
        "faq-rules": (
            "regeln ändern einstellung herausforderungen schwierigkeit challenge menü pc nachträglich "
            "shiny chance shinyrate rate level cap levelcap limit",
            "change rules settings challenge menu difficulty later pc shiny odds rate level cap"),
        "faq-clock": (
            "uhr uhrzeit zeit falsch bleibt stehen rtc echtzeit fake emulator tag nacht wochentag stellen",
            "clock time wrong stuck stopped rtc real time fake emulator day night weekday set change"),
        "faq-nuzlocke": (
            "nuzlocke nuzlock regeln ende tot gestorben fang pro route hart",
            "nuzlocke nuzlock rules end dead death permadeath catch per route hard"),
        "faq-randomizer": (
            "randomizer zufallsmodus zufällig random fundorte stimmen nicht",
            "randomizer randomized random locations wrong differ"),
        "faq-saves": (
            "spielstand alter spielstand update aktualisieren neue version laden weiterspielen savestate",
            "save file old save update new version load continue savestate"),
    },
    "guides/breeding": {
        "special": None,
        "day-care": (
            "pension züchten zucht brüten eier ei ditto wo abgeben",
            "day care daycare breed breeding eggs egg ditto where leave"),
        "oval-charm": (
            "ovalpin mehr eier schneller zucht",
            "oval charm more eggs faster breeding"),
        "party-room": (
            "ei annehmen team voll platz",
            "take egg party full room space"),
        "babies": (
            "baby babys rauch item schlüpfen",
            "baby babies incense hatch"),
        "odd-egg": (
            "seltsames ei odd egg route 34 pension wörter antwort frage passwort jede woche wöchentlich "
            "baby pichu elekid magby kussilla schillernd shiny",
            "odd egg route 34 day care words answer question password phrase every week weekly baby pichu "
            "elekid magby smoochum shiny"),
    },
    "guides/completion": {
        "rewards": (
            "belohnung pokédex vollständig komplett schillerpin ep pin auroraticket starter",
            "reward pokedex complete shiny charm exp charm aurora ticket starter"),
        "diplomas": (
            "diplom urkunde",
            "diploma certificate"),
        "aides": (
            "gehilfe gehilfen assistent assistenten eich itemradar blitz ep teiler ewigstein münzamulett "
            "anzahl gefangen",
            "aide aides oak assistant itemfinder dowsing machine flash everstone amulet coin how many "
            "caught"),
        "stars": (
            "sterne trainerpass trainerkarte",
            "stars trainer card"),
        "lists": (
            "liste welche pokémon zählen regional pokédex fehlen fehlt",
            "list which pokemon count regional pokedex missing"),
    },
    "guides/gifts": {
        "starter": (
            "starter starterpokémon bisasam glumanda schiggy endivie feurigel karnimani geckarbor flemmli "
            "hydropi pikachu wo andere",
            "starter starters bulbasaur charmander squirtle chikorita cyndaquil totodile treecko torchic "
            "mudkip pikachu other"),
        "kanto": (
            "geschenk geschenke geschenkt kanto",
            "gift gifts free given kanto"),
        "johto": (
            "geschenk geschenke geschenkt johto",
            "gift gifts free given johto"),
        "hoenn": (
            "geschenk geschenke geschenkt hoenn",
            "gift gifts free given hoenn"),
        "prizes": (
            "spielhalle casino münzen preise porygon",
            "game corner casino coins prizes porygon"),
        "trades": (
            "tausch tauschen npc",
            "trade trades npc in game"),
        "trades-kanto": None,
        "trades-johto": None,
        "trades-hoenn": None,
    },
    "guides/keyitems": {
        "travel": (
            "ticket tickets schiff boot zug magnetzug fahrschein fahrrad rad eilrad kunstrad hoennticket "
            "bootsticket",
            "ticket tickets ship boat train magnet pass bike bicycle mach acro hoenn ticket ss"),
        "legend": (
            "gs ball glocke flügel pokéflöte schiggykanne silph scope devon scope relaxo wecken",
            "gs ball bell wing poke flute squirtbottle silph scope devon scope wake snorlax"),
        "story": (
            "geschichte story schlüssel türöffner tee wächter saffronia geheimschlüssel goldzähne "
            "geheimtrank wüstenglas magmaemblem",
            "story key card tea guards saffron secret key gold teeth secretpotion go goggles magma emblem"),
        "tools": (
            "angel angeln itemradar schlüssel werkzeug",
            "rod rods fishing itemfinder tools"),
        "fossil": (
            "fossil fossile zweites anderes 2 zweite wurzelfossil klauenfossil helixfossil domfossil "
            "altbernstein wiederbeleben beleben hoenn wüste wunderturm wüstentunnel liliep anorith kabuto "
            "amonitas aerodactyl",
            "fossil second other 2nd root claw helix dome old amber revive hoenn desert mirage tower "
            "underpass maniac lileep anorith kabuto omanyte aerodactyl"),
    },
    "guides/legendaries": {
        "rules": (
            "legendäre legis besiegt getötet geflohen weggelaufen flucht weg verschwunden respawn kommt "
            "wieder zurück 3 tage umherstreifen wandern roaming roamer",
            "legendary legendaries legends defeated killed knocked out fainted fled ran away gone respawn "
            "come back return reset 3 days roaming roamer"),
        "kanto": None,
        "johto": None,
        "hoenn": None,
        "articuno": (
            "arktos vogel eis eisvogel legendäre vögel seeschauminseln wo",
            "articuno bird ice legendary birds seafoam where"),
        "zapdos": (
            "zapdos vogel elektro donnervogel legendäre vögel kraftwerk wo",
            "zapdos bird electric thunder legendary birds power plant where"),
        "moltres": (
            "lavados vogel feuer feuervogel legendäre vögel siegesstraße ebene stockwerk leiter nicht "
            "gefunden versteckt wo",
            "moltres bird fire legendary birds victory road floor ladder cannot find hidden hiding where"),
        "mewtwo": (
            "mewtu azuria höhle wache eingang wo",
            "mewtwo cerulean cave guard entrance where"),
        "mew": (
            "mew mondberg höhle mysteriös wo",
            "mew mt moon cave mythical where"),
        "jirachi": (
            "jirachi weißer stein felsen route 4 nachts mysteriös wo",
            "jirachi white rock stone route 4 night mythical where"),
        "choice": (
            "lugia ho oh wahl entscheidung gold silber farbe schatten baoba route 39 falsch",
            "lugia ho oh choice choose gold silver color colour shadow baoba route 39 wrong"),
        "kimono-girls": (
            "kimono girls tanztheater tänzerinnen glocke klarglocke gischtglocke meisterball lind anruf "
            "johto liga",
            "kimono girls dance theater theatre bell clear tidal master ball elm call johto league"),
        "lugia": (
            "lugia strudelinseln tentoxa gischtglocke wo",
            "lugia whirl islands tentacruel tidal bell where"),
        "ho-oh": (
            "ho oh hooh glockenturm turm klarglocke weise wo",
            "ho oh hooh tin tower bell tower clear bell sage where"),
        "suicune": (
            "suicune hund hunde bestie bestien raubkatzen legendärer hund blau wasser anemonia eusin "
            "route 42 route 36 glockenturm nächste begegnung verloren verschwunden wo beasts dogs",
            "suicune beast beasts dog dogs legendary blue water cianwood eusine route 42 route 36 tin "
            "tower next encounter lost track disappeared where"),
        "raikou": (
            "raikou entei hund hunde bestie bestien raubkatzen legendäre hunde die anderen zwei "
            "umherstreifen streifen wandern roaming roamer beasts dogs turmruine gras johto wo",
            "raikou entei beast beasts dog dogs legendary other two 2 roam roaming roamer burned tower "
            "grass johto where"),
        "celebi": (
            "celebi zeitreise fee grün schrein steineichenwald gs ball kurt lind anruf voraussetzung "
            "mysteriös",
            "celebi time travel fairy green shrine ilex forest gs ball kurt elm call requirements "
            "requirement mythical event"),
        "gyarados": (
            "rotes garados shiny schillernd see des zorns rote haut",
            "red gyarados shiny lake of rage red scale"),
        "lapras": (
            "lapras einheitstunnel freitag wochentag",
            "lapras union cave friday weekday"),
        "regirock": (
            "regirock regice registeel regis golems blindenschrift siegelkammer wailord relicanth "
            "wüstenruine inselhöhle grabmal",
            "regirock regice registeel regis golems braille sealed chamber wailord relicanth desert ruins "
            "island cave ancient tomb"),
        "kyogre": (
            "kyogre groudon ungewöhnliches wetter abnormal weather kein forscher wissenschaftler "
            "wettermann wetterinstitut klimainstitut regen dürre ozeanhöhle terrahöhle geflohen "
            "weggelaufen besiegt respawn kommt wieder zurück",
            "kyogre groudon abnormal weather no normal scientist weather guy man institute rain heavy "
            "drought marine cave terra cave fled ran away killed defeated respawn come back return reset"),
        "rayquaza": (
            "rayquaza himmelturm drache spitze xeneroville",
            "rayquaza sky pillar dragon top sootopolis"),
        "latias": (
            "latias latios eon drachen umherstreifen wandern roaming roamer hoenn",
            "latias latios eon dragons roam roaming roamer hoenn"),
        "deoxys-normal": (
            "deoxys auroraticket entstehungsinsel dreieck rätsel meteorit",
            "deoxys aurora ticket birth island triangle puzzle meteorite"),
        "fixed": (
            "relaxo wecken blockiert weg pokéflöte flöte mogelbaum baum kecleon unsichtbar knogga geist "
            "lektrobal tentoxa voltobal schläft",
            "snorlax wake up blocking road poke flute sudowoodo tree kecleon invisible marowak ghost "
            "electrode tentacruel voltorb asleep sleeping"),
        "none": (
            "eon ticket alte seekarte geheimticket südliche insel ferne insel nabelfels gibt es nicht "
            "event",
            "eon ticket old sea map mystic ticket southern island faraway island navel rock not available "
            "event"),
    },
    "guides/puzzles": {
        "alph": (
            "alph ruinen rätsel puzzle schiebepuzzle schieberätsel lösung geheimraum geheimräume "
            "geheimtür kammer sensor geht nicht secret room kabuto amonitas aerodactyl ho oh",
            "alph ruins puzzle puzzles sliding tile solution solve solved secret room rooms hidden door "
            "chamber sensor not working wont open kabuto omanyte aerodactyl ho oh"),
        "ilex": (
            "porenta steineichenwald vogel fangen treiben zerschneider lehrling",
            "farfetchd ilex forest bird catch chase herd cut apprentice"),
        "radio": (
            "radioturm quiz fragen antworten fahrschein",
            "radio tower quiz questions answers magnet train pass"),
        "rocket": (
            "rocket versteck hq mahagonia statuen alarm passwort passwörter tür rüpel",
            "rocket hideout hq mahogany statues alarm password passwords door grunt"),
        "goldenrod": (
            "schalter untergrund tunnel dukatia türen reihenfolge",
            "switches underground tunnel goldenrod doors shutters order"),
        "dragon": (
            "drachenschrein drachenhöhle prüfung fragen antworten ältester dratini sandra orden",
            "dragon shrine den test questions answers elder dratini clair badge"),
        "vermilion": (
            "mülleimer major bob orania arena schalter",
            "trash cans lt surge vermilion gym switch"),
        "saffron": (
            "teleporter warp felder sabrina saffronia arena",
            "teleporters warp panels tiles sabrina saffron gym"),
        "seafoam": (
            "strömung seeschauminseln felsbrocken löcher",
            "current seafoam islands boulders holes"),
        "mansion": (
            "statuen schalter villa zinnoberinsel geheimschlüssel",
            "statues switches mansion cinnabar secret key"),
        "cinnabar": (
            "quiz fragen antworten pyro zinnoberinsel arena",
            "quiz questions answers blaine cinnabar gym"),
        "mauville": (
            "schranken schalter walter malvenfroh arena",
            "barriers switches wattson mauville gym"),
        "newmauville": (
            "neu malvenfroh generator schalter türen",
            "new mauville generator switches doors"),
        "ship": (
            "schiffswrack schlüssel scanner räume",
            "abandoned ship keys scanner rooms"),
        "regi": (
            "regis blindenschrift siegelkammer regirock regice registeel",
            "regis braille sealed chamber regirock regice registeel"),
        "sootopolis": (
            "eis eisboden juan xeneroville arena",
            "ice floor juan sootopolis gym"),
        "skypillar": (
            "himmelturm eilrad risse brüchiger boden",
            "sky pillar mach bike cracked floor tiles"),
    },
    "guides/shiny": {
        "locks": (
            "shiny shinys schillernd schillernde schillerpin starter tausch chance hunting",
            "shiny shinies charm starter trade locked odds hunting"),
        "alternate": (
            "shiny farbe färbung alternativ zweite andere",
            "shiny color colour alternate alternative second other"),
    },
}

# (kind, const) -> second spelling (de, en) of a name the game shortens
SPELLINGS = {
    ("item", "ITEM_ABILITY_PATCH"): ("Fähigkeitenpflaster", ""),
    ("item", "ITEM_ABILITY_CAPSULE"): ("Fähigkeitenkapsel", ""),
    ("item", "ITEM_BLACK_FLUTE"): ("Schwarze Flöte", ""),
}

# sections whose text stays out of the index (long lists of names)
NO_TEXT = {("guides/completion", "lists")}

# pages whose section results show the first Pokémon of the section
MON_ICONS = {"guides/legendaries"}
