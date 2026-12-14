# Blog posts for the News section, taken from the GIS@UNC newsletters on daveparr.com.
# Stories that ran in more than one issue are merged, keeping the most recent details.

NL_OCT = ("October 2026", "https://daveparr.com/newsletters/gis-unc-october-2026.html")
NL_NOV = ("November 2026", "https://daveparr.com/newsletters/gis-unc-november-2026.html")
NL_WEEK = ("November 2026 (GIS Week)", "https://daveparr.com/newsletters/gis-unc-november-2026-gis-week.html")

IMG = "assets/images/news/"

# Images to copy from the daveparr.com repo (relative to assets/img/newsletter/)
IMAGES = [
    "2026-10/bsgds-launch-banner.jpg", "2026-10/addison-lioy-round.jpg", "2026-10/lioy-self-defined-communities-map.jpg",
    "2026-10/hickory-ward-investment-map.jpg", "2026-10/hickory-historic-districts-map.jpg", "2026-10/alex-henson-round.jpg",
    "2026-10/henson-miami-dade-mold-index-map.jpg", "2026-10/henson-miami-dade-land-temperature-map.jpg",
    "2026-10/davis-map-room.jpg",
    "2026-11/gis-day-2026-banner.jpg", "2026-11/gis-career-panel-flyer.jpg", "2026-11/geoguessr-tournament-flyer.jpg",
    "2026-11/dave-parr-coffee.jpg", "2026-11/geog115-flyer.jpg", "2026-11/geog570-flyer.jpg",
    "2026-11/geog586-flyer.jpg", "2026-11/geog592-flyer.jpg",
]


def fig(src, alt, caption=None):
    cap = f"<figcaption>{caption}</figcaption>" if caption else ""
    return (f'<figure class="mock-figure mock-figure-natural"><img alt="{alt}" class="img-responsive" '
            f'src="{IMG}{src}"/>{cap}</figure>')


def pair(a, b, caption):
    return (f'<figure class="mock-figure mock-pair"><div class="mock-pair-imgs">'
            f'<img alt="{a[1]}" class="img-responsive" src="{IMG}{a[0]}"/>'
            f'<img alt="{b[1]}" class="img-responsive" src="{IMG}{b[0]}"/></div>'
            f'<figcaption>{caption}</figcaption></figure>')


CONFERENCES = """<ul>
<li><strong>NC GIS Conference</strong>, Feb 3-5, 2027, Winston-Salem. <a href="https://ncgisconference.com/">ncgisconference.com</a></li>
<li><strong>SEDAAG 2026</strong>, Southeastern Division of the AAG: November 22, 2026, Tuscaloosa, AL. <a href="https://sedaag.org/2026-meeting-information">sedaag.org/2026-meeting-information</a></li>
<li><strong>NACIS Annual Meeting</strong>, North American Cartographic Information Society: October 21-24, Milwaukee, WI. <a href="https://nacis.org/annual-meeting/current-meeting">nacis.org/annual-meeting/current-meeting</a></li>
<li><strong>Esri User Conference</strong>, July 12-16, 2027, San Diego, CA. <a href="https://esri.com/uc">esri.com/uc</a></li>
<li><strong>AAG 2027 Annual Meeting</strong>, American Association of Geographers: February 8-12, 2027, New York, NY. <a href="https://aag.org/events/aag2027">aag.org/events/aag2027</a></li>
</ul>"""

# Newest first. Each post: slug, title, kicker, newsletter, thumb, excerpt, body
POSTS = [
    dict(slug="news-spring-2027-gis-courses", title="Four GIS courses for Spring 2027", kicker="Spring 2027 registration",
         nl=NL_WEEK, thumb="2026-11/geog570-flyer.jpg",
         excerpt="From a first look at maps and society to big-data GIS and AI-assisted programming: GEOG 115, 570, 586, and 592.",
         body=f"""<p>Planning your spring schedule? Here are four GIS courses on offer, from a first look at maps and society to big-data GIS and AI-assisted programming. Questions about a course? Email the instructor.</p>
<table class="mock-course-table">
<thead><tr><th>Course</th><th>Title and meeting time</th></tr></thead>
<tbody>
<tr><td>GEOG 115</td><td>Geospatial Technologies, Maps, and Society. MWF 9:05&ndash;9:55 AM</td></tr>
<tr><td>GEOG 570</td><td>Geographic Information Analysis. MWF 10:10&ndash;11:00 AM</td></tr>
<tr><td>GEOG 586</td><td>Scaling Up Geospatial Analysis. MWF 2:30&ndash;3:20 PM</td></tr>
<tr><td>GEOG 592</td><td>GIS Programming with AI. MWF 2:30&ndash;3:20 PM</td></tr>
</tbody></table>
<h2>GEOG 115: Geospatial Technologies, Maps, and Society</h2>
{fig("geog115-flyer.jpg", "GEOG 115 flyer: Geospatial Technologies, Maps, and Society, Spring 2027, MWF 9:05 to 9:55 AM, instructor Dr. Cardwell, CRN 5414", "GEOG 115 course flyer.")}
<p><strong>MWF 9:05 to 9:55 AM | In person</strong></p>
<p>Maps and geospatial technologies as both everyday technical tools and powerful ways of shaping knowledge. Explore how geographic information is collected, represented, and used to shape how we understand the world.</p>
<ul>
<li><strong>Instructor:</strong> Dr. Julia Cardwell</li>
<li><strong>Topics:</strong> Fundamentals of spatial data; GPS and remote sensing; cartographic design and map interpretation; history of mapping, power, and society</li>
<li><strong>Dates:</strong> January 6 to May 6, 2027</li>
<li><strong>Credits:</strong> 3.0</li>
<li><strong>Register:</strong> CRN 5414, Section 001. Registration is open now.</li>
</ul>
<p><a href="mailto:jmcard@email.unc.edu">Email Dr. Cardwell</a></p>
<h2>GEOG 570: Geographic Information Analysis <span class="label label-primary">New course</span></h2>
{fig("geog570-flyer.jpg", "GEOG 570 flyer: Geographic Information Analysis, new course, Spring 2027, Monday, Wednesday, Friday 10:10 to 11 AM", "GEOG 570 course flyer.")}
<p><strong>MWF 10:10 to 11:00 AM</strong></p>
<p>Learn to use GIS in spatial analysis and modeling, and how to choose the right geospatial method to answer your question.</p>
<ul>
<li><strong>Instructor:</strong> Dr. Paul Delamater</li>
<li><strong>Counts toward:</strong> Core requirement for the BS in Geospatial Data Science; core requirement for the GIS Minor; elective for the GIS Graduate Certificate</li>
<li><strong>Prerequisites:</strong> One GIS course and one statistics course</li>
</ul>
<p><a href="mailto:pld@email.unc.edu">Email Dr. Delamater</a></p>
<h2>GEOG 586: Scaling Up Geospatial Analysis</h2>
{fig("geog586-flyer.jpg", "GEOG 586 flyer: Scaling Up Geospatial Analysis, Spring 2027, MWF 2:30 to 3:20 PM, with Databricks, SQL, DuckDB, and Apache Spark logos", "GEOG 586 course flyer.")}
<p><strong>MWF 2:30 to 3:20 PM</strong></p>
<p>Ever wondered what happens when your GIS project gets too big for your laptop? This course takes the GIS skills you already have and applies them at larger scale: spatial databases, distributed computing, the cloud, and a university supercomputer, using common sources of big geospatial data.</p>
<ul>
<li><strong>Instructor:</strong> Dr. Julia Cardwell</li>
<li><strong>Tools:</strong> Databricks, SQL, DuckDB, Apache Spark</li>
<li><strong>Prerequisite:</strong> GEOG 491 or equivalent</li>
</ul>
<p><a href="mailto:jmcard@email.unc.edu">Email Dr. Cardwell</a></p>
<h2>GEOG 592: GIS Programming with AI</h2>
{fig("geog592-flyer.jpg", "GEOG 592 flyer: GIS Programming with AI, instructor Jun Liang, Ph.D., Spring 2027, MWF 2:30 to 3:20 PM", "GEOG 592 course flyer.")}
<p><strong>MWF 2:30 to 3:20 PM</strong></p>
<p>AI can write code. Can you make it solve a geographic problem? Combine AI-assisted programming with geographic knowledge, spatial analysis, and GIS software to automate tasks, analyze vector and raster data, build reusable tools, and develop a geospatial project.</p>
<ul>
<li><strong>Instructor:</strong> Dr. Jun Liang</li>
<li><strong>You&rsquo;ll use:</strong> Python and ArcGIS Pro; AI-assisted development; R (sf and terra) and Google Earth Engine</li>
<li><strong>Prerequisite:</strong> GEOG 370 or GEOG 491 (or equivalent GIS experience). No advanced programming background required.</li>
</ul>
<p><a href="mailto:liangj@email.unc.edu">Email Dr. Liang</a></p>"""),

    dict(slug="news-gis-day-2026", title="Celebrate GIS Day at Davis Library", kicker="GIS Day 2026",
         nl=NL_WEEK, thumb="2026-11/gis-day-2026-banner.jpg",
         excerpt="Wednesday, November 18, Davis Library Room 247: see every student map on display and vote for your favorite.",
         body=f"""{fig("gis-day-2026-banner.jpg", "UNC GIS Day: Geographic Information Science logo")}
<p><strong>Wednesday, November 18 | 3:00 to 4:00 PM | Davis Library, 2nd floor, Room 247</strong></p>
<p>Join University Libraries and the Department of Geography and Environment for UNC&rsquo;s GIS Day Celebration and Map Competition. Look through a display of student maps, enjoy light snacks, and vote for your favorite map.</p>
<p>This year&rsquo;s theme is <strong>Connecting NC: Transit, Active Transportation, and Safety</strong>. Winners are chosen half by the judges and half by popular vote, so your vote counts. Read more about the <a href="https://geography.unc.edu/2026/10/04/2026-gis-day-map-contest-connecting-nc/">2026 GIS Day Map Contest</a>.</p>
<h2>Cash prizes for the top three maps</h2>
<ul>
<li><strong>First place, $500:</strong> Top map by combined judges&rsquo; score and popular vote.</li>
<li><strong>Second place, $300:</strong> Cash prize for the runner-up map.</li>
<li><strong>Third place, $200:</strong> Cash prize for the third-place map.</li>
</ul>
<p>One map per person, using the provided NC GIS data package plus any extra data you choose. Submissions closed on <strong>November 14</strong>. Come see every entry on display and help pick the winners.</p>
<p><a href="https://calendar.lib.unc.edu/event/17767721">See the GIS Day event details</a></p>
<p>Questions about the event? Email <a href="mailto:library-data-services@unc.edu">Library Data Services</a>.</p>"""),

    dict(slug="news-gis-career-panel", title="What is a career in GIS like? Watch the alumni panel", kicker="Alumni panel",
         nl=NL_NOV, thumb="2026-11/gis-career-panel-flyer.jpg",
         excerpt="UNC alumni from Esri, county and town government shared their GIS career paths on November 4. The recording is now online.",
         body=f"""<p><strong>Recorded Wednesday, November 4</strong></p>
<p>On November 4th, UNC alumni spoke about their careers in GIS. Alumni at different career stages and in public, private, and non-profit work shared their paths, job-market advice, and how they use spatial skills, with live Q&amp;A at the end. If you missed it, the recorded Zoom session is now online.</p>
{fig("gis-career-panel-flyer.jpg", "Flyer for the What does a GIS career look like? alumni panel, with panelists Sidney Hipp, Mark Chilton, Will Corbett, and Lisa Ushakova", "Panelists: Sidney Hipp (Esri), Mark Chilton (former Orange County Register of Deeds), Will Corbett (Wilson County), and Lisa Ushakova (Town of Kernersville).")}
<p><a href="https://youtu.be/vkZfTW0UH3c">Watch the recording here!</a></p>"""),

    dict(slug="news-geoguessr-tournament", title="GeoGuessr Tournament", kicker="GeoGuessr Club at Carolina",
         nl=NL_NOV, thumb="2026-11/geoguessr-tournament-flyer.jpg",
         excerpt="Tuesday, November 17 in Carolina Hall 220. All levels welcome, with leveled brackets.",
         body=f"""<p><strong>Tuesday, November 17 | 7:00 PM | Carolina Hall 220</strong></p>
<p>Join GeoGuessr Club at Carolina for a GeoGuessr tournament. All levels are welcome and encouraged to come! There will be leveled brackets.</p>
{fig("geoguessr-tournament-flyer.jpg", "Flyer: Join GeoGuessr Club at Carolina for a GeoGuessr Tournament, November 17th at 7:00 PM, Carolina Hall 220. All levels welcome; leveled brackets.", "GeoGuessr Club at Carolina tournament flyer.")}"""),

    dict(slug="news-gis-club", title="A new GIS Club at UNC-Chapel Hill", kicker="New student organization",
         nl=NL_NOV, thumb=None,
         excerpt="Beginning in Spring 2027, a GIS club will host events, bring in speakers, and do GIS-y things. Request to join on Heel Life.",
         body="""<p>Beginning in Spring 2027, there will be a GIS club on campus! The club will host events, bring in speakers, and do GIS-y things. Possible activities include community mapathons, industry guest speakers, and field trips to local and regional GIS departments.</p>
<p>You can learn more and request to join the GIS club on Heel Life.</p>
<p><a href="https://heellife.unc.edu/organization/gisclub">Request to join the GIS Club</a></p>"""),

    dict(slug="news-coffee-with-gds-advisor", title="Coffee with the GDS Advisor", kicker="Advising",
         nl=NL_NOV, thumb="2026-11/dave-parr-coffee.jpg",
         excerpt="Questions about GIS careers, classes, or internships? Get coffee with Dr. Parr on select Fridays in Carolina 317B.",
         body=f"""<p>Have questions about careers in GIS? What classes to take? How to get internships? What can you do with GIS? On select Fridays, you can get coffee with Dr. Parr. Meet at Carolina 317B and ask your questions!</p>
<p><strong>Fall 2026 dates (10 AM):</strong> Friday, October 23; Friday, October 30; Friday, November 6; Friday, November 13; Friday, November 20.</p>
{fig("dave-parr-coffee.jpg", "Dr. David Parr on the Oregon coast", "Dr. David Parr, Geospatial Data Science BS advisor.")}"""),

    dict(slug="news-map-competitions", title="Map competitions: GIS Day and Innovative Use of GIS", kicker="Competitions",
         nl=NL_NOV, thumb=None,
         excerpt="Cash prizes for the GIS Day map competition, and the Innovative Use of GIS competition is due December 13.",
         body="""<h2>2026 UNC GIS Day Map Competition (due Nov 14)</h2>
<p>Theme: Connecting NC. Open to all students. One map per person, made with the provided NC data package.</p>
<p>1st Place: $500; 2nd Place: $300; 3rd Place: $200. Maps will be displayed in Davis Library on November 18! See <a href="news-gis-day-2026.html">Celebrate GIS Day at Davis Library</a>.</p>
<p><a href="https://geography.unc.edu/private-forms/2026-unc-gis-day-map-competition/">Get the datasets and submit</a></p>
<h2>2026 UNC Innovative Use of GIS (due Dec 13)</h2>
<p>First-place undergraduate and graduate winners get the G. Herbert Stout Award ($50 and free registration) and an invitation to present at the NC GIS Conference in Winston-Salem, Feb 3-5, 2027.</p>
<p><a href="https://geography.unc.edu/2026-unc-innovative-use-of-gis-competition/">See submission details</a></p>"""),

    dict(slug="news-career-toolkit", title="Career toolkit: GIS job roundups and conferences to know", kicker="Career toolkit",
         nl=NL_NOV, thumb=None,
         excerpt="A weekly roundup of GIS jobs and internships, plus the conferences coming up in 2026 and 2027.",
         body=f"""<p>The EarthStuff blog by Greg Cocks posts a weekly summary of GIS jobs around the world, including links to job boards and internships. Check out <a href="https://earthstuff.substack.com/">earthstuff.substack.com</a> for the free spatial job roundups on the EarthStuff Substack and LinkedIn newsletter.</p>
<h2>Conferences to know</h2>
{CONFERENCES}"""),

    dict(slug="news-bs-geospatial-data-science", title="Put your data on the map: a new B.S. in Geospatial Data Science", kicker="New degree program",
         nl=NL_OCT, thumb="2026-10/bsgds-launch-banner.jpg",
         excerpt="The new B.S. launched this fall for students who want to point technology, coding, and spatial analytics at real problems.",
         body=f"""{fig("bsgds-launch-banner.jpg", "Explore the World with Data. Introducing the B.S. in Geospatial Data Science at Carolina. Launching Fall 2026.")}
<p>The new B.S. launched this fall for students who like technology, coding, and spatial analytics and want to point them at real problems in sustainability, social justice, and global health. It takes data out of spreadsheets and puts it on the map.</p>
<p>Students track climate change, analyze satellite imagery, map disease outbreaks, and design resilient cities. They get hands-on with Python, R, GIS software, Google Earth Engine, and machine learning, and build interactive maps, dashboards, and spatial models.</p>
<h2>Five pillars, 54 to 57 credits</h2>
<ul>
<li><strong>GIS Methods (30 credits):</strong> Spatial Data Science, GIS, Cartography and Geovisualization, Remote Sensing, applied GIS.</li>
<li><strong>Electives (9 credits):</strong> Ethics of Data Science, Information Visualization, Environmental Applications of Drones, and more.</li>
<li><strong>Geographic Foundations (6 credits):</strong> The Blue Planet, Weather and Climate, Geographies of Globalization.</li>
<li><strong>Mathematical Foundations (6 credits):</strong> Data Science, Data Models, or Calculus.</li>
<li><strong>Capstone or Honors Thesis (3-6 credits):</strong> Capstone Seminar in Geographic Research, or an Honors Thesis on a complex spatial problem.</li>
</ul>
<p>Questions about enrolling? Email Program Director <a href="mailto:daveparr@unc.edu">Dr. David Parr</a>. See the <a href="bs-geospatial-data-science.html">B.S. in Geospatial Data Science</a> page for requirements.</p>
<h2>Meet the faculty</h2>
<p>Research and teaching across GIS, remote sensing, spatial epidemiology, and environmental science.</p>
<ul>
<li><strong>David Parr</strong>, Program Director: GIS education, VGI, space-time modeling</li>
<li><strong>Paul Delamater</strong>: Health and medical geography, spatial analysis</li>
<li><strong>Jun Liang</strong>: Programming, cartography, urban modeling</li>
<li><strong>Javier Arce-Nazario</strong>: Landscape history, water, sustainability</li>
<li><strong>Julia Cardwell</strong>: Spatial data science education, transportation, extreme weather</li>
<li><strong>Michael Emch</strong>, Kenan Distinguished Professor: Spatial epidemiology, health and environment</li>
<li><strong>Aaron Moody</strong>: Remote sensing, landscape ecology, conservation</li>
<li><strong>Conghe Song</strong>, Department Chair: Remote sensing, ecological modeling, land-use change</li>
<li><strong>Paul Taillie</strong>: Remote sensing, wildlife conservation, global change</li>
<li><strong>Amanda DelVecchia</strong>, Voit Gilmore Fellow: Freshwater and ecosystem ecology, ArcGIS modeling</li>
</ul>"""),

    dict(slug="news-student-research-addison-lioy", title="How Charlotte community organizations respond to federal immigration enforcement", kicker="Student research",
         nl=NL_OCT, thumb="2026-10/lioy-self-defined-communities-map.jpg",
         excerpt="Addison Lioy mapped community identity and protest of federal immigration enforcement for her SURF project.",
         body=f"""<div class="mock-person"><img alt="Addison Lioy" class="img-responsive" src="{IMG}addison-lioy-round.jpg"/>
<p><strong>Addison Lioy</strong>, Geography major, GIS and Public Policy minors (Dec 2027)</p></div>
<p>Mentored by Dr. Nina Martin and funded by a Summer Undergraduate Research Fellowship (SURF), Addison did a summer project examining community identity and protest of federal immigration enforcement.</p>
<p>Trying to meet community members, cold emails drew few replies, so she showed up in person at pop-up protests and community meetings and recruited far more participants. Interviewees drew their communities on county maps; she georeferenced them in QGIS, merged the polygons, and tied spatial layers to coded interview themes. Congrats to Addison on her great project!</p>
{fig("lioy-self-defined-communities-map.jpg", "Geographic Centers of Self-Defined Community, Addison Lioy", "Geographic Centers of Self-Defined Community, Addison Lioy.")}
<p>Addison&rsquo;s advice: talk to someone about a cause you care about. UNC Geography faculty are open and welcoming to excited students.</p>"""),

    dict(slug="news-internship-charlotte-zimmerman", title="From City of Hickory utilities to the USDA Forest Service", kicker="Internship",
         nl=NL_OCT, thumb="2026-10/hickory-ward-investment-map.jpg",
         excerpt="Charlotte Zimmerman skipped the job boards, went straight to municipal websites, and landed a GIS internship with the City of Hickory.",
         body=f"""<p><strong>Charlotte Zimmerman</strong>, Geospatial Data Science major (May 2027)</p>
<p>LinkedIn and Handshake went nowhere, so Charlotte went straight to municipal websites. She found an internship with the city of Hickory over the summer. She built a portfolio first by mapping for the non-profit Let Us Lead, which led to work on local city council campaigns.</p>
<p>In Hickory she edited attributes in ArcGIS Pro, digitized hundreds of historical paper maps, made ward and trail maps, and spent one day a week at construction sites using ArcGIS Field Maps and ground-penetrating radar to update water and sewer data. Next: digitizing and mapping historic cemeteries in Kentucky for the Forest Service from 1950s USGS topo maps.</p>
<h2>Maps Charlotte made for the city</h2>
{pair(("hickory-ward-investment-map.jpg", "City of Hickory Ward Investment Project Map 2026"), ("hickory-historic-districts-map.jpg", "Hickory local historic districts and landmarks map"), "Left: City of Hickory Ward Investment Project Map, 2026: 45 projects across six wards, color-coded as in progress, under design, or planned. Right: Hickory&rsquo;s local historic districts (Claremont, Kenworth, Oakwood) and 16 local landmarks. Maps by Charlotte Zimmerman.")}
<p>Charlotte&rsquo;s advice: if job boards fail, do GIS projects for people you know, so you have something besides coursework to show.</p>"""),

    dict(slug="news-geog-515-alex-henson", title="Forty years of climate trends in one script", kicker="Course spotlight: GEOG 515",
         nl=NL_OCT, thumb="2026-10/henson-miami-dade-mold-index-map.jpg",
         excerpt="In GEOG 515: Applied Spatial Data Science, Alex Henson modeled land temperature and humidity for Miami-Dade County in R.",
         body=f"""<div class="mock-person"><img alt="Alex Henson" class="img-responsive" src="{IMG}alex-henson-round.jpg"/>
<p><strong>GEOG 515 Applied Spatial Data Science</strong>, with Alex Henson (PhD, year 2)</p></div>
<p>GEOG 515: Applied Spatial Data Science is taught by Dr. Paul Delamater, and the course showed Alex how R goes beyond point-and-click desktop GIS with open-source, reproducible workflows. Hundreds of gigabytes of data and 40 years of climate trends run from a single automated script. &ldquo;The beauty of R&rdquo;, Alex says, &ldquo;is that you aren&rsquo;t bound by what tools the software offers but rather have the ability to create any analysis you could imagine.&rdquo;</p>
<p>His project combined land cover, tree canopy, impervious surface, and personal weather station data to model 30-meter land temperature and relative humidity for Miami-Dade County. In GEOG 591 with Dr. Amanda DelVecchia, he extended it to mold index estimates by census block group in ArcGIS.</p>
{pair(("henson-miami-dade-mold-index-map.jpg", "30 Meter Mold Index Over Miami-Dade County, June 2023"), ("henson-miami-dade-land-temperature-map.jpg", "Modeled land temperature from PWS observations, Miami-Dade County"), "Left: 30 Meter Mold Index Over Miami-Dade County, June 2023. Right: Modeling Land Temperature from PWS Observations. By Alex Henson.")}
<p>Alex&rsquo;s advice: If you&rsquo;re looking for a cool class, talk to your professors. They are just people!</p>"""),

    dict(slug="news-geography-unplugged", title="Geography Unplugged", kicker="Around the department",
         nl=NL_OCT, thumb="2026-10/davis-map-room.jpg",
         excerpt="An informal session on major and minor requirements, spring course previews, undergraduate research, and priority registration.",
         body=f"""<p><strong>Monday, Oct. 19 | 3:30 to 5:00 PM | Sitterson Hall SN011</strong></p>
<p>An informal session on major and minor requirements, spring course previews, undergraduate research, and getting on the priority registration list. Free pizza and snacks. Come meet fellow students in Geography and Geospatial Data Science!</p>
{fig("davis-map-room.jpg", "Students exploring the Davis Map Room", "Students excitedly explore the Davis Map Room!")}"""),
]
