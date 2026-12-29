---
name: sync-to-edu
description: Copy a Claude Artifact page into this repo (edu-widgets) and deploy it to GitHub Pages. Use when the user says 同步到 edu / sync to edu, or asks to put, publish or update an Artifact page on edu-widgets.
---

# Sync an Artifact page to edu-widgets

The Artifact is the source of truth; this repo holds a deployed copy. Read `AGENTS.md` first. Run every command from the repo root. On Windows, use `py` instead of `python`. On Linux and macOS, use `python3`.

1. **Prepare the repo.** On `main`, `git pull --ff-only`, and the working tree is clean. Done when `git status` shows nothing.
2. **Pair the Artifact with a page.** `python tools/artifact_sync.py list` shows every page with its source Artifact.
   - The user named a page or an Artifact that `list` shows: use that pair.
   - An Artifact with no page yet: ask the user for the path. Suggest the course folder (`api/`, `nn/`, `classroom/`, or a new one) and a short kebab-case file name.
   Done when you have one Artifact URL and one page path.
3. **Read the Artifact.** Use the `claude-artifacts` MCP tools. Only read; do not change the Artifact.
   - Call `mcp__claude-artifacts__get_artifact` with `slug: "<Artifact URL>"`. Take `slug` (a UUID) from the result. Use the UUID only in the next call.
   - Call `mcp__claude-artifacts__read_file` with `slug: "<UUID>"` and `paths: ["index.html"]`. Take the path of the saved file and `version` from the result. Use this `version` in the next steps.
   - Do not use `mcp__claude-artifacts__read_artifact` for the copy. It cuts a long page and returns text, not a file.
   - ToolSearch does not find the tools, or `read_file` gives no saved file: stop and tell the user.
   - The version equals the page's `source-artifact-version`: report that the page is already up to date, and stop.
   - The file uses `window.claude` or loads files beside the page: these break outside claude.ai. Tell the user which, and stop until they decide.
4. **Check the page.** `python tools/artifact_sync.py check <page>`.
   - `clean` or `new`: go on.
   - `edited`: someone changed the file in the repo after the last sync. Show the user `git log -p -- <page>` since the last `Sync <page>` commit, and stop until they decide. A `--force` throws that work away.
   - `no-source`: the page lives only in the repo. Confirm with the user before replacing it.
5. **Write the page.** `python tools/artifact_sync.py write <saved index.html> <page> --url <url> --version <version>`. Done when `check <page>` says `clean` with the new version.
6. **Deploy.** Branch, commit, fast-forward `main`, push, delete the branch. The user's request to sync is the go-ahead to push.
   - Make one commit for each page. The commit adds or changes only that page.
   - Commit with `git commit -m "Sync <page> from Artifact <version>" -m "<Artifact URL>"`. Use this exact subject.
   - After the fast-forward and before the push, run `git log --stat origin/main..main`. Make sure that it lists only such sync commits. If the list is empty or has another commit, stop and tell the user. Do not push.
   - Run `git push origin main` in its own command, after the fast-forward. Do not force the push.
7. **Confirm it is live.** Poll `https://mz038197.github.io/edu-widgets/<page>` until it serves the new `source-artifact-version` (GitHub Pages takes about a minute). Report the URL.
