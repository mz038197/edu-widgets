"""Copy a Claude Artifact page into this repo, and check pages that came from an Artifact.

A synced page is the Artifact's own index.html, with three <meta> tags added to <head>:

    source-artifact          the Artifact URL
    source-artifact-version  the Artifact version that was copied
    source-artifact-sha256   hash of everything after <body>, at copy time

Usage:
    python tools/artifact_sync.py list
    python tools/artifact_sync.py check PAGE
    python tools/artifact_sync.py write ARTIFACT_INDEX_HTML PAGE --url URL --version VERSION [--force]

`check` exits 1 when the page was edited by hand after the last sync.
`write` refuses to replace a page edited by hand, unless --force.
"""
import argparse
import hashlib
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
META = re.compile(r'<meta name="(source-artifact(?:-version|-sha256)?)" content="([^"]*)">')


def body_hash(text):
    """Hash of everything after the first <body>; line endings do not count."""
    if "<body>" not in text:
        raise SystemExit("no <body> in the page")
    body = text.split("<body>", 1)[1].replace("\r\n", "\n")
    return hashlib.sha256(body.encode("utf-8")).hexdigest()


def meta(text):
    return dict(META.findall(text))


def state(page):
    """'new', 'no-source', 'clean' or 'edited'."""
    if not page.exists():
        return "new"
    text = page.read_text(encoding="utf-8")
    m = meta(text)
    if "source-artifact" not in m:
        return "no-source"
    return "clean" if m.get("source-artifact-sha256") == body_hash(text) else "edited"


def cmd_list(_):
    for page in sorted(ROOT.rglob("*.html")):
        m = meta(page.read_text(encoding="utf-8"))
        rel = page.relative_to(ROOT).as_posix()
        if m:
            print(f"{rel}\t{m['source-artifact']}\t{m.get('source-artifact-version', '?')}\t{state(page)}")
        else:
            print(f"{rel}\t(no source Artifact)")


def cmd_check(a):
    page = ROOT / a.page
    s = state(page)
    m = meta(page.read_text(encoding="utf-8")) if page.exists() else {}
    print(f"{a.page}: {s}", m.get("source-artifact", ""), m.get("source-artifact-version", ""))
    sys.exit(1 if s == "edited" else 0)


def cmd_write(a):
    page = ROOT / a.page
    s = state(page)
    if s == "edited" and not a.force:
        raise SystemExit(f"{a.page} was edited by hand after the last sync. Nothing written. Use --force to replace it.")
    if s == "no-source" and not a.force:
        raise SystemExit(f"{a.page} has no source Artifact yet. Nothing written. Use --force to replace it.")
    text = pathlib.Path(a.artifact_index).read_text(encoding="utf-8")
    if not text.lstrip().lower().startswith("<!doctype html>") or "<head>" not in text or "<body>" not in text:
        raise SystemExit("this does not look like an Artifact index.html (no doctype, <head> or <body>)")
    tags = (f'<meta name="source-artifact" content="{a.url}">'
            f'<meta name="source-artifact-version" content="{a.version}">'
            f'<meta name="source-artifact-sha256" content="{body_hash(text)}">')
    head, rest = text.split("<head>", 1)
    head = re.sub(r"<html(?=[\s>])(?![^>]*\blang=)", '<html lang="zh-Hant"', head, count=1)
    page.parent.mkdir(parents=True, exist_ok=True)
    page.write_text(head + "<head>" + tags + rest, encoding="utf-8", newline="\n")
    print(f"wrote {a.page} from {a.url} version {a.version}")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(required=True)
    sub.add_parser("list").set_defaults(run=cmd_list)
    c = sub.add_parser("check")
    c.add_argument("page")
    c.set_defaults(run=cmd_check)
    w = sub.add_parser("write")
    w.add_argument("artifact_index")
    w.add_argument("page")
    w.add_argument("--url", required=True)
    w.add_argument("--version", required=True)
    w.add_argument("--force", action="store_true")
    w.set_defaults(run=cmd_write)
    a = p.parse_args()
    a.run(a)


if __name__ == "__main__":
    main()
