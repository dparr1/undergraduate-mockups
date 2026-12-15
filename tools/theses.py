"""Geography theses and dissertations from the Carolina Digital Repository (CDR).

    python -I theses.py fetch ..     # harvest -> theses.json (resumable; ~1 request/second)

CDR's own search sits behind a bot challenge, so we don't use it.  Instead:
  1. DataCite (public API) lists every CDR record (DOI prefix 10.17615) typed
     "Dissertation" or "Masters Thesis" for the years we want.
  2. Each record's CDR landing page gives the graduation year, degree and advisors.
  3. A record counts as Geography when its committee chair (the first advisor CDR
     lists) is on the department's faculty or emeritus roster, or its author is on
     graduate-recent-alumni.html for that year.  Neither DataCite nor CDR records the
     department itself, so check the result by hand before publishing.
"""
import html
import json
import os
import re
import sys
import time
import unicodedata
import urllib.parse
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "theses.json")
YEARS = (2026, 2025)
UA = {"User-Agent": "geography-mockup-builder"}
TYPES = {"Dissertation": "PhD dissertation", "Masters Thesis": "Master's thesis"}


def get(url, tries=4):
    for i in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=90) as r:
                return r.read().decode("utf-8", "replace")
        except Exception as e:  # noqa: BLE001
            if i == tries - 1:
                raise
            time.sleep(5 * (i + 1))


def fold(s):
    return unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower().strip()


def datacite(rtype):
    out, page = [], 1
    q = f'prefix:10.17615 AND types.resourceType:"{rtype}" AND publicationYear:[{min(YEARS)} TO {max(YEARS)}]'
    while True:
        u = "https://api.datacite.org/dois?" + urllib.parse.urlencode(
            {"query": q, "page[size]": "500", "page[number]": str(page)})
        d = json.loads(get(u))
        for x in d["data"]:
            a = x["attributes"]
            desc = [z.get("description", "") for z in a.get("descriptions", []) if z.get("descriptionType") == "Abstract"]
            out.append(dict(doi=a["doi"], url=a.get("url"), type=rtype, title=a["titles"][0]["title"] if a["titles"] else "",
                            author=a["creators"][0]["name"] if a["creators"] else "", abstract=(desc or [""])[0]))
        if page >= d["meta"].get("totalPages", 1):
            return out
        page += 1


def landing(url):
    b = get(url)
    if "Bot Detect" in b:
        raise RuntimeError("bot challenge")
    def vals(attr):
        return [re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", m))).strip()
                for m in re.findall(rf'<li class="attribute attribute-{attr}"[^>]*>(.*?)</li>', b, re.S)]
    year = vals("graduation_year")
    thumb = re.search(r'src="(/downloads/[^"?]+\?file=thumbnail)"', b)
    return dict(advisors=[v for v in vals("advisor_display") if v], degree=(vals("degree") or [""])[0],
                grad_year=int(year[0]) if year and year[0].isdigit() else None,
                keywords=vals("keyword"), thumb="https://cdr.lib.unc.edu" + thumb.group(1) if thumb else None)


def faculty_keys(root):
    sys.path.insert(0, HERE)
    import publications as P
    keys = set()
    for p in P.roster(root).values():
        keys.add((fold(p["last"]), fold(p["first"])[0]))
    return keys


def alumni(root):
    sys.path.insert(0, HERE)
    import alumni as A
    b = open(os.path.join(root, "graduate-recent-alumni.html"), encoding="utf-8").read()
    return {(y,) + advisor_key(name) for y, name, _ in A.parse(b)}  # (year, last name, first initial)


def advisor_key(a):
    last, _, first = a.partition(",")
    return (fold(last), fold(first)[:1])


def roster_names(root):
    sys.path.insert(0, HERE)
    import publications as P
    return {(fold(p["last"]), fold(p["first"])[0]): p["name"] for p in P.roster(root).values()}


def is_geography(r, fac, alum):
    if r.get("grad_year") not in YEARS:
        return False
    chair = advisor_key(r["advisors"][0]) if r.get("advisors") else None
    return chair in fac or (r["grad_year"],) + advisor_key(r["author"]) in alum


def person(name):
    """'Graybill, Sophia Ayame' -> 'Sophia Ayame Graybill'."""
    last, _, first = name.partition(",")
    return f"{first.strip()} {last.strip()}".strip()


def thumb(root, r):
    """The repository's first-page thumbnail, saved under assets/images/theses/."""
    if not r.get("thumb"):
        return None
    rel = "assets/images/theses/" + r["doi"].split("/")[-1] + ".jpg"
    path = os.path.join(root, rel)
    if not os.path.exists(path):
        try:
            data = urllib.request.urlopen(urllib.request.Request(r["thumb"], headers=UA), timeout=60).read()
        except Exception:  # noqa: BLE001
            return None
        os.makedirs(os.path.dirname(path), exist_ok=True)
        open(path, "wb").write(data)
    return rel


SMALL = {"a", "an", "and", "as", "at", "but", "by", "for", "from", "in", "into", "of", "on", "or", "the", "to", "with"}


def nice_title(t):
    """Some records are in ALL CAPS: show those in title case."""
    if not t or t != t.upper():
        return t
    words = t.lower().split(" ")
    return " ".join(w if i and w in SMALL and not words[i - 1].endswith(":") else w[:1].upper() + w[1:]
                    for i, w in enumerate(words))


SECTIONS = [("Dissertation", "dissertations", "PhD Dissertations", "Doctoral dissertation"),
            ("Masters Thesis", "theses", "Master&rsquo;s Theses", "Master&rsquo;s thesis")]


def entry(root, r, names, kind_label):
    e = lambda x: html.escape(x or "", quote=True)  # noqa: E731
    link = f'https://doi.org/{r["doi"]}'
    year = r["grad_year"]
    img = thumb(root, r)
    parts = ['<article class="mock-pub mock-thesis">']
    if img:
        parts.append(f'<div class="mock-pub-thumb"><a href="{link}" tabindex="-1" aria-hidden="true">'
                     f'<img alt="" loading="lazy" src="{img}"/></a></div>')
    parts.append(f'<h3 class="mock-pub-title"><a href="{link}">{e(r["title"])}</a></h3>')
    chair = names.get(advisor_key(r["advisors"][0])) if r.get("advisors") else None
    meta = f'{e(person(r["author"]))}, {e(r.get("degree") or "")}, {year}'.replace(", , ", ", ")
    parts.append(f'<p class="mock-pub-venue">{meta}' + (f'<br/>Advisor: {e(chair)}' if chair else "") + "</p>")
    if r.get("abstract"):
        parts.append(f'<details class="mock-pub-abstract"><summary>Abstract</summary><p>{e(r["abstract"])}</p></details>')
    parts.append(f'<p class="mock-pub-citation">{e(person(r["author"]))}. ({year}). <em>{e(r["title"])}</em> '
                 f'[{kind_label}, University of North Carolina at Chapel Hill]. '
                 f'Carolina Digital Repository. <a href="{link}">{link}</a></p>')
    parts.append("</article>")
    return "\n".join(parts)


def render(root):
    """The Recent Dissertations and Theses page body: one section per degree type, newest first."""
    if not os.path.exists(DATA):
        return None
    recs = json.load(open(DATA, encoding="utf-8"))["records"].values()
    names = roster_names(root)
    fac, alum = set(names), alumni(root)
    recs = [dict(r, title=nice_title(r["title"])) for r in recs if is_geography(r, fac, alum)]
    groups = [(sid, head, label, sorted((r for r in recs if r["type"] == kind),
                                        key=lambda r: (-r["grad_year"], fold(r["author"]))))
              for kind, sid, head, label in SECTIONS]
    groups = [g for g in groups if g[3]]
    out = [f'<p>PhD dissertations and master&rsquo;s theses completed in the Department of Geography and Environment '
           f'in {YEARS[-1]} and {YEARS[0]}. Each links to its full text in the '
           '<a href="https://cdr.lib.unc.edu/">Carolina Digital Repository</a>.</p>']
    if not groups:
        return "\n".join(out + ["<p>None found yet.</p>"])
    out.append('<nav class="mock-course-levels" aria-label="Sections">'
               + "".join(f'<a href="#{sid}">{head} <span>{len(rows)}</span></a>' for sid, head, _, rows in groups)
               + "</nav>")
    for sid, head, label, rows in groups:
        out.append(f'<h2 class="mock-course-level" id="{sid}">{head}</h2>\n<div class="mock-pubs">')
        out.extend(entry(root, r, names, label) for r in rows)
        out.append("</div>")
    return "\n".join(out)


def fetch(root):
    data = json.load(open(DATA, encoding="utf-8")) if os.path.exists(DATA) else {"records": {}}
    recs = data["records"]
    fac, alum = faculty_keys(root), alumni(root)
    todo = [r for t in TYPES for r in datacite(t)]
    print(len(todo), "candidate records from DataCite", flush=True)
    for i, r in enumerate(todo, 1):
        if r["doi"] in recs:
            continue
        try:
            r.update(landing(r["url"]))
        except Exception as e:  # noqa: BLE001
            print("  skip", r["url"], e, flush=True)
            continue
        recs[r["doi"]] = r
        time.sleep(0.8)
        if i % 25 == 0:
            json.dump(data, open(DATA, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
            print(f"  {i}/{len(todo)}", flush=True)
    for r in recs.values():
        r["geography"] = is_geography(r, fac, alum)
    json.dump(data, open(DATA, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    geo = [r for r in recs.values() if r["geography"]]
    print(len(geo), "Geography theses/dissertations for", YEARS)
    for r in sorted(geo, key=lambda r: (-r["grad_year"], r["author"])):
        print(" ", r["grad_year"], r["type"], "|", r["author"], "|", r["title"][:80], "| chair:", r["advisors"][:1])


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    cmd, root = sys.argv[1], sys.argv[2]
    {"fetch": fetch}[cmd](root)
