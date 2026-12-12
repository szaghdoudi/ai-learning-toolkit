# AI Learning Toolkit

A personal, open collection of reusable AI-agent assets: skills, plugins, hooks,
slash commands, subagents, MCP configs and instruction files. It targets
**Claude Code / Claude**, **OpenAI Codex** and **GitHub Copilot**.

Inspired by [github/awesome-copilot](https://github.com/github/awesome-copilot)
and [anthropics/skills](https://github.com/anthropics/skills).

## Ground rule: research before you build

Before creating any asset, check the official Anthropic, OpenAI Codex and GitHub
Copilot repositories to see whether it already exists or can be adapted.
Record the verdict (*Exists / Adapt / Build new*) and credit any source.

## Layout

| Folder | Contents |
|---|---|
| `skills/` | Agent Skills (`SKILL.md` folders) |
| `plugins/` | Plugins / bundles |
| `hooks/` | Lifecycle hooks |
| `agents/` | Subagents, custom agents and chat modes |
| `instructions/` | `CLAUDE.md`, `AGENTS.md`, `copilot-instructions.md` |
| `mcp/` | MCP server configurations |
| `templates/` | Templates for new assets |
| `docs/` | Research notes and design docs |
| `catalog.md` | Index of all assets |

## Roadmap

- **Phase 0**: research the official repos and settle the structure and conventions
- **Phase 1**: skill #1, `create-asset` (create skills and other assets, research-first)
- **Phase 2**: skill #2, `bootstrap-project` (set up a project in GitHub, Jira and Notion)
- **Phase 3**: dogfooding, using `bootstrap-project` on this repo
- **Phase 4**: skill #3, `post-merge` (update Jira and Notion after a merge)
- **Phase 5**: skill #4, `check-wip` (check that work in progress has an In Progress Jira ticket)

## Install

```
/plugin marketplace add szaghdoudi/ai-learning-toolkit
```

See each asset's README for Codex and Copilot steps.

## Project links

- Jira: [ALT board](https://sofienezaghdoudi.atlassian.net/jira/software/projects/ALT/boards/6)
- Notion: [AI Learning Toolkit](https://www.notion.so/43287114da8b81698855f655144492a2) (private workspace page)

## License

[MIT](LICENSE)
