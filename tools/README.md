# Mockup builder

These scripts build the department sections of the mockup (About, People, Graduate, Research,
News; Diversity sits under About, and the course pages sit under Undergraduate and Graduate) from the live geography.unc.edu pages, styled to match the
Undergraduate pages, and rewrite the main menu on every page.

The Undergraduate pages are hand-built and are not generated. The builder only replaces their
main menu, the "Home" breadcrumb, the header link and the mock-up banner text, and adds the built
course pages (`UG_COURSES` in `build.py`) to their Courses group.

## Files

| File | Contents |
|---|---|
| `build.py` | The builder. The site tree (which live page becomes which local file, and the menu and sidebar structure) is the `SECTIONS` list at the top |
| `faculty.py` | Turns the live Faculty, Staff, Emeritus, Adjunct and Graduate Students tables into card directories (after emes.unc.edu/faculty/). Faculty gets a Faculty Type filter. `OVERRIDES` corrects details the live pages get wrong |
| `courses.py` | The five course-list pages: brings them in line with the UNC catalog (dropped, renumbered and retitled courses, plus missing ones) and lays them out as course cards grouped by level. Per-page intro text is in `INTROS` |
| `catalog_geog.json` | Snapshot of the GEOG courses in the UNC catalog (catalog.unc.edu/courses/geog/), used by `courses.py` |
| `about.py` | About the Department page body (intro, history timeline, research areas), edited from the live text. Edit it here; rebuilds keep it |
| `mvv.py` | Mission, Vision and Values page: the three statements as colored panels in UNC brand colors |
| `visiting.py` | Visiting the Department page: planning links, colored cards for each kind of visit, and the Carolina Hall history |
| `alumni.py` | Recent Alumni page: the live PhD placement table as stats, year links and a card grid per graduating class |
| `a11y.py` | Accessibility fixes run on every page as the last build step: alt text for copied photos (`ALT`), descriptive text for "here" links (`LINKS`), `aria-level` where headings skip a level, header rows for tables, unique ids, and names for icon-only links |
| `theses.py` | `python -I theses.py fetch ..` harvests recent Geography theses and dissertations from the Carolina Digital Repository (through DataCite and each record's landing page) into `theses.json` |
| `events.py` | Upcoming events for the Events page. Edit the `UPCOMING` list; past dates drop off at the next build |
| `publications.py` | The Publications pages (one per year, plus the new year from OpenAlex), in the daveparr.com/research style with a faculty filter. `fetch` builds `publications.json`; `thumbs` adds first-page images (needs PyMuPDF) |
| `publications.json` | Cached citations, DOIs, abstracts and open-access PDF links. The builder renders the Publications pages from it |
| `news_posts.py` | The News posts, written from the GIS@UNC newsletters on daveparr.com |
| `fetch_live.py` | Downloads the live pages that `build.py` reads |
| `urls.txt`, `urls2.txt`, `urls3.txt` | The live pages to download, one `key URL` pair per line. `urls.txt` holds the menu pages, `urls2.txt` their child pages, and `urls3.txt` the research theme and project pages |

## Rebuild

Run from the repo root. Pick any folder outside the repo for the downloaded pages:

```
python tools/fetch_live.py ../mockup-live
python tools/build.py . ../mockup-live ../daveparr.com/assets/img/newsletter
```

The third argument to `build.py` is the newsletter image folder in the daveparr.com repo. The
builder copies the post images from there into `assets/images/news/`.

To change only the menu, sidebars, breadcrumbs, sitemap or the header Make a Gift button,
without downloading anything:

```
python tools/build.py . --nav-only
```

To refresh the Publications data (Crossref and OpenAlex, no API key needed), then rebuild:

```
python -I tools/publications.py fetch .
python -I tools/publications.py thumbs .   # optional: first-page thumbnails; needs PyMuPDF
python tools/build.py . --nav-only
```

Rerunning is safe. Built pages are overwritten, downloaded images are reused, and the sitemap
gets the new sections only once.

## What the builder does with live pages

- Keeps the page's main content. Drops the live sidebar, scripts, styles and any `<form>`.
- Rewrites links to pages that have a local copy. Other links go to the live site.
- Downloads images into `assets/images/site/`.
- Shows the Events page as a simple list of past events, linking to the live calendar.

To add a page, add its `key URL` line to a URL list, add a node for it in `SECTIONS`, then
fetch and rebuild.
