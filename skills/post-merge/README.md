# post-merge

Once a story's code is merged, this skill updates **Jira** and **Notion** with the merge details and the new status.
It's the follow-on to [`bootstrap-project`](../bootstrap-project/), which writes the `.claude/post-merge.md` settings this skill reads.

**Example:** "ALT-12 is merged" or `/post-merge ALT-12`. The skill then:
1. Runs `scripts/merge_info.py ALT-12` to check the merge, either a merged PR or commits on `main`.
2. Plans the changes: ALT-12 to Done, a merge comment, the epic's progress, the Notion roadmap row to Done, and the project status.
3. Waits for your OK, applies the changes, and reports with links.

## Files
| Path | What it is |
|---|---|
| `SKILL.md` | The workflow (portable frontmatter) |
| `scripts/merge_info.py` | Read-only: finds the issue key, checks the merge, lists PRs, commits and files (JSON output) |
| `references/settings.md` | Format of `.claude/post-merge.md` |
| `references/notion.md` | How to find the task row and project row, and which properties to set |

## Research (create-asset, 2026-12-10)
| Candidate | Source | Verdict |
|---|---|---|
| Owner's personal `post-merge` skill | `~/.claude/skills/post-merge` (owner's own work) | **Adapted**: the workflow, the confirm-before-write rule and the comment format come from it |
| `status-report` | anthropics/knowledge-work-plugins (Apache-2.0) | Writes a status report; doesn't update trackers |
| `github-release`, `release-notes-showcase` | github/awesome-copilot (MIT) | Release notes only |
| `notion-*` skills | openai/plugins | Notion only, not tied to merges |

Changes from the personal version:
- **Spec-only frontmatter:** `argument-hint` is dropped. In Claude Code you can still pass the key as an argument.
- **New script:** `merge_info.py` collects the merge facts in a single read-only run.
- **Direct commits count as a merge:** for repos that push straight to `main`, commits on the default branch that mention the key count as merged.
- **Exact Notion lookup:** the roadmap row is found by its Jira URL instead of a broad search.
- **Project-level rule:** the project row goes to Done only when every roadmap row is Done.

## Triggering
The skill runs when you call it or describe a merge. Running it automatically on every merge would need a CI job or a scheduled agent, which isn't included yet.
