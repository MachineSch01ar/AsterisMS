"""One build path for local previews, project exports, tests and CI."""

import argparse
import functools
import io
import os
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import time
import unittest
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from catalog import REPOSITORY, Catalog, inputs, require
from edition import Edition
from validation import validate

ROOT = Path(__file__).resolve().parents[3]
VERSION = "0.5.4"


@functools.cache
def mdbook():
    local = ROOT / ".build/bin/mdbook"
    binary = local if local.is_file() else shutil.which("mdbook")
    message = f"Install mdBook {VERSION} as described in docs/contributing/documentation.md"
    require(binary, message)
    version = subprocess.check_output([binary, "--version"], text=True).strip().split()[-1]
    require(version.lstrip("v") == VERSION, f"Found {version}. {message}")
    return binary


def build(catalog, slug=None, *, pages_revision=None):
    site_url = "/"
    repository_url = None
    if pages_revision is not None:
        require(slug is None, "Only the combined book can be published to Pages")
        require(re.fullmatch(r"[0-9a-f]{40}", pages_revision), "Expected a full Git commit SHA")
        site_url = f"/{REPOSITORY.rsplit('/', 1)[1]}/"
        repository_url = f"{REPOSITORY}/tree/{pages_revision}"
    edition = Edition(catalog, slug)
    root = catalog.root
    work = root / ".build"
    require(not work.is_symlink(), "Refusing a symlinked build directory")
    if slug:
        work /= "projects"
        require(not work.is_symlink(), "Refusing a symlinked projects build directory")
    work.mkdir(parents=True, exist_ok=True)
    target = work / (slug or "main")
    require(not target.is_symlink(), f"Unexpected output symlink: {target}")
    # Render in a fresh directory. A failing preview leaves the last good build intact.
    with tempfile.TemporaryDirectory(dir=work) as tmp:
        stage = Path(tmp) / "edition"
        stage.mkdir()
        edition.stage(stage)
        env = {k: v for k, v in os.environ.items() if not k.startswith("MDBOOK_")}
        if slug:
            env["MDBOOK_BOOK__TITLE"] = edition.chapters[0].title
        if repository_url:
            env["MDBOOK_OUTPUT__HTML__SITE_URL"] = site_url
            env["MDBOOK_OUTPUT__HTML__GIT_REPOSITORY_URL"] = repository_url
        run = subprocess.run(
            [mdbook(), "build", stage], check=False, env=env, capture_output=True, text=True
        )
        require(run.returncode == 0, f"mdBook failed:\n{run.stderr}{run.stdout}")
        for line in run.stderr.splitlines():
            if "WARN" in line:
                print(line, file=sys.stderr)
        validate(edition, stage / "book", site_url=site_url, repository_url=repository_url)
        previous = Path(tmp) / "previous"
        if target.exists():
            target.rename(previous)
        try:
            stage.rename(target)
        except OSError:
            if previous.exists():
                previous.rename(target)
            raise
    if root == ROOT:
        print(f"Built {len(edition.paths)} chapters in {target / 'book'}", flush=True)
    return target / "book"


RELOAD = b"""<script>
let revision;
setInterval(async () => {
    const current = await (await fetch('/__revision', {cache: 'no-store'})).text();
    if (revision !== undefined && revision !== current) location.reload();
    revision = current;
}, 800);
</script>"""


class Preview(SimpleHTTPRequestHandler):
    def send_head(self):
        if self.path == "/__revision":
            data = str(self.server.revision).encode()
            mime = "text/plain"
        else:
            path = Path(self.translate_path(self.path))
            if path.is_dir():
                path /= "index.html"
            if path.suffix != ".html" or not path.is_file():
                return super().send_head()
            data = path.read_bytes().replace(b"</body>", RELOAD + b"</body>")
            mime = "text/html; charset=utf-8"
        self.send_response(200)
        self.send_header("Content-Type", mime)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        return io.BytesIO(data)

    def log_request(self, *args):
        if self.path != "/__revision":
            super().log_request(*args)


def snapshot(root, slug=None):
    paths = [*inputs(root, slug), Path("docs/asterisms.css")]
    return {path: (root / path).lstat().st_mtime_ns for path in paths}


def serve(root, slug, port):
    path = build(Catalog(root, slug), slug)
    handler = functools.partial(Preview, directory=str(path))
    with ThreadingHTTPServer(("127.0.0.1", port), handler) as server:
        server.revision = 0
        threading.Thread(target=server.serve_forever, daemon=True).start()
        print(f"Preview http://127.0.0.1:{server.server_port}/ (Ctrl-C to stop)", flush=True)
        previous = snapshot(root, slug)
        try:
            while True:
                time.sleep(0.5)
                try:
                    current = snapshot(root, slug)
                    if current != previous:
                        previous = current
                        build(Catalog(root, slug), slug)
                        server.revision += 1
                except (OSError, ValueError, subprocess.CalledProcessError) as error:
                    print(f"Preview unchanged: {error}", file=sys.stderr)
        finally:
            server.shutdown()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    for name in ("build", "serve", "check"):
        cmd = commands.add_parser(name)
        if name != "check":
            cmd.add_argument("--project", metavar="SLUG")
        if name == "serve":
            cmd.add_argument("--port", type=int, default=3000)
        else:
            cmd.add_argument(
                "--pages-revision", metavar="SHA",
                help="Build the combined book for GitHub Pages at this commit",
            )
    args = parser.parse_args()
    if args.command == "serve":
        serve(ROOT, args.project, args.port)
    else:
        if args.command == "check":
            catalog = Catalog(ROOT)
            build(catalog, pages_revision=args.pages_revision)
            for slug in catalog.projects:
                build(catalog, slug)
            suite = unittest.defaultTestLoader.discover(str(ROOT / "tools/docs/tests"))
            require(suite.countTestCases(), "No documentation tests discovered")
            if not unittest.TextTestRunner(verbosity=2).run(suite).wasSuccessful():
                return 1
        else:
            build(Catalog(ROOT, args.project), args.project, pages_revision=args.pages_revision)
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        sys.exit(f"Documentation error: {error}")
    except KeyboardInterrupt:
        pass
