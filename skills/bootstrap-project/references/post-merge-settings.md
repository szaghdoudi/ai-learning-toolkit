# Template: `.claude/post-merge.md`

Write this file at the repo root in step 7. Replace the `<...>` values and turn off (`off`) any tool that was skipped.
The [`post-merge`](../../post-merge/) skill reads it, and its format is documented in `post-merge/references/settings.md`.

```markdown
# Post-merge settings (written by bootstrap-project)
jira: on
jira_site: <site>.atlassian.net
jira_project: <KEY>
notion: on
notion_project: <Notion project page URL>
notion_roadmap: collection://<Roadmap data source id>
ongoing: no        # yes for a long-running project that should never be closed automatically
notes:
```
