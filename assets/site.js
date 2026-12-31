/* Pokémon Origin Jade - player documentation. Enhancements only: every page
   reads fine without this file. No dependencies, works from file://.
   Parts: theme, language, menu, search, filter bars, tabs, outline.        */
(function () {
  "use strict";
  var doc = document, html = doc.documentElement;
  var lang = html.getAttribute("data-lang") || "de";
  var root = html.getAttribute("data-root") || "";
  var assets = root + "../assets/";
  var T = ({"de":{"close":"Schließen","filter_all":"Alle","filter_count":"{shown} von {total}","filter_none":"Kein Eintrag passt zu diesem Filter.","filter_picked":"{n} gewählt","fold_all":"Alles einklappen","kind_ability":"Fähigkeiten","kind_item":"Items","kind_location":"Orte","kind_move":"Attacken","kind_page":"Seiten","kind_section":"Guides & FAQ","kind_species":"Pokémon","kind_trainer":"Trainer","menu":"Menü","menu_close":"Menü schließen","search":"Suche","search_best":"Vielleicht hilft das:","search_failed":"Der Suchindex konnte nicht geladen werden.","search_hint":"Tippe, um alles zu durchsuchen.","search_keys_close":"schließen","search_keys_move":"wählen","search_keys_open":"öffnen","search_loading":"Suchindex wird geladen …","search_more":"+ {n} weitere, bitte Suche verfeinern","search_none":"Nichts gefunden für „{q}“.","search_placeholder":"Name, Stichwort oder Frage …","search_results":"Suchergebnisse","unfold_all":"Alles ausklappen"},"en":{"close":"Close","filter_all":"All","filter_count":"{shown} of {total}","filter_none":"Nothing matches this filter.","filter_picked":"{n} selected","fold_all":"Collapse all","kind_ability":"Abilities","kind_item":"Items","kind_location":"Places","kind_move":"Moves","kind_page":"Pages","kind_section":"Guides & FAQ","kind_species":"Pokémon","kind_trainer":"Trainers","menu":"Menu","menu_close":"Close menu","search":"Search","search_best":"This might help:","search_failed":"The search index could not be loaded.","search_hint":"Type to search everything.","search_keys_close":"close","search_keys_move":"select","search_keys_open":"open","search_loading":"Loading the search index …","search_more":"+ {n} more, please refine your search","search_none":"Nothing found for “{q}”.","search_placeholder":"Name, keyword or question …","search_results":"Search results","unfold_all":"Expand all"}})[lang] || {};

  function $(sel, el) { return (el || doc).querySelector(sel); }
  function $$(sel, el) { return Array.prototype.slice.call((el || doc).querySelectorAll(sel)); }
  function el(tag, cls, text) {
    var e = doc.createElement(tag);
    if (cls) e.className = cls;
    if (text != null) e.textContent = text;
    return e;
  }
  function store(key, value) {
    try {
      if (value === undefined) return localStorage.getItem(key);
      localStorage.setItem(key, value);
    } catch (e) { /* private mode, file:// restrictions */ }
    return null;
  }
  function fmt(s, vars) {
    return String(s || "").replace(/\{(\w+)\}/g, function (m, k) { return k in vars ? vars[k] : m; });
  }

  function script(file, done, failed) {
    var s = doc.createElement("script");
    s.src = file;
    s.onload = done;
    s.onerror = failed;
    doc.head.appendChild(s);
  }

  /* ---- every Pokémon in the game files: a switch on the Pokédex, off by default and remembered ---- */
  var allMons = store("oj-all-mons") === "1";
  try {
    if (new URLSearchParams(location.search).get("all") === "1") { allMons = true; store("oj-all-mons", "1"); }
  } catch (e) { /* no URL state */ }

  /* ---- text folding: keep in step with common/search.py fold() ---- */
  var UML = { "ä": "ae", "ö": "oe", "ü": "ue" };
  function fold(s) {
    s = String(s).toLowerCase().replace(/ß/g, "ss");
    if (s.normalize) s = s.normalize("NFD").replace(/[̀-ͯ]/g, "");
    return s.replace(/[^a-z0-9]+/g, " ").trim();
  }
  function altFold(s) {
    var low = String(s).toLowerCase();
    if (!/[äöü]/.test(low)) return "";
    return fold(low.replace(/[äöü]/g, function (c) { return UML[c]; }));
  }

  /* ---- theme ---- */
  function currentTheme() {
    var t = html.getAttribute("data-theme");
    if (t === "light" || t === "dark") return t;
    return window.matchMedia && matchMedia("(prefers-color-scheme: dark)").matches ? "dark" : "light";
  }
  /* one button that switches (wiki) or one for each side (start page) */
  var themeBtns = $$("[data-theme-toggle], [data-theme-set]");
  function showTheme() {
    var t = currentTheme();
    themeBtns.forEach(function (b) {
      b.setAttribute("aria-pressed", t === (b.getAttribute("data-theme-set") || "dark") ? "true" : "false");
    });
  }
  themeBtns.forEach(function (b) {
    b.addEventListener("click", function () {
      var t = b.getAttribute("data-theme-set") || (currentTheme() === "dark" ? "light" : "dark");
      html.setAttribute("data-theme", t);
      store("oj-theme", t);
      showTheme();
    });
  });
  showTheme();
  /* no choice yet: the page follows the device, the buttons too */
  if (window.matchMedia) {
    var device = matchMedia("(prefers-color-scheme: dark)");
    if (device.addEventListener) device.addEventListener("change", showTheme);
  }

  /* ---- language: same page in the other tree, keep query and hash, remember ---- */
  $$("a[data-lang]").forEach(function (a) {
    a.addEventListener("click", function () {
      store("oj-lang", a.getAttribute("data-lang"));
      a.href = a.getAttribute("href").split(/[?#]/)[0] + location.search + location.hash;
    });
  });

  /* ---- start page: once the menu is out of sight it stays at the top as a bar ---- */
  var startMenu = $(".start-menu");
  if (startMenu) {
    var place = el("div", "start-menu-place");
    startMenu.parentNode.insertBefore(place, startMenu);
    var setBar = function () {
      var bar = startMenu.classList.contains("is-bar");
      /* on phones the menu takes up room in the page, keep that room while it is away */
      if (!bar) {
        place.style.height = "";
        place.dataset.end = Math.round(startMenu.getBoundingClientRect().bottom + window.pageYOffset);
        place.dataset.room = getComputedStyle(startMenu).position === "static" ? startMenu.offsetHeight : 0;
      }
      var away = window.pageYOffset > +place.dataset.end;
      if (away === bar) return;
      place.style.height = away ? place.dataset.room + "px" : "";
      startMenu.classList.toggle("is-bar", away);
    };
    window.addEventListener("scroll", setBar, { passive: true });
    window.addEventListener("resize", function () { startMenu.classList.remove("is-bar"); setBar(); });
    setBar();
  }

  /* ---- menu (phones and tablets): the sidebar becomes a drawer ---- */
  var menuBtn = $("[data-menu]"), nav = $("#nav"), page = $("#main");
  if (menuBtn && nav) {
    var scrim = el("div", "scrim");
    doc.body.appendChild(scrim);
    menuBtn.setAttribute("role", "button");
    menuBtn.setAttribute("aria-expanded", "false");
    menuBtn.setAttribute("aria-controls", "nav");
    var setMenu = function (open) {
      html.classList.toggle("nav-open", open);
      menuBtn.setAttribute("aria-expanded", open ? "true" : "false");
      menuBtn.setAttribute("aria-label", open ? T.menu_close : T.menu);
      if (page) { if (open) page.setAttribute("inert", ""); else page.removeAttribute("inert"); }
      if (open) {
        var first = $("[aria-current]", nav) || $("a, summary", nav);
        if (first) first.focus();
      } else if (nav.contains(doc.activeElement)) {
        menuBtn.focus();
      }
    };
    menuBtn.addEventListener("click", function (e) {
      e.preventDefault();
      setMenu(!html.classList.contains("nav-open"));
    });
    menuBtn.addEventListener("keydown", function (e) {
      if (e.key === " ") { e.preventDefault(); menuBtn.click(); }
    });
    scrim.addEventListener("click", function () { setMenu(false); });
    doc.addEventListener("keydown", function (e) {
      if (e.key === "Escape" && html.classList.contains("nav-open")) setMenu(false);
    });
    if (window.matchMedia) {
      var wide = matchMedia("(min-width: 68.75rem)");
      var onWide = function () { if (wide.matches && html.classList.contains("nav-open")) setMenu(false); };
      if (wide.addEventListener) wide.addEventListener("change", onWide); else if (wide.addListener) wide.addListener(onWide);
    }
  }

  /* ---- menu entry of a list that opens filtered: mark it instead of the list itself ---- */
  if (nav && location.search) {
    var here = $("a[aria-current=page]", nav), asked = location.search.slice(1).split("&");
    $$("a[href*='?']", nav).forEach(function (a) {
      var parts = a.getAttribute("href").split("?");
      if (!here || parts[0] !== here.getAttribute("href") || asked.indexOf(parts[1]) < 0) return;
      here.removeAttribute("aria-current");
      a.setAttribute("aria-current", "page");
      here = null;
    });
  }

  /* the menu is longer than a small window: keep the current entry in view */
  var spot = nav && $("ul:not(.side-foot) > li > [aria-current]", nav), side = nav && $(".side-in", nav);
  if (spot && side && side.scrollHeight > side.clientHeight) {
    var below = spot.getBoundingClientRect().bottom - side.getBoundingClientRect().bottom;
    if (below > 0) side.scrollTop = below + 60;
  }

  /* ---- search: command palette over the whole site ---- */
  var search = (function () {
    var dlg, input, list, entries = null, state = "idle", active = -1, options = [], lastFocus = null, waiting = "", section = -1;
    var PER_GROUP = 7, SINGLE = 40;

    function build() {
      dlg = el("dialog", "search");
      dlg.setAttribute("aria-label", T.search);
      var top = el("div", "search-top");
      var ic = el("span", "i i-search");
      ic.setAttribute("aria-hidden", "true");
      input = el("input", "search-in");
      input.type = "search";
      input.placeholder = T.search_placeholder;
      input.autocomplete = "off";
      input.spellcheck = false;
      input.setAttribute("role", "combobox");
      input.setAttribute("aria-label", T.search);
      input.setAttribute("aria-expanded", "true");
      input.setAttribute("aria-controls", "search-list");
      input.setAttribute("aria-autocomplete", "list");
      var x = el("button", "search-x", "Esc");
      x.type = "button";
      x.setAttribute("aria-label", T.close);
      top.appendChild(ic); top.appendChild(input); top.appendChild(x);
      list = el("div", "search-list");
      list.id = "search-list";
      list.setAttribute("role", "listbox");
      list.setAttribute("aria-label", T.search_results);
      var foot = el("div", "search-foot");
      foot.setAttribute("aria-hidden", "true");
      [["↑↓", T.search_keys_move], ["↵", T.search_keys_open], ["Esc", T.search_keys_close]].forEach(function (k) {
        var s = el("span");
        s.appendChild(el("kbd", "", k[0]));
        s.appendChild(doc.createTextNode(k[1]));
        foot.appendChild(s);
      });
      dlg.appendChild(top); dlg.appendChild(list); dlg.appendChild(foot);
      doc.body.appendChild(dlg);
      x.addEventListener("click", close);
      dlg.addEventListener("click", function (e) { if (e.target === dlg) close(); });
      dlg.addEventListener("close", function () {
        html.classList.remove("search-open");
        if (lastFocus && lastFocus.focus) lastFocus.focus();
      });
      dlg.addEventListener("cancel", function () { /* Esc: native close */ });
      input.addEventListener("input", function () { run(input.value); });
      input.addEventListener("keydown", onKey);
      list.addEventListener("click", function (e) {
        var o = e.target.closest ? e.target.closest(".search-o") : null;
        if (o && !e.ctrlKey && !e.metaKey && !e.shiftKey && !e.altKey) { e.preventDefault(); go(o); }
      });
      list.addEventListener("mousemove", function (e) {
        var o = e.target.closest ? e.target.closest(".search-o") : null;
        if (o) select(options.indexOf(o), false);
      });
    }

    function message(text) {
      list.textContent = "";
      list.appendChild(el("p", "search-msg", text));
      options = []; active = -1;
      input.removeAttribute("aria-activedescendant");
    }

    function load() {
      if (state !== "idle") return;
      state = "loading";
      if (allMons) script(assets + "search-all-" + lang + ".js", index, index);
      else index();
    }
    function index() {
      script(assets + "search-" + lang + ".js", function () {
        var d = window.OJ_SEARCH, more = window.OJ_SEARCH_ALL;
        if (!d || !d.e) { state = "failed"; message(T.search_failed); return; }
        entries = (more && more.e ? d.e.concat(more.e) : d.e).map(function (r, i) {
          var f = fold(r[0]);
          return { t: r[0], k: r[1], u: r[2], i: r[4] || "", s: r[5] || "", f: f, a: altFold(r[0]),
            w: fold((r[3] || "") + " " + (r[5] || "")), b: r[6] || "", n: i };
        });
        entries.kinds = d.kinds;
        section = d.kinds.indexOf("section");
        /* the seventh field: words of the text for a section, a second spelling for a name */
        entries.forEach(function (e) { if (e.k !== section && e.b) { e.a = e.b; e.b = ""; } });
        state = "ready";
        run(waiting);
      }, function () { state = "failed"; message(T.search_failed); });
    }

    /* score of one token against a folded text: 0 exact, 1 prefix, 2 word start, 3 inside, -1 none */
    function hit(text, tok) {
      var p = text.indexOf(tok);
      if (p < 0) return -1;
      if (p === 0) return text.length === tok.length ? 0 : 1;
      if (text.indexOf(" " + tok) >= 0) return 2;
      return 3;
    }
    function score(e, toks, whole) {
      if (e.f === whole || (e.a && e.a === whole)) return 0;
      var total = 0;
      for (var i = 0; i < toks.length; i++) {
        var s = hit(e.f, toks[i]);
        if (e.a) { var s2 = hit(e.a, toks[i]); if (s2 >= 0 && (s < 0 || s2 < s)) s = s2; }
        if (s < 0) {
          var k = e.w ? hit(e.w, toks[i]) : -1;
          if (k >= 0) s = k <= 2 ? 5 : 6;
          else if (toks[i].length > 2 && e.b && (" " + e.b).indexOf(" " + toks[i]) >= 0) s = 8;
          else return -1;
        } else {
          s += 1;
        }
        total += s;
      }
      /* sections of the guides come after a name with the same score */
      return e.k === section ? total + .5 : total;
    }
    function strict(toks, whole) {
      var found = [], i, s;
      for (i = 0; i < entries.length; i++) {
        s = score(entries[i], toks, whole);
        if (s >= 0) found.push({ e: entries[i], s: s });
      }
      return found;
    }
    function inTitle(e, toks) {
      return toks.every(function (t) { return hit(e.f, t) >= 0 || (e.a && hit(e.a, t) >= 0); });
    }

    /* ---- whole questions: filler words are left out, rare words count more, small typos are fine ---- */
    var STOP = {};
    ("a actually already an and any anybody anyone anywhere are as at am be been but by can cant could did didnt do does doesnt doing dont else ever everywhere excuse for from game get gets getting got had has hasnt have havent having he hello help her here hey hi him his how i idea idk if im in into is isnt it its ive just keep kindly know let like lol looked looking many me mean my n need no nobody nothin nothing now obtain obtained of on one only or our please pls possible really seem seems searched searching she should since so some somehow someone somewhere sorry still stuck supposed sure tell than thank thanks that thats the their them then there these they thing things think this those to too tried try trying u ur us very wanna want was wasnt we were what whats when whenever where wheres which who whole whos whose why will with wont work working would wrong yall yes yet you your" +
      (lang === "de" ? " ab aber alle alles als also am an auch auf aus bei beim bekomme bekommen bekommt bekommst bin bitte brauche braucht da damit dann das dass dem den denn der des die dies diese diesem diesen dieser dieses doch dort du durch ein eine einem einen einer eines einfach er es etwas finde finden findet findest frage für fur gar geht geben gibt gibts habe haben hab hallo hast hat hatte helfen hey hier hilfe ich ihm ihn ihr im immer in irgendwie irgendwo ist ja jemand jetzt kann kannst kein keine keinen klappt komme kommen kommt konnen kriege kriegen leute mache machen macht mal man mein meine meinem meinen mich mir mit mochte moin muss mussen nach nicht nichts noch nun nur ob oder paar schon sehr sein seit sich sie sind so soll spiel steht uber um und uns vom von vor wann war warum was weil weiss weiter welche welchen welcher welches wenn wer wie wieso will wir wird wo woher wohin zu zum zur" : ""))
      .split(" ").forEach(function (w) { STOP[w] = 1; });

    /* the regions are named in almost every guide */
    var REGION = { kanto: 1, johto: 1, hoenn: 1 };

    var words = null, vocab = [], known = {};
    function buildWords() {
      words = Object.create(null);
      entries.forEach(function (e) {
        var seen = Object.create(null);
        function add(text, weight) {
          text.split(" ").forEach(function (w) {
            if (w.length < 2 || seen[w]) return;
            seen[w] = 1;
            if (!words[w]) { words[w] = []; vocab.push(w); }
            words[w].push([e, weight]);
          });
        }
        add(e.f, 3);
        if (e.a) add(e.a, 3);
        if (e.k === section) { add(e.w, 2.5); add(e.b, 1); }
      });
    }
    /* edits between two words (two swapped letters count as one), gives up above max */
    function edits(a, b, max) {
      var pp = [], p = [], c, i, j, low;
      for (j = 0; j <= b.length; j++) p[j] = j;
      for (i = 1; i <= a.length; i++) {
        c = [i]; low = i;
        for (j = 1; j <= b.length; j++) {
          c[j] = Math.min(p[j] + 1, c[j - 1] + 1, p[j - 1] + (a[i - 1] === b[j - 1] ? 0 : 1));
          if (i > 1 && j > 1 && a[i - 1] === b[j - 2] && a[i - 2] === b[j - 1]) c[j] = Math.min(c[j], pp[j - 2] + 1);
          if (c[j] < low) low = c[j];
        }
        if (low > max) return max + 1;
        pp = p; p = c;
      }
      return p[b.length];
    }
    /* words of the index that a typed word can stand for: [word, how sure 0-1] */
    function similar(tok) {
      if (known[tok]) return known[tok];
      if (!words) buildWords();
      var out = [];
      if (words[tok]) out.push([tok, 1]);
      if (tok.length > 3) vocab.forEach(function (w) {
        if (w === tok || Math.abs(w.length - tok.length) > 3 || w.length < 4) return;
        if (w.indexOf(tok) === 0 || tok.indexOf(w) === 0) out.push([w, .8]);
      });
      if (!out.length && tok.length > 3) {
        var best = tok.length > 7 ? 2 : 1;
        if (tok.length > 4) vocab.forEach(function (w) {
          if (w[0] !== tok[0] || Math.abs(w.length - tok.length) > best) return;
          var d = edits(tok, w, best);
          if (d < best) { best = d; out = []; }
          if (d === best) out.push([w, .6]);
        });
        /* four letters: only one missing letter is forgiven */
        else vocab.forEach(function (w) {
          if (w.length === 5 && w[0] === tok[0] && edits(tok, w, 1) === 1) out.push([w, .6]);
        });
      }
      known[tok] = out;
      return out;
    }
    function ask(toks) {
      var acc = {}, list = [], best = 0;
      toks.forEach(function (tok) {
        var near = similar(tok), hits = {}, n = 0;
        near.forEach(function (x) {
          words[x[0]].forEach(function (p) {
            var e = p[0], h = hits[e.n];
            if (!h) { h = hits[e.n] = { e: e, v: 0, len: 0, title: false }; n++; }
            if (x[1] * p[1] > h.v) { h.v = x[1] * p[1]; h.len = Math.min(tok.length, x[0].length); h.title = p[1] > 1; }
          });
        });
        var rare = Math.log(1 + entries.length / (n + 1)) * (REGION[tok] ? .5 : 1);
        for (var id in hits) {
          var h = hits[id], a = acc[id] || (acc[id] = { e: h.e, s: 0, len: 0, n: 0, strong: false });
          a.s += rare * h.v; a.len += h.len; a.n++; a.strong = a.strong || h.title;
        }
      });
      for (var id in acc) {
        var r = acc[id];
        if (r.e.k === section) {
          /* one ordinary word somewhere in the text is not an answer */
          if (!r.strong && (r.n < 2 || r.n * 3 < toks.length)) continue;
        } else {
          /* a name counts only when most of it was typed */
          var part = r.len / r.e.f.replace(/ /g, "").length;
          if (part <= .67) continue;
          r.s *= .85 * Math.min(1, part);
        }
        if (r.s > best) best = r.s;
        list.push(r);
      }
      return list.filter(function (r) { return r.s >= best * .4; }).map(function (r) { return { e: r.e, s: -r.s }; });
    }

    function mark(node, title, toks) {
      /* bold the first place a token starts a word (plain text nodes only) */
      var low = title.toLowerCase(), best = -1, len = 0;
      toks.forEach(function (t) {
        var p = low.indexOf(t);
        if (p >= 0 && (best < 0 || p < best)) { best = p; len = t.length; }
      });
      if (best < 0) { node.textContent = title; return; }
      node.appendChild(doc.createTextNode(title.slice(0, best)));
      node.appendChild(el("mark", "", title.slice(best, best + len)));
      node.appendChild(doc.createTextNode(title.slice(best + len)));
    }

    function run(q) {
      waiting = q;
      if (state === "idle") { message(T.search_loading); load(); return; }
      if (state === "loading") { message(T.search_loading); return; }
      if (state === "failed") { message(T.search_failed); return; }
      var whole = fold(q);
      if (!whole) { message(T.search_hint); return; }
      var toks = whole.split(" "), found = strict(toks, whole), question = false;
      var main = toks.filter(function (t) { return t.length > 1 && !STOP[t]; });
      if (main.length && (!found.length || (main.length < toks.length && !found.some(function (r) { return inTitle(r.e, toks); })))) {
        var other = [];
        if (main.length === 1) {
          other = strict(main, main[0]);
          if (!other.length && similar(main[0]).length) {
            main = [similar(main[0])[0][0]];
            other = strict(main, main[0]);
          }
          /* entries with the word in their name, and first of all the section that explains it */
          var named = other.filter(function (r) { return r.e.k === section || inTitle(r.e, main); });
          if (named.length) other = named;
          other.forEach(function (r) {
            if (r.e.k === section && inTitle(r.e, main)) r.s -= r.e.u.indexOf("#faq-") > 0 ? 2 : 1;
          });
        } else {
          other = ask(main);
        }
        if (other.length) { found = other; toks = main; question = true; }
      }
      if (!found.length) { message(fmt(T.search_none, { q: q.trim() })); return; }
      found.sort(function (a, b) { return a.s - b.s || a.e.t.length - b.e.t.length || a.e.n - b.e.n; });
      var groups = {}, order = [];
      found.forEach(function (r) {
        if (!groups[r.e.k]) { groups[r.e.k] = []; order.push(r.e.k); }
        groups[r.e.k].push(r);
      });
      order.sort(function (a, b) { return groups[a][0].s - groups[b][0].s || a - b; });
      var limit = order.filter(function (k) { return +k !== section; }).length <= 1 ? SINGLE : PER_GROUP;
      if (question && toks.length > 1) limit = 4;
      list.textContent = "";
      options = [];
      if (question && toks.length > 1) list.appendChild(el("p", "search-more", T.search_best));
      order.forEach(function (k) {
        var g = el("div");
        g.setAttribute("role", "group");
        var label = el("p", "search-g", T["kind_" + entries.kinds[k]] || "");
        label.id = "search-g" + k;
        g.setAttribute("aria-labelledby", label.id);
        g.appendChild(label);
        groups[k].slice(0, limit).forEach(function (r) {
          var a = el("a", "search-o");
          a.href = root + r.e.u;
          a.id = "search-o" + options.length;
          a.setAttribute("role", "option");
          a.setAttribute("aria-selected", "false");
          a.tabIndex = -1;
          if (r.e.i) {
            var im = doc.createElement("img");
            im.src = assets + r.e.i;
            im.alt = "";
            im.className = "px" + (r.e.i.indexOf("item/") === 0 ? " s-item" : "");
            im.width = im.height = r.e.i.indexOf("item/") === 0 ? 24 : 32;
            a.appendChild(im);
          } else {
            a.appendChild(el("span", "search-ph"));
          }
          var b = el("b");
          mark(b, r.e.t, toks);
          a.appendChild(b);
          if (r.e.s) a.appendChild(el("span", "search-s", r.e.s));
          g.appendChild(a);
          options.push(a);
        });
        if (groups[k].length > limit) g.appendChild(el("p", "search-more", fmt(T.search_more, { n: groups[k].length - limit })));
        list.appendChild(g);
      });
      list.scrollTop = 0;
      select(0, false);
    }

    function select(i, scroll) {
      if (i < 0 || i >= options.length) return;
      if (active >= 0 && options[active]) options[active].setAttribute("aria-selected", "false");
      active = i;
      options[i].setAttribute("aria-selected", "true");
      input.setAttribute("aria-activedescendant", options[i].id);
      if (scroll && options[i].scrollIntoView) options[i].scrollIntoView({ block: "nearest" });
    }

    function onKey(e) {
      if (e.key === "Escape") { e.preventDefault(); close(); }
      else if (e.key === "ArrowDown") { e.preventDefault(); select(Math.min(active + 1, options.length - 1), true); }
      else if (e.key === "ArrowUp") { e.preventDefault(); select(Math.max(active - 1, 0), true); }
      else if (e.key === "Home" && options.length && !input.value) { e.preventDefault(); select(0, true); }
      else if (e.key === "Enter") {
        e.preventDefault();
        if (active >= 0 && options[active]) {
          if (e.ctrlKey || e.metaKey) window.open(options[active].href, "_blank");
          else go(options[active]);
        }
      }
    }
    /* a section of the page that is already open: close the search, then jump */
    function go(a) {
      var here = a.href.split("#")[0] === location.href.split("#")[0];
      if (here) close();
      if (here && a.href === location.href) openHash();
      else location.href = a.href;
    }

    function open() {
      if (!dlg) build();
      if (dlg.open) { input.focus(); input.select(); return; }
      lastFocus = doc.activeElement;
      html.classList.add("search-open");
      if (dlg.showModal) dlg.showModal(); else dlg.setAttribute("open", "");
      input.focus();
      input.select();
      run(input.value);
    }
    function close() {
      if (!dlg) return;
      if (dlg.close) dlg.close(); else { dlg.removeAttribute("open"); html.classList.remove("search-open"); }
    }
    return { open: open, close: close };
  })();

  $$("[data-search-open]").forEach(function (b) {
    b.addEventListener("click", function () { search.open(); });
  });
  doc.addEventListener("keydown", function (e) {
    var k = e.key;
    if ((k === "k" || k === "K") && (e.ctrlKey || e.metaKey) && !e.altKey) { e.preventDefault(); search.open(); return; }
    if (k === "/" && !e.ctrlKey && !e.metaKey && !e.altKey) {
      var t = e.target, tag = t && t.tagName;
      if (tag === "INPUT" || tag === "TEXTAREA" || tag === "SELECT" || (t && t.isContentEditable)) return;
      e.preventDefault();
      search.open();
    }
  });

  /* ---- the switch for every Pokémon: adds the tiles, counts like the official Pokédex ---- */
  function addAllMons(list, form) {
    var d = window.OJ_DEX_ALL;
    if (!d) return;
    var own = $$(":scope > li", list), box = doc.createElement("ul");
    box.innerHTML = d.tiles.join("");
    own.forEach(function (li, i) {
      var no = ("00" + d.nat[i]).slice(-3 - (d.nat[i] > 999));
      li.nat = d.nat[i];
      li.setAttribute("data-text", li.getAttribute("data-text").replace(/ \d+ \d+(?= |$)/, " " + no + " " + d.nat[i]));
      $(".ent-no", li).textContent = "#" + no;
    });
    var more = $$(":scope > li", box);
    more.forEach(function (li) { li.nat = +$(".ent-no", li).textContent.slice(1); });
    own.concat(more).sort(function (a, b) { return a.nat - b.nat; }).forEach(function (li) { list.appendChild(li); });
    ["gen", "how"].forEach(function (key) {
      var s = $("select[name=" + key + "]", form);
      if (!s) return;
      d[key].forEach(function (o) {
        var opt = $("option[value='" + o[0] + "']", s) || new Option(o[1], o[0]);
        s.appendChild(opt);
      });
    });
  }
  /* ---- filter bars ---- */
  $$("form[data-filter]").forEach(function (form) {
    var box = $("[data-all-mons='" + form.getAttribute("data-filter") + "']");
    function start() { filterBar(form); }
    if (!box) { start(); return; }
    var on = $("input", box);
    on.checked = allMons;
    box.hidden = false;
    on.addEventListener("change", function () {
      store("oj-all-mons", on.checked ? "1" : "0");
      try {
        var p = new URLSearchParams(location.search);
        p.delete("all");
        history.replaceState(null, "", location.pathname + (p.toString() ? "?" + p : "") + location.hash);
      } catch (e) { /* no URL state */ }
      location.reload();
    });
    if (!allMons) { start(); return; }
    script(assets + "dex-all-" + lang + ".js", function () {
      addAllMons(doc.getElementById(form.getAttribute("data-filter")), form);
      start();
    }, start);
  });
  function filterBar(form) {
    var target = doc.getElementById(form.getAttribute("data-filter"));
    if (!target) return;
    var nodes = $$("[data-text]", target);
    var items = nodes.map(function (n) { return { n: n, t: " " + n.getAttribute("data-text") + " ", g: n.closest ? n.closest("[data-group]") : null }; });
    var groups = $$("[data-group]", target);
    if (target.hasAttribute("data-group")) groups.push(target);
    var text = $("input[name=q]", form), selects = $$("select", form), chipsets = $$(".filter-chips", form);
    var count = $(".filter-count", form), reset = $(".filter-reset", form);
    var none = el("p", "filter-none", T.filter_none);
    none.hidden = true;
    target.parentNode.insertBefore(none, target.nextSibling);
    var facets = {};
    var timer = 0;

    /* every facet can hold several values: any of them fits, or all of them with data-match="all" */
    function chipValues(set) {
      return $$("button[aria-pressed=true]", set).map(function (b) { return b.getAttribute("data-value"); });
    }
    /* a select box becomes a drop-down list with check boxes */
    var picks = selects.map(function (s) {
      var wrap = el("div", "msel");
      var btn = el("button", "msel-btn");
      btn.type = "button";
      btn.setAttribute("aria-haspopup", "true");
      btn.setAttribute("aria-expanded", "false");
      var list = el("div", "msel-list");
      list.hidden = true;
      var boxes = $$("option", s).filter(function (o) { return o.value; }).map(function (o) {
        var lab = el("label", "msel-opt");
        var cb = doc.createElement("input");
        cb.type = "checkbox";
        cb.value = o.value;
        lab.appendChild(cb);
        lab.appendChild(doc.createTextNode(" " + o.textContent));
        list.appendChild(lab);
        return { cb: cb, lab: lab, region: o.getAttribute("data-region") };
      });
      wrap.appendChild(btn);
      wrap.appendChild(list);
      s.hidden = true;
      s.parentNode.insertBefore(wrap, s.nextSibling);
      function label() {
        var on = boxes.filter(function (x) { return x.cb.checked; });
        btn.textContent = on.length === 0 ? T.filter_all
          : on.length === 1 ? on[0].lab.textContent.trim() : fmt(T.filter_picked, { n: on.length });
        btn.classList.toggle("is-on", on.length > 0);
      }
      function open(yes) {
        list.hidden = !yes;
        btn.setAttribute("aria-expanded", yes ? "true" : "false");
      }
      btn.addEventListener("click", function () { open(list.hidden); });
      list.addEventListener("change", function () { label(); apply(); });
      doc.addEventListener("click", function (e) { if (!wrap.contains(e.target)) open(false); });
      wrap.addEventListener("keydown", function (e) { if (e.key === "Escape") { open(false); btn.focus(); } });
      var p = {
        name: s.name, all: s.getAttribute("data-match") === "all", boxes: boxes, label: label,
        values: function () { return boxes.filter(function (x) { return x.cb.checked; }).map(function (x) { return x.cb.value; }); },
        set: function (vals) { boxes.forEach(function (x) { x.cb.checked = vals.indexOf(x.cb.value) >= 0; }); label(); }
      };
      label();
      return p;
    });
    var all = {};
    picks.forEach(function (p) { all[p.name] = p.all; });
    chipsets.forEach(function (s) { all[s.getAttribute("data-key")] = s.getAttribute("data-match") === "all"; });
    /* options bound to a region are only offered for the chosen regions */
    function regionOptions() {
      var regions = [];
      chipsets.forEach(function (s) { if (s.getAttribute("data-key") === "region") regions = chipValues(s); });
      picks.forEach(function (p) {
        p.boxes.forEach(function (x) {
          var off = !!x.region && regions.length > 0 && regions.indexOf(x.region) < 0;
          x.lab.hidden = off;
          if (off && x.cb.checked) x.cb.checked = false;
        });
        p.label();
      });
    }
    function apply() {
      regionOptions();
      var toks = text ? fold(text.value).split(" ").filter(Boolean) : [];
      var keys = [];
      picks.forEach(function (p) { facets[p.name] = p.values(); });
      chipsets.forEach(function (s) { facets[s.getAttribute("data-key")] = chipValues(s); });
      for (var k in facets) if (facets[k].length) keys.push(k);
      var shown = 0, i, j, n, it, ok, v, want, hit;
      for (i = 0; i < items.length; i++) {
        it = items[i];
        ok = true;
        for (j = 0; ok && j < toks.length; j++) if (it.t.indexOf(toks[j]) < 0) ok = false;
        for (j = 0; ok && j < keys.length; j++) {
          v = " " + (it.n.getAttribute("data-" + keys[j]) || "") + " ";
          want = facets[keys[j]];
          hit = 0;
          for (n = 0; n < want.length; n++) if (v.indexOf(" " + want[n] + " ") >= 0) hit++;
          if (all[keys[j]] ? hit < want.length : hit === 0) ok = false;
        }
        if (it.n.hidden === ok) it.n.hidden = !ok;
        if (ok) shown++;
      }
      groups.forEach(function (g) {
        if (g === target) return;
        g.hidden = !$("[data-text]:not([hidden])", g);
      });
      var filtered = toks.length > 0 || keys.length > 0;
      /* groups that start folded open while a filter is set, and fold again without one */
      if (filtered !== target.classList.contains("is-filtered")) {
        target.classList.toggle("is-filtered", filtered);
        $$(".letters a[aria-current]").forEach(function (a) { a.removeAttribute("aria-current"); });
        $$(".start-closed", target).forEach(function (g) {
          g.classList.toggle("is-closed", !filtered);
          var h = g.firstElementChild;
          if (h) h.setAttribute("aria-expanded", filtered ? "true" : "false");
        });
        try { target.dispatchEvent(new CustomEvent("oj-filter", { detail: filtered })); } catch (e) { /* old browsers */ }
      }
      if (count) count.textContent = fmt(T.filter_count, { shown: shown, total: items.length });
      if (reset) reset.hidden = !filtered;
      none.hidden = shown > 0;
      try {
        var p = new URLSearchParams(location.search);
        if (text) { if (text.value.trim()) p.set("q", text.value.trim()); else p.delete("q"); }
        for (k in facets) { if (facets[k].length) p.set(k, facets[k].join(",")); else p.delete(k); }
        var qs = p.toString();
        history.replaceState(null, "", location.pathname + (qs ? "?" + qs : "") + location.hash);
      } catch (e) { /* file:// may refuse; the filter still works */ }
    }
    function later() { clearTimeout(timer); timer = setTimeout(apply, 60); }

    try {
      var p0 = new URLSearchParams(location.search);
      if (text && p0.get("q")) text.value = p0.get("q");
      picks.forEach(function (p) { if (p0.get(p.name)) p.set(p0.get(p.name).split(",")); });
      chipsets.forEach(function (set) {
        var v = (p0.get(set.getAttribute("data-key")) || "").split(",");
        $$("button", set).forEach(function (b) { if (v.indexOf(b.getAttribute("data-value")) >= 0) b.setAttribute("aria-pressed", "true"); });
      });
    } catch (e) { /* no URL state */ }
    if (text) text.addEventListener("input", later);
    chipsets.forEach(function (set) {
      set.addEventListener("click", function (e) {
        var b = e.target.closest ? e.target.closest("button") : null;
        if (!b) return;
        b.setAttribute("aria-pressed", b.getAttribute("aria-pressed") === "true" ? "false" : "true");
        apply();
      });
    });
    form.addEventListener("submit", function (e) { e.preventDefault(); apply(); });
    form.addEventListener("reset", function () {
      chipsets.forEach(function (set) { $$("button", set).forEach(function (o) { o.setAttribute("aria-pressed", "false"); }); });
      picks.forEach(function (p) { p.set([]); });
      setTimeout(apply, 0);
    });
    form.hidden = false;
    apply();
  }

  /* ---- tabs: headings become a tab list ---- */
  var tabsets = $$("[data-tabs]").map(function (box) {
    var panels = $$(":scope > .tab", box);
    if (panels.length < 2) return null;
    var sync = box.getAttribute("data-sync");
    var bar = el("div", "tablist");
    bar.setAttribute("role", "tablist");
    if (box.getAttribute("aria-label")) bar.setAttribute("aria-label", box.getAttribute("aria-label"));
    var tabs = panels.map(function (p, i) {
      var h = $(".tab-h", p);
      var b = el("button", "", h ? h.textContent : String(i + 1));
      b.type = "button";
      b.id = p.id + "-tab";
      b.setAttribute("role", "tab");
      b.setAttribute("aria-controls", p.id);
      p.setAttribute("role", "tabpanel");
      p.setAttribute("aria-labelledby", b.id);
      b.addEventListener("click", function () { show(i, false); if (sync) spread(i); });
      bar.appendChild(b);
      return b;
    });
    function show(n, focus) {
      panels.forEach(function (p, i) {
        p.hidden = i !== n;
        tabs[i].setAttribute("aria-selected", i === n ? "true" : "false");
        tabs[i].tabIndex = i === n ? 0 : -1;
      });
      if (focus) tabs[n].focus();
    }
    bar.addEventListener("keydown", function (e) {
      var i = tabs.indexOf(doc.activeElement), n = -1;
      if (i < 0) return;
      if (e.key === "ArrowRight") n = (i + 1) % tabs.length;
      else if (e.key === "ArrowLeft") n = (i - 1 + tabs.length) % tabs.length;
      else if (e.key === "Home") n = 0;
      else if (e.key === "End") n = tabs.length - 1;
      if (n >= 0) { e.preventDefault(); show(n, true); if (sync) spread(n); }
    });
    /* the same choice in every set of this kind, on this page and the next ones */
    function spread(n) {
      var top = bar.getBoundingClientRect().top;
      tabsets.forEach(function (s) { if (s.sync === sync && n < s.panels.length) s.show(n, false); });
      window.scrollBy(0, bar.getBoundingClientRect().top - top);
      store("oj-tab-" + sync, String(n));
    }
    box.insertBefore(bar, panels[0]);
    box.classList.add("is-on");
    show(sync && store("oj-tab-" + sync) === "1" ? 1 : 0, false);
    return { panels: panels, show: show, sync: sync };
  }).filter(Boolean);
  /* ---- section tabs: the main sections of a page, one at a time ---- */
  var secTabs = (function () {
    var body = $("body:not(.no-tabs) .page-body");
    if (!body) return null;
    var secs = $$(".sec", body).filter(function (s) {
      return s.parentNode === body && s.id && s.firstElementChild && s.firstElementChild.tagName === "H2";
    });
    if (secs.length < 2) return null;
    /* a page that fits on the screen anyway keeps its sections below each other */
    if (body.offsetHeight < window.innerHeight * 0.8) return null;
    /* a filter bar that spans several sections needs all of them on screen */
    var spans = $$("form[data-filter]").some(function (f) {
      var t = doc.getElementById(f.getAttribute("data-filter"));
      return t && secs.filter(function (s) { return t === s || t.contains(s); }).length > 1;
    });
    if (spans) return null;
    var bar = el("div", "tablist sectabs");
    bar.setAttribute("role", "tablist");
    var tabs = secs.map(function (s, i) {
      var b = el("button", "", s.firstElementChild.textContent);
      b.type = "button";
      b.id = s.id + "-sectab";
      b.setAttribute("role", "tab");
      b.setAttribute("aria-controls", s.id);
      s.setAttribute("role", "tabpanel");
      s.setAttribute("aria-labelledby", b.id);
      b.addEventListener("click", function () {
        show(i, false);
        try { history.replaceState(null, "", location.pathname + location.search + "#" + s.id); } catch (e) { /* file:// */ }
      });
      bar.appendChild(b);
      return b;
    });
    function show(n, focus) {
      secs.forEach(function (s, i) {
        s.hidden = i !== n;
        tabs[i].setAttribute("aria-selected", i === n ? "true" : "false");
        tabs[i].tabIndex = i === n ? 0 : -1;
      });
      if (focus) tabs[n].focus();
    }
    bar.addEventListener("keydown", function (e) {
      var i = tabs.indexOf(doc.activeElement), n = -1;
      if (i < 0) return;
      if (e.key === "ArrowRight") n = (i + 1) % tabs.length;
      else if (e.key === "ArrowLeft") n = (i - 1 + tabs.length) % tabs.length;
      else if (e.key === "Home") n = 0;
      else if (e.key === "End") n = tabs.length - 1;
      if (n >= 0) { e.preventDefault(); show(n, true); }
    });
    body.insertBefore(bar, secs[0]);
    body.classList.add("is-tabbed");
    if (page) page.classList.add("has-tabs");
    show(0, false);
    return { secs: secs, show: show };
  })();
  /* ---- sections fold: click a heading to hide or show its section ---- */
  if (window.matchMedia && window.matchMedia("(max-width: 40rem)").matches) {
    $$("[data-phone-fold] .sec").forEach(function (s) { s.classList.add("start-closed"); });
  }
  var folds = $$("body:not(.no-tabs) .page-body .sec > h2, body:not(.no-tabs) .page-body .sub > h3").filter(function (h) {
    return !secTabs || secTabs.secs.indexOf(h.parentNode) < 0;
  }).map(function (h) {
    var box = h.parentNode;
    h.setAttribute("role", "button");
    h.tabIndex = 0;
    h.classList.add("fold-h");
    function set(open) {
      box.classList.toggle("is-closed", !open);
      h.setAttribute("aria-expanded", open ? "true" : "false");
    }
    function toggle() { set(box.classList.contains("is-closed")); syncAll(); }
    h.addEventListener("click", function (e) { if (!e.target.closest("a")) toggle(); });
    h.addEventListener("keydown", function (e) {
      if (e.key === "Enter" || e.key === " ") { e.preventDefault(); toggle(); }
    });
    set(!box.classList.contains("start-closed") || !!(box.closest && box.closest(".is-filtered")));
    return { box: box, set: set, main: h.tagName === "H2" };
  });
  /* ---- letter bar: one letter group at a time, shown below the bar ---- */
  $$(".letters").forEach(function (bar) {
    var wrap = bar.nextElementSibling, links = $$("a", bar);
    if (!wrap) return;
    function show(id) {
      folds.forEach(function (f) {
        if (wrap.contains(f.box) && f.box.classList.contains("start-closed")) f.set(f.box.id === id);
      });
      links.forEach(function (a) {
        if (id && a.getAttribute("href") === "#" + id) a.setAttribute("aria-current", "true");
        else a.removeAttribute("aria-current");
      });
    }
    links.forEach(function (a) {
      a.setAttribute("role", "button");
      a.addEventListener("click", function (e) {
        e.preventDefault();
        show(a.hasAttribute("aria-current") ? null : a.getAttribute("href").slice(1));
      });
    });
    /* the first letter is open from the start, and again when a filter is cleared */
    function first() { if (links.length) show(links[0].getAttribute("href").slice(1)); }
    if (!wrap.classList.contains("is-filtered")) first();
    wrap.addEventListener("oj-filter", function (e) { if (!e.detail) first(); });
  });
  var allBtn = null;
  function syncAll() {
    if (!allBtn) return;
    var anyOpen = folds.some(function (f) { return f.main && !f.box.classList.contains("is-closed"); });
    allBtn.textContent = anyOpen ? T.fold_all : T.unfold_all;
    allBtn.setAttribute("data-open", anyOpen ? "1" : "0");
  }
  if (folds.filter(function (f) { return f.main; }).length > 1) {
    var body = $(".page-body");
    allBtn = el("button", "fold-all");
    allBtn.type = "button";
    allBtn.addEventListener("click", function () {
      var close = allBtn.getAttribute("data-open") === "1";
      folds.forEach(function (f) { if (f.main) f.set(!close); });
      syncAll();
    });
    body.insertBefore(allBtn, body.firstChild);
    syncAll();
  }
  function openHash() {
    var id = decodeURIComponent(location.hash.slice(1));
    if (!id) return;
    var t = doc.getElementById(id);
    if (!t) return;
    tabsets.forEach(function (s) {
      s.panels.forEach(function (p, i) { if (p === t || p.contains(t)) s.show(i, false); });
    });
    var isTab = false;
    if (secTabs) secTabs.secs.forEach(function (x, i) {
      if (x === t || x.contains(t)) { secTabs.show(i, false); isTab = x === t; }
    });
    folds.forEach(function (f) { if (f.box === t || f.box.contains(t)) f.set(true); });
    for (var d = t; d && d !== doc.body; d = d.parentNode) if (d.tagName === "DETAILS") d.open = true;
    syncAll();
    if (t.scrollIntoView && !isTab) t.scrollIntoView();
  }
  openHash();
  window.addEventListener("hashchange", openHash);

  /* ---- pictures of maps and puzzles: larger in a window over the page; back, Esc, x or a click beside it closes ---- */
  (function () {
    var dlg, area, title, img, big = false;
    if (!window.HTMLDialogElement) return;
    function build() {
      dlg = el("dialog", "zoom");
      var bar = el("div", "zoom-bar"), x = el("button", "zoom-x", "×");
      title = el("span");
      x.type = "button";
      x.setAttribute("aria-label", T.close);
      bar.appendChild(title); bar.appendChild(x);
      area = el("div", "zoom-area");
      dlg.appendChild(bar); dlg.appendChild(area);
      doc.body.appendChild(dlg);
      x.addEventListener("click", shut);
      area.addEventListener("click", function (e) {
        if (e.target !== img) { shut(); return; }
        var r = img.getBoundingClientRect(), fx = (e.clientX - r.left) / r.width, fy = (e.clientY - r.top) / r.height;
        big = !big;
        size();
        area.scrollLeft = fx * img.width - area.clientWidth / 2;
        area.scrollTop = fy * img.height - area.clientHeight / 2;
      });
      dlg.addEventListener("close", function () {
        html.classList.remove("zoom-open");
        if (history.state && history.state.zoom) history.back();
      });
      window.addEventListener("popstate", function () { if (dlg.open) dlg.close(); });
      window.addEventListener("resize", function () { if (dlg.open) size(); });
    }
    function shut() { dlg.close(); }
    function size() {
      var w = img.naturalWidth, h = img.naturalHeight, pad = 24;
      if (!w || !h) return;
      var k = Math.min((area.clientWidth - pad) / w, (area.clientHeight - pad / 2) / h, 4);
      if (k > 1) k = Math.floor(k * 2) / 2;
      if (big) k = Math.max(2 * k, 1);
      img.style.width = Math.round(w * k) + "px";
      img.style.height = Math.round(h * k) + "px";
      area.classList.toggle("is-big", big);
    }
    function open(src, text) {
      if (!dlg) build();
      title.textContent = text;
      dlg.setAttribute("aria-label", text);
      area.textContent = "";
      img = el("img");
      img.alt = text;
      img.onload = size;
      img.src = src;
      area.appendChild(img);
      big = false;
      html.classList.add("zoom-open");
      dlg.showModal();
      history.pushState({ zoom: 1 }, "");
      size();
    }
    $$(".pz-fig img").forEach(function (i) { i.classList.add("zoomable"); });
    doc.addEventListener("click", function (e) {
      if (e.ctrlKey || e.metaKey || e.shiftKey || e.altKey || !e.target.closest) return;
      var a = e.target.closest("figure.map a"), i = a ? $("img", a) : e.target.closest(".pz-fig img");
      if (!i) return;
      e.preventDefault();
      var cap = $("figcaption", i.closest("figure"));
      open(a ? a.href : i.src, i.alt || (cap ? cap.textContent : ""));
    });
  })();

  /* ---- clickable region maps: light up every spot of a place and name it ---- */
  $$(".rmap-nav").forEach(function (fig) {
    var cap = $("figcaption", fig), hint = cap ? cap.getAttribute("data-hint") : "";
    var spots = $$(".rmap-a", fig);
    function hot(name, href) {
      spots.forEach(function (a) { a.classList.toggle("is-hot", !!name && a.getAttribute("data-name") === name); });
      if (!cap) return;
      cap.textContent = name || hint;
      if (name && href) {
        var go = el("a", "rmap-go", cap.getAttribute("data-open"));
        go.href = href;
        cap.appendChild(go);
      }
    }
    /* a finger covers several routes: the first tap picks the place, the button below opens it */
    if (window.matchMedia && window.matchMedia("(hover: none)").matches) {
      fig.classList.add("is-touch");
      spots.forEach(function (a) {
        a.addEventListener("click", function (e) {
          if (a.classList.contains("is-hot")) return;
          e.preventDefault();
          hot(a.getAttribute("data-name"), a.getAttribute("href"));
        });
      });
      return;
    }
    spots.forEach(function (a) {
      a.addEventListener("mouseenter", function () { hot(a.getAttribute("data-name")); });
      a.addEventListener("focus", function () { hot(a.getAttribute("data-name")); });
    });
    fig.addEventListener("mouseleave", function () { hot(""); });
  });

  /* ---- changelog: fold all pictures away or show them again ---- */
  $$(".cl-all").forEach(function (b) {
    var pics = $$(".cl-pics"), hide = b.textContent;
    b.hidden = false;
    b.addEventListener("click", function () {
      var open = b.textContent !== hide;
      pics.forEach(function (d) { d.open = open; });
      b.textContent = open ? hide : b.getAttribute("data-all");
    });
  });

  /* ---- visit counter: total of the whole site, shown small in the footer ---- */
  $$("[data-visits]").forEach(function (box) {
    if (!window.fetch) return;
    fetch(box.getAttribute("data-visits")).then(function (r) { return r.ok ? r.json() : null; }).then(function (d) {
      /* page views, as the dashboard shows them; a total of 0 stays hidden */
      var n = d && d.count != null ? String(d.count) : "";
      if (!n || !/[1-9]/.test(n)) return;
      box.textContent = fmt(box.getAttribute("data-label"), { n: n });
      box.hidden = false;
    }).catch(function () { /* blocked or offline: no counter */ });
  });

  /* ---- outline: mark the section in view ---- */
  var outline = $(".outline");
  if (outline && "IntersectionObserver" in window) {
    var links = {}, visible = {};
    $$("a", outline).forEach(function (a) { links[a.getAttribute("href").slice(1)] = a; });
    var cur = null;
    var io = new IntersectionObserver(function (es) {
      es.forEach(function (e) { visible[e.target.id] = e.isIntersecting; });
      var first = null;
      for (var id in links) if (visible[id]) { first = id; break; }
      if (first && first !== cur) {
        if (cur && links[cur]) links[cur].removeAttribute("aria-current");
        links[first].setAttribute("aria-current", "true");
        cur = first;
      }
    }, { rootMargin: "-64px 0px -55% 0px" });
    for (var id in links) { var s = doc.getElementById(id); if (s) io.observe(s); }
  }
})();
