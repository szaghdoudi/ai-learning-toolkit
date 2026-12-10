# Phase 0: Conventions proposal

_Status: **approved 2026-12-10** (Checkpoint 1). Marketplace files added now. Jira: [ALT-7](https://sofienezaghdoudi.atlassian.net/browse/ALT-7). Based on [00-landscape.md](00-landscape.md)._

## Principles

1. **One format, three tools.** Use the open Agent Skills spec and `AGENTS.md` wherever possible, and add tool-specific files only where needed.
2. **Research first.** Every asset README records *Exists / Adapt / Build new* with links, licenses and credit.
3. **Reference before copying.** Point to upstream assets (or install them) instead of duplicating them.
4. **The repo is itself installable** as a plugin marketplace for Claude Code and Codex.

## Proposed layout

```
ai-learning-toolkit/
├── AGENTS.md                         # instructions for Codex/Copilot working on this repo
├── CLAUDE.md                         # "@AGENTS.md" + Claude-only notes
├── .claude-plugin/marketplace.json   # Claude Code marketplace (Codex reads it too)
├── .agents/plugins/marketplace.json  # Codex marketplace (added when the first plugin ships)
├── skills/<skill-name>/              # open-spec skills (portable, tool-neutral)
│   ├── SKILL.md
│   ├── README.md                     # research verdict, install, credits
│   ├── scripts/ references/ assets/  # optional
│   └── LICENSE.txt                   # only if it differs from the repo license
├── plugins/<plugin-name>/            # bundles of skills/agents/hooks/MCP
│   ├── plugin.json                   # portable manifest (agent-plugins schema)
│   ├── .claude-plugin/plugin.json    # Claude Code manifest
│   └── skills/ agents/ hooks/ mcp.json README.md
├── hooks/<hook-name>/                # hooks.json + script + README (per tool if formats differ)
├── agents/<agent-name>.agent.md      # subagents / custom agents
├── instructions/<topic>.instructions.md   # reusable instruction snippets (applyTo globs)
├── mcp/<server-name>/                # MCP configs + README
├── templates/                        # starters for each asset type
├── catalog.md                        # generated index of all assets
└── docs/research/                    # research notes, one per asset or topic
```

**Change from the current scaffold:** remove the `commands/` folder. Claude Code has moved commands into skills, and Copilot prompt files overlap with skills. A command becomes a skill (with `disable-model-invocation: true` in a Claude variant when it should run only when called).

## Naming and metadata

- Folder names are kebab-case and **identical to the skill `name`** (a spec requirement).
- `SKILL.md` frontmatter uses **only the six spec fields** (`name`, `description`, `license`, `compatibility`, `metadata`, `allowed-tools`), so the skill also works on claude.ai and through the Skills API.
- `metadata` keys we always set: `ecosystems` (e.g. `"claude,codex,copilot"`), `verdict` (`exists|adapt|build`), `source` (upstream URL, if any) and `jira` (issue key).
- `description` states **what** the skill does and **when** to use it, in the third person, within 1024 characters.
- The body stays under 500 lines, with detail moved to `references/`.

## Asset README (every asset)

Use `templates/ASSET_README.md`. Its sections are Purpose, Ecosystems, Research verdict (with links), Install (for each tool), Credits & license.

## Validation (Phase 1 or later)

- A small script (or reuse of `skill-creator/scripts/quick_validate.py`, Apache-2.0) checks name/folder match, field lengths and allowed fields.
- A GitHub Action runs it on every PR.
- `catalog.md` is regenerated from the frontmatter.

## Install story (target)

```powershell
# Claude Code
/plugin marketplace add szaghdoudi/ai-learning-toolkit
```

Codex reads the same repo through `.agents/plugins/marketplace.json` (or `.claude-plugin/` for compatibility). Copilot users copy or symlink `skills/<name>` into `.github/skills/` (or `~/.copilot/skills/`).

## Decisions needed

1. Approve the layout, including **removing `commands/`**.
2. Approve "spec-only frontmatter" for portability.
3. Add the marketplace files **now** or **at the first release**?
