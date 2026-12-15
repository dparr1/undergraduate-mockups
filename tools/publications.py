"""Faculty publications pages (research-publications-<year>.html), in the style of
daveparr.com/research: each entry has a first-page thumbnail, the title linked to its DOI,
the venue, a collapsible abstract, and the citation with its DOI link. A "Show publications
by" menu at the top filters the page by faculty member.

Data lives in tools/publications.json, built by:

    python -I tools/publications.py fetch <mockup_root>    # both of the next two
    python -I tools/publications.py existing <mockup_root> # older years: DOIs (slow: Crossref throttles)
    python -I tools/publications.py new <mockup_root>      # the NEW_YEAR list from OpenAlex
    python -I tools/publications.py thumbs <mockup_root>   # first-page images (needs PyMuPDF)

`fetch` is resumable and only looks up what the JSON does not have yet:
  - Existing years: the citations from the committed pages (git HEAD), matched to DOIs with
    Crossref, then enriched from OpenAlex (abstract, open-access PDF, authors) in batches.
  - The new year (NEW_YEAR): every OpenAlex work of the year by a current faculty member. Faculty
    are identified by the OpenAlex author IDs found on their matched older papers, or else by a
    single UNC-affiliated author profile with their name.
Entries without a DOI keep their citation and get a plain placeholder thumbnail.

render(year) returns a page body; build.py calls it for the publication pages.
"""
import difflib
import html
import json
import os
import re
import subprocess
import sys
import time
import unicodedata
import urllib.parse
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "publications.json")
THUMB_DIR = "assets/images/pubs"
NEW_YEAR = 2026
YEARS = [str(y) for y in range(2010, NEW_YEAR)] + ["before-2010"]
UNC = "I114027177"  # OpenAlex: University of North Carolina at Chapel Hill
UA = {"User-Agent": "geography-mockup-publications/1.0 (static site builder)"}
REPOSITORY = re.compile(r"zenodo|unc libraries|carolina digital repository|ssrn|arxiv|figshare|researchgate|osf|"
                        r"europe pmc|biorxiv|medrxiv|eartharxiv|preprint|research square", re.I)  # copies, not venues
KEEP_TYPES = {"article", "book", "book-chapter", "review", "letter", "editorial"}


# ---------------------------------------------------------------- helpers
def fold(s):
    s = re.sub("[\u2010-\u2015\u2212]", "-", s.replace("ı", "i").replace("İ", "I"))
    return unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode()


def norm(s):
    return re.sub(r"[^a-z0-9]+", " ", fold(html.unescape(s)).lower()).strip()


def text(h):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", h))).strip()


def slug(s):
    return re.sub(r"[^a-z0-9]+", "-", norm(s)).strip("-")


def get_json(url, tries=6):
    for i in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=40) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return None
            if e.code not in (429, 500, 502, 503, 504) or i == tries - 1:
                raise
            wait = e.headers.get("Retry-After")
            time.sleep(int(wait) if wait and wait.isdigit() else 5 * (i + 1))
            continue
        except (urllib.error.URLError, TimeoutError):
            if i == tries - 1:
                raise
        time.sleep(2 * (i + 1))


def load():
    return json.load(open(DATA, encoding="utf-8")) if os.path.exists(DATA) else {"years": {}, "faculty": {}}


def save(d):
    tmp = DATA + ".tmp"
    json.dump(d, open(tmp, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    os.replace(tmp, DATA)


# The last commit whose People and Publications pages are still in the live site's format (tables and
# plain citations).  Later commits hold this builder's own card layouts, which these parsers don't read.
LIVE_REF = "22c80ba"


def git_show(root, path):
    return subprocess.run(["git", "-C", root, "show", f"{LIVE_REF}:{path}"], capture_output=True, check=True).stdout.decode("utf-8")


def body_of(page):
    t = '<div id="parent-fieldname-text">'
    return page[page.index(t) + len(t):page.rindex("</div></main>")]


# ---------------------------------------------------------------- faculty roster
def roster(root):
    """Current and emeritus faculty, from the committed People pages: {slug: {name, first, last, status}}."""
    sys.path.insert(0, HERE)
    import faculty as F
    out = {}
    for path, status in (("people-faculty.html", "current"), ("people-emeritus-faculty.html", "emeritus")):
        b = body_of(git_show(root, path))
        people = F.parse(b) if status == "current" else F.parse_people(b)[0]
        for p in people:
            name = p["name"].replace("QI Zhang", "Qi Zhang")
            last = F.SURNAME.get(name) or _last(name)
            first = name.split()[0]
            out[slug(name)] = dict(name=name, first=first, last=last, status=status)
    return out


def _last(name):
    words = name.split()
    i = len(words) - 1
    while i > 1 and words[i - 1].lower() in {"da", "de", "del", "di", "du", "la", "le", "van", "von"}:
        i -= 1
    return " ".join(words[i:])


FIRST_INITIALS = {"Chip": "C", "Banu": "B"}
SEARCH_AS = {"Chip Konrad": "Charles Konrad"}  # name to search OpenAlex with  # nicknames: Chip Konrad publishes as C. E. Konrad


def author_part(cite):
    """The author list: the text before the year."""
    t = text(cite)
    m = re.search(r"\(?\b(1[89]\d\d|20\d\d)[a-z]?\b\)?", t)
    return t[:m.start()] if m else t[:120]


def faculty_in(cite, fac):
    """Faculty slugs whose surname and first initial appear in the citation's author list."""
    a = fold(author_part(cite))
    hits = []
    for k, f in fac.items():
        last = fold(f["last"])
        ini = FIRST_INITIALS.get(f["first"], fold(f["first"])[0])
        for m in re.finditer(r"(?<![A-Za-z])" + re.escape(last) + r"(?![a-z])", a, re.I):
            win = a[max(0, m.start() - 14):m.end() + 10]
            if re.search(r"(?<![A-Za-z])" + ini + r"(?:\.|\b|[A-Z])", win) or fold(f["first"]).lower() in win.lower():
                hits.append(k)
                break
    return hits


# ---------------------------------------------------------------- existing citations
def parse_page(b):
    out = []
    for para in re.findall(r"<p\b[^>]*>(.*?)</p>", b, re.S):
        para = re.sub(r"\s+style=\"[^\"]*\"", "", para)
        para = re.sub(r"</?span\b[^>]*>", "", para).strip()
        t = text(para)
        if len(t) < 25 or not re.search(r"(1[89]|20)\d\d", t):
            continue
        out.append(dict(cite=para))
    return out


def cite_year(cite):
    m = re.search(r"\b(1[89]\d\d|20\d\d)\b", text(cite))
    return int(m.group(1)) if m else None


def title_match(title, cite):
    """Share of the candidate title found, in order, in the citation (0-1)."""
    nt, nc = norm(title), norm(cite)
    if not nt:
        return 0
    if nt in nc:
        return 1.0
    sm = difflib.SequenceMatcher(None, nt, nc, autojunk=False)
    return sum(b.size for b in sm.get_matching_blocks()) / len(nt)


def crossref_match(e):
    t = text(e["cite"])
    q = urllib.parse.quote(t[:400])
    d = get_json(f"https://api.crossref.org/works?query.bibliographic={q}&rows=4"
                 "&select=DOI,title,container-title,issued,author,type")
    y = cite_year(e["cite"])
    for it in (d or {}).get("message", {}).get("items", []):
        title = (it.get("title") or [""])[0]
        if len(norm(title)) < 12 or title_match(title, t) < 0.92:
            continue
        iy = ((it.get("issued") or {}).get("date-parts") or [[None]])[0][0]
        if y and iy and abs(iy - y) > 1:
            continue
        fam = [fold(a.get("family", "")).lower() for a in it.get("author", []) if a.get("family")]
        if fam and not any(f and f in fold(author_part(e["cite"])).lower() for f in fam):
            continue
        return it["DOI"].lower()
    return None


# ---------------------------------------------------------------- OpenAlex
OA_SELECT = "id,doi,title,publication_year,type,primary_location,best_oa_location,abstract_inverted_index,authorships,biblio"


def abstract(inv):
    if not inv:
        return None
    words = sorted((i, w) for w, idx in inv.items() for i in idx)
    return " ".join(w for _, w in words)


def oa_info(w):
    loc = w.get("best_oa_location") or {}
    src = ((w.get("primary_location") or {}).get("source") or {})
    return dict(title=w.get("title"), venue=src.get("display_name"), abstract=abstract(w.get("abstract_inverted_index")),
                pdf=loc.get("pdf_url"), oa_url=loc.get("landing_page_url"), openalex=w["id"].rsplit("/", 1)[-1],
                authors=[dict(id=((a.get("author") or {}).get("id") or "").rsplit("/", 1)[-1],
                              name=(a.get("author") or {}).get("display_name"),
                              unc=any((i.get("id") or "").endswith(UNC) for i in a.get("institutions") or []))
                         for a in w.get("authorships", [])],
                biblio=w.get("biblio"), year=w.get("publication_year"), type=w.get("type"))


def openalex_by_doi(dois):
    out = {}
    for i in range(0, len(dois), 50):
        chunk = dois[i:i + 50]
        f = urllib.parse.quote("doi:" + "|".join(chunk), safe=":|/")
        d = get_json(f"https://api.openalex.org/works?filter={f}&per_page=50&select={OA_SELECT}")
        for w in (d or {}).get("results", []):
            if w.get("doi"):
                out[w["doi"].lower().replace("https://doi.org/", "")] = oa_info(w)
        time.sleep(0.3)
    return out


def name_ok(display, f):
    d = fold(display or "").lower()
    return fold(f["last"]).lower() in d and (d.startswith(fold(f["first"])[0].lower()) or
                                             FIRST_INITIALS.get(f["first"], "").lower() == d[:1])


# ---------------------------------------------------------------- citation for new entries
def initials(given):
    parts = re.split(r"[\s.]+", given.strip())
    return " ".join(p[0] + "." for p in parts if p)


def split_name(display):
    w = display.split()
    return (" ".join(w[:-1]), w[-1]) if len(w) > 1 else ("", display)


def make_cite(info):
    """Citation in the style of the existing pages: 'Last, F. M., F. Last & F. Last (2026) Title. Venue, 12, 1-9.'"""
    names = []
    for i, a in enumerate(info["authors"]):
        given, fam = split_name(a["name"] or "")
        names.append(f"{fam}, {initials(given)}" if i == 0 else f"{initials(given)} {fam}")
    if len(names) > 12:
        names = names[:10] + ["&hellip;", names[-1]]
        auth = ", ".join(names[:-1]) + " " + names[-1]
    else:
        auth = names[0] if len(names) == 1 else ", ".join(names[:-1]) + " &amp; " + names[-1]
    e = lambda s: html.escape(s or "", quote=False)  # noqa: E731
    b = info.get("biblio") or {}
    tail = ""
    if b.get("volume"):
        tail += f" {e(b['volume'])}"
        if b.get("issue"):
            tail += f"({e(b['issue'])})"
        tail += "<strong>,</strong>"
    if b.get("first_page"):
        tail += f" {e(b['first_page'])}" + (f"-{e(b['last_page'])}" if b.get("last_page") and b["last_page"] != b["first_page"] else "")
    title = e(info["title"]).rstrip(".")
    venue = f" <em>{e(info['venue'])},</em>" if info.get("venue") else ""
    return f"{auth} ({info['year']}) {title}.{venue}{tail}".rstrip(",") + "."


# ---------------------------------------------------------------- fetch
def fetch(root):
    fetch_existing(root)
    fetch_new(root)


def fetch_existing(root):
    """Older years: citations from the committed pages, Crossref DOIs, then OpenAlex details."""
    d = load()
    fac = roster(root)
    d["faculty"] = {**fac, **{k: {**d["faculty"].get(k, {}), **v} for k, v in fac.items()}}
    for y in YEARS:  # existing citations, once
        if y not in d["years"]:
            d["years"][y] = parse_page(body_of(git_show(root, f"research-publications-{y}.html")))
    for y in YEARS:
        for e in d["years"][y]:
            e["faculty"] = faculty_in(e["cite"], fac)
    save(d)
    todo = [e for y in YEARS for e in d["years"][y] if "doi" not in e]
    print(f"crossref: {len(todo)} citations to match")
    failed = 0
    for n, e in enumerate(todo, 1):  # one at a time: Crossref's public pool rate-limits parallel clients
        try:
            e["doi"] = crossref_match(e)
        except Exception as ex:  # leave it for the next run
            failed += 1
            print("  failed:", text(e["cite"])[:60], ex)
        time.sleep(0.4)
        if n % 25 == 0:
            save_merge(d, YEARS)
            print(f"  {n}/{len(todo)}", flush=True)
    save_merge(d, YEARS)
    if failed:
        print(f"crossref: {failed} lookups failed; run fetch again to retry them")
    need = sorted({e["doi"] for y in YEARS for e in d["years"][y] if e.get("doi") and "oa" not in e})
    print(f"openalex: details for {len(need)} DOIs")
    got = openalex_by_doi(need)
    for y in YEARS:
        for e in d["years"][y]:
            if e.get("doi") and "oa" not in e:
                e["oa"] = got.get(e["doi"])
    save_merge(d, YEARS)
    m = sum(1 for y in YEARS for e in d["years"][y] if e.get("doi"))
    print(f"done: {m}/{sum(len(d['years'][y]) for y in YEARS)} older citations matched to a DOI")


def save_merge(d, years):
    """Save only these years over the file on disk, so fetch_new and fetch_existing can run side by side."""
    disk = load()
    for y in years:
        disk["years"][y] = d["years"][y]
    disk["faculty"] = {k: {**disk["faculty"].get(k, {}), **d["faculty"].get(k, {})} for k in set(disk["faculty"]) | set(d["faculty"])}
    save(disk)


def verified_ids(f, k, d):
    """OpenAlex author IDs for a faculty member, checked against the titles already on our pages."""
    mine = [norm(text(e["cite"])) for y in YEARS for e in d["years"].get(y, []) if k in e.get("faculty", [])]
    ids = {}  # from DOI-matched papers, when fetch_existing has got that far
    for y in YEARS:
        for e in d["years"].get(y, []):
            if k in e.get("faculty", []):
                for a in ((e.get("oa") or {}).get("authors") or []):
                    if a["id"] and name_ok(a["name"], f):
                        ids[a["id"]] = 1
    if ids:
        return sorted(ids), "matched papers"
    q = urllib.parse.quote(SEARCH_AS.get(f["name"], f"{f['first']} {f['last']}"))
    r = get_json(f"https://api.openalex.org/authors?search={q}&per_page=15&select=id,display_name,affiliations")
    cands = [a["id"].rsplit("/", 1)[-1] for a in (r or {}).get("results", []) if name_ok(a["display_name"], f)
             and any((x.get("institution") or {}).get("id", "").endswith(UNC) for x in a.get("affiliations") or [])]
    if not mine:  # new to the pages: only an unambiguous profile
        return (cands, "single UNC profile, unverified") if len(cands) == 1 else ([], f"{len(cands)} UNC profiles, none verifiable")
    keep = []
    mine_all = " | ".join(mine)
    for c in cands:
        titles = []
        for page in (1, 2):  # up to 400 works, newest first
            w = get_json(f"https://api.openalex.org/works?filter=author.id:{c},publication_year:<{NEW_YEAR}"
                         f"&sort=publication_year:desc&per_page=200&page={page}&select=title")
            got = [norm(x["title"]) for x in (w or {}).get("results", []) if x.get("title")]
            titles += got
            if len(got) < 200:
                break
        # a title, or its first 35 characters, appears in one of their citations on our pages
        if any(len(t) >= 20 and (t in mine_all or t[:35] in mine_all) for t in titles):
            keep.append(c)
        time.sleep(0.2)
    return keep, f"verified against our pages ({len(keep)} of {len(cands)} UNC profiles)"


def fetch_new(root):
    """The new year: every OpenAlex work of NEW_YEAR by a current faculty member, listed with UNC."""
    d = load()
    fac = roster(root)
    for k, v in fac.items():
        d["faculty"].setdefault(k, {}).update(v)
    for y in YEARS:
        if y not in d["years"]:
            d["years"][y] = parse_page(body_of(git_show(root, f"research-publications-{y}.html")))
        for e in d["years"][y]:
            e["faculty"] = faculty_in(e["cite"], fac)
    new, seen = [], {}
    for k, f in fac.items():
        if f["status"] != "current":
            continue
        aids, how = verified_ids(f, k, d)
        d["faculty"][k].update(openalex_ids=aids, id_source=how)
        print(f"  {f['name']}: {how}", flush=True)
        if not aids:
            continue
        flt = urllib.parse.quote(f"author.id:{'|'.join(aids)},publication_year:{NEW_YEAR}", safe=":|,")
        r = get_json(f"https://api.openalex.org/works?filter={flt}&per_page=200&select={OA_SELECT}")
        for w in (r or {}).get("results", []):
            info = oa_info(w)
            if info["type"] not in KEEP_TYPES or not info["title"] or REPOSITORY.search(info.get("venue") or ""):
                continue
            if not [a for a in info["authors"] if a["id"] in aids and a["unc"]]:  # listed with a UNC affiliation
                continue
            doi = (w.get("doi") or "").lower().replace("https://doi.org/", "") or None
            key = norm(info["title"])[:80]  # by title: the same paper can have two DOIs
            if key in seen:
                seen[key]["faculty"] = sorted(set(seen[key]["faculty"]) | {k})
                continue
            seen[key] = dict(cite=make_cite(info), doi=doi, oa=info, faculty=[k], source="openalex")
            new.append(seen[key])
        time.sleep(0.3)
    new.sort(key=lambda e: norm(text(e["cite"])))
    d["years"][str(NEW_YEAR)] = new
    save_merge(d, [str(NEW_YEAR)])
    print(f"done: {len(new)} publications for {NEW_YEAR}")


# ---------------------------------------------------------------- thumbnails
def thumbs(root):
    import fitz  # PyMuPDF
    d = load()
    os.makedirs(os.path.join(root, THUMB_DIR), exist_ok=True)
    for y, items in d["years"].items():
        for e in items:
            pdf = (e.get("oa") or {}).get("pdf")
            if not pdf or e.get("thumb") or e.get("thumb_failed"):
                continue
            name = slug(e.get("doi") or text(e["cite"])[:60]) + ".jpg"
            try:
                with urllib.request.urlopen(urllib.request.Request(pdf, headers={"User-Agent": "Mozilla/5.0"}), timeout=60) as r:
                    data = r.read()
                doc = fitz.open(stream=data, filetype="pdf")
                page = doc[0]
                pix = page.get_pixmap(matrix=fitz.Matrix(440 / page.rect.width, 440 / page.rect.width))
                pix.save(os.path.join(root, THUMB_DIR, name), jpg_quality=80)
                e["thumb"] = f"{THUMB_DIR}/{name}"
            except Exception as ex:  # keep the placeholder
                e["thumb_failed"] = str(ex)[:120]
        save(d)
    print("thumbnails:", sum(1 for i in d["years"].values() for e in i if e.get("thumb")))


# ---------------------------------------------------------------- render
def render(year):
    """Page body for research-publications-<year>.html, or None if the JSON has no such year."""
    d = load()
    items = d["years"].get(str(year))
    if items is None:
        return None
    fac = d["faculty"]
    e = lambda s: html.escape(s or "", quote=False)  # noqa: E731
    on_page = sorted({k for it in items for k in it.get("faculty", [])}, key=lambda k: norm(fac[k]["last"]))
    counts = {k: sum(k in it.get("faculty", []) for it in items) for k in on_page}
    opts = "".join(f'<option value="{k}">{e(fac[k]["name"])} ({counts[k]})</option>' for k in on_page)
    out = ['<div class="mock-fac-filters mock-pub-filters">'
           '<label for="pub-fac">Show publications by</label>'
           f'<select id="pub-fac"><option value="">All faculty ({len(items)})</option>{opts}</select>'
           '<p class="mock-fac-count" id="pub-count" aria-live="polite"></p></div>']
    if str(year) == str(NEW_YEAR):
        out.append(f'<p class="mock-pub-note">Publications by current faculty in {NEW_YEAR}, compiled from OpenAlex and '
                   'Crossref records. Faculty names are as listed on the Faculty page.</p>')
    out.append('<div class="mock-pubs">')
    for it in items:
        oa = it.get("oa") or {}
        doi = it.get("doi")
        doi_url = f"https://doi.org/{doi}" if doi else None
        title = oa.get("title")
        venue = oa.get("venue")
        yr = oa.get("year") or cite_year(it["cite"])
        link = oa.get("pdf") or doi_url
        if it.get("thumb"):
            thumb = f'<img alt="First page of &ldquo;{e(title or "this publication")}&rdquo;" loading="lazy" src="{it["thumb"]}"/>'
        else:
            thumb = (f'<span class="mock-pub-page" aria-hidden="true"><span class="mock-pub-page-venue">{e(venue or "Publication")}</span>'
                     f'<span class="mock-pub-page-year">{yr or ""}</span><span class="mock-pub-page-lines"></span></span>')
        if link:  # same target as the title link, so keep it out of the tab order and screen-reader output
            thumb = f'<a href="{e(link)}" tabindex="-1" aria-hidden="true">{thumb}</a>' if title else f'<a href="{e(link)}">{thumb}</a>'
        parts = [f'<article class="mock-pub" data-faculty="{" ".join(it.get("faculty", []))}">',
                 f'<div class="mock-pub-thumb">{thumb}</div>']
        if title:
            parts.append(f'<h3 class="mock-pub-title">' + (f'<a href="{doi_url}">{e(title)}</a>' if doi_url else e(title)) + "</h3>")
            if venue:
                parts.append(f'<p class="mock-pub-venue">Published in <em>{e(venue)}</em>, {yr}</p>')
        if oa.get("abstract"):
            parts.append(f'<details class="mock-pub-abstract"><summary>Abstract</summary><p>{e(oa["abstract"])}</p></details>')
        cite = it["cite"]
        if doi_url:
            cite += f' <a href="{doi_url}">{doi_url}</a>'
        if oa.get("pdf"):
            cite += f' [<a href="{e(oa["pdf"])}">PDF</a>]'
        parts.append(f'<p class="mock-pub-citation">{cite}</p></article>')
        out.append("".join(parts))
    out.append("</div>")
    out.append("""<script>
(function(){
 var sel=document.getElementById('pub-fac'), items=[].slice.call(document.querySelectorAll('.mock-pub')),
     count=document.getElementById('pub-count');
 function run(push){
  var f=sel.value, n=0;
  items.forEach(function(it){var ok=!f||(' '+it.getAttribute('data-faculty')+' ').indexOf(' '+f+' ')>-1; it.hidden=!ok; if(ok)n++;});
  count.textContent='Showing '+n+' of '+items.length+' publications';
  if(push) history.replaceState(null,'',f?'#faculty='+f:location.pathname);
 }
 var m=location.hash.match(/faculty=([a-z0-9-]+)/);
 if(m&&sel.querySelector('option[value="'+m[1]+'"]')) sel.value=m[1];
 sel.addEventListener('change',function(){run(true);});
 run(false);
})();
</script>""")
    return "\n".join(out)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    cmd, root = sys.argv[1], sys.argv[2]
    {"fetch": fetch, "existing": fetch_existing, "new": fetch_new, "thumbs": thumbs}[cmd](root)
