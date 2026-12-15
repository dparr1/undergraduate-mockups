"""Turn the live Faculty page's two-column table into a filterable card grid,
laid out like the EMES faculty directory (emes.unc.edu/faculty/): a Faculty Type
filter, then one card per person, sorted by last name, with photo, name (linked to
their website), title, research areas, email, office and a
Website link.

render(main_html) takes the page body after build.convert() (images and links
already localized) and returns the new body. If the body holds no faculty
table, it is returned unchanged, so running it twice is safe.
"""
import html
import re

TYPES = [("tenure", "Tenure-track/Tenured Faculty"),
         ("teaching", "Teaching Faculty"),
         ("research", "Research Faculty")]

# Corrections to the live page, by name
OVERRIDES = {
    "David Parr": {"office": "Carolina Hall 317B", "img": "assets/images/site/david-parr.jpg"},
    "Lawrence Band": {"title": ["Adjunct Professor", "University of Virginia"]},  # live page: "Virgina"
}

PHONE = re.compile(r"\(?\d{3}\)?[\s.-]*\d{3}[\s.-]*\d{4}")


def text(h):
    return html.unescape(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", h))).strip()


def parse(main_html):
    people = []
    for row in re.findall(r"<tr>(.*?)</tr>", main_html, re.S):
        tds = re.findall(r"<td\b[^>]*>(.*?)</td>", row, re.S)
        if len(tds) < 2:
            continue
        img = re.search(r'<img\b[^>]*\ssrc="([^"]*)"', row)
        link = re.search(r'<a\b[^>]*href="([^"]*)"', tds[1])
        site = link.group(1) if link and not link.group(1).startswith("mailto:") else None
        parts = [p for p in (text(x) for x in re.split(r"<br\b[^>]*>", tds[1])) if p]
        if not parts:
            continue
        p = dict(name=parts[0], img=img.group(1) if img else None, site=site,
                 title=[], office=None, phone=None, email=None, research=[])
        for part in parts[1:]:
            if part.lower().startswith("office:"):
                p["office"] = part.split(":", 1)[1].strip()
            elif "@" in part and " " not in part:
                p["email"] = part
            elif PHONE.fullmatch(re.sub(r"\s*\(phone\)\s*$", "", part)):
                p["phone"] = re.sub(r"\s*\(phone\)\s*$", "", part)
            elif re.fullmatch(r"Chapel Hill, NC \d{5}", part):
                continue
            elif p["email"] or p["office"] is None and p["title"] and len(part) > 60:
                p["research"].append(part)
            else:
                p["title"].append(part)
        t = " ".join(p["title"]).lower()
        p["type"] = "teaching" if "teaching" in t else "research" if t.startswith("research") else "tenure"
        p.update(OVERRIDES.get(p["name"], {}))
        people.append(p)
    return people


def sort_key(p):
    return p["name"].split()[-1].lower()


def card(p):
    e = html.escape
    name = e(p["name"])
    name_h = f'<a href="{e(p["site"])}">{name}</a>' if p["site"] else name
    photo = (f'<img alt="{name}" loading="lazy" src="{e(p["img"])}"/>' if p["img"]
             else '<span class="mock-fac-nophoto" aria-hidden="true"></span>')
    research = "; ".join(p["research"])
    contact = []
    if p["email"]:
        contact.append(f'<a href="mailto:{e(p["email"])}">{e(p["email"])}</a>')
    if p["office"]:
        contact.append(e(p["office"]))
    if p["site"]:
        contact.append(f'<a href="{e(p["site"])}">Website</a>')
    return (f'<article class="mock-fac-card" data-type="{p["type"]}">'
            f'<div class="mock-fac-photo">{photo}</div>'
            f'<div class="mock-fac-body"><h3 class="mock-fac-name">{name_h}</h3>'
            + "".join(f'<p class="mock-fac-title">{e(t)}</p>' for t in p["title"])
            + (f'<p class="mock-fac-research">{e(research)}</p>' if research else "")
            + (f'<p class="mock-fac-contact">{"<br/>".join(contact)}</p>' if contact else "")
            + "</div></article>")


SCRIPT = """<script>
(function(){
 var type=document.getElementById('fac-type'),
     cards=[].slice.call(document.querySelectorAll('.mock-fac-card')),
     count=document.getElementById('fac-count');
 function run(){
  var t=type.value, n=0;
  cards.forEach(function(c){ var ok=!t||c.getAttribute('data-type')===t; c.hidden=!ok; if(ok)n++; });
  count.textContent='Showing '+n+' of '+cards.length+' faculty';
 }
 type.addEventListener('change',run);
 run();
})();
</script>"""


def render(main_html):
    people = parse(main_html)
    if not people:
        return main_html
    people.sort(key=sort_key)
    opts = "".join(f'<option value="{k}">{v}</option>' for k, v in TYPES)
    return ('<div class="mock-fac-filters">'
            '<label for="fac-type">Faculty Type</label>'
            f'<select id="fac-type"><option value="">All Faculty</option>{opts}</select>'
            '<p class="mock-fac-count" id="fac-count" aria-live="polite"></p>'
            '</div>\n'
            '<div class="mock-fac-grid">\n' + "\n".join(card(p) for p in people) + '\n</div>\n'
            + SCRIPT)


# ---------------------------------------------------------------- staff page
def parse_staff_table(table_html):
    """People in one live Staff table: name, title, phone/email lines, optional room address."""
    people = []
    for row in re.findall(r"<tr>(.*?)</tr>", table_html, re.S):
        tds = re.findall(r"<td\b[^>]*>(.*?)</td>", row, re.S)
        if len(tds) < 2 or not text(tds[1]):
            continue
        img = re.search(r'<img\b[^>]*\ssrc="([^"]*)"', row)
        img = img.group(1) if img and "logo" not in img.group(1).lower() else None  # generic logo = no photo
        parts = [x for x in (text(x) for x in re.split(r"<br\b[^>]*>", tds[1])) if x]
        p = dict(name=parts[0], img=img, site=None, title=[], office=None, phone=None, email=None, research=[], type="staff")
        for part in parts[1:]:
            low = part.lower()
            if low.startswith(("e-mail:", "email:")):
                p["email"] = part.split(":", 1)[1].strip()
            elif low.startswith(("phone:", "telephone:")):
                p["phone"] = part.split(":", 1)[1].strip()
            elif re.search(r"\b(building|hall)\b.*\broom\b|\broom \d", low):
                p["office"] = part
            elif re.search(r"^\d+ .*\b(street|st\.?)$|^chapel hill, nc", low):
                continue
            else:
                p["title"].append(part)
        p.update(OVERRIDES.get(p["name"], {}))
        people.append(p)
    return people


def render_staff(main_html):
    """Two card groups: department staff, then Southeast Regional Climate Center staff."""
    tables = re.findall(r"<table\b.*?</table>", main_html, re.S)
    groups = [parse_staff_table(t) for t in tables]
    if not any(groups):
        return main_html
    sercc = ""
    m = re.search(r"Director\s*(?:&#8211;|–|-)\s*([^<]+)</strong>\s*<a href=\"mailto:([^\"]+)\"", main_html)
    if m:
        sercc = (f'<p class="mock-fac-intro">Director: {html.escape(m.group(1).strip())}, '
                 f'<a href="mailto:{html.escape(m.group(2))}">{html.escape(m.group(2))}</a></p>\n')
    heads = ["Department Staff", "Southeast Regional Climate Center"]
    out = []
    for i, people in enumerate(g for g in groups if g):
        head = heads[i] if i < len(heads) else "Staff"
        out.append(f'<h2 class="mock-fac-group">{head}</h2>\n' + (sercc if i == 1 else "")
                   + '<div class="mock-fac-grid">\n' + "\n".join(card(p) for p in people) + "\n</div>")
    return "\n".join(out)


# ---------------------------------------------------------------- graduate students page
# Surnames the last-word rule gets wrong, by full name as the live page gives it
SURNAME = {
    "Suraj K C": "K C",
    "Gonzalo Francisco Rivas Torres": "Rivas Torres",
}
PARTICLES = {"da", "de", "del", "della", "di", "du", "la", "le", "van", "von"}


def surname_key(name):
    """Sort key: surname (with particles such as Di, Van), then the full name; case and accents ignored."""
    import unicodedata
    words = name.split()
    last = SURNAME.get(name)
    if not last:
        i = len(words) - 1
        while i > 1 and words[i - 1].lower() in PARTICLES:
            i -= 1
        last = " ".join(words[i:])
    fold = lambda x: unicodedata.normalize("NFKD", x).encode("ascii", "ignore").decode().lower().replace(" ", "")  # noqa: E731
    return fold(last), fold(name)


def render_grads(main_html):
    """Graduate Students: one card per student, sorted by last name."""
    people = []
    for row in re.findall(r"<tr>(.*?)</tr>", main_html, re.S):
        tds = re.findall(r"<td\b[^>]*>(.*?)</td>", row, re.S)
        if len(tds) < 2 or not text(tds[1]):
            continue
        img = re.search(r'<img\b[^>]*\ssrc="([^"]*)"', row)
        img = img.group(1) if img and "logo" not in img.group(1).lower() else None  # generic logo = no photo
        link = re.search(r'<a\b[^>]*href="([^"]*)"', tds[1])
        site = link.group(1) if link and not link.group(1).startswith("mailto:") else None
        parts = [x for x in (text(x) for x in re.split(r"<br\b[^>]*>", tds[1])) if x]
        p = dict(name=parts[0], img=img, site=site, title=[], office=None, phone=None, email=None,
                 research=[], type="grad")
        for part in parts[1:]:
            if "@" in part and " " not in part:
                p["email"] = part
            elif p["email"]:
                p["research"].append(re.sub(r"^research interests:\s*", "", part, flags=re.I))
            else:
                p["title"].append(part)  # degrees
        p.update(OVERRIDES.get(p["name"], {}))
        people.append(p)
    if not people:
        return main_html
    people.sort(key=lambda p: surname_key(p["name"]))
    return ('<p class="mock-fac-intro">Current graduate students in the Department of Geography and Environment.</p>\n'
            '<div class="mock-fac-grid">\n' + "\n".join(card(p) for p in people) + "\n</div>")


# ---------------------------------------------------------------- emeritus / adjunct pages
AFFIL = re.compile(r"\b(university|univ\.|unc\b|department|dept\.|school|institute|college|center|centre|"
                   r"anthropology|public policy|sociology|epidemiology|planning|ecuador|england|duke|app state|rti\b|epa\b)", re.I)
TITLE = re.compile(r"\b(professor|lecturer|emerit|adjunct|scientist|researcher|director|chair|fellow|instructor)", re.I)
OFFICE_NOTE = re.compile(r"contacted through the geography department office", re.I)


def parse_people(main_html):
    """A Faculty-style table whose rows mix titles, affiliations, contact lines and research."""
    people, notes = [], []
    for row in re.findall(r"<tr>(.*?)</tr>", main_html, re.S):
        tds = re.findall(r"<td\b[^>]*>(.*?)</td>", row, re.S)
        if len(tds) < 2 or not text(tds[1]):
            continue
        img = re.search(r'<img\b[^>]*\ssrc="([^"]*)"', row)
        img = img.group(1) if img and "logo" not in img.group(1).lower() else None
        links = [u for u in re.findall(r'<a\b[^>]*href="([^"]*)"', tds[1]) if not u.startswith("mailto:")]
        cell = re.sub(r"</?(?:a|span|strong|em|b|i)\b[^>]*>", "", tds[1])  # inline tags can split a word
        parts = [x for x in (text(x) for x in re.split(r"<br\b[^>]*>|</p>\s*<p\b[^>]*>|</?p\b[^>]*>", cell)) if x]
        p = dict(name=parts[0], img=img, site=links[0] if links else None, title=[], office=None, phone=None,
                 email=None, research=[], type="other")
        for part in parts[1:]:
            low = part.lower()
            if OFFICE_NOTE.search(part):
                notes.append(part)
            elif "@" in part and " " not in part:
                p["email"] = part
            elif low.startswith("office:"):
                p["office"] = part.split(":", 1)[1].strip()
            elif re.fullmatch(r"(?:[A-Z][a-z]+ )+(?:Hall )?\d+[A-Z]?", part):
                p["office"] = part  # e.g. "Mitchell 228"
            elif PHONE.search(part) and len(part) < 30:
                p["phone"] = re.sub(r"\s*\(phone\)\s*$", "", part)
            elif re.match(r"^https?://\S+$", part):
                continue  # bare URL: already the Website link
            elif TITLE.search(part) and len(part) < 90:
                p["title"].append(part)
            elif AFFIL.search(part) and len(part) < 90:
                p["title"].append(part)  # affiliation or location, shown under the title
            else:
                p["research"].append(re.sub(r"^(specialties|research interests):\s*", "", part, flags=re.I))
        p.update(OVERRIDES.get(p["name"], {}))
        people.append(p)
    return people, notes


def render_people(main_html):
    """Emeritus or Adjunct and Affiliated Faculty: cards sorted by last name, no filter."""
    people, notes = parse_people(main_html)
    if not people:
        return main_html
    people.sort(key=lambda p: surname_key(p["name"]))
    intro = ""
    if notes:
        m = PHONE.search(notes[0])
        intro = ('<p class="mock-fac-intro">Emeritus faculty can be contacted through the Geography Department office'
                 + (f": {html.escape(m.group(0))}" if m else "") + ".</p>\n")
    return intro + '<div class="mock-fac-grid">\n' + "\n".join(card(p) for p in people) + "\n</div>"
