---
name: bootstrap-project
description: Sets up a new project across GitHub, Jira and Notion in one pass and cross-links them. It creates a GitHub repository with a starter structure, a Jira project with epics and backlog tasks, and a Notion project page with a roadmap database, then puts each tool's links in the others. It checks what already exists first and confirms the full plan before creating anything. Use when the user wants to start, create, bootstrap, kick off or set up a new project, repo or workspace in GitHub, Jira and/or Notion, or to connect an existing repo to Jira and Notion.
license: MIT
compatibility: Needs the GitHub CLI (gh) logged in, git and Python 3, plus Atlassian (Jira) and Notion MCP connectors for those parts. Creating a Jira project also needs a browser tool or a manual step, because the Atlassian connector cannot create projects.
metadata:
  ecosystems: "claude,codex,copilot"
  verdict: "build"
  source: ""
  jira: "ALT-9"
---

# Bootstrap project (GitHub + Jira + Notion)

Each part is optional: run only the tools the user wants.
**Never create, push or publish anything before the user has confirmed the plan in step 3.**
Re-running the skill must not duplicate anything. Every create step first checks whether the thing already exists, and reuses it if so.

## 1. Gather inputs

Ask in one message for anything you can't infer. Offer the defaults:

| Input | Default |
|---|---|
| Project name | (required), e.g. "AI Learning Toolkit" |
| Slug (repo name) | kebab-case of the name |
| One-line description and goals/phases | (ask; used for README, epics and Notion) |
| GitHub owner and visibility | the `gh` user, **private** unless the user says public |
| License | MIT (`none` allowed) |
| Jira site, project key and template | the only accessible site; key = initials (2–10 uppercase letters); team-managed Kanban |
| Notion location | the user's existing **Projects database**, if there is one (found in step 2). Otherwise a parent page they name, else a top-level private page. |

## 2. Preflight (read-only)

```bash
python scripts/preflight.py --name "<Project Name>" [--owner <gh-owner>] [--key <JIRAKEY>]
```

It checks `gh` auth and that the repo name is free, and suggests a Jira key. Then use the connectors to check:
- **Jira:** list the projects visible to the user (Atlassian connector) and make sure the key and name are free. If a project with the same name exists, propose reusing it.
- **Notion projects database:** search for a database whose title contains "Projects" and fetch its data source. If one exists, plan to create the project **as a row in it** (that's where the user's "My projects" views look), and map its fields (`references/notion.md`).
- **Notion:** search for the title and treat only an **exact title match** as existing (search also returns related pages). If one exists, propose reusing it.

If GitHub, Jira and Notion all exist already, the run becomes a **link check**: verify the cross-links from step 7, add only what's missing, and create nothing.
- **Browser:** if a Jira project must be created, check whether a browser tool is available.

## 3. Confirm the plan

Show exactly what will be created (template in `references/plan-template.md`): names, owner, visibility, Jira key and template, Notion location, the epics and tasks, and what is reused. **Wait for an explicit yes.**

## 4. GitHub

```bash
python scripts/scaffold_repo.py --name "<Project Name>" --slug <slug> --description "<desc>" \
  --license MIT --phases "Phase 0: ..." "Phase 1: ..." --out <parent-dir>
cd <parent-dir>/<slug> && git init -b main && git add -A && git commit -m "Initial scaffold"
gh repo create <owner>/<slug> --private|--public --description "<desc>" --source . --push
```

If the repo already exists, clone it instead and add only the missing files. Details are in `references/github.md`.

## 5. Jira

1. **Project:** the Atlassian connector cannot create projects. Use one of:
   - a browser tool on the user's Jira site: **Create space → Kanban → Use template → name, "Team-managed", key → Next → skip invite → Done** (steps in `references/jira.md`). If a sign-in page appears, ask the user to sign in themselves. Never type credentials.
   - or ask the user to create it with those steps, then continue.
2. Confirm it exists by listing its issue types through the connector.
3. Create **one Epic per phase**, then **Tasks with `parent` = epic key**. Put the GitHub URL in the first epic's description.

## 6. Notion

1. Create the project page (title, icon) with Overview, Links, Goals and Roadmap sections. If a Projects database was found, create the page **in that database's data source** and fill its fields (status, start date, owner/assignee). Otherwise create it under the parent the user named, or as a top-level private page.
2. Create an **inline database** "Roadmap" under it (schema in `references/notion.md`) and one row per Jira task, with its `Phase` and `Jira` URL.

## 7. Cross-link and report

- README "Project links": the Jira board URL and the Notion page URL. Commit and push.
- **Post-merge settings:** write `.claude/post-merge.md` in the repo (template: `references/post-merge-settings.md`) with the Jira site and key, the Notion project page and the Roadmap data source (`collection://...`). Commit it with the README. The [`post-merge`](../post-merge/) skill reads it later to update Jira and Notion after each merge. If the file already exists, fill in only the missing keys.
- Notion page "Links": the GitHub and Jira URLs.
- Jira: the GitHub and Notion URLs in the setup task's description.
- Report a short table of what was created or reused, with links, plus anything skipped and why.
