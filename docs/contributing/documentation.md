# Maintaining the book

Edit each document in its authoritative location. The same Markdown serves repository readers, the combined book and any project books that reference it. Generated files under `.build/` can be recreated.

## Setup

Use [uv](https://docs.astral.sh/uv/getting-started/installation/) and [mdBook 0.5.4](https://github.com/rust-lang/mdBook/releases/tag/v0.5.4). Place the matching mdBook executable on your PATH or at `.build/bin/mdbook`. With Rust installed, the following command installs a local copy from the repository root.

```sh
cargo install mdbook --locked --version '=0.5.4' --root "$PWD/.build"
```

The commands below use Python 3.12 and the locked environment in `tools/docs/`. The first run may download Python and packages. Research environments, datasets and notebook execution are unnecessary.

## Everyday commands

Run these commands from the repository root. Replace `your-question` with a registered project slug.

| Command | Result |
| --- | --- |
| `./tools/docs/build` | Build and validate the combined site in `.build/main/book/` |
| `./tools/docs/serve` | Watch the original documents and preview the book at `http://127.0.0.1:3000/` |
| `./tools/docs/build --project your-question` | Export to `.build/projects/your-question/book/` |
| `./tools/docs/serve --project your-question --port 3001` | Preview that project on a different port |
| `./tools/docs/check` | Check all books and run the synthetic project tests |

The preview keeps the last successful build visible if an edit breaks a link. Read the terminal diagnostic, correct the source and save again. Stop the preview with Ctrl-C.

## Main navigation

Add global chapters to the root `SUMMARY.md`. Use a simple Markdown link with a plain label and repository-relative file path for each chapter. Nest lists with four spaces. Keep shared methodology and educational material in `docs/`. Register substantial resource notes in the summary and link them from the catalog.

The [project index](../../projects/README.md) supplies the order and titles of projects. Register each project there exactly once. Its status stays in the index. Keep paths stable when titles change. If an established page must move, update its source links and add a tested [mdBook redirect](https://rust-lang.github.io/mdBook/format/configuration/renderers.html#outputhtmlredirect) for its earlier URL. Put combined-site redirects in the `[output.html.redirect]` table of `book.toml`, using a relative HTML destination from the old page. Standalone books omit those global redirects.

## Project navigation

Each project's `SUMMARY.md` lists the children of its overview. The following example illustrates the local file for a project that has already added context, a protocol, experiments and a report.

```markdown
# Summary

- [Background](background/README.md)
    - [Related work](background/related-work.md)
- [Protocol](protocol.md)
- [Scientific decisions](SDR/README.md)
- [Experiments](experiments/README.md)
- [Reports](reports/README.md)
    - [Preliminary findings](reports/preliminary.md)
```

A directory's README opens the section. Indent its children under it, following the directory tree. Keep the decision register in every project. Add the [experiment index](../../templates/experiments.md) on the first comparison. Both registers supply child chapters in row order, using the link in the first column and the record's first heading. Register each record once, including proposals and inconclusive outcomes.

Use stable, simple filenames with letters, digits, hyphens or underscores. Link to a specific Markdown file using a relative path, optionally followed by a heading fragment. Keep link destinations on one line. The builder translates links to the correct HTML location. Use standard Markdown for tables, notes and code. File includes and embedded HTML are disabled. The native [math notation](https://rust-lang.github.io/mdBook/format/mathjax.html) uses MathJax, which loads from a remote service when reading the book.

## Standalone books

The project's overview becomes the homepage. Its navigation order is unchanged. The Shared references appendix includes cited chapters from `docs/`, `templates/` and `resources/`. References between those chapters are followed once. The builder stops at a shared README, so citing a catalog leaves unrelated studies out of the export. Cite the particular note to include it in full.

Links outside the edition, such as a project handoff or a different investigation, point to repository paths. Keep drafts and working notes in `notes/`. The build excludes operational instructions, project memory, source code, notebooks, local runs and data. A blank memory template in Reference is an example.

## Figures and checks

Place a permitted PNG, JPEG or WebP figure in an `assets/` directory beside the relevant material. After checking permissions and metadata, add its filename to `assets/approved.txt`, one per line. Reference it with useful alternative text, for example `![Comparison across visits](assets/visits.png)`. Only referenced, listed figures enter the book.

Check the combined site and the affected project after changes. Try a search, a deep link and the print view. Review light and dark themes and narrow-screen tables. Run the same checks when upgrading mdBook or updating the documentation lockfile. Follow the [release checklist](disclosure.md) before sharing.

## Publishing on GitHub Pages

The [Documentation workflow](https://github.com/MachineSch01ar/AsterisMS/actions/workflows/documentation.yml) validates pull requests. Every push to `main`, including a merge or a code-only change, runs the checks and publishes the combined book when they pass. Avoid commit messages that [skip GitHub Actions](https://docs.github.com/en/actions/how-tos/manage-workflow-runs/skip-workflow-runs). Tags, manual reruns and other branches cannot publish.

To reproduce the Pages build in a clean checkout, run `./tools/docs/check --pages-revision "$(git rev-parse HEAD)"`. For the combined book alone, use the same option with `./tools/docs/build`. The published edition uses `/AsterisMS/` for the error page and links the GitHub icon to the source revision. Local previews and standalone projects keep their own root.

GitHub Pages uses **GitHub Actions** as its source. Only `main` can deploy to the `github-pages` environment. The workflow uploads the validated `.build/main/book/` directory and checks the live homepage for the expected revision. It never uploads the checkout, staging sources or standalone books. Keep the pinned renderer, release checksum, workflow actions, Python dependencies and local setup instructions in sync when upgrading.

GitHub [queues up to 100 pending releases](https://docs.github.com/en/actions/how-tos/write-workflows/choose-when-workflows-run/control-workflow-concurrency). The workflow checks commit ancestry to prevent a delayed run from replacing a newer deployment. Inspect the run and its commit in Actions if a check fails. A build failure leaves the previous site online. If verification fails after deployment, check the live revision because the new site may already be visible. Push a fix or a revert to `main` to publish again.
