"""Read the editorial outline and expand its registers in source order."""

import os
import re
from dataclasses import dataclass
from pathlib import Path

from markdown_it import MarkdownIt

MD = MarkdownIt("commonmark").enable(["table", "strikethrough"])
REPOSITORY = "https://github.com/MachineSch01ar/AsterisMS"
INDEX = Path("projects/README.md")
SKILLS = Path("docs/skills.md")
SHARED = {"resources", "docs", "templates"}
SLUG = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")
EXCLUDED = {
    "data",
    "_local",
    "runs",
    "checkpoints",
    "notes",
    "notebooks",
    "src",
    "tests",
    "__pycache__",
    "node_modules",
    "tools",
}
SDR_STATUSES = {"Proposed", "Accepted", "Rejected", "Withdrawn", "Superseded"}


class BookError(ValueError):
    """A contributor can fix the indicated input."""


def require(condition, message):
    if not condition:
        raise BookError(message)


def regular(root, path):
    """Check each component before opening a file, even inside the checkout."""
    require(
        path.parts and not path.is_absolute() and ".." not in path.parts,
        f"Path escapes the repository: {path}",
    )
    file = root
    for part in path.parts:
        file = file / part
        require(not file.is_symlink(), f"Symlink is not a book input: {path}")
    require(file.is_file(), f"Missing file: {path}")
    return file


def text(root, path):
    return regular(root, path).read_text(encoding="utf-8")


def excluded(part):
    return part.startswith(".") or part.casefold() in EXCLUDED


def chapter_path(path):
    if path.suffix != ".md" or path.name.casefold() in {"summary.md", "agents.md"}:
        return False
    if path.name.casefold() == "memory.md" and path != Path("templates/project/MEMORY.md"):
        return False
    return not any(excluded(part) for part in path.parts)


def inputs(root, only=None):
    """Walk only documentation areas. Never traverse research environments."""
    for folder, dirs, names in os.walk(root):
        base = Path(folder).relative_to(root)
        dirs[:] = sorted(
            d
            for d in dirs
            if not excluded(d)
            and (only is None or base != Path("projects") or d == only)
            and (base.parts or d in SHARED | {"projects", "ideas", "publications", "assets"})
        )
        for name in sorted(names):
            if name.endswith(".md") or name == "book.toml" or "assets" in base.parts:
                yield base / name


def rows(content, header, source):
    """Read one named pipe table. Links in other cells cannot register chapters."""
    active = found = False
    cells = None
    for token in MD.parse(content):
        if token.type == "tr_open":
            cells = []
        elif token.type == "inline" and cells is not None:
            cells.append(token)
        elif token.type == "tr_close":
            if cells and cells[0].content == header:
                require(not found, f"{source}: duplicate {header} table")
                active = found = True
            elif active:
                yield cells
            cells = None
        elif token.type == "table_close":
            active = False
    require(found, f"{source}: missing table headed {header}")


def entry(cell, source):
    tokens = cell.children or []
    require(
        len(tokens) == 3 and [t.type for t in tokens] == ["link_open", "text", "link_close"],
        f"{source}:{(cell.map or [0])[0] + 1}: expected a single [title](path.md)",
    )
    href = tokens[0].attrGet("href")
    require(
        re.fullmatch(r"[a-zA-Z0-9_./-]+\.md", href)
        and not href.startswith("/")
        and ".." not in Path(href).parts,
        f"{source}: invalid navigation path {href}",
    )
    return tokens[1].content, Path(href)


@dataclass(frozen=True)
class Chapter:
    title: str
    path: Path | None  # None denotes a part heading
    depth: int = 0


def outline(root, base):
    """Local outlines contain only the children of the project's README."""
    source = base / "SUMMARY.md"
    parents = [base]
    tokens = MD.parse(text(root, source))
    for i, t in enumerate(tokens):
        if t.type != "inline":
            require(
                t.type.removesuffix("_open").removesuffix("_close")
                in {"heading", "bullet_list", "list_item", "paragraph"},
                f"{source}: unsupported outline element {t.type}",
            )
            continue
        if tokens[i - 1].type == "heading_open":
            if t.content != "Summary":
                require(not base.parts, f"{source}: use folder landing pages for sections")
                yield Chapter(t.content, None)
            continue
        title, rel = entry(t, source)
        path = base / rel
        depth = max(0, (t.level - 3) // 2)
        if base.parts:
            require(
                t.level >= 3 and depth < len(parents) and parents[depth] is not None,
                f"{source}: {rel} needs a parent README.md",
            )
            folder = path.parent.parent if path.name == "README.md" else path.parent
            require(
                folder == parents[depth] and path != base / "README.md",
                f"{source}: nest {rel} under its directory's README.md",
            )
            parents[depth + 1 :] = [path.parent if path.name == "README.md" else None]
        yield Chapter(title, path, depth)


def skill_directory(root):
    """Export just the two public fields of the skill catalog."""
    source = Path("AGENTS.md")
    lines = ["| Skill | When to use it |", "| --- | --- |"]
    seen = set()
    for cells in rows(text(root, source), "Skill", source):
        require(len(cells) == 2, f"{source}: expected two columns in the skill table")
        name, path = entry(cells[0], source)
        require(
            path == Path(".agents/skills") / name / "SKILL.md" and name not in seen,
            f"{source}: inconsistent skill {name}",
        )
        regular(root, path)
        seen.add(name)
        lines.append(f"| `{name}` | {cells[1].content} |")
    available = {p.parent.name for p in (root / ".agents/skills").glob("*/SKILL.md")}
    require(seen == available, f"Skill catalog mismatch: {seen ^ available}")
    return "\n".join(lines)


def records(root, chapter, decisions):
    source = chapter.path
    header = "Record" if decisions else "Experiment"
    numbers = set()
    for cells in rows(text(root, source), header, source):
        label, name = entry(cells[0], source)
        pattern = r"SDR-(\d{4,})-.+\.md" if decisions else r"(\d+)-.+\.md"
        match = re.fullmatch(pattern, name.name)
        require(match and len(name.parts) == 1, f"{source}: invalid record {name}")
        number = int(match[1])
        require(number not in numbers, f"{source}: duplicate record number {number}")
        numbers.add(number)
        path = source.parent / name
        content = text(root, path)
        tokens = MD.parse(content)
        title = next(
            (
                t.content
                for i, t in enumerate(tokens)
                if t.type == "inline" and tokens[i - 1].tag == "h1"
            ),
            None,
        )
        require(title, f"{path}: missing record title")
        require(len(cells) >= 3 and cells[2].content, f"{source}: missing status for {name}")
        if decisions:
            status = cells[2].content
            fields = {
                r[0].content: r[1].content for r in rows(content, "Field", path) if len(r) == 2
            }
            require(
                status in SDR_STATUSES and fields.get("Status") == status,
                f"{path}: decision status differs from {source} or is invalid",
            )
            require(
                re.match(rf"SDR-{match[1]}\b", label) and re.match(rf"SDR-{match[1]}\b", title),
                f"{source}: mismatched SDR identifier for {name}",
            )
        yield Chapter(title, path, chapter.depth + 1)


def project_outline(root, slug, label):
    base = Path("projects") / slug
    regular(root, base / "MEMORY.md")
    yield Chapter(label, base / "README.md")
    for chapter in outline(root, base):
        child = Chapter(chapter.title, chapter.path, chapter.depth + 1)
        rel = child.path.relative_to(base)
        require(
            len(rel.parts) == 1
            or rel.parts[0] not in {"SDR", "experiments"}
            or rel.name == "README.md"
            and len(rel.parts) == 2,
            f"{child.path}: register records in the directory README only",
        )
        yield child
        if rel in (Path("SDR/README.md"), Path("experiments/README.md")):
            yield from records(root, child, rel.parts[0] == "SDR")


class Catalog:
    def __init__(self, root, only=None):
        self.root = root
        self.chapters = []
        self.projects = {}
        self.other_projects = set()
        self.pages = {}
        for chapter in outline(root, Path()):
            require(
                not chapter.path
                or not chapter.path.is_relative_to("projects")
                or chapter.path == INDEX,
                "Register projects only in the project index",
            )
            self.add(chapter)
            if chapter.path == INDEX:
                for cells in rows(self.pages[INDEX], "Project", INDEX):
                    label, path = entry(cells[0], INDEX)
                    slug = path.parts[0]
                    require(
                        SLUG.fullmatch(slug) and path == Path(slug) / "README.md",
                        f"{INDEX}: invalid project path {path}",
                    )
                    require(
                        slug not in self.projects and slug not in self.other_projects,
                        f"{INDEX}: duplicate project {slug}",
                    )
                    if only is not None and slug != only:
                        self.other_projects.add(slug)
                        continue
                    require(
                        len(cells) >= 3
                        and cells[2].content in {"Exploring", "Active", "Paused", "Complete"},
                        f"{INDEX}: invalid status for {slug}",
                    )
                    project = list(project_outline(root, slug, label))
                    self.projects[slug] = project
                    for part in project:
                        self.add(Chapter(part.title, part.path, part.depth + chapter.depth + 1))
                    require(
                        Path("projects", slug, "SDR/README.md") in self.pages,
                        f"{slug}: missing scientific decision register",
                    )
        require(
            self.chapters and self.chapters[0].path == Path("README.md") and INDEX in self.pages,
            "SUMMARY.md must start with README.md and contain the project index",
        )
        missing = [str(p) for p in inputs(root, only) if chapter_path(p) and p not in self.pages]
        require(not missing, "Unregistered documentation: " + ", ".join(sorted(missing)))

    def outside_edition(self, path):
        return (
            len(path.parts) >= 3
            and path.parts[0] == "projects"
            and path.parts[1] in self.other_projects
            and chapter_path(path)
        )

    def add(self, chapter):
        self.chapters.append(chapter)
        path = chapter.path
        if path is None:
            return
        require(chapter_path(path), f"Excluded chapter: {path}")
        require(path not in self.pages, f"Duplicate chapter: {path}")
        content = text(self.root, path)
        if path == Path("README.md"):
            # Keep the workflow link, without embedding a live GitHub badge in the book.
            badge = f"{REPOSITORY}/actions/workflows/documentation.yml/badge.svg?branch=main&event=push"
            content = content.replace(f"![Documentation]({badge})", "Documentation")
        if path.parts[0] == "templates":
            title, _, rest = content.partition("\n")
            content = (
                title + "\n\n> **Template** · Copy and adapt this file for a project.\n" + rest
            )
        if path == SKILLS:
            marker = "<!-- skill-directory -->"
            require(content.count(marker) == 1, f"{path}: expected one {marker}")
            content = content.replace(marker, skill_directory(self.root))
        self.pages[path] = content
