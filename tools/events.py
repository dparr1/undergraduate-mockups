"""Upcoming department events for the Events page (events.html).

Edit UPCOMING to add or change events. The builder lists the ones dated today or later,
soonest first, above the past events taken from the live site. Every event uses TIME and
PLACE unless it gives its own.
"""
import datetime
import html

TIME = "3:30 pm - 5:00 pm"
PLACE = "220 Carolina Hall, Department of Geography, Chapel Hill"

# (date, title, description)
UPCOMING = [
    (datetime.date(2027, 1, 22), "Colloquium – Dr. Qi Zhang",
     "Dr. Qi Zhang, Research Assistant Professor, Department of Geography and Environment, UNC-Chapel Hill"),
    (datetime.date(2027, 1, 29), "GAGES", ""),
    (datetime.date(2027, 2, 26), "Eyre Lecture – Dr. Hanqin Tian",
     "Dr. Hanqin Tian, Boston College"),
    (datetime.date(2027, 4, 2), "Colloquium – Dr. Deirdre Pfeiffer",
     "Dr. Deirdre Pfeiffer, Associate Professor of Geographical Sciences and Urban Planning, Arizona State University"),
    (datetime.date(2027, 4, 9), "GAGES", ""),
    (datetime.date(2027, 4, 16), "Colloquium – Dr. Alex Mawyer",
     "Dr. Alex Mawyer, Director, Center for Pacific Islands Studies, University of Hawaiʻi at Mānoa"),
    (datetime.date(2027, 4, 23), "Undergraduate Honors Thesis Presentations", ""),
]


def render(today=None):
    """The upcoming-events block, wrapped in div.mock-upcoming so a rebuild can replace it."""
    today = today or datetime.date.today()
    items = sorted(e for e in UPCOMING if e[0] >= today)
    if not items:
        return ('<div class="mock-upcoming"><p>There are no upcoming events. '
                'Check back soon, or see the latest past events below.</p></div>')
    e = lambda s: html.escape(s, quote=False)  # noqa: E731
    terms = {}  # semester heading -> list items, in date order
    for d, title, desc in items:
        term = f'{"Spring" if d.month <= 5 else "Summer" if d.month <= 7 else "Fall"} {d.year}'
        when = f"{d:%A, %B} {d.day}, {d.year} | {TIME} | {PLACE}"
        terms.setdefault(term, []).append(
            f'<li><strong>{e(title)}</strong><br/><span class="mock-event-when">{e(when)}</span>'
            + (f"<br/>{e(desc)}" if desc else "") + "</li>")
    return ('<div class="mock-upcoming">'
            + "".join(f'<h2>{t}</h2>\n<ul class="mock-event-list">\n' + "\n".join(lis) + "\n</ul>\n"
                      for t, lis in terms.items())
            + "</div>")
