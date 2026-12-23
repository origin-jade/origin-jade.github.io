"""The two journeys side by side: tabs "Durchgehend" / "Jede Region neu" (names of the game).

Every page that shows teams, shops or items builds its content twice, once per journey, and
hands both to mode_tabs(); equal content is shown once, without tabs. site.js keeps all tabs
of this kind on the same journey and remembers the choice.
"""
import site_config
from common import html as H
from gamedata import fresh as FR

GUIDE = "guides/fresh-regions"


def name(ctx, fresh=True):
    return FR.mode_names(ctx.lang)[1 if fresh else 0]


def mode_tabs(ctx, normal, fresh, id):
    """normal, fresh: HTML of the same thing in both journeys."""
    if normal == fresh:
        return normal
    a, b = FR.mode_names(ctx.lang)
    none = H.p(ctx.ui("fresh_nothing"))
    return H.tabs([(a, normal or none, "a"), (b, fresh or none, "b")], id, label=ctx.ui("fresh_tabs"), sync="mode")


def both(ctx, normal, fresh):
    """Two paragraphs (HTML of the text), one per journey, each headed by its name."""
    return "".join("<p><strong>%s:</strong> %s</p>" % (H.esc(name(ctx, f)), x)
                   for f, x in ((False, normal), (True, fresh)))


def levels(e, wanted=None):
    """(levels, levels in "fresh regions") of a scripted encounter or gift (wild_statics Entry)."""
    a = list(e.levels if wanted is None else wanted)
    if e.kind == "roamer":
        return a, [FR.roamer_level(e.species, x) for x in a]
    return a, [FR.static_level(e.map_id, e.species, x)[0] for x in a]


def level_text(ctx, lvs):
    return " / ".join(ctx.level(x) for x in sorted(set(lvs)))


def level_cell(ctx, a, b):
    """One cell with the level of each journey, a single level when both are the same."""
    a, b = H.esc(level_text(ctx, a)), H.esc(level_text(ctx, b))
    if a == b:
        return a
    return "%s: %s<br>%s: %s" % (H.esc(name(ctx, False)), a, H.esc(name(ctx)), b)


def level_cols(ctx, label):
    """Two table columns for the level, one per journey."""
    return [("%s: %s" % (label, name(ctx, f)), "min") for f in (False, True)]


def preview_note(ctx):
    """Start page and guide: the site describes a version that is not out yet (site_config.PREVIEW)."""
    if not site_config.PREVIEW:
        return ""
    return H.callout(ctx, "note", H.p(ctx.ui("preview_note", n=site_config.PREVIEW, mode=name(ctx))),
                     title=ctx.ui("preview_title"))


def guide_link(ctx, text=None, frag=None):
    url = ctx.url(GUIDE)
    text = H.esc(text or name(ctx))
    return '<a href="%s%s">%s</a>' % (url, "#" + frag if frag else "", text) if url else text
