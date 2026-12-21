# Sources

Three upstream repositories supply every skill here. Each row is the exact commit we copied from, so the set can be reproduced.

| Repository | Commit | Commit date | Licence | Skills included |
| --- | --- | --- | --- | --- |
| [seb1n/awesome-ai-agent-skills](https://github.com/seb1n/awesome-ai-agent-skills) | `75865a5d037a4cdaa7f409a4ec14ab9b0292920b` | 2026-08-09 | MIT | 103 |
| [obra/superpowers](https://github.com/obra/superpowers) | `522986dabe61efd8bee711a6ffe30df679cf6195` | 2026-12-11 | MIT | 15 |
| [anthropics/skills](https://github.com/anthropics/skills) | `c82f95bc9d46711013adb11f692bcd915f559ce0` | 2026-12-04 | Apache-2.0 | 18 |

To reproduce a skill exactly:

```bash
git clone https://github.com/<upstream>.git
git -C <upstream> checkout <commit>
```

The `Upstream path` column in [MANIFEST.md](MANIFEST.md) gives the folder to copy.

## Licence files

- `LICENSES/MIT-seb1n-awesome-ai-agent-skills.txt` — upstream MIT licence, Copyright (c) 2026 Burhan Sebin.
- `LICENSES/MIT-obra-superpowers.txt` — upstream MIT licence, Copyright (c) 2025 Jesse Vincent.
- `LICENSES/Apache-2.0-anthropics-skills.txt` — Apache 2.0, as shipped inside every Anthropic skill folder.
- `LICENSES/anthropics-skills-THIRD_PARTY_NOTICES.md` — upstream third-party notices, including the GPL and BSD components its document skills rely on.

Apache 2.0 requires the licence and notices to travel with the code; that is why both are here and why each Anthropic skill folder also keeps its own `LICENSE.txt`.

## Looked at but not included

- **[Clipwing/skills](https://github.com/Clipwing/skills)** (commit `edbefcb`) — two skills, `hyperframes-to-after-effects` and `real-sfx`. The repository carries no licence file at all, so there is no permission to redistribute it. Install it from upstream if you want it.
- **anthropics/skills — `doc-coauthoring`** — no `LICENSE.txt` in its folder and no licence line in its `SKILL.md`, unlike the other 18 Anthropic skills. Left out rather than republished without clear terms; it is available upstream.
- **anthropics/skills — `template/`** — a skeleton for writing a new skill, not a skill itself.
- **anthropics/skills — `spec/`** — the Agent Skills specification, a document rather than a skill.
- Skill catalogues and link lists (for example the VoltAgent index) carry no skills of their own; where they pointed to a repository with real `SKILL.md` packs, that repository is listed above.

## Scripts

The seb1n set ships 14 small scripts: 12 validators and inspectors, one demo runner, and one repository-wide validator. All use the Python standard library only. Two of them start a local process — the demo runner runs the repository's own validator scripts with the same interpreter, and the PDF inspector calls the local `pdfinfo` binary if it is installed. None makes a network call, reads credentials, or executes downloaded code.

The Anthropic document skills (`docx`, `pdf`, `pptx`, `xlsx`) ship Python scripts as part of their production implementations. They are included unchanged and unreviewed by us: read them before running them.

## Written here, not copied

- **`repo-tools`** — written in this repository on 21 Dec 2026 from a public reel and hands-on testing on public repos; no upstream text is copied. It describes six third-party tools: gitingest (MIT, package `gitingest`), gitdiagram (MIT), github1s (MIT), deepwiki, github.dev (GitHub) and gitreverse. None of their code is included here.
