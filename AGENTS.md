# edu-widgets

Static teaching pages, one folder per course (`api/`, `nn/`, `classroom/`). GitHub Pages serves `main` from the repo root: a push to `main` is a deploy, live at `https://mz038197.github.io/edu-widgets/<path>`.

## Pages that come from a Claude Artifact

Most pages start life as a Claude Artifact. The Artifact is the source of truth; the file here is a copy. A copied page carries three tags in its `<head>`:

- `source-artifact`: the Artifact URL.
- `source-artifact-version`: the Artifact version that was copied.
- `source-artifact-sha256`: hash of the page body at copy time, so a hand edit shows up.

To change such a page, change the Artifact, then sync it here with the `sync-to-edu` skill (`.claude/skills/sync-to-edu/`). The skill runs `tools/artifact_sync.py`:

- `python tools/artifact_sync.py list`: every page, its source Artifact, and its state.
- `python tools/artifact_sync.py check <page>`: `clean`, or `edited` (exit 1) when someone changed the file here after the last sync.
- `python tools/artifact_sync.py write <artifact index.html> <page> --url <url> --version <version>`: copies the Artifact in. It refuses an `edited` page; `--force` replaces it.

An `edited` page holds work the Artifact does not have. Bring that change into the Artifact first, or confirm with the user that it can go, before any `--force`.

## Pages without a source Artifact

A page with no `source-artifact` tag (`nn/matrix.html`, `classroom/ranking.html`) lives only here. Edit the file in this repo.
