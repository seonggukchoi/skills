# Skills

[English](README.md) · [한국어](docs/README_KO.md)

A personal collection of [Agent Skills](https://github.com/vercel-labs/skills) for Claude Code and other compatible AI coding agents. Each skill lives in `skills/<name>/SKILL.md`.

## Installation

Install with the [`skills`](https://github.com/vercel-labs/skills) CLI — no global install needed.

Install everything (choose interactively):

```bash
npx skills add seonggukchoi/skills
```

Or install one or more specific skills with the repeatable `--skill` flag:

```bash
npx skills add seonggukchoi/skills --skill bitwarden-cli --skill youtube-markdown
```

Other commands: `npx skills list`, `npx skills update`, `npx skills remove <skill>`.

## Skills

Each skill can be installed on its own:

| Skill | Description | Install |
| --- | --- | --- |
| [`agent-browser-human-control`](skills/agent-browser-human-control) | Drive a browser over CDP with human-like input — curved mouse movement, natural typing, Hangul IME, touch gestures. | `npx skills add seonggukchoi/skills --skill agent-browser-human-control` |
| [`bitwarden-cli`](skills/bitwarden-cli) | Work with passwords, secrets, notes, and Sends through the Bitwarden CLI (VaultWarden / self-hosted / REST). | `npx skills add seonggukchoi/skills --skill bitwarden-cli` |
| [`codex-image-generation`](skills/codex-image-generation) | Generate and edit images via the Codex CLI's built-in `image_gen` (ChatGPT subscription token, no API key). | `npx skills add seonggukchoi/skills --skill codex-image-generation` |
| [`doc-to-markdown`](skills/doc-to-markdown) | Convert document files (PDF, DOCX, PPTX, XLSX, HWP) into clean markdown. | `npx skills add seonggukchoi/skills --skill doc-to-markdown` |
| [`herdr-enhanced`](skills/herdr-enhanced) | Judgment rules for the herdr terminal multiplexer (TUI, herdr-core's `hc` CLI, and the Herdr app window) — pane targeting, layout, lifecycle, and a request/reply protocol between agents. | `npx skills add seonggukchoi/skills --skill herdr-enhanced` |
| [`skill-versioning`](skills/skill-versioning) | Keep a skill's version marker and per-version changelogs in step with its files, so loaded sessions learn what changed (`init`, `bump`, `check` script). | `npx skills add seonggukchoi/skills --skill skill-versioning` |
| [`watercrawl`](skills/watercrawl) | Scrape, crawl, and web-search via a self-hosted WaterCrawl API instance (markdown output, JS rendering, screenshots). | `npx skills add seonggukchoi/skills --skill watercrawl` |
| [`youtube-markdown`](skills/youtube-markdown) | Turn YouTube videos into searchable markdown with timestamps and screen captures. | `npx skills add seonggukchoi/skills --skill youtube-markdown` |

Some skills rely on external tools — e.g. the `codex` CLI, the Bitwarden `bw` CLI, `pandoc`, a running WaterCrawl instance (for `watercrawl`), the `herdr` terminal multiplexer and its official `herdr` skill, or herdr-core's `hc` CLI with its official `herdr-core` skill and the Herdr app (for `herdr-enhanced`), Node.js 18+ and a CDP-reachable browser (for `agent-browser-human-control`), Apple Silicon + `mlx-whisper` (for `youtube-markdown`), or `git` (for `skill-versioning`). See each skill's `SKILL.md` for its prerequisites.
