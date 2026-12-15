"""Accessibility fixes applied to every page as the last build step (idempotent).

Most of these repair content copied from the live site: placeholder alt text, "here"
links, headings that wrap only a photo, duplicate ids, header-less tables, and heading
levels that skip.  Skipped levels are fixed with aria-level, which gives screen readers a
correct outline without changing how the theme styles each heading.
"""
import glob
import os
import re

# Image alt text, by src (replaces filename-like alt text such as "gis1")
ALT = {
    "assets/images/site/Picture9-300x225.jpg": "Giant prickly pear cactus trees on a lava field in the Galápagos Islands",
    "assets/images/site/aboutGeography.jpg": "A laughing gull perched on a piling above coastal water",
    "assets/images/pathway-photo2.jpg": "Seedlings growing among rocks on red clay soil",
    "assets/images/site/earthScience.jpg": "A tall waterfall in a green, forested gorge",
    "assets/images/image_up.jpg": "A researcher with a GPS unit records field notes outside a brick house in a rural village",
    "assets/images/site/GIS.jpg": "Satellite view of the eastern Mediterranean coast and the curve of the Earth",
    "assets/images/site/gis2.jpg": "Three-dimensional terrain model of a mountain, colored by elevation",
    "assets/images/site/gid.jpg": "A dancer in a flowing yellow dress performs in a plaza while musicians play",
    "assets/images/site/ns1.jpg": "An ocean pier with its lights reflected in the water at dusk",
    "assets/images/site/ns2.jpg": "City skyline and harbor with sailboats at night",
    "assets/images/site/summer_field_trip_geovisualisla_2017_coastal_polyptych-1024x744.jpg":
        "Students view an exhibit of aerial photographs of the Puerto Rico coast, from the GeoVisual Isla exhibit",
    "assets/images/site/Picture2-300x222.jpg": "Aerial view of a volcanic caldera rising above the clouds",
}

# Vague link text, by page: (old, new)
LINKS = {
    "department-home.html": [
        ('<p>Click <a href="research-publications.html">here </a>for all publications.</p>',
         '<p><a href="research-publications.html">See all publications</a>.</p>'),
        ('<p>Click <a href="recent-news.html">here </a>for recent news.</p>',
         '<p><a href="recent-news.html">See recent news</a>.</p>'),
    ],
    "graduate-current-students.html": [
        ('Check that page out <a href="http://gradschool.unc.edu/current.html">here</a>!',
         'Visit the <a href="http://gradschool.unc.edu/current.html">Graduate School&rsquo;s current students page</a>.'),
    ],
    "visiting-the-department.html": [
        ('can be found\u00a0<a href="http://www.unc.edu/visitors/">here</a>.',
         'is on <a href="http://www.unc.edu/visitors/">UNC&rsquo;s visitor information page</a>.'),
    ],
}


def fix_alt(s):
    def one(m):
        tag = m.group(0)
        src = re.search(r'\ssrc="([^"]+)"', tag)
        if not src or src.group(1) not in ALT:
            return tag
        return re.sub(r'\salt="[^"]*"', f' alt="{ALT[src.group(1)]}"', tag, count=1)
    return re.sub(r"<img\b[^>]*>", one, s)


def unwrap_photo_headings(s):
    """<h2><img ...></h2> -> <p><img ...></p>: a heading that holds only a photo."""
    return re.sub(r"<h([1-6])>((?:\s|&nbsp;)*<img\b[^>]*>(?:\s|&nbsp;)*)</h\1>", r"<p>\2</p>", s)


def dedupe_ids(s):
    seen = {}

    def one(m):
        i = m.group(1)
        seen[i] = seen.get(i, 0) + 1
        return m.group(0) if seen[i] == 1 else f' id="{i}-{seen[i]}"'
    return re.sub(r'\sid="([^"]+)"', one, s)


def table_headers(s):
    """A first row of bold cells becomes column headers."""
    def row(m):
        tr = m.group(0)
        cells = re.findall(r"<td\b[^>]*>(.*?)</td>", tr, re.S)
        if not cells or not all(re.fullmatch(r"\s*<strong>.*?</strong>\s*", c, re.S) for c in cells):
            return tr
        return re.sub(r"<td\b([^>]*)>\s*<strong>(.*?)</strong>\s*</td>", r'<th scope="col"\1>\2</th>', tr, flags=re.S)
    return re.sub(r"(?<=<tbody>)\s*<tr>.*?</tr>", row, s, flags=re.S)


def heading_levels(main):
    """Add aria-level wherever a heading skips a level, so the outline has no gaps."""
    stack = []  # (tag level, outline level)

    def one(m):
        tag = int(m.group(1))
        attrs = re.sub(r'\saria-level="\d"', "", m.group(2))
        while stack and stack[-1][0] >= tag:
            stack.pop()
        level = stack[-1][1] + 1 if stack else (1 if tag == 1 else 2)
        stack.append((tag, level))
        return f"<h{tag}{attrs}" + (f' aria-level="{level}"' if level != tag else "") + ">"
    return re.sub(r"<h([1-6])(\b[^>]*)>", one, main)


def fix(name, s):
    for old, new in LINKS.get(name, []):
        s = s.replace(old, new)
    s = dedupe_ids(fix_alt(s))
    s = re.sub(r"<svg (?![^>]*\brole=)([^>]*\baria-label=)", r'<svg role="img" \1', s)  # icon-only links get a name
    if "<main" in s:
        a, b = s.index("<main"), s.index("</main>")
        main = table_headers(unwrap_photo_headings(s[a:b]))
        s = s[:a] + heading_levels(main) + s[b:]
    return s


def run(root):
    changed = 0
    for p in glob.glob(os.path.join(root, "*.html")):
        s = open(p, encoding="utf-8").read()
        t = fix(os.path.basename(p), s)
        if t != s:
            open(p, "w", encoding="utf-8", newline="").write(t)
            changed += 1
    print(f"a11y: fixed {changed} pages")
