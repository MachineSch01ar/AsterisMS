"""Audit the actual generated site, including the print page and search index."""

import json
import re
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit

from catalog import require
from edition import local_path


class Page(HTMLParser):
    def __init__(self, content):
        super().__init__()
        self.ids = set()
        self.urls = []
        self.bases = []
        self.feed(content)
        self.close()

    def handle_starttag(self, tag, attrs):
        values = dict(attrs)
        if "id" in values:
            self.ids.add(values["id"])
        if tag == "base":
            self.bases.append(values.get("href"))
        else:
            for key in ("href", "src"):
                if values.get(key):
                    self.urls.append(values[key])


# These files come from the pinned mdBook renderer, never from project folders.
THEME = re.compile(
    r"(?:css/[\w.-]+\.css|fonts/[\w.-]+\.(?:woff2?|txt|css)|"
    r"favicon[\w.-]*\.(?:png|svg)|"
    r"(?:book|toc|clipboard|elasticlunr|highlight|mark|searcher|searchindex)[\w.-]*\.js|"
    r"(?:asterisms|ayu-highlight|highlight|tomorrow-night)[\w.-]*\.css|\.nojekyll)"
)


def validate(edition, directory, *, site_url="/", repository_url=None):
    expected = (
        edition.outputs
        | edition.redirects
        | {Path("print.html"), Path("toc.html"), Path("404.html")}
    )
    pages = {}
    search = []
    for file in directory.rglob("*"):
        path = file.relative_to(directory)
        require(not file.is_symlink(), f"Unexpected output symlink: {path}")
        if file.is_dir():
            continue
        if path in expected:
            pages[path] = Page(file.read_text(encoding="utf-8"))
        elif path in edition.assets:
            require(
                file.read_bytes() == edition.assets[path].read_bytes(),
                f"Figure changed during rendering: {path}",
            )
        else:
            require(THEME.fullmatch(str(path)), f"Unexpected output file: {path}")
            if file.name.startswith("searchindex") and file.suffix == ".js":
                search.append(file)
    require(expected == pages.keys(), f"Missing pages: {expected - pages.keys()}")
    require(pages[Path("404.html")].bases == [site_url], f"404.html: expected base {site_url}")
    if repository_url:
        require(repository_url in pages[Path("index.html")].urls, "Missing published revision link")
    require(len(search) == 1, "Expected one mdBook search index")
    data = search[0].read_text(encoding="utf-8")
    match = re.search(r'"doc_urls"\s*:\s*(\[.*?\])', data, re.DOTALL)
    require(match, "Missing document list in search index")
    for href in json.loads(match[1]):
        target = Path(unquote(urlsplit(href).path))
        require(target in edition.outputs, f"Unexpected search result: {href}")
    for source, page in pages.items():
        for href in page.urls:
            path = local_path(source, href)
            if path is None:
                continue
            require((directory / path).is_file(), f"{source}: broken link to {href}")
            fragment = unquote(urlsplit(href).fragment)
            if fragment and path in pages:
                require(fragment in pages[path].ids, f"{source}: missing heading {href}")
