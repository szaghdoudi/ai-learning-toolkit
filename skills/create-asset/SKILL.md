---
name: create-asset
description: Creates a new AI-agent asset (skill, plugin, hook, subagent, instruction file or MCP config) for Claude Code, OpenAI Codex or GitHub Copilot, research-first. Before building anything it searches the official Anthropic, OpenAI and GitHub repositories for an existing or similar asset, reports a verdict (Exists, Adapt or Build new) with licenses, then builds or adapts the asset following the target repository's conventions. Use when the user asks to create, write, scaffold or add a skill, plugin, hook, agent, command, prompt, instruction file or MCP config, or asks whether one already exists.
license: MIT
compatibility: Needs the GitHub CLI (gh) logged in, git and Python 3. Works in Claude Code, Codex and Copilot agents with shell access.
metadata:
  ecosystems: "claude,codex,copilot"
  verdict: "adapt"
  source: "https://github.com/anthropics/skills/tree/main/skills/skill-creator"
  jira: "ALT-8"
---

# Create asset (research-first)

Build agent assets without reinventing what official repositories already ship.
Follow the five steps in order, and don't write asset files before step 3 is agreed with the user.

## 1. Clarify the request

Pin down, asking only for what you can't infer:
- **What** it should do and **when** it should trigger (one or two sentences).
- **Asset type**: skill (default; also covers slash commands and prompts), plugin, hook, subagent, instruction file or MCP config. See `references/asset-types.md` for where each tool expects each type.
- **Target ecosystems**: Claude Code, Codex, Copilot (default: all three).
- **Destination**: in this toolkit repo, `skills/<name>/` etc. (see the repo's CONTRIBUTING.md); otherwise the user's project or personal folder.

Choose a kebab-case name (1–64 chars, `a-z0-9-`).

## 2. Research the official sources

Run the search script with 2–5 keywords taken from the request (names, verbs, tools):

```bash
python scripts/search_official.py <keyword> [<keyword> ...]
```

It lists matching skills, plugins, agents, hooks and instruction files across the repos in `references/sources.md`, with links.
Then:
- Open the 2–4 most relevant hits (`gh api repos/<owner>/<repo>/contents/<path> -H "Accept: application/vnd.github.raw"`) and read what they actually do.
- For each one you would reuse, read **its own** LICENSE file (per skill for `anthropics/skills` and `openai/skills`; per repo otherwise). Source-available or unlicensed content can be referenced but not copied.
- If the script finds nothing, also try `gh search code "<keyword>" --filename SKILL.md` and synonyms before concluding.

## 3. Report the verdict and agree on a plan

Present a short table (candidate, repo, license, fit) and one verdict:

| Verdict | Meaning | What you do next |
|---|---|---|
| **Exists** | An official asset already does it | Give install steps for each target tool, and optionally add a catalog entry pointing to it. Build nothing. |
| **Adapt** | Something close exists under a reusable license | Build on it: keep the license notice, credit it, and change only what's needed. |
| **Build new** | Nothing suitable | Build from the templates, borrowing structure ideas from the closest hits. |

**Stop and wait for the user to confirm** the verdict and the plan.

## 4. Build

- If an authoring helper is installed, use it rather than duplicating it: Anthropic `skill-creator` (skills, with evals) or `plugin-dev` (plugins, hooks, agents, commands) in Claude Code, `$skill-creator` / `$plugin-creator` in Codex, `npm run skill:create` in an awesome-copilot clone.
- Otherwise, start from `templates/SKILL.md` and `templates/ASSET_README.md` in the toolkit repo.
- Skill rules (open Agent Skills spec):
  - Frontmatter uses only `name`, `description`, `license`, `compatibility`, `metadata` and `allowed-tools`.
  - `name` must equal the folder name.
  - `description` (≤1024 chars) says what the skill does and when to use it.
  - Keep the body under 500 lines and move detail to `references/`, linked one level deep.
  - In this repo, `metadata` also carries `ecosystems`, `verdict`, `source` and `jira`.
- The asset README records the research table, the verdict, install steps for each tool, and credits.

## 5. Validate and register

```bash
python scripts/validate_skill.py <path-to-skill-folder>
```

Fix every error. Then, in this toolkit repo:
- Add a row to `catalog.md`.
- Add the skill path to `.claude-plugin/marketplace.json`.
- Commit with the Jira key in the message.

Tell the user what was created, where, and how to install it in each tool.
