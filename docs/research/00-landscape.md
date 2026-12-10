# Phase 0: Landscape research

_Status: done (2026-12-10). Jira: [ALT-6](https://sofienezaghdoudi.atlassian.net/browse/ALT-6)._

This document surveys the official asset repositories for **Anthropic (Claude)**, **GitHub Copilot** and **OpenAI Codex**: what they hold, how they're laid out, and what that means for this repo.
The conventions proposal that follows from it is in [01-conventions-proposal.md](01-conventions-proposal.md).

## 1. Official repositories

| Repo | What it is | License | Notes |
|---|---|---|---|
| [anthropics/skills](https://github.com/anthropics/skills) | Anthropic's public Agent Skills (~20) | **Per skill** (`LICENSE.txt` in each folder; e.g. `skill-creator` is Apache-2.0) | No repo-level license. It is also a Claude Code plugin marketplace (`.claude-plugin/marketplace.json`). It has a `template/SKILL.md`, and the spec moved to agentskills.io. |
| [anthropics/claude-plugins-official](https://github.com/anthropics/claude-plugins-official) | Official Claude Code plugin directory | Apache-2.0 | `plugins/` (Anthropic) + `external_plugins/` (partners). Has `example-plugin`, `plugin-dev`, `hookify`, `skill-creator`. |
| [anthropics/knowledge-work-plugins](https://github.com/anthropics/knowledge-work-plugins) | Plugins for knowledge workers (Cowork / Claude) | Apache-2.0 | One folder per domain (engineering, product-management, productivity...). Has `cowork-plugin-management/create-cowork-plugin`. |
| [anthropics/claude-code](https://github.com/anthropics/claude-code) | The Claude Code CLI | n/a | Product repo; docs at code.claude.com. |
| [github/awesome-copilot](https://github.com/github/awesome-copilot) | Community Copilot customizations | MIT | ~475 skills, 226 agents, 196 instructions, 117 plugins, hooks, workflows. Validated with `npm run skill:validate` / `plugin:validate`. JSON schemas live in `.schemas/`. |
| [openai/plugins](https://github.com/openai/plugins) | Official Codex plugins (current) | none detected | `plugins/<name>/` with `.codex-plugin/plugin.json` + `skills/`. Repo-level catalog: `.agents/plugins/marketplace.json`. Has a `plugin-creator` skill in `.agents/skills/`. |
| [openai/skills](https://github.com/openai/skills) | Codex skills catalog | Per skill | **Deprecated** in favor of `openai/plugins`. Organized as `skills/.system` (built-in: `skill-creator`, `plugin-creator`, `skill-installer`), `.curated` and `.experimental`. |
| [openai/codex](https://github.com/openai/codex) | The Codex CLI | Apache-2.0 | Docs point to developers.openai.com (skills, AGENTS.md, config, slash commands). |
| [agentsmd/agents.md](https://github.com/agentsmd/agents.md) | The `AGENTS.md` open format | MIT | One instruction file that Codex, Copilot and others read. |

## 2. Shared standards (the good news)

- **Agent Skills open spec** ([agentskills.io/specification](https://agentskills.io/specification)) is shared by Claude, Codex and Copilot.
  - A skill is a folder with a required `SKILL.md`, plus optional `scripts/`, `references/` and `assets/`.
  - Required frontmatter: `name` (1–64 chars, lowercase letters, digits and hyphens; it must match the folder name) and `description` (1–1024 chars: what the skill does and when to use it).
  - Optional frontmatter: `license`, `compatibility` (≤500 chars), `metadata` (string map) and `allowed-tools` (experimental).
  - Progressive disclosure: only name and description load at startup, and the body loads on use. Keep the body under about 5000 tokens and under 500 lines, and keep file references one level deep.
- **AGENTS.md** is read by Codex and Copilot. Claude Code reads `CLAUDE.md`, so a `CLAUDE.md` that imports or points to `AGENTS.md` covers all three.
- **Plugin marketplaces are converging.** Codex reads a repo's `.agents/plugins/marketplace.json` and also, for compatibility, `.claude-plugin/marketplace.json`. One repo can therefore serve as a marketplace for both.
- **Portable plugin manifest.** Codex now describes a root `plugin.json` following the [Agent Plugins schema](https://agent-plugins.org/schemas/1.0.0/plugin.schema.json). `.codex-plugin/plugin.json` remains as a fallback. Claude Code uses `.claude-plugin/plugin.json`.

## 3. Asset types per ecosystem

| Asset | Claude Code | GitHub Copilot | OpenAI Codex |
|---|---|---|---|
| **Skill** | `.claude/skills/<n>/SKILL.md`, `~/.claude/skills/`, `<plugin>/skills/` | `.github/skills`, `.claude/skills`, `.agents/skills`; personal `~/.copilot/skills`, `~/.agents/skills` | `.agents/skills` (repo), plugin `skills/`; system skills built in *(exact user path: to verify, the docs page moved)* |
| **Plugin** | `.claude-plugin/plugin.json` + `commands/ agents/ skills/ hooks/ .mcp.json` | `plugin.json` (awesome-copilot format) | Root `plugin.json` (portable) or `.codex-plugin/plugin.json`; `skills/`, `mcp.json`, `hooks/hooks.json`, `assets/` |
| **Marketplace** | `.claude-plugin/marketplace.json` | n/a | `.agents/plugins/marketplace.json` (also reads `.claude-plugin/`) |
| **Slash command / prompt** | `.claude/commands/*.md` (legacy; skills now cover this) | `.github/prompts/*.prompt.md` | Slash commands (see Codex docs) |
| **Subagent / custom agent** | `.claude/agents/*.md` | `.github/agents/*.md` (awesome-copilot uses `*.agent.md`) | `agents/openai.yaml` inside a skill (UI metadata) |
| **Instructions** | `CLAUDE.md` | `.github/copilot-instructions.md`, `.github/instructions/*.instructions.md` (`applyTo:` glob), `AGENTS.md` | `AGENTS.md` |
| **Hooks** | `settings.json` `hooks` or plugin `hooks/hooks.json` | `.github/hooks/*.json` | Plugin `hooks/hooks.json` |
| **MCP config** | `.mcp.json` | `mcp.json` (varies by IDE) | `config.toml` / plugin `mcp.json` |
| **Output style** | plugin `output-styles` (e.g. `learning-output-style`) | n/a | n/a |

Claude Code also accepts **extra SKILL.md frontmatter**: `when_to_use`, `argument-hint`, `arguments`, `disable-model-invocation`, `user-invocable`, `allowed-tools`/`disallowed-tools`, `model`, `effort`, `context: fork`, `agent`, `hooks` and `paths`.
Claude Code ignores unknown fields, but **claude.ai uploads and the Skills API reject any field outside the six spec fields**. For portability, a skill should use only the spec fields, or keep Claude-only fields in a variant.

## 4. Verdicts for our first two skills

### Skill #1 `create-asset`: **Adapt / compose** (don't rebuild)

Existing assets that already cover the authoring part:

| Asset | Where | License | Covers |
|---|---|---|---|
| `skill-creator` | anthropics/skills | Apache-2.0 | Interview, draft, eval and description optimization; `quick_validate.py`, `package_skill.py` |
| `plugin-dev` plugin | claude-plugins-official | Apache-2.0 | Skills for skill, hook, agent, command, MCP and plugin-structure development; `/create-plugin`; agents `plugin-validator`, `skill-reviewer` |
| `hookify` | claude-plugins-official | Apache-2.0 | Generating hook rules from conversation |
| `skill-creator`, `plugin-creator` | openai/skills `.system`, openai/plugins | per skill | Codex-flavored skill and plugin scaffolding, marketplace.json entries |
| `agent-skills.instructions.md`, `gem-skill-creator.agent.md`, `npm run skill:create` | github/awesome-copilot | MIT | Copilot authoring guidance and scaffolding |

**The gap nobody fills:** the research step itself, meaning searching all three official sources for an existing or similar asset and recording *Exists / Adapt / Build new* with license and credit. Nothing applies *this* repo's conventions and catalog either.

**Decision proposed:** `create-asset` is a thin orchestrator.
1. Classify the request (asset type and target ecosystems).
2. **Research**: search the sources in §1 (GitHub code search / tree listing via `gh`), then report candidates with licenses.
3. **Author**: hand off to `skill-creator` / `plugin-dev` (or follow their guidance) instead of rewriting it.
4. Apply our conventions, write the asset README with the verdict and credits, and update the catalog.

### Skill #2 `bootstrap-project`: **Build new**, borrowing pieces

| Related asset | Where | Why it isn't enough |
|---|---|---|
| `notion`, `github`, `atlassian-rovo`, `linear` plugins | openai/plugins | Connectors and skills for each tool separately, with no cross-tool setup |
| `meta-agentic-project-scaffold.agent.md` | awesome-copilot | Only pulls awesome-copilot files into a repo |
| `atlassian-requirements-to-jira.agent.md`, `github-issues`, `create-github-issues-*` skills, `project-planning` plugin | awesome-copilot | Backlog creation only, in one tool |
| `sprint-planning`, `roadmap-update` | knowledge-work-plugins/product-management | Planning, not setup |
| `project-artifact` | claude-plugins-official | Status page, not setup |

**Lessons from setting up this project by hand (2026-12-10)**, which the skill must handle:
- `gh repo create --source . --push` creates and pushes the repo in one step.
- **The Atlassian MCP connector cannot create Jira projects**, only issues, epics and boards. Creating a project needs the browser (Jira's *Create space → Kanban → Team-managed* wizard) or a manual step by the user. After that, epics and tasks go through the connector.
- The browser may need a sign-in (Google SSO for Atlassian) that only the user can complete.
- In Notion, create a page, then an inline database (Status, Phase, Type, Jira URL), then the task rows. Cross-link last, once all URLs are known.
- Always confirm names, visibility and keys before any external create, and check for existing repos and project keys first.

## 5. Licensing rules for this repo

- Before adapting anything, read **that asset's own** `LICENSE.txt`. Some Anthropic skills (e.g. the document skills) are source-available, not open source.
- Apache-2.0 and MIT content can be adapted. Keep the license notice and credit the source in the asset README.
- Prefer **referencing or installing** upstream assets (marketplace entries, install instructions) over copying them.

## 6. Open questions

1. Confirm the exact Codex user-level skill path (the docs page moved to `learn.chatgpt.com/docs/build-skills`).
2. Should this repo publish a **marketplace** (`.claude-plugin/marketplace.json` + `.agents/plugins/marketplace.json`) from day one, or only once there are a few assets?
3. Should commands be kept as their own folder, or folded into skills (Claude has moved commands into skills, and Copilot prompt files overlap)?
