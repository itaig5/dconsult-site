#!/usr/bin/env python3
"""Every link inside the site must lead somewhere. Run by build.py and by CI.

Reads the pages on disk and checks each href, src and action that points inside
the site: the file exists, with the same upper and lower case (GitHub Pages is
case sensitive, a Mac is not), and a "#part" exists in the page it points to.
Links to other sites are not checked: many answer a robot with an error.
"""
import os
import re
import sys
from html.parser import HTMLParser
from urllib.parse import unquote, urljoin, urlsplit

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
SITE = "https://dconsult.me"


class Page(HTMLParser):
    def __init__(self, text):
        super().__init__()
        self.ids, self.links = set(), []
        self.feed(text)

    def handle_starttag(self, tag, attrs):
        for k, v in attrs:
            if k in ("id", "name") and v:
                self.ids.add(v)
            if k in ("href", "src", "action") and v:
                self.links.append(v)


def check(root=ROOT):
    """(number of links checked, list of problems)"""
    files, pages = set(), {}
    for base, dirs, names in os.walk(root):
        dirs[:] = [d for d in dirs if not d.startswith(".") and d != "node_modules"]
        for name in names:
            rel = os.path.relpath(os.path.join(base, name), root).replace(os.sep, "/")
            files.add(rel)
            if rel.endswith(".html"):
                with open(os.path.join(base, name), encoding="utf-8") as f:
                    pages[rel] = Page(f.read())
    # the lists that search engines and readers use
    for rel in ("sitemap.xml", "llms.txt", "blog/feed.xml"):
        if rel in files:
            with open(os.path.join(root, rel), encoding="utf-8") as f:
                pages[rel] = Page("")
                pages[rel].links = re.findall(rf"{re.escape(SITE)}[^\s<>\"')\]]*", f.read())
    n, bad = 0, []
    for rel, page in sorted(pages.items()):
        for link in page.links:
            u = urlsplit(urljoin(f"{SITE}/{rel}", link.strip()))
            if f"{u.scheme}://{u.netloc}" != SITE:
                continue
            n += 1
            path = unquote(u.path).lstrip("/")
            if path == "" or path.endswith("/"):
                path += "index.html"
            if path not in files and f"{path}.html" in files:
                path += ".html"                      # GitHub Pages serves /x for x.html
            if path not in files:
                bad.append(f"{rel}: {link} (no such file)")
            elif u.fragment and path in pages and unquote(u.fragment) not in pages[path].ids:
                bad.append(f"{rel}: {link} (no such part in {path})")
    return n, bad


def main():
    n, bad = check()
    if not n:
        sys.exit("FAIL: the link check found no links at all.")
    if bad:
        sys.exit(f"FAIL: {len(bad)} broken link(s) inside the site:\n  " + "\n  ".join(bad))
    print(f"  ✓ {n} links inside the site, none broken")


if __name__ == "__main__":
    main()
