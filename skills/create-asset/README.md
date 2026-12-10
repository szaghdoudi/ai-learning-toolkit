# create-asset

**Type:** skill · **Ecosystems:** Claude Code · Codex · Copilot · **Jira:** [ALT-8](https://sofienezaghdoudi.atlassian.net/browse/ALT-8)

## Purpose

Creates agent assets (skills, plugins, hooks, subagents, instruction files, MCP configs) **research-first**.
Before building, it searches the official Anthropic, OpenAI and GitHub repos and reports **Exists / Adapt / Build new** with licenses.
It then builds or adapts the asset following this repo's conventions, validates it and registers it.

Files:
- `SKILL.md`: the 5-step workflow (clarify → research → verdict and plan, where it stops for confirmation → build → validate and register).
- `scripts/search_official.py`: lists existing assets that match keywords across the official repos (needs `gh`).
- `scripts/validate_skill.py`: checks the Agent Skills spec (errors) and this repo's conventions (warnings). Works with or without PyYAML.
- `references/sources.md`: the repos to search, what to look in, and licenses.
- `references/asset-types.md`: where Claude Code, Copilot and Codex expect each asset type.

## Research verdict: **Adapt / compose**

The research step was run on this skill itself (keywords `skill creator`, 2026-12-10):

| Candidate | Repo | License | Fit |
|---|---|---|---|
| `skill-creator` | anthropics/skills (also as a plugin in claude-plugins-official) | Apache-2.0 | Authoring and evals for skills; no cross-repo research step |
| `plugin-dev` | anthropics/claude-plugins-official | Apache-2.0 | Authoring for plugins, hooks, agents and commands |
| `skill-creator`, `plugin-creator` | openai/skills `.system`, openai/plugins | per skill | Codex authoring |
| `gem-skill-creator.agent.md`, `microsoft-skill-creator`, `agent-skills.instructions.md` | github/awesome-copilot | MIT | Copilot authoring guidance |

None of them searches the official repos before building or records a verdict with licenses, so that is what this skill adds.
For the authoring itself it **delegates** to the tools above when they're installed, and it copies no upstream code.

## Example run: research for Skill #2 (`bootstrap-project`)

```
$ python scripts/search_official.py bootstrap scaffold project jira notion github
## anthropics/claude-plugins-official  4 hit(s)   external_plugins/github, plugins/project-artifact, ...
## github/awesome-copilot             31 hit(s)   agents/meta-agentic-project-scaffold.agent.md,
                                                 agents/atlassian-requirements-to-jira.agent.md, plugins/project-planning, ...
## openai/plugins                      6 hit(s)   plugins/notion/skills/*, plugins/vercel/skills/bootstrap, ...
45 hit(s)
```

Verdict: **Build new.** Each hit covers a single tool (a Notion skill, GitHub issues, a Jira backlog) or only pulls files. None sets up a project across GitHub, Jira and Notion together.

## Install

- **Claude Code:** `/plugin marketplace add szaghdoudi/ai-learning-toolkit`, then install `toolkit-skills`. Or copy this folder to `~/.claude/skills/create-asset/`.
- **Codex:** copy to `.agents/skills/create-asset/` in your repo.
- **Copilot:** copy to `.github/skills/create-asset/` (repo) or `~/.copilot/skills/create-asset/`.

## Credits and license

MIT (this repo). The workflow is informed by Anthropic's `skill-creator` and `plugin-dev` (Apache-2.0), OpenAI's `skill-creator` / `plugin-creator`, and the open [Agent Skills spec](https://agentskills.io/specification). No code was copied.
