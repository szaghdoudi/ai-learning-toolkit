# Official sources to search

Checked 2026-12-10. Update this list when repos move. The search script reads the `SOURCES` list in `scripts/search_official.py`, so keep the two in sync.

| Repo | Ecosystem | What to look in | License |
|---|---|---|---|
| anthropics/skills | Claude | `skills/<name>/SKILL.md` | per skill (`LICENSE.txt`) |
| anthropics/claude-plugins-official | Claude Code | `plugins/<name>/`, `external_plugins/<name>/` (skills, agents, commands, hooks) | Apache-2.0 |
| anthropics/knowledge-work-plugins | Claude / Cowork | `<domain>/skills/<name>/`, `<domain>/commands/` | Apache-2.0 |
| github/awesome-copilot | Copilot | `skills/`, `agents/*.agent.md`, `instructions/*.instructions.md`, `plugins/`, `hooks/` | MIT |
| openai/plugins | Codex | `plugins/<name>/skills/<skill>/SKILL.md`, `.agents/skills/` | none detected: reference only |
| openai/skills (deprecated) | Codex | `skills/.system`, `.curated`, `.experimental` | per skill |

Specs and docs:
- Agent Skills spec: https://agentskills.io/specification
- Claude Code skills: https://code.claude.com/docs/en/skills
- Copilot customization cheat sheet: https://docs.github.com/en/copilot/reference/customization-cheat-sheet
- Codex plugins: https://developers.openai.com/codex/plugins/build
