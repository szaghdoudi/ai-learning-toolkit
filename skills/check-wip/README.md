# check-wip

**Type:** skill
**Ecosystems:** Claude Code · Codex · Copilot
**Jira:** ALT-13

## Purpose

Checks that all work in progress is linked to a Jira ticket whose status is In Progress.
It covers the time between [`bootstrap-project`](../bootstrap-project/), which sets up the trackers, and [`post-merge`](../post-merge/), which updates them after a merge.

- **Before a task:** "let's build X" checks that X has a ticket and that it's In Progress.
- **Full check:** "check my work in progress" or `/check-wip` compares git, GitHub, Jira and Notion.

It proposes fixes and changes nothing until you approve.

## Files

| Path | What it is |
|---|---|
| `SKILL.md` | The workflow (portable frontmatter) |
| `scripts/wip_info.py` | Read-only: lists uncommitted changes, unpushed commits, unmerged branches and open PRs with their issue keys (JSON output) |

Settings come from `.claude/post-merge.md`; the format is in [post-merge's settings reference](../post-merge/references/settings.md).

## Research verdict (create-asset, 2026-12-12)

**Build new**: no asset found in the official repos compares work in progress with Jira statuses.

| Candidate | Repo | License | Notes |
|---|---|---|---|
| `standup` | [anthropics/knowledge-work-plugins](https://github.com/anthropics/knowledge-work-plugins/tree/HEAD/engineering/skills/standup) | Apache-2.0 | Summarises commits and ticket moves; doesn't look for mismatches |
| `Git::Hooks::CheckJira` | [MetaCPAN](https://metacpan.org/pod/release/GNUSTAVO/Git-Hooks-2.5.0/lib/Git/Hooks/CheckJira.pm) | Not checked (nothing copied) | Perl git hook that requires Jira keys in commits; not an agent skill |
| `post-merge` | this repo | MIT | Runs after the merge; its settings format and key detection are reused |

## Install

- **Claude Code:** `/plugin marketplace add szaghdoudi/ai-learning-toolkit`, or copy to `~/.claude/skills/check-wip/`
- **Codex:** copy to `.agents/skills/check-wip/`
- **Copilot:** copy to `.github/skills/check-wip/` or `~/.copilot/skills/check-wip/`

## Running it before every task

A skill runs only when it's called or when a request matches its description. To make the check a habit, add this rule to the project's `AGENTS.md` or `CLAUDE.md`:

```markdown
Before starting work that changes files, use the `check-wip` skill to confirm the task has a Jira
ticket with status In Progress. If it doesn't, propose the fix first.
```

This is an instruction, not a guarantee. Blocking work without a ticket would need a hook, which isn't included.

## Limits

- Work that isn't in git, GitHub or the Notion roadmap isn't seen.
- Stashes aren't checked.
- Without `jira_project` in the settings, text such as `UTF-8` can look like an issue key.

## Credits and license

MIT. No upstream content was copied. The key detection and settings parsing are adapted from this repo's `post-merge` skill.
