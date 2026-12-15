"""Build department-section mockup pages (Home, People, Graduates, Research, Courses,
Diversity, News) from saved copies of the live geography.unc.edu pages, styled like the
existing Undergraduate mockup pages, and rewrite the main menu on every page.

Usage: python -I build.py <mockup_root> <live_dir> <newsletter_img_dir>
       python -I build.py <mockup_root> --nav-only

--nav-only needs no downloads: it rewrites the menu, header Make a Gift button, section
sidebars, breadcrumbs and sitemap on the pages already built, turns a Faculty, Staff or Graduate Students page that
still holds the live table into the card directory, and refreshes the upcoming list on the
Events page from events.py. Page content is otherwise left alone.
"""
import hashlib
import json
import html
import os
import re
import shutil
import sys
import urllib.parse
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import news_posts as NP  # noqa: E402
import faculty  # noqa: E402
import events  # noqa: E402
import publications  # noqa: E402
import courses  # noqa: E402
import a11y  # noqa: E402
import theses  # noqa: E402
import alumni  # noqa: E402
import about  # noqa: E402
import mvv  # noqa: E402
import visiting  # noqa: E402

ROOT = sys.argv[1]
NAV_ONLY = sys.argv[2:3] == ["--nav-only"]
LIVE, NLIMG = (None, None) if NAV_ONLY else sys.argv[2:4]
GIFT_URL = "https://geography.unc.edu/give/"
SITE_IMG_DIR = os.path.join(ROOT, "assets", "images", "site")
NEWS_IMG_DIR = os.path.join(ROOT, "assets", "images", "news")
LIVE_BASE = "https://geography.unc.edu"
SUFFIX = " - Department of Geography and Environment"


# ---------------------------------------------------------------- site tree
class Node:
    def __init__(self, label, file=None, key=None, children=(), url=None, h1=None, mega_cap=None):
        self.label, self.file, self.key, self.url, self.h1 = label, file, key, url, h1
        self.children = list(children)
        self.mega_cap = mega_cap
        self.parent = None
        for c in self.children:
            c.parent = self

    @property
    def href(self):
        return self.file or self.url

    def walk(self):
        yield self
        for c in self.children:
            yield from c.walk()


def P(label, file, key, children=(), **kw):
    return Node(label, file, key, children, **kw)


def X(label, url):  # external link (menus only)
    return Node(label, url=url)


def G(label, file, children, **kw):  # group heading that links to an existing page
    return Node(label, file, None, children, **kw)


def L(label, file):  # link to a page that another section builds (menus and sidebars only)
    return Node(label, file)


pubs = [P(f"{y} Publications", f"research-publications-{y}.html", f"pubs-{y}") for y in range(publications.NEW_YEAR, 2009, -1)]
pubs.append(P("Publications Before 2010", "research-publications-before-2010.html", "pubs-before-2010"))

SECTIONS = [
    dict(id="home", cls="menu-home", label="About", top="Department Home",
         root=P("Home", "department-home.html", "home-landing", h1="Geography and Environment at UNC-Chapel Hill", children=[
             P("About the Department", "about-the-department.html", "about"),
             P("Mission, Vision and Values", "mission-vision-values.html", "vision"),
             P("Visiting the Department", "visiting-the-department.html", "visiting"),
             X("Geography News Submission", LIVE_BASE + "/geography-news-twitter-post-submission/"),
             P("Diversity", "diversity.html", "diversity", [
                 P("Diversity in Geography", "diversity-in-geography.html", "diversity-in-geography"),
                 P("Mission Statement", "diversity-mission-statement.html", "diversity-mission"),
                 P("The Diversity, Equity, and Inclusiveness Pathway", "diversity-dei-pathway.html", "dei-pathway"),
                 P("Social Justice Research at UNC-CH Geography and Environment", "diversity-social-justice-research.html", "sj-research"),
                 P("Teaching Social Justice at UNC-CH Geography and Environment", "diversity-teaching-social-justice.html", "sj-teaching")]),
         ])),
    dict(id="people", cls="menu-people", label="People", top="People Overview", flat=True,
         root=P("People", "people.html", "people", children=[
             P("Faculty", "people-faculty.html", "faculty"),
             P("Staff", "people-staff.html", "staff"),
             P("Emeritus Faculty", "people-emeritus-faculty.html", "emeritus"),
             P("Graduate Students", "people-graduate-students.html", "grad-students"),
             P("Adjunct and Affiliated Faculty", "people-adjunct-affiliated-faculty.html", "adjunct"),
         ])),
    "UNDERGRAD",
    dict(id="graduates", cls="menu-graduates", label="Graduate", top="Graduate Program Overview",
         root=P("Graduate Program", "graduate-program.html", "grad-program", children=[
             P("For Prospective Students", "graduate-prospective-students.html", "grad-prospective", [
                 P("How to Apply", "graduate-how-to-apply.html", "grad-apply")]),
             P("For Current Students", "graduate-current-students.html", "grad-current", [
                 P("Geography Graduate Handbook", "graduate-handbook.html", "grad-handbook"),
                 P("Awards and Fellowships", "graduate-awards-fellowships.html", "grad-awards")]),
             P("Recent Alumni", "graduate-recent-alumni.html", "recent-alumni"),
             P("Recent Dissertations and Theses", "graduate-recent-dissertations.html", "dissertations"),
             P("Dual Bachelor’s–Master’s Degree", "graduate-dual-degree.html", "dual-degree"),
             G("Courses", "courses-graduate.html", [
                 P("Graduate Courses", "courses-graduate.html", "courses-graduate"),
                 L("Courses for Advanced Undergraduate and Graduate Students", "courses-advanced-undergraduate-graduate.html"),
                 L("Spring 2027 Course Schedule", "courses-spring-2027.html"),
                 P("Seminars for Graduates", "courses-graduate-seminars.html", "courses-seminars"),
                 P("Special Work, Theses and Dissertations", "courses-special-work.html", "courses-special")]),
             X("GISc Certificate Program", "https://tarheels.live/gisc/"),
         ])),
    dict(id="research", cls="menu-research", label="Research", top="Research Overview",
         root=P("Research", "research-themes.html", "research", children=[
             G("Research Themes", "research-themes.html", [
                 P("Earth and Environment", "research-earth-environment.html", "theme-earth"),
                 P("Geographic Information Sciences and Geovisualization", "research-gis-geovisualization.html", "theme-gis"),
                 P("Culture, Society and Space", "research-culture-society-space.html", "theme-culture"),
                 P("Globalization and International Development", "research-globalization-development.html", "theme-globalization"),
                 P("Nature and Society", "research-nature-society.html", "theme-nature")]),
             P("Research Projects", "research-projects.html", "research-projects", [
                 P("Bounded Revolutions: Dien Bien Phu", "research-project-dien-bien-phu.html", "proj-dien-bien-phu"),
                 P("Cultivating Subjects: Vietnam’s Black River Region", "research-project-black-river.html", "proj-opium"),
                 P("Dr. Gökarıksel’s Research Projects", "research-project-gokariksel.html", "proj-gokariksel")]),
             P("Geography Active Grants", "research-active-grants.html", "active-grants"),
             P("Faculty and Student Publications", "research-publications.html", "publications", pubs, mega_cap=4),
             X("Southeast Regional Climate Center", "http://sercc.com/about-us"),
         ])),
    dict(id="news", cls="menu-news", label="News", top="All News",
         root=P("News", "news.html", "@news-index", children=[
             G("GIS@UNC Newsletter Stories", "news.html",
               [P(p["title"], p["slug"] + ".html", "@post:" + p["slug"]) for p in NP.POSTS], mega_cap=5),
             P("Department News", "recent-news.html", "recent-news", h1="Recent News"),
             P("Upcoming Events", "events.html", "events", h1="Upcoming Events"),
         ])),
]
# Built pages that live in the hand-built Undergraduate section, under Program Overview > Courses.
# They get the Undergraduate menu, sidebar and breadcrumbs (copied from courses.html), and are
# added to the Courses group in the Undergraduate menu, sidebars and sitemap.
UG_COURSES = [
    P("Undergraduate Courses (Under 400)", "courses-undergraduate-under-400.html", "course-list"),
    P("Courses for Advanced Undergraduate and Graduate Students", "courses-advanced-undergraduate-graduate.html", "courses-advanced"),
    P("Spring 2027 Course Schedule", "courses-spring-2027.html", "spring-2027"),
]
NEW_SECTIONS = [s for s in SECTIONS if s != "UNDERGRAD"]
for s in NEW_SECTIONS:
    for n in s["root"].walk():
        n.section = s

LIVE_URLS = {}
for f in () if NAV_ONLY else ("urls.txt", "urls2.txt", "urls3.txt"):
    for line in open(os.path.join(LIVE, f), encoding="utf-8"):
        k, u = line.split()
        LIVE_URLS[k] = u


def norm(u):
    u = html.unescape(u).split("#")[0].split("?")[0]
    u = re.sub(r"^(https?:)?//", "", u).lower().rstrip("/")
    return u


URLMAP = {}
for n in [n for s in NEW_SECTIONS for n in s["root"].walk()] + UG_COURSES:
    if n.key and n.key in LIVE_URLS:
        URLMAP.setdefault(norm(LIVE_URLS[n.key]), n.file)
URLMAP.update({norm(LIVE_BASE + p): f for p, f in {
    "/": "department-home.html",
    "/undergraduates/": "index.html",
    "/undergraduates/become-a-geography-major/": "undergraduate-degrees.html",
    "/courses-2/": "advising.html",
    "/undergraduates/geospatial-data-science-b-s/": "bs-geospatial-data-science.html",
    "/awards-and-scholarships/": "awards-scholarships.html",
    "/undergraduates/honors/": "honors.html",
    "/undergraduates/unc-national-university-singapore-joint-degree-program/": "study-abroad.html",
    "/undergraduates/careers/": "careers.html",
    "/recent-news/": "recent-news.html",
    "/events/": "events.html",
}.items()})


# ---------------------------------------------------------------- helpers
def balanced(s, start, tag):
    """Return end index of the element of type `tag` that opens at s[start]."""
    depth, i = 0, start
    pat = re.compile(rf"<(/?){tag}\b[^>]*>", re.I)
    for m in pat.finditer(s, start):
        depth += -1 if m.group(1) else 1
        if depth == 0:
            return m.end()
    raise ValueError("unbalanced " + tag)


def read(p):
    return open(p, encoding="utf-8").read()


def write(p, s):
    open(p, "w", encoding="utf-8", newline="").write(s)


UA = {"User-Agent": "Mozilla/5.0 (mockup builder)"}
_img_cache = {}


def local_image(url):
    url = html.unescape(url)
    if url.startswith("//"):
        url = "https:" + url
    if url in _img_cache:
        return _img_cache[url]
    name = os.path.basename(urllib.parse.urlparse(url).path)
    dest = os.path.join(SITE_IMG_DIR, name)
    if os.path.exists(dest) and _img_cache.get(("name", name)) not in (None, url):
        name = hashlib.md5(url.encode()).hexdigest()[:6] + "-" + name
        dest = os.path.join(SITE_IMG_DIR, name)
    if not os.path.exists(dest):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30) as r:
                data = r.read()
            open(dest, "wb").write(data)
        except Exception as e:  # keep the live URL if the download fails
            print("  image failed:", url, e)
            _img_cache[url] = url
            return url
    _img_cache[url] = "assets/images/site/" + name
    _img_cache[("name", name)] = url
    return _img_cache[url]


def rewrite_links(h):
    def a(m):
        u = m.group(2)
        if re.match(r"^(https?:)?//geography\.unc\.edu", u, re.I) and "wp-content" not in u:
            loc = URLMAP.get(norm(u))
            if loc:
                frag = "#" + u.split("#", 1)[1] if "#" in u else ""
                return f'{m.group(1)}"{loc}{frag}"'
            if u.startswith("//"):
                return f'{m.group(1)}"https:{u}"'
        elif u.startswith("//"):
            return f'{m.group(1)}"https:{u}"'
        return m.group(0)
    return re.sub(r'(href=)"([^"]*)"', a, h)


PEOPLE_PHOTO = ('<figure class="mock-page-photo"><img alt="Geography graduates with their families and faculty at the '
                'department&rsquo;s graduation ceremony" class="img-responsive" src="assets/images/site/geography-graduation.jpg" '
                'width="1600" height="600"/></figure>')


def people_photo(h):
    """People page: the department graduation photo, full width, in place of the live page's starfish."""
    h = re.sub(r'<p><img\b[^>]*starfish-300x225\.jpg[^>]*/?>', PEOPLE_PHOTO + "\n<p>", h, count=1)
    return h


def convert(main, key):
    h = re.sub(r'<div class="page-header">.*?</div>', "", main, count=1, flags=re.S)
    h = re.sub(r"<(script|style|noscript)\b.*?</\1>", "", h, flags=re.S | re.I)
    h = re.sub(r"<form\b.*?</form>", "", h, flags=re.S | re.I)
    h = re.sub(r"<!--.*?-->", "", h, flags=re.S)
    # unwrap links to full-size uploads around thumbnails
    h = re.sub(r'<a [^>]*href="[^"]*wp-content/uploads/[^"]*\.(?:jpe?g|png|gif)"[^>]*>\s*(<img\b[^>]*>)\s*</a>', r"\1", h, flags=re.I)

    def img(m):
        t = m.group(0)
        t = re.sub(r'\s(srcset|sizes)="[^"]*"', "", t)
        src = re.search(r'\ssrc="([^"]*)"', t)
        if src and "geography.unc.edu" in src.group(1):
            t = t.replace(src.group(0), f' src="{local_image(src.group(1))}"')
        return t
    h = re.sub(r"<img\b[^>]*>", img, h)
    h = rewrite_links(h)
    if key in ("spring-2027", "fall-2026"):
        h = re.sub(r'<table\b[^>]*>', '<table class="mock-course-table mock-schedule">', h)
        h = re.sub(r'<(th|td)\b[^>]*>', r"<\1>", h)
    if key == "faculty":
        h = faculty.render(h)
    if key == "people":
        h = people_photo(h)
    if key in courses.PAGES:
        h = courses.render(h, key)
    if key == "recent-alumni":
        h = alumni.render(h)
    if key == "about":
        h = about.body()
    if key == "vision":
        h = mvv.body()
    if key == "visiting":
        h = visiting.body()
    if key == "staff":
        h = faculty.render_staff(h)
    if key == "grad-students":
        h = faculty.render_grads(h)
    if key in ("emeritus", "adjunct"):
        h = faculty.render_people(h)
    return h.strip()


def live_parts(key):
    s = read(os.path.join(LIVE, key + ".html"))
    main = re.search(r"<main\b[^>]*>(.*?)</main>", s, re.S).group(1)
    h1 = re.search(r"<h1[^>]*>(.*?)</h1>", main, re.S)
    h1 = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", h1.group(1))).strip() if h1 else None
    return main, h1


def events_html():
    s = read(os.path.join(LIVE, "events.html"))
    out = [events.render(), '<h2>Latest past events</h2>', '<ul class="mock-event-list">']
    for row in re.findall(r'<div\s+class="tribe-common-g-row tribe-events-calendar-latest-past__event-row"\s*>(.*?)</article>', s, re.S):
        def g(p):
            m = re.search(p, row, re.S)
            return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", m.group(1))).strip() if m else ""
        href = re.search(r'<h3[^>]*>\s*<a\s+href="([^"]*)"', row).group(1)
        title = g(r'<h3[^>]*>(.*?)</h3>')
        when = g(r'<time class="tribe-events-calendar-latest-past__event-datetime"[^>]*>(.*?)</time>')
        year = g(r'event-date-tag-year">(.*?)</span>')
        venue = ", ".join(x for x in (g(r'event-venue-title[^>]*>(.*?)</span>'), g(r'event-venue-address">(.*?)</span>')) if x)
        desc = g(r'event-description[^>]*>(.*?)</div>')
        out.append(f'<li><strong><a href="{href}">{title}</a></strong><br/><span class="mock-event-when">{when}, {year}'
                   + (f" | {venue}" if venue else "") + "</span>" + (f"<br/>{desc}" if desc else "") + "</li>")
    out.append("</ul>")
    out.append('<p>See the <a href="https://geography.unc.edu/events/">full events calendar</a> on the department website.</p>')
    return "\n".join(out)


# ---------------------------------------------------------------- navigation
def flat_li(sec, active):
    """A dropdown with one plain list: the overview, then its pages one level down (People)."""
    root = sec["root"]
    sub = "".join(f'<li><a href="{c.href}">{c.label}</a></li>' for c in root.children if c.href)
    items = f'<li><a href="{root.href}">{sec["top"]}</a>' + (f'<ul class="mega-flat-sub">{sub}</ul>' if sub else "") + "</li>"
    cls = ("active " if active else "") + f'dropdown {sec["cls"]} mega mega-flat'
    return (f'<li class="{cls}"><a aria-expanded="false" class="dropdown-toggle" data-target="#" data-toggle="dropdown" '
            f'href="{root.href}">{sec["label"]} <b class="caret"></b></a>\n<ul class="dropdown-menu mega-menu"><li class="mega-panel">'
            f'<ul class="mega-flat-links">{items}</ul></li></ul>\n</li>')


def mega_li(sec, active):
    if sec.get("flat"):
        return flat_li(sec, active)
    root = sec["root"]
    cols, weights = [], []
    for c in root.children:
        cap = c.mega_cap
        kids = c.children[:cap] if cap else c.children
        part = f'<h3 class="mega-heading"><a href="{c.href}">{c.label}</a></h3>'
        if kids:
            links = "".join(f'<li><a href="{k.href}">{k.label}</a></li>' for k in kids)
            if cap and len(c.children) > cap:
                links += f'<li><a href="{c.href}">More&hellip;</a></li>'
            part += f'<ul class="mega-links">{links}</ul>'
        cols.append(part)
        weights.append(1 + len(kids))
    # pack sequentially into up to 3 columns of similar weight
    ncol = min(3, len(cols))
    target = sum(weights) / ncol
    groups, cur, w = [], [], 0
    for part, wt in zip(cols, weights):
        if cur and w + wt > target * 1.15 and len(groups) < ncol - 1:
            groups.append(cur)
            cur, w = [], 0
        cur.append(part)
        w += wt
    groups.append(cur)
    body = "".join(f'<div class="mega-col">{"".join(g)}</div>' for g in groups)
    cls = ("active " if active else "") + f'dropdown {sec["cls"]} mega'
    return (f'<li class="{cls}"><a aria-expanded="false" class="dropdown-toggle" data-target="#" data-toggle="dropdown" '
            f'href="{root.href}">{sec["label"]} <b class="caret"></b></a>\n<ul class="dropdown-menu mega-menu"><li class="mega-panel">'
            f'<div class="mega-top"><a href="{root.href}">{sec["top"]}</a></div><div class="mega-cols">{body}</div></li></ul>\n</li>')


GIFT_BTN = f'<a class="mock-gift-btn" href="{GIFT_URL}">Make a Gift</a>'


def set_gift(s):
    """Drop Make a Gift from the main menu and put it as a button under the header search bar."""
    s = re.sub(r'\s*<li class="menu-make-a-gift">.*?</li>', "", s, flags=re.S)
    if "mock-gift-btn" not in s:
        f = s.index('<form action="https://geography.unc.edu/" class="search-form')
        e = s.index("</form>", f) + len("</form>")
        s = s[:e] + "\n" + GIFT_BTN + s[e:]
    return s


def ug_courses(s, current=None):
    """Put the UG_COURSES pages first in the Undergraduate Courses group: in the mega menu, in a
    sidebar that has the group open, and in the sitemap. Safe to repeat: earlier copies are replaced."""
    old = re.compile(r'<li(?: class="[^"]*")?><a href="(?:%s)">[^<]*</a></li>' % "|".join(re.escape(n.file) for n in UG_COURSES))

    def put(fmt):
        return lambda m: m.group(1) + "".join(fmt(n) for n in UG_COURSES) + old.sub("", m.group(2)) + m.group(3)
    plain = lambda n: f'<li><a href="{n.file}">{n.label}</a></li>'  # noqa: E731
    side = lambda n: f'<li class="{"current_page_item" if n.file == current else ""}"><a href="{n.file}">{n.label}</a></li>'  # noqa: E731
    s = re.sub(r'(<a href="courses.html">Courses</a></h4><ul class="mega-links">)(.*?)(</ul>)', put(plain), s, flags=re.S)
    s = re.sub(r'(<a href="courses.html">Courses</a><ul class="children">)(.*?)(</ul>)', put(side), s, flags=re.S)
    s = re.sub(r'(<a href="courses.html">Courses</a><ul>)(.*?)(</ul>)', put(plain), s, flags=re.S)
    return s


def build_menu(active_id, undergrad_li):
    items = []
    for s in SECTIONS:
        if s == "UNDERGRAD":
            li = undergrad_li
            li = li.replace('<li class="active dropdown menu-undergraduates mega">', '<li class="dropdown menu-undergraduates mega">')
            if active_id == "undergrad":
                li = li.replace('<li class="dropdown menu-undergraduates mega">', '<li class="active dropdown menu-undergraduates mega">', 1)
            else:
                li = li.replace(' aria-current="page"', "", 1)
            items.append(li)
        else:
            items.append(mega_li(s, s["id"] == active_id))
    return '<ul class="nav navbar-nav" id="menu-geography-main-menu">' + "\n".join(items) + "</ul>"


def chain(node):
    out = []
    while node:
        out.append(node)
        node = node.parent
    return out[::-1]


def sidebar(node):
    sec = node.section
    path = set(map(id, chain(node)))

    def li(n):
        if not n.file:
            return ""
        cls = "current_page_item" if n is node else ("current_page_ancestor" if id(n) in path else "")
        inner = ""
        if n.children and (id(n) in path):
            kids = "".join(li(c) for c in n.children)
            if kids:
                inner = f'<ul class="children">{kids}</ul>'
        return f'<li class="{cls}"><a href="{n.file}">{n.label}</a>{inner}</li>'
    root = sec["root"]
    rcls = "current_page_item" if root is node else "current_page_ancestor"
    kids = "".join(li(c) for c in root.children)
    return (f'<aside class="sidebar col-sm-3"><div class="widget mock-sectionnav"><h3>{sec["label"]}</h3><ul class="subpage-menu">'
            f'<li class="{rcls}"><a href="{root.file}">{root.label}</a><ul class="children">{kids}</ul></li></ul></div></aside>')


def breadcrumbs(node, title):
    parts = ['<a href="department-home.html">Home</a>']
    for n in chain(node)[:-1]:
        if n.file == "department-home.html" or (n.parent and n.file == n.parent.file):
            continue
        parts.append(f'<a href="{n.file}">{n.label}</a>')
    if node.file == "department-home.html":
        parts = []
    parts.append(f'<span class="current">{title}</span>')
    return ('<div aria-label="breadcrumbs" class="breadcrumbs" role="navigation" xmlns:v="http://rdf.data-vocabulary.org/#">'
            + " / ".join(parts) + "</div>")


# ---------------------------------------------------------------- news pages
def news_card(p):
    if p["thumb"]:
        visual = f'<img alt="" class="img-responsive" src="{NP.IMG}{os.path.basename(p["thumb"])}"/>'
    else:
        visual = f'<span class="mock-news-noimg">{p["kicker"]}</span>'
    return (f'<div class="col-sm-4"><a class="mock-photo-card" href="{p["slug"]}.html">{visual}'
            f'<strong>{p["title"]}</strong><span><em class="mock-news-date">{p["kicker"]} | {p["nl"][0]}</em><br/>{p["excerpt"]}</span></a></div>')


def news_index():
    cards = "\n".join(news_card(p) for p in NP.POSTS)
    return ('<p>Stories from the <strong>GIS@UNC</strong> newsletter, plus department news and events. '
            'See also <a href="recent-news.html">Department News</a> and <a href="events.html">Upcoming Events</a>.</p>\n'
            f'<div class="row mock-photo-cards">\n{cards}\n</div>')


def post_body(p):
    return (f'<p class="mock-post-meta"><span class="mock-post-kicker">{p["kicker"]}</span> | {p["nl"][0]} | '
            f'From the <a href="{p["nl"][1]}">GIS@UNC newsletter</a></p>\n{p["body"]}\n'
            '<p class="mock-post-back"><a href="news.html">&larr; All news</a></p>')


# ---------------------------------------------------------------- assemble
def main():
    if not NAV_ONLY:
        os.makedirs(SITE_IMG_DIR, exist_ok=True)
        os.makedirs(NEWS_IMG_DIR, exist_ok=True)
        for rel in NP.IMAGES:
            shutil.copy2(os.path.join(NLIMG, rel), os.path.join(NEWS_IMG_DIR, os.path.basename(rel)))

    tpl = read(os.path.join(ROOT, "honors.html"))
    idx = read(os.path.join(ROOT, "index.html"))
    a = idx.index('<li class="active dropdown menu-undergraduates mega">')
    undergrad_li = ug_courses(idx[a:balanced(idx, a, "li")])

    def set_menu(s, active):
        m = s.index('<ul class="nav navbar-nav" id="menu-geography-main-menu">')
        return set_gift(s[:m] + build_menu(active, undergrad_li) + s[balanced(s, m, "ul"):])

    def common(s):
        s = s.replace("Mock-up of the proposed Undergraduate pages, not the live site.",
                      "Mock-up of the proposed department website, not the live site.")
        s = s.replace('<a class="brand" href=" https://geography.unc.edu ">', '<a class="brand" href="department-home.html">')
        s = s.replace('<a class="navbar-brand" href="https://geography.unc.edu/">', '<a class="navbar-brand" href="department-home.html">')
        return s

    # 1. existing undergraduate pages: new menu, local Home links
    new_files = {n.file for s in NEW_SECTIONS for n in s["root"].walk() if n.file} | {n.file for n in UG_COURSES}
    # pages this script builds are rebuilt; everything else is an existing Undergraduate page
    existing = [f for f in os.listdir(ROOT) if f.endswith(".html") and f not in new_files]
    undergrad_names = {"index.html", "honors.html", "sitemap.html"}
    assert undergrad_names <= set(existing), "Undergraduate page names collide with built pages"
    for f in existing:
        p = os.path.join(ROOT, f)
        s = ug_courses(common(set_menu(read(p), "undergrad")))
        s = s.replace('<div aria-label="breadcrumbs" class="breadcrumbs" role="navigation" xmlns:v="http://rdf.data-vocabulary.org/#"><a href="https://geography.unc.edu/">Home</a>',
                      '<div aria-label="breadcrumbs" class="breadcrumbs" role="navigation" xmlns:v="http://rdf.data-vocabulary.org/#"><a href="department-home.html">Home</a>')
        write(p, s)

    # 2. new pages
    built = []
    posts = {p["slug"]: p for p in NP.POSTS}
    for sec in NEW_SECTIONS:
        seen = set()
        for node in sec["root"].walk():
            if not node.file or node.file in seen or node.key is None:
                continue
            seen.add(node.file)
            pub_body = (publications.render(node.key[5:]) if node.key.startswith("pubs-")
                        else theses.render(ROOT) if node.key == "dissertations" else None)
            if NAV_ONLY and not os.path.exists(os.path.join(ROOT, node.file)):
                if pub_body is None:  # nothing to build it from yet (e.g. publications.json has no such year)
                    print("  skipped, not built yet:", node.file)
                    continue
                # a new publications page: build it below from the template
            elif NAV_ONLY:
                p = os.path.join(ROOT, node.file)
                s = read(p)
                title = html.unescape(re.search(r'<span class="current">(.*?)</span>', s, re.S).group(1))
                s = re.sub(r'(<body class="[^"]*?)\bsection-[a-z]+\b', rf'\1section-{sec["id"]}', s, count=1)
                s = common(set_menu(s, sec["id"]))
                s = re.sub(r'<div aria-label="breadcrumbs".*?</div>', lambda m: breadcrumbs(node, html.escape(title, quote=False)), s, count=1, flags=re.S)
                as_ = s.index('<aside class="sidebar col-sm-3">')
                ae = s.index("</aside>", as_) + len("</aside>")
                s = s[:as_] + sidebar(node) + s[ae:]
                if node.key in ("faculty", "staff", "grad-students", "emeritus", "adjunct"):
                    bs = s.index('<div id="parent-fieldname-text">') + len('<div id="parent-fieldname-text">')
                    be = s.rindex("</div></main>")
                    fn = {"faculty": faculty.render, "staff": faculty.render_staff,
                          "grad-students": faculty.render_grads,
                          "emeritus": faculty.render_people, "adjunct": faculty.render_people}[node.key]
                    s = s[:bs] + "\n" + fn(s[bs:be].strip()) + "\n" + s[be:]
                if node.key == "people":
                    s = people_photo(s)
                if node.key in courses.PAGES:
                    s = courses.page(s, node.key)
                if node.key == "recent-alumni":
                    s = alumni.page(s)
                if node.key == "about":
                    s = about.page(s)
                if node.key == "vision":
                    s = mvv.page(s)
                if node.key == "visiting":
                    s = visiting.page(s)
                if pub_body is not None:
                    bs = s.index('<div id="parent-fieldname-text">') + len('<div id="parent-fieldname-text">')
                    be = s.rindex("</div></main>")
                    s = s[:bs] + "\n" + pub_body + "\n" + s[be:]
                if node.key == "events":  # refresh the upcoming list; past events stay as fetched
                    old = re.compile(r'<div class="mock-upcoming">.*?</div>|<p>There are no upcoming events\..*?</p>', re.S)
                    s = old.sub(lambda m: events.render(), s, count=1)
                write(p, s)
                built.append(node.file)
                continue
            if node.key == "@news-index":
                title, body = "News", news_index()
            elif node.key.startswith("@post:"):
                p = posts[node.key[6:]]
                title, body = p["title"], post_body(p)
            elif node.key == "events":
                title, body = "Upcoming Events", events_html()
            elif pub_body is not None:
                title, body = node.h1 or node.label, pub_body
            else:
                main_html, h1 = live_parts(node.key)
                title = node.h1 or h1 or node.label
                body = convert(main_html, node.key)
            s = tpl
            s = re.sub(r"<title>.*?</title>", f"<title>{title}{SUFFIX}</title>", s, count=1, flags=re.S)
            s = s.replace(" undergraduates ", f' section-{sec["id"]} ', 1)
            s = common(set_menu(s, sec["id"]))
            s = re.sub(r'<div aria-label="breadcrumbs".*?</div>', lambda m: breadcrumbs(node, title), s, count=1, flags=re.S)
            ms = s.index('<main class="main col-sm-9">')
            me = s.index("</main>", ms) + len("</main>")
            s = s[:ms] + (f'<main class="main col-sm-9"><div class="page-header"><h1>{title}</h1></div>'
                          f'<div id="parent-fieldname-text">\n{body}\n</div></main>') + s[me:]
            as_ = s.index('<aside class="sidebar col-sm-3">')
            ae = s.index("</aside>", as_) + len("</aside>")
            s = s[:as_] + sidebar(node) + s[ae:]
            write(os.path.join(ROOT, node.file), s)
            built.append(node.file)

    # 2b. built pages that sit in the Undergraduate section (sidebar and breadcrumbs from courses.html)
    cs = read(os.path.join(ROOT, "courses.html"))
    c_as = cs.index('<aside class="sidebar col-sm-3">')
    c_aside = cs[c_as:cs.index("</aside>", c_as) + len("</aside>")]
    c_crumbs = re.search(r'<div aria-label="breadcrumbs".*?</div>', cs, re.S).group(0)
    for node in UG_COURSES:
        p = os.path.join(ROOT, node.file)
        if NAV_ONLY:
            s = read(p)
            title = html.escape(html.unescape(re.search(r'<span class="current">(.*?)</span>', s, re.S).group(1)), quote=False)
            s = re.sub(r'(<body class="[^"]*?)\bsection-[a-z]+\b', r"\1undergraduates", s, count=1)
            if node.key in courses.PAGES:
                s = courses.page(s, node.key)
        else:
            main_html, h1 = live_parts(node.key)
            title = node.h1 or h1 or node.label
            body = convert(main_html, node.key)
            s = re.sub(r"<title>.*?</title>", f"<title>{title}{SUFFIX}</title>", tpl, count=1, flags=re.S)
            ms = s.index('<main class="main col-sm-9">')
            me = s.index("</main>", ms) + len("</main>")
            s = s[:ms] + (f'<main class="main col-sm-9"><div class="page-header"><h1>{title}</h1></div>'
                          f'<div id="parent-fieldname-text">\n{body}\n</div></main>') + s[me:]
        s = common(set_menu(s, "undergrad"))
        crumbs = c_crumbs.replace('<span class="current">Courses</span>',
                                  f'<a href="courses.html">Courses</a> / <span class="current">{title}</span>')
        s = re.sub(r'<div aria-label="breadcrumbs".*?</div>', lambda m: crumbs, s, count=1, flags=re.S)
        aside = ug_courses(c_aside, current=node.file).replace(
            'class="current_page_item"><a href="courses.html">', 'class="current_page_ancestor"><a href="courses.html">')
        as_ = s.index('<aside class="sidebar col-sm-3">')
        s = s[:as_] + aside + s[s.index("</aside>", as_) + len("</aside>"):]
        write(p, s)
        built.append(node.file)

    # 3. sitemap: add the new sections
    sp = os.path.join(ROOT, "sitemap.html")
    s = read(sp)

    def tree(n):
        if not n.file:
            return ""
        kids = "".join(tree(c) for c in n.children if c.file and c.file != n.file)
        if n.children and any(c.file == n.file for c in n.children):  # group sharing the parent's page
            kids = "".join(tree(k) for c in n.children if c.file == n.file for k in c.children) + kids
        return f'<li><a href="{n.file}">{n.label}</a>' + (f"<ul>{kids}</ul>" if kids else "") + "</li>"
    extra = "".join(tree(sec["root"]) for sec in NEW_SECTIONS)

    def put(m):  # replace the built sections from any earlier run, keep the Undergraduate tree
        body = m.group(2)
        cut = body.find('<li><a href="department-home.html">')
        return m.group(1) + (body if cut < 0 else body[:cut]) + extra + m.group(3)
    s = re.sub(r"(<ul class=\"mock-sitemap\">)(.*?)(</ul></div></main>)", put, s, count=1, flags=re.S)
    s = ug_courses(s)
    s = s.replace("These pages mock up the proposed Undergraduate section. Text comes from the current geography.unc.edu pages, reorganized to follow the new outline.",
                  "These pages mock up the proposed department website. Text comes from the current geography.unc.edu pages; the Undergraduate section is reorganized to follow the new outline, and News stories come from the GIS@UNC newsletter.")
    write(sp, s)
    print(f"updated {len(existing)} existing pages; built {len(built)} new pages; {len([v for k,v in _img_cache.items() if isinstance(k,str)])} images")
    a11y.run(ROOT)


main()
