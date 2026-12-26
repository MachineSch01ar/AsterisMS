"""Resolve a book's chapters and turn repository links into edition-local links."""

import os
import re
import shutil
import tomllib
from collections import deque
from dataclasses import dataclass
from pathlib import Path
from urllib.parse import unquote, urlsplit

from catalog import MD, SHARED, Chapter, excluded, regular, require, text


def local_path(source, href):
    url = urlsplit(href)
    if url.scheme in {"http", "https", "mailto"}:
        return None
    raw = unquote(url.path)
    require(
        not url.scheme
        and not url.netloc
        and not url.query
        and not raw.startswith("/")
        and "\\" not in raw
        and "\x00" not in raw,
        f"{source}: use a relative repository link instead of {href}",
    )
    if not raw:
        return source
    target = Path(os.path.normpath(source.parent / raw))
    require(".." not in target.parts, f"{source}: link escapes repository: {href}")
    return target / "README.md" if raw.endswith("/") else target


def source_only(path):
    if path == Path("AGENTS.md"):
        return True
    if path.parts[:2] == (".agents", "skills"):
        return path.name == "SKILL.md"
    if len(path.parts) >= 3 and path.parts[0] == "projects":
        return (
            path.parts[2:] == ("MEMORY.md",)
            or path.parts[2] in {"src", "tests", "notebooks"}
            and not any(
                p.startswith(".") or p in {"data", "runs", "_local", "checkpoints"}
                for p in path.parts[3:]
            )
        )
    return False


@dataclass(frozen=True)
class Link:
    href: str
    target: Path
    image: bool


def links(source, content):
    """Use Markdown tokens, so code examples and prose never register files."""
    require(
        not re.search(r"\{\{\s*#(?:include|rustdoc_include|playground)\b", content),
        f"{source}: file inclusion directives are disabled",
    )
    for block in MD.parse(content):
        for token in [block, *(block.children or [])]:
            if token.type in {"html_inline", "html_block"}:
                require(
                    not re.sub(r"<!--.*?-->", "", token.content, flags=re.DOTALL).strip(),
                    f"{source}: use Markdown instead of embedded HTML",
                )
            if token.type in {"link_open", "image"}:
                image = token.type == "image"
                href = token.attrGet("src" if image else "href")
                path = local_path(source, href)
                if image:
                    require(
                        path is not None and token.content.strip(),
                        f"{source}: figures require local paths and alternative text",
                    )
                if path is not None:
                    yield Link(href, path, image)


def approved_asset(root, path):
    require(
        path.parent.name == "assets"
        and path.suffix.lower() in {".png", ".jpg", ".jpeg", ".webp"}
        and not any(excluded(part) for part in path.parts)
        and re.fullmatch(r"[a-zA-Z0-9._-]+", path.name),
        f"Unsupported figure path: {path}",
    )
    manifest = path.parent / "approved.txt"
    require(
        path.name in text(root, manifest).splitlines(), f"Figure {path} is missing from {manifest}"
    )
    file = regular(root, path)
    with file.open("rb") as stream:
        header = stream.read(12)
    suffix = path.suffix.lower()
    valid = (
        suffix == ".png"
        and header.startswith(b"\x89PNG\r\n\x1a\n")
        or suffix in {".jpg", ".jpeg"}
        and header.startswith(b"\xff\xd8\xff")
        or suffix == ".webp"
        and header.startswith(b"RIFF")
        and header[8:12] == b"WEBP"
    )
    require(valid, f"Unexpected image format: {path}")
    return file


def rewrite(content, changes):
    """Edit only parsed link destinations, retaining mdBook's Markdown extensions."""
    if not changes:
        return content
    lines = content.splitlines(keepends=True)
    # Reference definitions may appear apart from their use. Preserve code blocks.
    protected = set()
    for block in MD.parse(content):
        if block.type in {"fence", "code_block"}:
            protected.update(range(*block.map))

    def replace(match):
        if match["code"]:
            return match[0]
        dest = match["dest"]
        replacement = changes.get(MD.normalizeLink(dest))
        return match["prefix"] + replacement if replacement else match[0]

    pattern = re.compile(
        r"(?P<code>(?P<ticks>`+).*?(?P=ticks))|"
        r"(?P<prefix>\](?:\(\s*|:\s*)<?)(?P<dest>[^\s)>]+)"
    )
    for i, line in enumerate(lines):
        if i not in protected:
            lines[i] = pattern.sub(replace, line)
    return "".join(lines)


def output_path(path):
    return path.with_name("index.html") if path.name == "README.md" else path.with_suffix(".html")


def summary(chapters, paths):
    lines = ["# Summary", ""]
    for i, chapter in enumerate(chapters):
        if chapter.path is None:
            lines.extend(["", "# " + chapter.title, ""])
            continue
        label = re.sub(r"([\\\[\]*_`])", r"\\\1", chapter.title)
        link = f"[{label}]({paths[chapter.path]})"
        if i == 0:
            lines.extend([link, ""])
        else:
            lines.append("    " * chapter.depth + "- " + link)
    return "\n".join(lines) + "\n"


class Edition:
    def __init__(self, catalog, slug=None):
        self.catalog = catalog
        self.slug = slug
        self.chapters = catalog.chapters
        self.paths = {p: p for p in catalog.pages}
        if slug is not None:
            require(slug in catalog.projects, f"Unknown project: {slug}")
            project = catalog.projects[slug]
            base = project[0].path.parent
            self.paths = {c.path: c.path.relative_to(base) for c in project}
            refs = self.references()
            # The overview is an unnumbered prefix in a standalone book. Its
            # children start a new list at the top level, one level shallower.
            self.chapters = [project[0]] + [
                Chapter(c.title, c.path, c.depth - 1) for c in project[1:]
            ]
            if refs:
                self.chapters.append(Chapter("Shared references", None))
                for c in catalog.chapters:
                    if c.path in refs:
                        self.paths[c.path] = Path("shared") / c.path
                        self.chapters.append(Chapter(c.title, c.path))
        self.outputs = {output_path(p) for p in self.paths.values()}
        names = {str(p).casefold() for p in self.outputs}
        require(
            len(names) == len(self.paths)
            and not names.intersection({"print.html", "404.html", "toc.html"}),
            "Conflicting HTML output paths",
        )
        self.assets = {}
        self.redirects = set()
        self.config = text(catalog.root, Path("book.toml"))
        settings = tomllib.loads(self.config)
        require(
            settings["book"]["src"] == "src"
            and settings["build"].get("build-dir", "book") == "book"
            and settings["build"].get("create-missing") is False
            and settings["build"].get("use-default-preprocessors") is False
            and set(settings.get("preprocessor", {})) == {"index"},
            "Use isolated src/ and book/ with only the index preprocessor in book.toml",
        )
        redirects = settings["output"]["html"].get("redirect", {})
        if slug and redirects:
            # Global redirects refer to the combined site's URLs.
            self.config = re.sub(r"(?ms)^\[output\.html\.redirect\].*?(?=^\[|\Z)", "", self.config)
            require(
                "redirect" not in tomllib.loads(self.config)["output"]["html"],
                "Use the [output.html.redirect] table for redirects",
            )
        elif redirects:
            for old, new in redirects.items():
                previous = Path(old.removeprefix("/"))
                require(
                    previous.suffix == ".html"
                    and ".." not in previous.parts
                    and not previous.is_absolute()
                    and str(previous).casefold() not in names
                    and previous.name not in {"print.html", "404.html", "toc.html"},
                    f"Invalid or conflicting redirect: {old}",
                )
                require(
                    local_path(previous, new) in self.outputs,
                    f"Redirect {old} must point to an existing relative chapter URL",
                )
                self.redirects.add(previous)

    def references(self):
        found = set()
        queue = deque(self.paths)
        while queue:
            path = queue.popleft()
            for link in links(path, self.catalog.pages[path]):
                target = link.target
                if (
                    target not in found
                    and target in self.catalog.pages
                    and target.parts[0] in SHARED
                ):
                    found.add(target)
                    if target.name != "README.md":
                        queue.append(target)
        return found

    def page(self, source, destination):
        content = self.catalog.pages[source]
        changes = {}
        repository = {}
        for link in links(source, content):
            path = link.target
            fragment = urlsplit(link.href).fragment
            if link.image or path.parent.name == "assets":
                file = approved_asset(self.catalog.root, path)
                require(not fragment, f"{source}: unexpected fragment on figure {path}")
                target = path
                if self.slug:
                    base = Path("projects") / self.slug
                    if path.is_relative_to(base):
                        target = path.relative_to(base)
                    else:
                        require(
                            path.parts[0] in SHARED, f"{source}: unrelated project figure {path}"
                        )
                        target = Path("shared") / path
                require(
                    self.assets.setdefault(target, file) == file,
                    f"Conflicting figure destinations: {target}",
                )
            elif path in self.paths:
                target = self.paths[path]
            else:
                require(
                    path in self.catalog.pages
                    or self.catalog.outside_edition(path)
                    or source_only(path),
                    f"{source}: missing, unregistered or forbidden link: {link.href}",
                )
                regular(self.catalog.root, path)
                citation = str(path) + ("#" + fragment if fragment else "")
                prefix = str(destination.with_suffix("")).replace("/", "-")
                repository.setdefault(citation, f"repo-{prefix}-{len(repository) + 1}")
                changes[link.href] = "#" + repository[citation]
                continue
            if link.href.startswith("#"):
                continue
            if target.name == "README.md":
                target = target.with_name("index.md")
            rel = os.path.relpath(target, destination.parent)
            new = rel + ("#" + fragment if fragment else "")
            if link.href != new:
                changes[link.href] = new
        content = rewrite(content, changes)
        if repository:
            content += (
                "\n\n## Repository references\n\nPaths are relative to the AsterisMS checkout.\n"
            )
            for path, anchor in repository.items():
                content += f'\n- <span id="{anchor}"></span>`{path}`'
        return content.rstrip() + "\n"

    def stage(self, directory):
        root = self.catalog.root
        src = directory / "src"
        src.mkdir()
        (directory / "book.toml").write_text(self.config, encoding="utf-8")
        shutil.copyfile(regular(root, Path("docs/asterisms.css")), directory / "asterisms.css")
        for source, dest in self.paths.items():
            output = src / dest
            output.parent.mkdir(parents=True, exist_ok=True)
            output.write_text(self.page(source, dest), encoding="utf-8")
        for path, file in self.assets.items():
            (src / path.parent).mkdir(parents=True, exist_ok=True)
            shutil.copyfile(file, src / path)
        (src / "SUMMARY.md").write_text(summary(self.chapters, self.paths), encoding="utf-8")
