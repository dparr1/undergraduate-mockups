"""Course-list pages (Undergraduate Courses, Advanced, Graduate, Seminars, Special Work).

render(body, key) reads the courses on a page, brings them in line with the UNC catalog
(catalog_geog.json), and lays them out as readable course cards: a GEOG number badge, the
title, credits, cross-listings, the prerequisites on their own line, then the description.
Long pages are grouped by level, with jump links at the top.

It reads either the live page's paragraphs ("<p><strong>115 Title (3).</strong> ...") or its own
cards, so rebuilding a page that is already done gives the same result.
"""
import html
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
CATALOG = json.load(open(os.path.join(HERE, "catalog_geog.json"), encoding="utf-8"))["courses"]

# ---- the course lists against the catalog (catalog.unc.edu/courses/geog/, December 2026)
DROPPED = ["434", "454", "481"]                       # no longer in the catalog
RENUMBERED = {"210": "210I", "293": "298", "447": "447I"}  # old number -> catalog number
RETITLED = ["115", "124", "237", "254", "370", "428", "435", "437", "442", "477", "480", "491", "544", "591",
            "650", "993", "994"]                      # outdated titles: use the catalog's
SPECIAL_WORK = {"691H", "692H", "900", "993", "994"}  # listed on the Special Work page only

# page key -> (lowest, highest course number it lists, and adds from the catalog), level groups or None
PAGES = {
    "course-list": ((0, 399), [("fys", "First-Year Seminars", 0, 99), ("100", "100-level", 100, 199),
                               ("200", "200-level", 200, 299), ("300", "300-level", 300, 399)]),
    "courses-advanced": ((400, 699), [("400", "400-level", 400, 499), ("500", "500-level", 500, 599),
                                      ("600", "600-level", 600, 699)]),
    "courses-graduate": ((700, 799), None),
    "courses-seminars": ((800, 899), None),
    "courses-special": (None, None),
}

INTROS = {  # page key -> the opening paragraph to use instead of the live page's (its notes are kept)
    "course-list": "The following courses are available for undergraduate students at UNC.",
}

OBSOLETE = [  # sentences in the live intro text that point at menus the mockup no longer has
    r"Please see the menu to the right for a full listing of courses\.",
    r"For courses offered during the current academic year, please use the .{1,12}Courses.{1,12} drop down menu\.",
]


def key(num):
    m = re.match(r"(\d+)(\w*)", num)
    return int(m.group(1)), m.group(2)


def text(h):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", h))).strip()


def esc(s):
    return html.escape(s, quote=False)


# ---------------------------------------------------------------- reading a page
P_COURSE = re.compile(r"<p\b[^>]*>\s*(?:<[^>]+>\s*)*(\d{2,3}[A-Z]?)\b(?:(?!</p>).)*</p>", re.S)
CARD = re.compile(r'<article class="mock-course"[^>]*>.*?</article>', re.S)
XLIST = re.compile(r"\(((?:[A-Z]{2,5} \d{2,3}[A-Z]?(?:,\s*)?)+)\)")
CREDITS = re.compile(r"\((\d+(?:\s*(?:-|\u2013|or)\s*\d+)?(?: or more)?)\.?\)\s*\.?\s*$")


def from_paragraph(p, num):
    """A live-page paragraph: heading in the first <strong>, description after it."""
    inner = re.sub(r"^<p\b[^>]*>|</p>$", "", p.strip())
    head = re.search(r"<strong>(.*?)</strong>", inner, re.S)
    if head and num in text(head.group(1))[:6]:
        head_t = text(head.group(1))
        desc = inner[head.end():]
        # a heading split over two <strong>s ("... (3)</strong><strong>.</strong>")
        desc = re.sub(r"^\s*(?:<strong>\s*\.?\s*</strong>)", "", desc)
    else:  # no bold heading: number and title run into the text
        head_t, desc = text(inner), ""
    head_t = re.sub(r"^" + num + r"\b\.?\s*", "", head_t).strip()
    xl = XLIST.search(head_t)
    xlist = xl.group(1) if xl else ""
    if xl:
        head_t = (head_t[:xl.start()] + head_t[xl.end():]).strip()
    cr = CREDITS.search(head_t)
    credits = cr.group(1).replace("\u2013", "-") if cr else ""
    title = (head_t[:cr.start()] if cr else head_t).strip().rstrip(".").strip()
    if not cr and not desc:  # "691H Honors Course By permission..." : keep it whole as the description
        title, desc = head_t.split(" By ")[0] if " By " in head_t else head_t, ""
    desc = re.sub(r"^[\s. ]+", "", desc)
    desc = re.sub(r"\s*style=\"[^\"]*\"", "", desc)
    desc = re.sub(r"</?span\b[^>]*>", "", desc).strip()
    return dict(num=num, title=title, credits=credits, xlist=xlist, desc=desc)


def from_card(c):
    g = lambda pat: (re.search(pat, c, re.S) or [None, ""])[1]  # noqa: E731
    return dict(num=g(r'data-num="([^"]*)"'), title=html.unescape(text(g(r'<h[23] class="mock-course-title"[^>]*>(.*?)</h[23]>'))),
                credits=g(r'data-credits="([^"]*)"'), xlist=g(r'data-xlist="([^"]*)"'),
                desc=(g(r'<p class="mock-course-req">(.*?)</p>') + " " + g(r'<div class="mock-course-desc">(.*?)</div>')).strip())


def read(body):
    """(intro html, [courses]) from a page body in either format."""
    items = []
    for m in CARD.finditer(body):
        items.append((m.start(), from_card(m.group(0))))
    if not items:
        for m in P_COURSE.finditer(body):
            items.append((m.start(), from_paragraph(m.group(0), m.group(1))))
    first = min([i for i, _ in items] + [len(body)])
    nav = body.find('<nav class="mock-course-levels"')
    intro = body[:nav if 0 <= nav < first else first]
    intro = re.sub(r'<div class="courseblock">\s*$', "", intro.strip())
    return intro, [c for _, c in items]


# ---------------------------------------------------------------- catalog
def from_catalog(num, old=None):
    c = CATALOG[num]
    return dict(num=num, title=c["title"], credits=c["credits"], xlist=(old or {}).get("xlist", ""), desc=esc(c["desc"]))


def apply_catalog(courses, page_key):
    out = []
    for c in courses:
        n = c["num"]
        if n in DROPPED:
            continue
        if n in RENUMBERED:  # the catalog's number, title and description
            c = from_catalog(RENUMBERED[n])
        elif n in RETITLED and n in CATALOG:
            c = dict(c, title=CATALOG[n]["title"], credits=CATALOG[n]["credits"])
        if not c["title"] and c["num"] in CATALOG:
            c = dict(c, title=CATALOG[c["num"]]["title"])
        if not c["credits"] and c["num"] in CATALOG:
            c = dict(c, credits=CATALOG[c["num"]]["credits"])
        out.append(c)
    rng = PAGES[page_key][0]
    if rng:
        have = {c["num"] for c in out}
        for n in CATALOG:
            if n not in have and n not in SPECIAL_WORK and rng[0] <= key(n)[0] <= rng[1]:
                out.append(from_catalog(n))
    seen, uniq = set(), []
    for c in sorted(out, key=lambda c: key(c["num"])):
        if c["num"] not in seen:
            seen.add(c["num"])
            uniq.append(c)
    return uniq


# ---------------------------------------------------------------- layout
REQ = re.compile(r"^((?:<[^>]+>)*\s*(?:Pre-?requisites?|Requisites?|Co-?requisites?)[,:]?\s+[^.]{2,200}?\.)(?=\s|$|<)", re.I)


def clean_intro(intro, page_key=None):
    t = intro
    for pat in OBSOLETE:
        t = re.sub(r"(?:<[^>]+>\s*)*" + pat + r"(?:\s*</[^>]+>)*", "", t)
    t = re.sub(r"\s*style=\"[^\"]*\"", "", t)
    t = re.sub(r"</?span\b[^>]*>", "", t)
    t = re.sub(r'\s*class="body"', "", t)
    t = re.sub(r"<p>\s*(?:&nbsp;| )?\s*</p>", "", t)
    out = [f'<p class="mock-course-intro">{esc(INTROS[page_key])}</p>'] if page_key in INTROS else []
    for p in re.findall(r"<p\b[^>]*>(.*?)</p>", t, re.S):
        tx = text(p)
        if not tx:
            continue
        # "Note: ..." becomes a note box; a note inside a longer paragraph is split out
        m = re.search(r"Note:\s*(.*)$", tx)
        lead = tx[:m.start()].strip() if m else tx
        if lead and page_key not in INTROS:
            out.append(f"<p class=\"mock-course-intro\">{esc(lead)}</p>")
        if m:
            note = re.sub(r"^(\d{3})\b", r"GEOG \1", m.group(1).strip())
            out.append(f'<p class="mock-course-note"><strong>Note:</strong> {esc(note)}</p>')
    return "\n".join(out)


def card(c):
    desc = c["desc"].strip()
    req = ""
    m = REQ.match(desc)
    if m:
        req = f'<p class="mock-course-req">{m.group(1).strip()}</p>'
        desc = desc[m.end():].strip()
    credits = c["credits"]
    cred_label = f'{credits} credit{"" if credits == "1" else "s"}' if credits else ""
    return (f'<article class="mock-course" id="geog-{c["num"].lower()}" data-num="{c["num"]}" data-credits="{esc(credits)}" '
            f'data-xlist="{esc(c["xlist"])}">'
            f'<div class="mock-course-head"><span class="mock-course-code">GEOG {c["num"]}</span>'
            f'<h3 class="mock-course-title">{esc(c["title"])}</h3>'
            + (f'<span class="mock-course-credits">{cred_label}</span>' if cred_label else "") + "</div>"
            + (f'<p class="mock-course-xlist">Cross-listed as {esc(c["xlist"])}</p>' if c["xlist"] else "")
            + req
            + f'<div class="mock-course-desc">{desc}</div></article>')


def render(body, page_key):
    """A course-list page body: intro, level links, then the course cards."""
    intro, courses = read(body)
    if not courses:
        return body
    courses = apply_catalog(courses, page_key)
    out = [clean_intro(intro, page_key)]
    groups = PAGES[page_key][1]
    if groups:
        filled = [(gid, label, [c for c in courses if lo <= key(c["num"])[0] <= hi]) for gid, label, lo, hi in groups]
        filled = [g for g in filled if g[2]]
        out.append('<nav class="mock-course-levels" aria-label="Course levels">'
                   + "".join(f'<a href="#level-{gid}">{label} <span>{len(cs)}</span></a>' for gid, label, cs in filled)
                   + "</nav>")
        for gid, label, cs in filled:
            out.append(f'<h2 class="mock-course-level" id="level-{gid}">{label}</h2>')
            out.append('<div class="mock-course-list">\n' + "\n".join(card(c) for c in cs) + "\n</div>")
    else:
        out.append('<div class="mock-course-list">\n' + "\n".join(card(c) for c in courses) + "\n</div>")
    out.append(f'<p class="mock-course-source">Course numbers, titles and credits follow the '
               f'<a href="https://catalog.unc.edu/courses/geog/">UNC Catalog</a>.</p>')
    return "\n".join(x for x in out if x)


def page(s, page_key):
    """render() on the main content of a whole page."""
    t = '<div id="parent-fieldname-text">'
    if t not in s:
        return s
    a = s.index(t) + len(t)
    b = s.rindex("</div></main>")
    return s[:a] + "\n" + render(s[a:b].strip(), page_key) + "\n" + s[b:]
