"""Integration tests use only synthetic projects in disposable checkouts."""

import shutil
import tempfile
import unittest
from pathlib import Path

from catalog import BookError, Catalog, inputs
from cli import ROOT, build, snapshot
from edition import Edition
from validation import validate


def write(root, path, body):
    target = root / path
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(body, encoding="utf-8")
    return target


def append(root, path, body):
    with (root / path).open("a", encoding="utf-8") as file:
        file.write(body)


def fixture(root):
    """Only copy the public template inputs. Never depend on any real study."""
    for name in (
        "book.toml",
        "docs/asterisms.css",
        "templates/sdr.md",
        "templates/experiment.md",
        "templates/experiments.md",
    ):
        write(root, name, (ROOT / name).read_text())
    write(root, "README.md", "# Synthetic handbook\n\n[Studies](projects/README.md)\n")
    write(
        root,
        "SUMMARY.md",
        """# Summary

[Start](README.md)

- [Projects](projects/README.md)
- [Resources](resources/README.md)
    - [Reference A](resources/a.md)
    - [Reference B](resources/b.md)
    - [Unrelated](resources/extra.md)
- [Decisions](templates/sdr.md)
- [Experiments](templates/experiment.md)
- [Index](templates/experiments.md)
""",
    )
    write(
        root,
        "projects/README.md",
        """# Projects

| Project | Question or purpose | Status | Topics | Latest report |
| --- | --- | --- | --- | --- |
""",
    )
    write(root, "resources/README.md", "# Resources\n\n[Unrelated](extra.md)\n")
    write(root, "resources/a.md", "# First reference\n\n[Second](b.md#context)\n")
    write(root, "resources/b.md", "# Second reference\n\n## Context\n\n[First](a.md)\n")
    write(root, "resources/extra.md", "# OutsideStudySentinel\n")


def register(root, slug="example"):
    project = root / "projects" / slug
    shutil.copytree(ROOT / "templates/project", project)
    append(
        root,
        "projects/README.md",
        f"| [Study {slug}]({slug}/README.md) | Synthetic | Exploring | Tests | |\n",
    )
    write(project, "MEMORY.md", "# HandoffSentinel\n")
    overview = project / "README.md"
    overview.write_text(overview.read_text().replace("Project title", "Synthetic " + slug))
    return project


def populate(project):
    append(
        project,
        "SUMMARY.md",
        """- [Context](background/README.md)
    - [Conditions](background/conditions/README.md)
        - [Protocol](background/conditions/protocol.md)
- [Experiments](experiments/README.md)
- [Reports](reports/README.md)
    - [Preliminary](reports/preliminary.md)
""",
    )
    write(project, "background/README.md", "# Context\n")
    write(project, "background/conditions/README.md", "# Conditions\n")
    write(
        project,
        "background/conditions/protocol.md",
        """# Protocol

[Evidence][ref] and [context](../README.md).

[ref]: ../../../../resources/a.md

```markdown
[Example](../../../../resources/a.md)
```
""",
    )
    for number, status, other in (("0001", "Superseded", "0002"), ("0002", "Accepted", "0001")):
        name = f"SDR-{number}"
        link = f"[SDR-{other}](SDR-{other}-test.md)"
        write(
            project,
            "SDR/" + name + "-test.md",
            f"""# {name} — Test

| Field | Value |
| --- | --- |
| Status | {status} |
| Related | {link} |
""",
        )
        index = project / "SDR/README.md"
        register_text = index.read_text().replace(
            "<!-- Append real rows",
            f"| [{name}]({name}-test.md) | Synthetic | {status} | 2026-01-01 | {link} |\n<!-- Append real rows",
        )
        index.write_text(register_text)
    write(
        project,
        "experiments/README.md",
        (ROOT / "templates/experiments.md").read_text()
        + "| [001](001-test.md) | Baseline | Inconclusive |\n",
    )
    write(project, "experiments/001-test.md", "# 001 — Synthetic comparison\n\nFailed first run.\n")
    write(project, "reports/README.md", "# Reports\n")
    write(
        project,
        "reports/preliminary.md",
        "# Preliminary report\n\n[Comparison](../experiments/001-test.md)\n\n"
        "[Shared note](../../../resources/a.md)\n\n"
        "Inline math " + r"\\( x^2 \\)" + ".\n",
    )


class Books(unittest.TestCase):
    def setUp(self):
        work = tempfile.TemporaryDirectory()
        self.addCleanup(work.cleanup)
        self.root = Path(work.name)
        fixture(self.root)

    def test_empty_index_and_unregistered_slug(self):
        site = build(Catalog(self.root))
        self.assertTrue((site / "index.html").is_file())
        with self.assertRaisesRegex(BookError, "Unknown project"):
            build(Catalog(self.root), "../missing")

    def test_pages_configuration_is_isolated(self):
        register(self.root)
        catalog = Catalog(self.root)
        revision = "a1" * 20
        url = f"https://github.com/MachineSch01ar/AsterisMS/tree/{revision}"
        site = build(catalog, pages_revision=revision)
        self.assertIn('<base href="/AsterisMS/">', (site / "404.html").read_text())
        self.assertIn(url, (site / "projects/example/index.html").read_text())
        with self.assertRaisesRegex(BookError, "expected base"):
            validate(Edition(catalog), site)
        with self.assertRaisesRegex(BookError, "revision link"):
            validate(Edition(catalog), site, site_url="/AsterisMS/", repository_url=url + "0")
        for slug in ("example", None):
            local = build(catalog, slug)
            self.assertIn('<base href="/">', (local / "404.html").read_text())
            self.assertNotIn(url, (local / "index.html").read_text())
        with self.assertRaisesRegex(BookError, "combined book"):
            build(catalog, "example", pages_revision=revision)
        with self.assertRaisesRegex(BookError, "commit SHA"):
            build(catalog, pages_revision="main")

    def test_workflow_badge_becomes_a_link_in_the_book(self):
        workflow = "https://github.com/MachineSch01ar/AsterisMS/actions/workflows/documentation.yml"
        badge = f"{workflow}/badge.svg?branch=main&event=push"
        append(self.root, "README.md", f"\n[![Documentation]({badge})]({workflow})\n")
        site = build(Catalog(self.root))
        page = (site / "index.html").read_text()
        self.assertIn(f'href="{workflow}">Documentation</a>', page)
        self.assertNotIn("badge.svg", page)

    def test_project_lifecycle(self):
        project = register(self.root)
        home = "projects/example/index.html"
        site = build(Catalog(self.root))
        self.assertTrue((site / home).is_file())
        self.assertTrue((site / "projects/example/SDR/index.html").is_file())
        self.assertIn("Study example", (site / "toc.html").read_text())
        self.assertTrue((build(Catalog(self.root), "example") / "index.html").is_file())

        register(self.root, "second")
        populate(project)
        append(project, "README.md", "\n[Another project](../second/README.md)\n")
        index = self.root / "projects/README.md"
        index.write_text(index.read_text().replace("Exploring", "Paused"))
        catalog = Catalog(self.root)
        site = build(catalog)
        self.assertTrue((site / home).is_file())
        self.assertIn("Paused", (site / "projects/index.html").read_text())
        solo = build(catalog, "example")
        self.assertTrue((solo / "experiments/001-test.html").is_file())
        self.assertIn("Superseded", (solo / "SDR/SDR-0001-test.html").read_text())
        self.assertIn('href="SDR-0002-test.html"', (solo / "SDR/SDR-0001-test.html").read_text())
        self.assertIn("Inconclusive", (solo / "experiments/index.html").read_text())
        self.assertIn(
            "shared/resources/a.html", (solo / "background/conditions/protocol.html").read_text()
        )
        self.assertIn("projects/second/README.md", (solo / "index.html").read_text())
        self.assertFalse((solo / "projects").exists())
        self.assertFalse((solo / "shared/resources/extra.html").exists())
        for file in ("a", "b"):
            self.assertTrue((solo / f"shared/resources/{file}.html").exists())
        summary = (solo.parent / "src/SUMMARY.md").read_text()
        self.assertIn("        - [Protocol]", summary)
        self.assertEqual(summary.count("(SDR/SDR-0001-test.md)"), 1)
        self.assertEqual(summary.count("(experiments/001-test.md)"), 1)
        self.assertEqual(summary.count("(shared/resources/a.md)"), 1)
        self.assertIn("Shared references", summary)
        for file in solo.rglob("*"):
            if file.suffix in {".html", ".js"}:
                self.assertFalse("outsidestudysentinel" in file.read_text().lower(), file.name)

    def test_repeatable_build_and_preview_inputs(self):
        register(self.root)
        before = snapshot(self.root)
        site = build(Catalog(self.root))
        initial = (site.parent / "src/SUMMARY.md").read_bytes()
        build(Catalog(self.root))
        self.assertEqual(initial, (site.parent / "src/SUMMARY.md").read_bytes())
        self.assertEqual(before, snapshot(self.root))
        append(self.root, "projects/example/README.md", "\nA change.\n")
        self.assertNotEqual(before, snapshot(self.root))

    def test_broken_link_keeps_last_successful_output(self):
        site = build(Catalog(self.root))
        markup = (site / "index.html").read_bytes()
        append(self.root, "README.md", "\n[Missing](resources/a.md#missing)\n")
        with self.assertRaisesRegex(BookError, "missing heading"):
            build(Catalog(self.root))
        self.assertEqual((site / "index.html").read_bytes(), markup)

    def test_reject_invalid_navigation(self):
        cases = [
            ("- [Duplicate](resources/a.md)", "Duplicate chapter"),
            ("- [Absent](missing.md)", "Missing file"),
            ("- [Escape](../README.md)", "invalid navigation"),
            ("- [Memory](AGENTS.md)", "Excluded chapter"),
            ("- [Notes](notes/test.md)", "Excluded chapter"),
        ]
        for line, message in cases:
            with self.subTest(line=line):
                fixture(self.root)
                append(self.root, "SUMMARY.md", line + "\n")
                with self.assertRaisesRegex(BookError, message):
                    Catalog(self.root)
        fixture(self.root)
        write(self.root, "resources/index.md", "# Collision\n")
        append(self.root, "SUMMARY.md", "- [Collision](resources/index.md)\n")
        with self.assertRaisesRegex(BookError, "Conflicting"):
            Edition(Catalog(self.root))

    def test_records_and_structure(self):
        project = register(self.root)
        populate(project)
        index = project / "SDR/README.md"
        original = index.read_text()
        index.write_text(original.replace("| Superseded |", "| Proposed |"))
        with self.assertRaisesRegex(BookError, "decision status"):
            Catalog(self.root)
        index.write_text(original)
        append(project, "SUMMARY.md", "- [Misplaced](reports/preliminary.md)\n")
        with self.assertRaisesRegex(BookError, "nest"):
            Catalog(self.root)

    def test_missing_and_duplicate_registration(self):
        project = register(self.root)
        orphan = write(project, "orphan.md", "# Orphan\n")
        with self.assertRaisesRegex(BookError, "Unregistered documentation"):
            Catalog(self.root)
        orphan.unlink()
        append(
            self.root,
            "projects/README.md",
            "| [Again](example/README.md) | Synthetic | Paused | | |\n",
        )
        with self.assertRaisesRegex(BookError, "duplicate project"):
            Catalog(self.root)

    def test_publication_boundaries(self):
        project = register(self.root)
        for path in [
            "notes/work.md",
            "_local/raw.csv",
            "data/study.nii",
            "runs/result.json",
            "notebooks/work.ipynb",
            "src/code.py",
            ".env",
            "checkpoints/m.bin",
        ]:
            write(project, path, "ExcludedSentinel")
        write(self.root, "AGENTS.md", "# OperationalSentinel\n")
        self.assertNotIn(Path("projects/example/notes/work.md"), inputs(self.root))
        catalog = Catalog(self.root)
        site = build(catalog)
        for file in site.rglob("*"):
            if file.is_file():
                for marker in (b"HandoffSentinel", b"OperationalSentinel", b"ExcludedSentinel"):
                    self.assertFalse(marker.lower() in file.read_bytes().lower(), file.name)
        write(site, "unexpected.csv", "test")
        with self.assertRaisesRegex(BookError, "Unexpected output"):
            validate(Edition(catalog), site)

    def test_no_includes_symlinks_or_private_links(self):
        for body in [
            "{{#include ../unknown}}",
            "[Data](data/private.md)",
            "[Escape](../../escape.md)",
            "![Remote](https://example.org/figure.png)",
        ]:
            with self.subTest(body=body):
                write(self.root, "README.md", "# Example\n\n" + body)
                with self.assertRaises(BookError):
                    build(Catalog(self.root))
        link = self.root / "resources/linked.md"
        link.symlink_to(self.root / "README.md")
        append(self.root, "SUMMARY.md", "- [Link](resources/linked.md)\n")
        with self.assertRaisesRegex(BookError, "Symlink"):
            Catalog(self.root)

    def test_only_approved_referenced_figures(self):
        import base64

        png = base64.b64decode(
            "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR"
            "42mP8/x8AAwMCAO+jRZkAAAAASUVORK5CYII="
        )
        project = register(self.root)
        append(project, "README.md", "\n![Synthetic example](assets/example.png)\n")
        write(project, "assets/approved.txt", "unused.png\n")
        (project / "assets/example.png").write_bytes(png)
        with self.assertRaisesRegex(BookError, "missing from"):
            build(Catalog(self.root))
        append(project, "assets/approved.txt", "example.png\n")
        (project / "assets/unused.png").write_bytes(png)
        for slug, base in ((None, Path("projects/example")), ("example", Path())):
            site = build(Catalog(self.root), slug)
            self.assertEqual((site / base / "assets/example.png").read_bytes(), png)
            self.assertFalse((site / base / "assets/unused.png").exists())

    def test_redirect_is_local_to_combined_book(self):
        register(self.root)
        append(
            self.root,
            "book.toml",
            '\n[output.html.redirect]\n"/old-note.html" = "resources/b.html#context"\n',
        )
        catalog = Catalog(self.root)
        redirect = build(catalog) / "old-note.html"
        self.assertIn("resources/b.html#context", redirect.read_text())
        self.assertFalse((build(catalog, "example") / "old-note.html").exists())

    def test_extra_files_and_forged_figures(self):
        site = build(Catalog(self.root))
        write(site, "unrelated.js", "excluded")
        with self.assertRaisesRegex(BookError, "Unexpected output file"):
            validate(Edition(Catalog(self.root)), site)
        append(self.root, "README.md", "\n![Test](assets/figure.png)\n")
        write(self.root, "assets/approved.txt", "figure.png\n")
        with self.assertRaisesRegex(BookError, "Missing file"):
            build(Catalog(self.root))
        write(self.root, "assets/figure.png", "plain text, synthetic")
        with self.assertRaisesRegex(BookError, "Unexpected image format"):
            build(Catalog(self.root))

    def test_required_project_files(self):
        project = register(self.root)
        for name in ("SUMMARY.md", "MEMORY.md", "SDR/README.md", "README.md"):
            with self.subTest(name=name):
                original = (project / name).read_bytes()
                (project / name).unlink()
                with self.assertRaisesRegex(BookError, "Missing file"):
                    Catalog(self.root)
                (project / name).write_bytes(original)

    def test_preserve_code_examples_and_local_paths(self):
        project = register(self.root)
        populate(project)
        append(
            project,
            "reports/preliminary.md",
            "\nLink to [code](../src/example.py). Keep `[code](../src/example.py)` intact.\n",
        )
        write(project, "src/example.py", "raise RuntimeError('SyntheticCodeMarker')")
        solo = build(Catalog(self.root), "example")
        source = solo.parent / "src"
        protocol = (source / "background/conditions/protocol.md").read_text()
        self.assertIn("[Example](../../../../resources/a.md)", protocol)
        self.assertIn("[ref]: ../../shared/resources/a.md", protocol)
        report = (source / "reports/preliminary.md").read_text()
        self.assertIn("projects/example/src/example.py", report)
        self.assertIn("`[code](../src/example.py)`", report)
        self.assertFalse((solo / "src/example.py").exists())
        self.assertNotIn("SyntheticCodeMarker", (solo / "print.html").read_text())

    def test_isolated_export_with_an_unfinished_neighbor(self):
        project = register(self.root)
        neighbor = register(self.root, "neighbor")
        append(project, "README.md", "\n[Neighbor](../neighbor/README.md)\n")
        write(neighbor, "unfinished.md", "# Work in progress\n")
        with self.assertRaisesRegex(BookError, "Unregistered documentation"):
            Catalog(self.root)
        site = build(Catalog(self.root, "example"), "example")
        self.assertIn("projects/neighbor/README.md", (site / "index.html").read_text())
        self.assertFalse((site / "neighbor").exists())
