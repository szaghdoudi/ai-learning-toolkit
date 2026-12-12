# AGENTS.md

Instructions for AI coding agents (Codex, Copilot, Claude Code and others) working in this repository.

## What this repo is

A collection of reusable AI-agent assets (skills, plugins, hooks, agents, instructions, MCP configs)
for Claude Code, OpenAI Codex and GitHub Copilot. Conventions are in [CONTRIBUTING.md](CONTRIBUTING.md).

## Rules

1. **Research before you build.** Before creating any asset, search the official repos listed in
   [docs/research/00-landscape.md](docs/research/00-landscape.md) and record the verdict
   (Exists / Adapt / Build new) with links and licenses in the asset README.
   Use the `create-asset` skill (`skills/create-asset/`) for this.
2. Skills follow the open Agent Skills spec: the folder name equals `name`, and frontmatter uses only
   `name`, `description`, `license`, `compatibility`, `metadata`, `allowed-tools`.
3. Validate skills with `python skills/create-asset/scripts/validate_skill.py skills/<name>`.
4. Add every new asset to `catalog.md` and, for skills, to `.claude-plugin/marketplace.json`.
5. Never copy upstream content without checking its own LICENSE file. Credit every source.
6. Track work in Jira project **ALT** (https://sofienezaghdoudi.atlassian.net/browse/ALT) and put the
   issue key in `metadata.jira` and in commit messages.
7. Before starting work that changes files, use the `check-wip` skill (`skills/check-wip/`) to confirm the
   task has a Jira ticket with status In Progress. If it doesn't, propose the fix first.
8. Never commit or push to `main`. Work on `feature/<KEY>-<slug>`, open a PR, give its link, then stop.
   Never merge a PR, even if the user approves it: only the user merges. The ticket is done only once its PR is merged.
