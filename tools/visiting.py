"""Visiting the Department page: the live text in sections, with colored cards for each kind of visit.

Same palette approach as mvv.py: pale brand-color tints with dark text; color in edges, badges and headings.
"""

ICON = {
    "daily": '<rect x="3" y="4" width="18" height="17" rx="2"/><path d="M3 9h18M8 2v4M16 2v4"/>',            # calendar
    "short": '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',                                       # clock
    "semester": '<path d="M4 19V6a2 2 0 0 1 2-2h12v15H6a2 2 0 0 0-2 2zM8 8h6"/>',                           # book
}

VISITS = [
    ("daily", "Daily visitors", "A few hours",
     '<p>Metered parking is available at Morehead Planetarium on Franklin Street. Visitor parking is also '
     'marked on the <a href="http://unc.edu/maps/">Campus Visitors&rsquo; Map</a>.</p>'),
    ("short", "Short-term visitors", "A few days or weeks",
     "<p>We welcome visitors who want to carry out research or meet with colleagues. Depending on demand, we may "
     "be able to provide study space and access to the library and research facilities.</p>"
     '<p><strong>To arrange a visit:</strong> contact the <a href="people-faculty.html">faculty member</a> who '
     "would host you.</p>"),
    ("semester", "Semester-long visits", "A full semester",
     "<p>The department has no funds to support these visits. We can provide formal letters of invitation and help "
     "with access to UNC&rsquo;s libraries and research facilities for researchers working in the region.</p>"
     "<p>Visitors may present their research to research groups or in the Department Colloquium Series.</p>"
     '<p><strong>To arrange a visit:</strong> contact a <a href="people-faculty.html">faculty sponsor</a> in your '
     "research area.</p>"),
]


def body():
    cards = []
    for key, title, length, text in VISITS:
        icon = (f'<svg class="mock-mvv-icon" aria-hidden="true" focusable="false" viewBox="0 0 24 24" width="44" '
                f'height="44" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" '
                f'stroke-linejoin="round">{ICON[key]}</svg>')
        cards.append(f'<section class="mock-visit mock-visit-{key}" aria-labelledby="visit-{key}">{icon}'
                     f'<p class="mock-mvv-tag">{length}</p><h3 id="visit-{key}">{title}</h3>{text}</section>')
    return f"""<p class="mock-lead">We welcome visitors to the department, whether you are a high school student, a parent, or a prospective PhD student.</p>
<div class="mock-visit-plan">
<h2>Plan your visit</h2>
<ul>
<li>For general information about visiting campus, see <a href="http://www.unc.edu/visitors/">UNC&rsquo;s visitor information page</a>.</li>
<li>To meet with program administrators or faculty, contact them through the page for your program: <a href="index.html">Undergraduate</a> or <a href="graduate-program.html">Graduate</a>.</li>
</ul>
</div>
<h2>Types of visits</h2>
<div class="mock-visits">
{chr(10).join(cards)}
</div>
<h2>Our building: Carolina Hall</h2>
<figure class="mock-about-photo mock-about-photo-right"><img decoding="async" src="assets/images/site/saunders-hall.jpg" alt="Carolina Hall, a brick building with a flowering cherry tree in front" width="200" height="150" /></figure>
<p>Carolina Hall stands on historic Polk Place. The department shares the building with Religious Studies.</p>
<div class="mock-callout">
<h3>A note on the building&rsquo;s name</h3>
<p>From 1920 until 2015 the building was named Saunders Hall, after William L. Saunders: a UNC alumnus and trustee, North Carolina&rsquo;s Secretary of State, and a leader of the North Carolina Ku Klux Klan. In 2015 the UNC Board of Trustees renamed it Carolina Hall because of Saunders&rsquo; role in the Klan. Learn more at the <a href="http://carolinahallstory.unc.edu/">Carolina Hall Story</a> website.</p>
</div>"""


def page(s):
    t = '<div id="parent-fieldname-text">'
    if t not in s:
        return s
    a = s.index(t) + len(t)
    b = s.rindex("</div></main>")
    return s[:a] + "\n" + body() + "\n" + s[b:]
