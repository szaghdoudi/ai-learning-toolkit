# `.claude/post-merge.md` settings

One file per repository, at the repo root. `bootstrap-project` writes it when it sets up a project, and `post-merge` reads it.
Any line of `key: value` is a setting. Text after `#` is a comment.

```markdown
# Post-merge settings
jira: on                      # on | off
jira_site: example.atlassian.net
jira_project: ALT
jira_flow: In Progress -> Done   # optional: the statuses after merge; the last one is the target
notion: on                    # on | off
notion_project: https://www.notion.so/<project-page-id>      # project row/page, property "Status"
notion_roadmap: collection://<roadmap-data-source-id>        # task rows, matched by property "Jira"
ongoing: no                   # yes = long-running project: never propose closing it
notes: free text, e.g. "close epics only after the release"
```

| Key | Used for | If it's missing |
|---|---|---|
| `jira` / `notion` | Turns a tracker on or off | Ask the user |
| `jira_site` | The Atlassian cloudId (a hostname works) | The only accessible site |
| `jira_project` | Sanity check: the key's prefix must match | Skip the check |
| `jira_flow` | Target status after merge | The first transition into the Done category |
| `notion_project` | The project row whose Status is updated | Skip the project-level update |
| `ongoing` | `yes` stops the skill from proposing the project as Done (epics can still close) | `no` |
| `notion_roadmap` | The data source holding one row per task | Search Notion for the key (slower, less reliable) |
