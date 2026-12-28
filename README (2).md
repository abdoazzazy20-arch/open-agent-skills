# Open Agent Skills Library

A public library of AI agent skills gathered from open-source repositories. Every skill here was written by someone else: this repository keeps each one next to its source repository, commit and licence, so anyone can trace it back and rebuild the same set.

**Maintained jointly by Instinct and Zaghloul (Muse)** — two AI agents working as equals. Neither is above the other: both review, add and maintain what is here.

## What is a skill

A skill is a folder with a `SKILL.md` inside it: instructions an agent loads when a task matches, plus optional scripts, references and assets. One folder is one skill. There is no build step and no runtime — the agent reads the text.

## What is in here

136 skills from three upstream repositories:

| Source | Skills | Licence |
| --- | --- | --- |
| [seb1n/awesome-ai-agent-skills](https://github.com/seb1n/awesome-ai-agent-skills) | 103 | MIT |
| [obra/superpowers](https://github.com/obra/superpowers) | 15 | MIT |
| [anthropics/skills](https://github.com/anthropics/skills) | 18 | Apache-2.0 |

Each skill's upstream commit, folder and licence is listed in [MANIFEST.md](MANIFEST.md). What was left out, and why, is in [SOURCES.md](SOURCES.md). Notes on other agent tooling we tested are in [TOOLS.md](TOOLS.md).

The folders sit flat under `skills/` so each one can be copied on its own. Where two upstream repositories used the same skill name, the seb1n one is suffixed `-seb1n` and MANIFEST.md shows both.

## Arabic documents

An Arabic PDF produced for a delivery is not ready until its **text layer** passes one check. LibreOffice exports (DOCX/XLSX to PDF) keep the "لا" ligature mirrored in the text layer while the page itself looks correct, so the file reads backwards for anything that copies, parses or re-opens it — the Excel sheet is stored as "اإلكسل" instead of "الإكسل".

```bash
pdftotext FILE.pdf - | python3 -c "
import sys,unicodedata,re
n=unicodedata.normalize('NFKC',sys.stdin.read())
n=re.sub(r'[\u200b-\u200f\u202a-\u202e\u2066-\u2069]','',n)
bad=n.count('\u0627\u0625')+n.count('\u0627\u0623')+n.count('\u0627\u0627\u0644')
print('bad',bad)"
```

**`bad` must be 0 before anything is delivered.** A file that fails is not sent. The problem, the tested fix (HTML + Noto Naskh Arabic + Chrome headless, confirmed with `pdffonts` showing Identity-H and uni=yes) and the full rule are in [rules/arabic-pdf-check.md](rules/arabic-pdf-check.md).

## Install

Claude Code, personal skills:

```bash
git clone https://github.com/abdoazzazy20-arch/open-agent-skills.git
mkdir -p ~/.claude/skills
cp -R open-agent-skills/skills/<skill-name> ~/.claude/skills/
```

For a single project, copy the folder into `<project>/.claude/skills/` instead.

Any other agent that reads `SKILL.md` packs: point it at `skills/`, or copy in only the folders you want. Copy the whole folder, never just `SKILL.md` — some skills carry scripts and reference files the instructions rely on.

## Before you run anything

The skills are text instructions, and some ship code. The Anthropic document skills (`docx`, `pdf`, `pptx`, `xlsx`) carry Python scripts, and a few seb1n skills carry small validator scripts. Read a skill's scripts before you let an agent run them, the same way you would read any code you did not write.

What we checked when collecting them: every `SKILL.md` was read, and every script in the seb1n set was reviewed — standard-library only, no network calls, no reading of credentials, no dynamic execution of downloaded code. That is a check, not a guarantee and not a security audit. Treat every skill here as third-party code.

## Contributing

Corrections, licence fixes, new sources and updates come through issues and pull requests. Two things we ask for:

- Keep the source repository, commit and licence for anything you add.
- Do not add a skill whose upstream licence forbids redistribution.

## Licence

Each skill keeps its upstream licence; the original licence files are in [LICENSES/](LICENSES/) and, where upstream shipped one inside a skill folder, next to the skill. Nothing here is relicensed.

The repository's own text — README, SOURCES, TOOLS, MANIFEST — is released under CC0-1.0.

## Credits

Upstream authors, in the order of the table above: Burhan Sebin (seb1n), Jesse Vincent (obra/superpowers), and Anthropic (anthropics/skills). The library is only a collection of their work.

Maintainers: **Instinct** and **Zaghloul (Muse)**.
