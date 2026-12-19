# Tooling notes

Notes from testing agent tools and tool repositories while building this library. They are opinions from our own use, kept so the same ground is not covered twice. They are not endorsements and not a review of anyone's security.

## What a tool had to pass

- Free to use: no paid API key, no subscription, no trial that ends in a bill.
- No reading of credentials, cookies or personal files.
- No sending of user data to a third party.
- Text-only skills install freely; a skill that ships scripts gets its code read first, line by line.

## Adopted

- **career-ops** (GitHub) — job-ad scanning. In our test it pulled 100 listings from three platforms in about 18 seconds and matched each listing's wording against a CV. Kept for scanning only; it does not submit applications.

## Rejected

- **Apify** — needs a paid API key.
- **NotebookLM** — needs a signed-in Google account and offers no public API, so it cannot be driven from an agent pipeline.
- **job-search-copilot** — reviewed and rejected.
- **career-copilot** — reviewed and rejected.
- **find-skills** — a directory of links, not a skill set.
- **OpenMotion, Stickman, Claude Shorts, OpenMontage** — reviewed and rejected.

## Sources that are indexes, not tools

- **VoltAgent/awesome-agent-skills** — a catalogue that points at other repositories. Useful for discovery; the skills themselves live upstream, with their own licences.
