# Jira details

## Creating the project (the connector can't)

Checked 2026-12-10 against the Atlassian MCP connector: it has operations for issues, epics, boards, versions and Confluence spaces, but **no "create Jira project"** operation.
Re-check with the connector's `discover` ("create a jira project") in case one has been added.

Browser steps (Jira Cloud, "spaces" UI):
1. Open `https://<site>.atlassian.net/jira/projects` and click **Create space**.
2. Pick **Kanban** (or Scrum), then **Use template**. The template cards may not be findable by text (accessibility lookup), so take a screenshot and click the card.
3. Name = project name; **How your space is managed** = Team-managed; Access = Open (or as asked); **Key** = the agreed key (Jira proposes one from the name, so overwrite it if it differs). Click **Next**.
4. Step 2 (work types, statuses, views): keep the defaults and click **Next**.
5. Step 3 (invite team): **I'll do this later**.
6. Step 4 (connect GitHub etc.): **Done**, without connecting anything. A connection is an OAuth grant, so only the user should do it.
7. The page lands on the new board. The board id is in the URL (`.../projects/<KEY>/boards/<id>`).

If a sign-in page appears (Atlassian or Google SSO), stop and ask the user to sign in in the browser pane. Then reload `/jira/projects`.
Decline optional cookies on the banner ("Only necessary").

## Verify and fill

- Verify: list the project's issue types (`listJiraProjectIssueTypesMetadata`, key `<KEY>`). It returns Epic, Story, Bug, Task and Subtask for team-managed software projects.
- Epics: `createJiraIssue` with `issueType: Epic`, summary "Phase N: …".
- Tasks: `createJiraIssue` with `issueType: Task` and `parent: <epic key>`.
- Status changes: `transitionJiraIssue` with `transitionName: "In Progress"` or `"Done"`.
- Board URL: `https://<site>.atlassian.net/jira/software/projects/<KEY>/boards/<id>`. The id appears after creation (also via `listJiraBoards`).
