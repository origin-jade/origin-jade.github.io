"""Text folding shared by the search index, the filter bars and site.js.

fold() must stay in step with fold() in static/site.js:
  * lower case, accents dropped (é -> e), ä/ö/ü -> a/o/u, ß -> ss,
  * everything that is not a-z or 0-9 becomes a single space.
The client additionally matches the ae/oe/ue spelling ("glueh" finds
"Glühbirne"); alt_fold() gives that second form for data attributes.

    fold("Glühbirne!")          -> "gluhbirne"
    filter_text("Ho-Oh", "Glühbirne") -> "ho oh hooh gluhbirne gluehbirne"
"""
import html
import json
import re
import unicodedata

from .i18n import LANG_INDEX
from .searchwords import MON_ICONS, NO_TEXT, SPELLINGS, WORDS

_UML = {"ä": "ae", "ö": "oe", "ü": "ue"}
_NON = re.compile(r"[^a-z0-9]+")


def _strip(s):
    s = unicodedata.normalize("NFD", s)
    return "".join(c for c in s if unicodedata.category(c) != "Mn")


def fold(s):
    """Folded form: "Flammenwurf (Stärke 90)" -> "flammenwurf starke 90"."""
    s = _strip(str(s).lower().replace("ß", "ss"))
    return _NON.sub(" ", s).strip()


def alt_fold(s):
    """Folded form with ae/oe/ue for umlauts, or None when it equals fold(s)."""
    low = str(s).lower()
    if not any(u in low for u in _UML):
        return None
    for u, r in _UML.items():
        low = low.replace(u, r)
    return fold(low)


def filter_text(*texts):
    """data-text value for filter bars: folded words of all texts, each once,
    plus joined forms of hyphenated names ("ho oh" + "hooh") and the ae/oe/ue
    spelling of umlaut words."""
    seen, out = set(), []

    def add(w):
        if w and w not in seen:
            seen.add(w)
            out.append(w)
    for t in texts:
        if t is None or t == "":
            continue
        for raw in str(t).split():
            for f in (fold(raw), alt_fold(raw)):
                if not f:
                    continue
                parts = f.split()
                for p in parts:
                    add(p)
                if len(parts) > 1:
                    add("".join(parts))
    return " ".join(out)


_SECTION = re.compile(r'<section class="(?:sec|sub)[^"]*" id="([^"]+)"[^>]*><h[23]>(.*?)</h[23]>'
                      r'|<details class="fold" id="([^"]+)"[^>]*><summary>(.*?)</summary>', re.S)
_TAG = re.compile(r"<[^>]+>")
_MON = re.compile(r"assets/mon/(\w+)\.png")


def sections(body):
    """[(id, heading, html up to the next section)] of a page body: sections, sub-sections
    and FAQ folds that have an id."""
    marks = list(_SECTION.finditer(body))
    ends = [m.start() for m in marks[1:]] + [len(body)]
    return [(m.group(1) or m.group(3), html.unescape(_TAG.sub("", m.group(2) or m.group(4))).strip(),
             body[m.end():end]) for m, end in zip(marks, ends)]


def spelling(lang, kind, key):
    """Folded second spelling of a name (searchwords.SPELLINGS) or ""."""
    return fold(SPELLINGS.get((kind, key), ("", ""))[LANG_INDEX[lang]])


def section_entries(lang, pages, complete=True):
    """Index entries of the long-form pages, one per section.

    pages: ctx.sections; complete: every page was rendered, so an entry of searchwords.WORDS
    without its section is an error. -> (entries, problems, warnings)"""
    entries, problems, warnings = [], [], []
    for path in sorted(pages):
        page_title, secs = pages[path]
        for frag, title, text in secs:
            if frag not in WORDS[path]:
                if path.startswith("world/"):
                    continue                 # a place: only its story hints, the page itself is an entity
                warnings.append("%s#%s: section without search words (common/searchwords.py)" % (path, frag))
            words = WORDS[path].get(frag, ("", ""))
            if words is None:
                continue
            words = words[LANG_INDEX[lang]]
            more = []
            if (path, frag) not in NO_TEXT:
                known = set(fold(" ".join((title, words, page_title))).split())
                more = [w for w in dict.fromkeys(fold(html.unescape(_TAG.sub(" ", text))).split())
                        if len(w) > 2 and w not in known]
            mon = _MON.search(text) if path in MON_ICONS else None
            entries.append((title, "section", "%s.html#%s" % (path, frag), words,
                            "icon/%s.png" % mon.group(1) if mon else "", page_title, " ".join(more)))
    if complete:
        for path, frags in WORDS.items():
            have = {s[0] for s in pages.get(path, ("", ()))[1]}
            problems += ["%s#%s: section missing, but it has search words (common/searchwords.py)" % (path, f)
                         for f in frags if f not in have]
    return entries, problems, warnings


def index_js(lang, kinds, entries):
    """Text of assets/search-<lang>.js.

    entries: [(title, kind, url, keywords, icon, sub, more)] - url relative to the language
    folder, icon relative to assets/ or "", sub = short second line or "",
    more = folded words that are searched but count less (text of a section) or a second
    spelling of a name.
    Row: [title, kind index, url, keywords, icon, sub, more] with trailing empty values cut.
    One entry per line keeps diffs small."""
    kidx = {k: i for i, k in enumerate(kinds)}
    lines = []
    for title, kind, url, keywords, icon, sub, more in entries:
        row = [title, kidx[kind], url, keywords or "", icon or "", sub or "", more or ""]
        while len(row) > 3 and not row[-1]:
            row.pop()
        lines.append(json.dumps(row, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/"))
    return ("window.OJ_SEARCH={lang:%s,kinds:%s,e:[\n%s\n]};\n"
            % (json.dumps(lang), json.dumps(list(kinds)), ",\n".join(lines)))
