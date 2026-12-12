# Contributing

Conventions approved in [docs/research/01-conventions-proposal.md](docs/research/01-conventions-proposal.md).

## 1. Research first

Before creating any asset, search the official sources (see [docs/research/00-landscape.md](docs/research/00-landscape.md)):
`anthropics/skills`, `anthropics/claude-plugins-official`, `anthropics/knowledge-work-plugins`,
`github/awesome-copilot`, `openai/plugins` (and the deprecated `openai/skills`).
Record the verdict (**Exists / Adapt / Build new**) with links and licenses in the asset README.
The `create-asset` skill automates this.

## 2. Layout

| Asset | Location |
|---|---|
| Skill | `skills/<name>/SKILL.md` (+ `README.md`, optional `scripts/ references/ assets/`) |
| Plugin | `plugins/<name>/` with `plugin.json` and `.claude-plugin/plugin.json` |
| Hook | `hooks/<name>/` (`hooks/hooks.json` + script + README; Claude Code ignores other locations without an error) |
| Agent | `agents/<name>.agent.md` |
| Instructions | `instructions/<topic>.instructions.md` |
| MCP config | `mcp/<name>/` |

There is no `commands/` folder: a slash command is a skill.

## 3. Skills

- The folder name is kebab-case and **must equal** the `name` field.
- Frontmatter uses **only the six spec fields**: `name`, `description`, `license`, `compatibility`, `metadata`, `allowed-tools`.
- `metadata` always sets `ecosystems`, `verdict`, `source` and `jira`.
- `description` says what the skill does and when to use it, in 1024 characters or fewer.
- Keep `SKILL.md` under 500 lines and put detail in `references/`.
- Start from [templates/SKILL.md](templates/SKILL.md) and [templates/ASSET_README.md](templates/ASSET_README.md).

## 4. Licensing

Read each upstream asset's own `LICENSE.txt`. Adapt only MIT or Apache-2.0 content (or similar), keep its notice, and credit it.
Prefer referencing or installing upstream assets over copying them.

## 5. Catalog

Add every new asset to [catalog.md](catalog.md).
