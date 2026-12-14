"""Download the live geography.unc.edu pages that build.py turns into mockup pages.

Usage: python fetch_live.py <out_dir>

Reads urls.txt, urls2.txt and urls3.txt (one "key URL" pair per line) from this folder,
saves each page as <out_dir>/<key>.html, and copies the URL lists into <out_dir>,
which build.py expects to find there.
"""
import os
import shutil
import sys
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)
UA = {"User-Agent": "Mozilla/5.0 (mockup builder)"}

for name in ("urls.txt", "urls2.txt", "urls3.txt"):
    shutil.copy2(os.path.join(HERE, name), os.path.join(OUT, name))
    for line in open(os.path.join(HERE, name), encoding="utf-8"):
        if not line.strip():
            continue
        key, url = line.split()
        with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60) as r:
            data = r.read()
        open(os.path.join(OUT, key + ".html"), "wb").write(data)
        print(f"{key:24} {len(data):>8} bytes  {url}")
