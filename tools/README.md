# Mockup builder

These scripts build the department sections of the mockup (Home, People, Graduates, Research,
Courses, Diversity, News) from the live geography.unc.edu pages, styled to match the
Undergraduate pages, and rewrite the main menu on every page.

The Undergraduate pages are hand-built and are not generated. The builder only replaces their
main menu, the "Home" breadcrumb, the header link and the mock-up banner text.

## Files

| File | Contents |
|---|---|
| `build.py` | The builder. The site tree (which live page becomes which local file, and the menu and sidebar structure) is the `SECTIONS` list at the top |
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

Rerunning is safe. Built pages are overwritten, downloaded images are reused, and the sitemap
gets the new sections only once.

## What the builder does with live pages

- Keeps the page's main content. Drops the live sidebar, scripts, styles and any `<form>`.
- Rewrites links to pages that have a local copy. Other links go to the live site.
- Downloads images into `assets/images/site/`.
- Shows the Events page as a simple list of past events, linking to the live calendar.

To add a page, add its `key URL` line to a URL list, add a node for it in `SECTIONS`, then
fetch and rebuild.
