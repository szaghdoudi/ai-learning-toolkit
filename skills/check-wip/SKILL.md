---
name: check-wip
description: Checks that all work in progress is linked to a Jira ticket whose status is In Progress. It collects uncommitted changes, unmerged branches, worktrees, open pull requests and In progress rows in the Notion roadmap, compares them with Jira, and reports work without a ticket, tickets in the wrong status and tickets with no visible work. It proposes fixes and changes nothing without approval. Use before starting a new task, story or feature, or when the user asks to check work in progress, find work without a ticket, or check that Jira matches the code. Accepts an optional issue key, such as ALT-13.
license: MIT
compatibility: Needs git and Python 3.9+. Open PR checks use the GitHub CLI (gh). Jira and Notion checks need the Atlassian and Notion MCP connectors.
metadata:
  ecosystems: "claude,codex,copilot"
  verdict: "build"
  source: "settings format and key detection from skills/post-merge"
  jira: "ALT-13"
---

# Check work in progress against Jira

Goal: every piece of work in progress has a Jira ticket, and that ticket is In Progress.
**Never write to Jira or Notion before the user approves the fix.**

## Choose the mode

- **Starting a task** (the user asks for new work, or this skill runs because of a project rule): check only that task. Go to step 1, then "Starting a task".
- **Full check** (the user asks to check everything): follow steps 1 to 5.

## 1. Collect the facts (read-only)

Run this skill's script from the root of the repository being checked:

```bash
python <skill-folder>/scripts/wip_info.py
```

It prints JSON with:
- `settings`: the parsed `.claude/post-merge.md`, or `null` if it's missing. The `post-merge` skill documents the format. This skill uses `jira`, `jira_site`, `jira_project`, `notion` and `notion_roadmap`.
- `items`: each piece of work (`uncommitted`, `unpushed_commit`, `branch` or `pr`) with the `keys` it mentions.
- `keys` and `without_key`: summaries of `items`.
- `warnings`: what couldn't be checked. Repeat these in the report.

**If `settings` is null:** ask for the Jira site and project key.
**If `jira` is off:** say the project doesn't use Jira and stop.

## Starting a task

1. Find the ticket: the key the user gave, else the key of the current branch if it's the same task, else search the project's open tickets for a matching summary.
2. Act on the result:
   - **In Progress:** say so in one line and start the work.
   - **To Do:** propose moving it to In Progress.
   - **Done:** ask whether to reopen it or create a new ticket.
   - **No ticket:** propose a summary and issue type for a new one, created and moved to In Progress.
3. If the user declines, do the work anyway and mention once that it has no In Progress ticket.

If the user's request already asks for the ticket to be created or moved, that is the approval.
Skip the check for questions, reviews and other requests that change no files.

## 2. Read Jira

With the Atlassian connector, using `jira_site` as the cloudId, run two searches and read every page of results:
- `key in (<keys>)`, for the tickets the work mentions. If Jira rejects the search because a key doesn't exist, look the keys up one by one.
- `project = <jira_project> AND statusCategory = "In Progress"`, for the tickets that claim to be in progress.

Judge by **status category**, not name: "In Review" and "In Development" also count as In Progress.

## 3. Read Notion (only if `notion: on`)

Query the `notion_roadmap` data source for rows whose Status is in the "in progress" group. Take the key from the end of each row's Jira URL (`/browse/<KEY>`).
Then find the rows for the tickets from step 2, to compare the two statuses. Match the whole URL ending, so `ALT-1` doesn't match `ALT-13`.

## 4. Compare and report

| Finding | Proposed fix |
|---|---|
| Work or Notion row with no key | Link it to an existing ticket, or create one |
| Key that doesn't exist in Jira | Ask for the right key |
| Work whose ticket is To Do | Move the ticket to In Progress |
| Work whose ticket is Done | Reopen it, use another ticket, or clean up the leftover branch |
| In Progress ticket with no work found | Possibly stale: ask. Never propose a status yourself |
| Notion and Jira disagree | Update the one that doesn't match the actual work |

Reading the facts correctly:
- An item with several keys is fine if at least one is In Progress. Mention the others only if they look wrong.
- Uncommitted changes on the default branch have no key to read. Use the conversation and the changed files to suggest one, and label it as a guess.
- A branch, its PR and its uncommitted changes are one piece of work. Report them together.
- Don't report epics as stale, or tickets whose work may not be in this repository (research, design). Name the assignee when a ticket or branch belongs to someone else.

Show one short report:

```
Work in progress: 3 items, 1 OK, 2 to fix

OK
  • ALT-13 In Progress: branch ALT-13-check-wip, PR #8
To fix
  1. Branch "fix-links" has no ticket → create Task "Fix broken links" and move it to In Progress
  2. ALT-14 is To Do but has uncommitted changes → move it to In Progress
Not checked: open PRs (GitHub CLI not logged in)
```

If everything matches, say so in one line. Never say that if something couldn't be checked.

## 5. Apply the approved fixes

Wait for the user's go-ahead and apply only what they approve:
- **Jira:** create or transition the ticket. Search for a similar open ticket before creating one.
- **Notion:** change only the Status of existing rows. Never change the schema or create rows unless asked.
- **Git:** never rename, delete or rewrite branches or commits. Suggest the command instead.

Report what changed, with links. If a write fails, report the error and don't retry with guessed values.
If a connector isn't authorized, report the git facts and say which connector to connect.
