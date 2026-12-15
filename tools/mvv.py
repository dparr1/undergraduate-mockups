"""Mission, Vision and Values page: the live statements as colored panels in UNC brand colors.

Panels are pale tints with near-black text (over 12:1); each takes its color from its edge, icon badge
and heading: Mission navy, Vision Carolina Blue edge with Bolin Creek heading, Values Longleaf Pine.
"""

# Simple line icons, decorative (aria-hidden)
ICON = {
    "mission": '<circle cx="12" cy="12" r="9"/><path d="M15.5 8.5l-2 5-5 2 2-5z"/>',          # compass
    "vision": '<path d="M2 12s3.6-6.5 10-6.5S22 12 22 12s-3.6 6.5-10 6.5S2 12 2 12z"/><circle cx="12" cy="12" r="3"/>',  # eye
    "values": '<path d="M12 20s-7-4.4-7-10a4 4 0 0 1 7-2.6A4 4 0 0 1 19 10c0 5.6-7 10-7 10z"/>',  # heart
}

PANELS = [
    ("mission", "Mission", "Why we exist",
     "Cultivate geographic research, education, and outreach programs that enhance global understanding of the "
     "interactions among people, place, and environment; and promote diversity, equity, and inclusion among our "
     "student body, faculty, staff, and discipline.", []),
    ("vision", "Vision", "Where we are going",
     "Be a model of an innovative, integrative, and interdisciplinary geographic program that deepens our "
     "understanding of social and environmental systems and addresses pressing real-world problems from local "
     "to global scales.", []),
    ("values", "Values", "What guides us",
     "Commitment to interdisciplinary and engaged scholarship, teaching, and service for social and environmental "
     "sustainability, justice, and well-being.", ["Sustainability", "Justice", "Well-being"]),
]


def body():
    out = ['<p class="mock-lead">Three statements guide the Department of Geography and Environment: '
           'what we do, what we aim to become, and the commitments behind our work.</p>',
           '<div class="mock-mvv">']
    for key, title, tag, text, chips in PANELS:
        icon = (f'<svg class="mock-mvv-icon" aria-hidden="true" focusable="false" viewBox="0 0 24 24" width="44" '
                f'height="44" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" '
                f'stroke-linejoin="round">{ICON[key]}</svg>')
        chip_html = ('<ul class="mock-mvv-chips">' + "".join(f"<li>{c}</li>" for c in chips) + "</ul>") if chips else ""
        out.append(f'<section class="mock-mvv-panel mock-mvv-{key}" aria-labelledby="mvv-{key}">{icon}'
                   f'<div><p class="mock-mvv-tag">{tag}</p><h2 id="mvv-{key}">{title}</h2>'
                   f'<p class="mock-mvv-text">{text}</p>{chip_html}</div></section>')
    out.append("</div>")
    return "\n".join(out)


def page(s):
    t = '<div id="parent-fieldname-text">'
    if t not in s:
        return s
    a = s.index(t) + len(t)
    b = s.rindex("</div></main>")
    return s[:a] + "\n" + body() + "\n" + s[b:]
