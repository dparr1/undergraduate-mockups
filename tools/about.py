"""About the Department page: the live text, edited and laid out for reading.

The page body is written here rather than converted from the live page, so rebuilds keep it.
"""

AREAS = [
    ("Earth and Environment", "research-earth-environment.html",
     "Hydrologic and fluvial systems, sediment transport, biogeography, ecosystem carbon and water budgets, "
     "landscape-level nutrient cycling, hydroclimate, and climate variability and ecosystem response.",
     "DelVecchia, Konrad, Moody, Riveros-Iregui, Song, Taillie, Walsh, Wise"),
    ("Geographic Information Science and Geovisualization", "research-gis-geovisualization.html",
     "Spatial analysis of environmental and human systems in the tropics, urban environments and biogeographic "
     "distributions, using geographic information systems, remote sensing, image processing and terrain analysis.",
     "Arce-Nazario, Cardwell, Delamater, Emch, Gray, Havice, Liang, Moody, Parr, Song, Walsh"),
    ("Nature and Society", "research-nature-society.html",
     "Analytical and theoretical perspectives in ecology, cultural ecology, political ecology, and science and "
     "technology studies.",
     "Allred, Arce-Nazario, Delamater, Emch, Gray, Havice, Kirsch, Matamoros-Mercado, Moody, Purifoy, Rivers, "
     "Song, Valdivia, Wise"),
    ("Globalization and International Development", "research-globalization-development.html",
     "The diverse processes of globalization, and the multi-scalar dynamics and networks of development across "
     "global spaces.",
     "Allred, Birdsall, Gökariksel, Gray, Havice, Kirsch, Martin, Olson, Pickles, Rivers, Smith, Valdivia"),
    ("Culture, Space, and Identity", "research-culture-society-space.html",
     "Political economy, cultural and social geographies, and health geographies, along with the history and "
     "philosophy of geography, social theory, cultural studies, gender studies and feminism.",
     "Allred, Birdsall, Gökariksel, Havice, Kirsch, Lentz, Martin, Matamoros-Mercado, Olson, Pickles, Purifoy, "
     "Rivers, Smith, Valdivia"),
]

HISTORY = [
    ("1913", "Geography classes are first taught at UNC."),
    ("1926", "The first master&rsquo;s degree in Geography is awarded."),
    ("1932", "The first doctorate in Geography is awarded."),
    ("1940s", "During World War II, the department teaches a political geography class sponsored by the Navy."),
    ("1962", "Geography becomes a stand-alone department after 26 years as part of the Department of Geology and "
             "Geography. Dr. John Douglas Eyre is its first chair."),
    ("2023", "The department is renamed the Department of Geography and Environment, to reflect the full scope "
             "of its teaching and research."),
    ("2026", 'The <a href="bs-geospatial-data-science.html">Geospatial Data Science, B.S.</a> degree is offered '
             "for the first time."),
]


def body():
    areas = "\n".join(
        f'<article class="mock-area"><h3><a href="{href}">{name}</a></h3><p>{desc}</p>'
        f'<p class="mock-area-people"><span>Faculty:</span> {people}</p></article>'
        for name, href, desc, people in AREAS)
    history = "\n".join(f'<li><span class="mock-timeline-year">{y}</span><p>{t}</p></li>' for y, t in HISTORY)
    return f"""<p class="mock-lead">Geography has been part of Carolina for more than a century. Today the Department of Geography and Environment studies how people and the environment interact, and how those interactions shape the world&rsquo;s most pressing social and environmental challenges.</p>
<h2>Research areas</h2>
<p>Faculty research and graduate training center on five areas. Many faculty work across more than one.</p>
<div class="mock-areas">
{areas}
</div>
<h2>Our history</h2>
<figure class="mock-about-photo"><img decoding="async" src="assets/images/site/Picture9-300x225.jpg" alt="Giant prickly pear cactus trees on a lava field in the Galápagos Islands" width="300" height="225" /></figure>
<ol class="mock-timeline">
{history}
</ol>
<h2>The department today</h2>
<figure class="mock-about-photo mock-about-photo-right"><img decoding="async" src="assets/images/site/aboutGeography.jpg" alt="A laughing gull perched on a piling above coastal water" width="380" height="268" /></figure>
<p>The department has grown from a single faculty member into a world-class department with 23 tenure-track faculty and a number of teaching and research faculty, covering a wide range of fields in geography. We conduct research all over the world, much of it on the most pressing social and environmental questions facing our planet, and we teach students how people and the environment interact to shape outcomes.</p>
<p>Our courses and related activities serve students interested in environmental science and policy, global issues and international studies, regional economic development, health geography, urbanism, and place and culture. We continue Carolina&rsquo;s legacy of education, research and service, sharing the importance of geographic knowledge with our community and the world.</p>
<blockquote class="mock-pullquote">At Carolina Geography, you can explore the world and find yourself.</blockquote>"""


def page(s):
    t = '<div id="parent-fieldname-text">'
    if t not in s:
        return s
    a = s.index(t) + len(t)
    b = s.rindex("</div></main>")
    return s[:a] + "\n" + body() + "\n" + s[b:]
