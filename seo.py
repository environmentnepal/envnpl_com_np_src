"""Sitemap, robots.txt and which pages search engines should skip."""
import os
from datetime import datetime
from xml.sax.saxutils import escape


def headline_only(article):
    """A story page with no summary has nothing to read, so it is kept out of search results."""
    return bool(getattr(article, "source_url", "")) and not getattr(article, "snippet", "")


def write_files(pelican):
    site, out = pelican.settings["SITEURL"], pelican.output_path
    if not site:  # local preview
        return
    urls = []
    for folder, _, files in os.walk(out):
        for name in files:
            if not name.endswith(".html") or name == "404.html":
                continue
            path = os.path.join(folder, name)
            with open(path, encoding="utf-8") as f:
                if 'content="noindex' in f.read(6000):
                    continue
            rel = os.path.relpath(path, out).replace(os.sep, "/")
            urls.append("" if rel == "index.html" else rel)
    day = datetime.now().strftime("%Y-%m-%d")
    fresh = {"", "digest.html", "archives.html", "collections.html"}
    rows = "".join(f"<url><loc>{escape(f'{site}/{u}')}</loc>{f'<lastmod>{day}</lastmod>' if u in fresh else ''}</url>\n" for u in sorted(urls))
    with open(os.path.join(out, "sitemap.xml"), "w", encoding="utf-8") as f:
        f.write(f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{rows}</urlset>\n')
    with open(os.path.join(out, "robots.txt"), "w", encoding="utf-8") as f:
        f.write(f"User-agent: *\nAllow: /\n\nSitemap: {site}/sitemap.xml\n")


def register():
    from pelican import signals
    signals.finalized.connect(write_files)
