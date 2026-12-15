"""Recent Alumni page: the live placement table as a card grid grouped by graduation year.

parse() reads the live table or this module's own cards, so rebuilding is idempotent.
"""
import html
import re

TITLE_WORDS = re.compile(r"\b(professor|postdoc|director|researcher|lecturer|coordinator|associate|organizer|"
                         r"scientist|engineer|curator|archivist|analyst|manager|fellow|instructor|specialist|"
                         r"officer|planner|consultant|teaching|research)\b", re.I)
FACULTY = re.compile(r"\b(professor|lecturer|instructor)\b", re.I)
POSTDOC = re.compile(r"\bpostdoc", re.I)


def text(h):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", h))).strip()


def parse(body):
    """[(year, 'Last, First', employment)] from the live table or from rendered cards."""
    out = []
    for y, name, job in re.findall(r'<article class="mock-alum" data-year="(\d{4})" data-name="([^"]*)" data-job="([^"]*)"', body):
        out.append((int(y), html.unescape(name), html.unescape(job)))
    if out:
        return out
    for tr in re.findall(r"<tr\b[^>]*>(.*?)</tr>", body, re.S):
        cells = [text(c) for c in re.findall(r"<td\b[^>]*>(.*?)</td>", tr, re.S)]
        if len(cells) >= 3 and re.fullmatch(r"\d{4}", cells[0]):
            out.append((int(cells[0]), cells[1], cells[2]))
    return out


def display_name(last_first):
    last, _, first = last_first.partition(",")
    return f"{first.strip()} {last.strip()}".strip()


def split_job(job):
    """'Assistant Professor, Indiana University' -> (role, organization); org-only when no title is given."""
    role, sep, org = job.partition(",")
    if sep and TITLE_WORDS.search(role):
        return role.strip(), org.strip()
    return "", job


def render(body):
    people = parse(body)
    if not people:
        return body
    e = lambda x: html.escape(x, quote=True)  # noqa: E731
    years = sorted({y for y, _, _ in people}, reverse=True)
    faculty = sum(1 for _, _, j in people if FACULTY.search(j))
    postdoc = sum(1 for _, _, j in people if POSTDOC.search(j))
    out = [f'<p class="mock-fac-intro">Where the department&rsquo;s PhD graduates from {years[-1]} to {years[0]} work now. '
           'For their research, see <a href="graduate-recent-dissertations.html">Recent Dissertations and Theses</a>.</p>',
           '<ul class="mock-alum-stats">'
           f'<li><strong>{len(people)}</strong> PhD graduates</li>'
           f'<li><strong>{faculty}</strong> in faculty positions</li>'
           f'<li><strong>{postdoc}</strong> in postdoctoral posts</li>'
           f'<li><strong>{len(people) - faculty - postdoc}</strong> in research, public-sector, nonprofit and industry roles</li></ul>',
           '<nav class="mock-course-levels" aria-label="Graduation years">'
           + "".join(f'<a href="#class-{y}">{y} <span>{sum(1 for p in people if p[0] == y)}</span></a>' for y in years)
           + "</nav>"]
    for y in years:
        group = sorted((p for p in people if p[0] == y), key=lambda p: p[1].lower())
        out.append(f'<h2 class="mock-course-level" id="class-{y}">Class of {y}</h2>\n<div class="mock-alum-grid">')
        for _, name, job in group:
            role, org = split_job(job)
            out.append(f'<article class="mock-alum" data-year="{y}" data-name="{e(name)}" data-job="{e(job)}">'
                       f'<h3 class="mock-alum-name">{e(display_name(name))}</h3>'
                       + (f'<p class="mock-alum-role">{e(role)}</p>' if role else "")
                       + f'<p class="mock-alum-org">{e(org)}</p></article>')
        out.append("</div>")
    return "\n".join(out)


def page(s):
    t = '<div id="parent-fieldname-text">'
    if t not in s:
        return s
    a = s.index(t) + len(t)
    b = s.rindex("</div></main>")
    return s[:a] + "\n" + render(s[a:b].strip()) + "\n" + s[b:]
