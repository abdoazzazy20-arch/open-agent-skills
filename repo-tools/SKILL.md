---
name: repo-tools
description: "Six GitHub URL tricks (gitingest, deepwiki, gitdiagram, github1s, github.dev, gitreverse) for reading, mapping and taking code from public repos, and when each one actually pays off in our shorts/automation work."
primary-agent-roles: [task_agent]
---

# Repo tools (the "swap a word in the GitHub URL" set)

Source: reel by Dev Dose (Abdul-Rahman Hamza), sent by Abdelrahman 21 Dec 2026
(https://www.facebook.com/share/r/1Gzqvi6LEn/). All six are websites, not programs,
except gitingest which is also a real CLI/package. Tested 21 Dec 2026 on
`coderamp-labs/gitingest` (public, Python) and on our own public repo
`abdoazzazy20-arch/open-agent-skills`.


## Install (any agent, ~20s)

```bash
python3 -m venv /workspace/repo-tools/venv
/workspace/repo-tools/venv/bin/pip install -q gitingest
printf '#!/bin/sh\nexec /workspace/repo-tools/venv/bin/gitingest "$@"\n' > /workspace/repo-tools/gitingest
chmod +x /workspace/repo-tools/gitingest
```

`/workspace/` survives a rebuild inside one agent's box, but each agent has its own
box: the wrapper one agent installs is not visible to another. Run the four lines
above, then use `/workspace/repo-tools/gitingest <url|folder>`.

## Hard rule

Public repos only. Never send a private repo URL, a private-repo token, or any key
to any of these sites. Our real pipeline repo (`shorts-render`) is private: it does
not go into gitingest.com, deepwiki, gitdiagram, gitreverse or github1s. Local
`gitingest` on a folder path is the only safe way to digest private code, and it
still must not leave the machine.

## The set, in the order to reach for them

| # | Tool | Form | What it gives | Free? | Speed (tested) |
|---|------|------|---------------|-------|----------------|
| 1 | deepwiki.com | `deepwiki.com/<owner>/<repo>` | Generated wiki + "Ask" Q&A with file/line citations | Free for public repos (Cognition/Devin product; private = paid Devin account) | page 2-3s, answer ~6s |
| 2 | gitdiagram.com | `gitdiagram.com/<owner>/<repo>` | Interactive architecture diagram, each box opens the real file | Free web (MIT, open source, self-hostable; optional own OpenAI key) | ~1s on a popular repo (cached), a run to regenerate |
| 3 | gitingest | `gitingest <url>` (CLI) / `gitingest.com/<owner>/<repo>` | Whole repo as one text digest + token count | Free, MIT, open source; `pip install gitingest` | 2.8-4.2s for a small/medium repo |
| 4 | github1s.com | `github1s.com/<owner>/<repo>` | VS Code UI over the repo in the browser, read-only | Free (MIT, unofficial, by connet) | ~10s to a usable editor |
| 5 | github.dev | `github.dev/<owner>/<repo>` or press `.` on the repo page | Official VS Code web editor; edit + commit | Free; needs GitHub sign-in to edit | ~17s to a usable editor |
| 6 | gitreverse.com | `gitreverse.com/<owner>/<repo>` | One short "build this" prompt written from README + depth-1 tree | Free web, sign-in offered, CodeRabbit ad on the page | <2s |

## Test results, 21 Dec 2026

| Tool | Result | Notes |
|------|--------|-------|
| deepwiki | Works | Wiki was on the repo's current HEAD commit; Ask answered with citations to `pyproject.toml` and `README.md`. Private repos need a Devin account. |
| gitdiagram | Works | Every file it mapped (entrypoint.py, query_parser_utils.py, s3_utils.py, main.py, ingest.py ...) exists in the repo. File names shown without their folder prefix, so grep the repo for the path. |
| gitingest CLI | Works | 700 files / 2.4M tokens in 4.2s; filtered run (`-i 'SKILL.md'`) 136 files / 326k tokens in 4s. |
| gitingest.com (web) | Partly broken | The form loads and prefills the repo, but it does not auto-run, and pressing Ingest returned `{"detail":"Method Not Allowed"}` (and an nginx 404 on another repo). Use the CLI. |
| github1s | Works | Explorer, files and README preview loaded in ~11s. Read-only, no commit. |
| github.dev | Works | Redirects to `vscode.dev/github/...`; repo opens without sign-in, but the GitHub Repositories extension asks to sign in before edits/commits. |
| gitreverse | Works but weak | Output for gitingest was ~150 words of product description: features only, no architecture, no file map, no stack details. Its own README says it reads repo metadata + a depth-1 tree + the README, then an LLM writes one conversational prompt. Do not use it to understand code. |

## When each one actually helps our work

Our work: Arabic 9:16 shorts (burned captions, Edge TTS voice, Pixabay footage, motion)
built by an n8n pipeline plus a small render service on Railway; we read public repos to
take a piece (caption burn-in, TTS wrapper, FFmpeg filter chain) and adapt it.

- **deepwiki** - first stop before adopting a public repo. Ask "how does the caption
  timing pipeline work / where is the entry point", get an answer with file citations,
  and only then decide whether to pull it in. Saves reading 50 files to find out a repo
  does not do what we need.
- **gitdiagram** - when the repo is big and we need to know which two or three files
  matter before borrowing (each diagram box links straight to the file). Best on
  Remotion-scale repos where a full digest would be millions of tokens.
- **gitingest CLI** - the step that actually gets code into an agent's context. Filtered
  digest of one subsystem (`-i '*.py' -e 'tests/*'`) is the shape that works: our public
  repo went from 2.4M tokens (useless) to 326k (usable) with one include pattern. For our
  private render repo, run it on the local folder path, never through a website.
- **github1s** - quick look at a single file on the 4 GB laptop without cloning, e.g.
  checking how a repo writes its FFmpeg subtitle filter before we copy the idea.
- **github.dev** - small edits + commits to a public repo from the browser, e.g. fixing a
  broken path in `abdoazzazy20-arch/open-agent-skills` without a local clone. Needs the
  GitHub sign-in, so it is a deliberate step, not a browse.
- **gitreverse** - only as a first brief when we want an AI agent to build a small
  internal tool "in the spirit of" a repo and we have nothing else. Its prompt is a
  product description, so it never replaces reading the code.

Order of use: deepwiki (understand) -> gitdiagram (map) -> gitingest (get the code) ->
github1s (one file) -> github.dev (edit) -> gitreverse (rare, brief only).

## Limits worth remembering

- All of these read only what is public. Private repo = nothing works except local
  gitingest on a folder and github.dev signed in as the repo owner.
- gitingest.com's web submit is broken as of 21 Dec 2026; the CLI is the reliable path
  and it also accepts `-t <PAT>` for private repos (do not use a PAT without the user's
  approval).
- deepwiki/gitdiagram show the commit they indexed; check it matches HEAD before trusting
  the answer on a fast-moving repo.
- gitdiagram "Regenerate" spends a run; the free tier shows cached diagrams for popular
  repos.
- github1s is unofficial and read-only; github.dev is official but needs sign-in to write.
