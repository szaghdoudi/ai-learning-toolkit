# Where each tool expects each asset type

| Asset | Claude Code | GitHub Copilot | OpenAI Codex |
|---|---|---|---|
| Skill | `.claude/skills/<n>/`, `~/.claude/skills/<n>/`, plugin `skills/` | `.github/skills/`, `.claude/skills/`, `.agents/skills/`; `~/.copilot/skills/` | `.agents/skills/`, plugin `skills/` |
| Plugin | `.claude-plugin/plugin.json` + `skills/ agents/ commands/ hooks/ .mcp.json` | `plugin.json` | root `plugin.json` (agent-plugins schema) or `.codex-plugin/plugin.json` |
| Marketplace | `.claude-plugin/marketplace.json` | n/a | `.agents/plugins/marketplace.json` (also reads `.claude-plugin/`) |
| Slash command / prompt | a skill (legacy `.claude/commands/*.md`) | `.github/prompts/*.prompt.md` | a skill |
| Subagent / custom agent | `.claude/agents/<n>.md` | `.github/agents/<n>.md` (`*.agent.md`) | skill `agents/openai.yaml` (UI metadata) |
| Instructions | `CLAUDE.md` (can `@AGENTS.md`) | `.github/copilot-instructions.md`, `.github/instructions/*.instructions.md` (`applyTo:`), `AGENTS.md` | `AGENTS.md` |
| Hooks | `settings.json` `hooks`, plugin `hooks/hooks.json` | `.github/hooks/*.json` | plugin `hooks/hooks.json` |
| MCP config | `.mcp.json` | `mcp.json` (location depends on IDE) | `config.toml`, plugin `mcp.json` |

Portability tip: one spec-only `SKILL.md` folder works in all three. Copy or symlink it into each tool's skills directory.
