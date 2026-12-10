---
name: post-merge
description: Wraps up a story or task after its code is merged. It checks the merge (a pull request or direct commits on the default branch), then updates Jira (status, merge comment, epic progress) and Notion (the task's roadmap row and the project's status) with links back to the code. It reads per-project settings from .claude/post-merge.md, which bootstrap-project writes, and proposes every change before making it. Use when the user says a story, ticket or task is finished, merged, shipped or done, or asks to update Jira or Notion after a merge. Accepts an optional issue key, such as ALT-12.
license: MIT
compatibility: Needs git and Python 3. GitHub merge checks use the GitHub CLI (gh) and fall back to git log. Jira and Notion updates need the Atlassian and Notion MCP connectors.
metadata:
  ecosystems: "claude,codex,copilot"
  verdict: "adapt"
  source: "owner's personal post-merge skill (~/.claude/skills/post-merge)"
  jira: "ALT-12"
---

# Post-merge wrap-up (Jira + Notion)

Goal: once code is merged, leave the project's trackers showing the true state of the work, with links back to the code.
**Never write to Jira or Notion before the user confirms the plan in step 4.**

## 1. Collect the facts (read-only)

Run from the repo root:

```bash
python scripts/merge_info.py [ISSUE-KEY]
```

It prints JSON with:
- `settings`: the parsed `.claude/post-merge.md`, or `null` if it's missing (format: `references/settings.md`).
- `key`: from the argument, else the branch, the last merged PRs or recent commits. `key_candidates` lists the others.
- `merged`: true if a merged PR **or** a commit on the default branch mentions the key. Direct commits count, since some projects push to `main`.
- `prs`, `commits`, `files_changed` and `merge_date`.

**If `settings` is null:** ask which trackers this project uses (Jira, Notion, both, or neither) and their IDs. Offer to save the answer to `.claude/post-merge.md`, and write it only if the user says yes.
**If `key_candidates` has more than one key:** ask which one.
**If `merged` is false:** stop. Report what was found, and continue only if the user explicitly says to.

## 2. Jira (only if `jira: on`)

With the Atlassian connector, using the `jira_site` from settings as the cloudId:
- Get the issue: status, type, parent epic and subtasks.
- List its transitions. Pick the target from `jira_flow` (the last status in it), or else the first transition into the Done category.
- If it has a parent epic, search `parent = <EPIC>` and count the children by status category, **counting this issue as done**.

If any subtasks are still open, don't move the issue: report them.

## 3. Notion (only if `notion: on`)

Find the pages directly. Don't search broadly unless settings give no IDs.
- **Task row:** query the `notion_roadmap` data source for the row whose Jira URL property ends with `/browse/<KEY>`. bootstrap-project creates one row per task with this URL. If none matches, look for a title that contains the key; if that fails too, report "no row" and don't create one.
- **Project row:** fetch `notion_project`, usually a row in the user's Projects database. Read its Status, and any progress or end-date properties.
- **Project status rule:** if the project is "Not started", propose "In progress".
  If settings have `ongoing: yes` (a long-running project, such as a toolkit that keeps growing), **never propose Done**; report the count of done rows instead.
  Otherwise, if every roadmap row will be Done after this update, propose Status → Done and End date → the merge date as a separate item that needs its own OK. In every other case, leave it unchanged.

Change only properties that already exist. Never change a schema. Details are in `references/notion.md`.

## 4. Propose, then confirm

Show one short plan covering only the trackers that are on:

```
ALT-12 "Build skill post-merge" — merged: PR #7 (abc1234, 2026-12-10)   [or: 3 commits on main]

Jira
  • ALT-12: In Progress → Done
  • Comment: merge summary + PR/commit links
  • Epic ALT-11: 1/1 done → propose Done (needs your OK)
Notion
  • Roadmap row "Skill post-merge": Status In progress → Done
  • Project "AI Learning Toolkit": stays In progress (6/7 rows done)
```

Wait for the user's go-ahead and apply only what they approve. Ask separately before closing an epic.

## 5. Apply

1. **Jira:** transition the issue, filling in any fields the transition screen requires (resolution) or asking for them. Then add the comment:
   ```
   Merged ✅ <PR link or "commits on <branch>"> (<sha7>, <date>)
   Changes:
   - <3–6 bullets from the PR body, the commits and files_changed>
   Tests: <what was run or added, CI status>
   Follow-ups: <open points, or "none">
   ```
   Transition the epic only if all its children are done and the user approved it.
2. **Notion:** update the roadmap row's Status, and set its Done or merge date if that property exists. Then update the project row as proposed. If the project page has a changelog section, append one line to it and never rewrite existing content.

## 6. Report

List what changed, with links, plus what was skipped and why, and any follow-ups. Offer to delete the merged local branch (`git branch -d`), but only do it if asked.

## Rules

- No writes before step 4's confirmation. Never touch a tracker that is `off`.
- Never transition an issue whose code isn't merged, unless the user explicitly overrides that.
- If a write fails, report the error. Don't retry with guessed values, and never claim a write succeeded unless the tool confirmed it.
- If a connector isn't authorized, do the rest and tell the user which connector to connect.
