"""Small pages at old addresses that send the reader on, so links from outside keep working.

MOVED[old page path] = (new page path, anchor or None). They are not in the search or the menus.
A page that exists again, a missing target or a missing anchor is a problem of the build.
"""
import os

from . import html as H

ITEMS = ("data/items/index", None)

MOVED = {
    "data/items/poke-flute": ("guides/legendaries", "fixed"),
    "data/items/azure-flute": ITEMS,
    "data/items/draco-plate": ITEMS,
    "data/items/icicle-plate": ITEMS,
    "data/items/iron-plate": ITEMS,
    "data/items/meadow-plate": ITEMS,
    "data/items/pixie-plate": ITEMS,
    "data/items/splash-plate": ITEMS,
}

DOC = """<!doctype html>
<html lang="%(lang)s">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex, nofollow">
<title>%(title)s</title>
<meta http-equiv="refresh" content="0; url=%(url)s">
<script>location.replace("%(url)s")</script>
</head>
<body>
<p><a href="%(url)s">%(title)s</a></p>
</body>
</html>
"""


def write(ctx, out):
    """-> the paths written"""
    done = []
    for old, (new, frag) in sorted(MOVED.items()):
        if old in ctx.pages:
            ctx.problem("common/redirects.py: %s is a page again" % old)
            continue
        page = ctx.pages.get(new)
        target = os.path.join(out, ctx.lang, *(new + ".html").split("/"))
        if page is None or not os.path.exists(target):
            ctx.problem("common/redirects.py: target %s of %s is missing" % (new, old))
            continue
        if frag:
            with open(target, encoding="utf-8") as f:
                if 'id="%s"' % frag not in f.read():
                    ctx.problem("common/redirects.py: %s#%s is missing" % (new, frag))
        url = "../" * old.count("/") + new + ".html" + ("#" + frag if frag else "")
        path = os.path.join(out, ctx.lang, *(old + ".html").split("/"))
        with open(path, "w", encoding="utf-8", newline="\n") as f:
            f.write(DOC % {"lang": ctx.lang, "title": H.esc(page.title), "url": url})
        done.append(old)
    return done
