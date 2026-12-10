# bootstrap-project

**Type:** skill · **Ecosystems:** Claude Code · Codex · Copilot · **Jira:** [ALT-9](https://sofienezaghdoudi.atlassian.net/browse/ALT-9)

## Purpose

Sets up a new project across **GitHub** (repo + starter files), **Jira** (project, one epic per phase, tasks) and **Notion** (project page + Roadmap database), then cross-links all three.
It checks what already exists, reuses it instead of duplicating, and **confirms the full plan before creating anything**.

Files:
- `SKILL.md`: the 7-step workflow (inputs → preflight → confirm → GitHub → Jira → Notion → cross-link).
- `scripts/preflight.py`: read-only checks (gh auth, repo name free or existing) and slug and Jira key suggestions, as JSON.
- `scripts/scaffold_repo.py`: writes README (with a Project links section), LICENSE, .gitignore, AGENTS.md and docs/. It never overwrites existing files.
- `references/`: the plan template, GitHub, Jira (including browser steps to create a project) and Notion (database schema) details.

## Research verdict: **Build new**

Found with `create-asset`'s search (`bootstrap scaffold project jira notion github`, 45 hits, 2026-12-10):

| Candidate | Repo | License | Why not enough |
|---|---|---|---|
| `notion`, `github`, `atlassian-rovo` plugins | openai/plugins | none detected | One tool each, no cross-tool setup |
| `meta-agentic-project-scaffold.agent.md` | github/awesome-copilot | MIT | Only pulls awesome-copilot files into a repo |
| `atlassian-requirements-to-jira.agent.md`, `project-planning` plugin, `create-github-issues-*` | github/awesome-copilot | MIT | A backlog in one tool |
| `project-artifact` | anthropics/claude-plugins-official | Apache-2.0 | A status page, not setup |

The steps come from setting up this repo by hand on 2026-12-10 (see `docs/research/00-landscape.md` §4).

## Known limitation

The Atlassian MCP connector **cannot create Jira projects**. The skill uses a browser tool (Jira's *Create space* wizard) or asks you to create the project, then fills it through the connector. If the browser needs a sign-in, you do it yourself.

## Install

- **Claude Code:** `/plugin marketplace add szaghdoudi/ai-learning-toolkit`, then install `toolkit-skills`. Or copy this folder to `~/.claude/skills/bootstrap-project/`.
- **Codex:** copy to `.agents/skills/bootstrap-project/`.
- **Copilot:** copy to `.github/skills/bootstrap-project/` or `~/.copilot/skills/bootstrap-project/`.

The Jira and Notion parts need the Atlassian and Notion MCP connectors in that tool.

## Credits and license

MIT (this repo). Original work; no upstream code was copied.
