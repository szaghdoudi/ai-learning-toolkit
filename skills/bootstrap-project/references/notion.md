# Notion details

1. **Page:** create it with title = project name, an icon, and sections Overview / Links / Goals / Roadmap.
   With no parent named, create a private top-level page. Otherwise use the parent page the user names.
2. **Roadmap database:** inline under the page (`is_inline: true`), with this schema:

```sql
CREATE TABLE ("Name" TITLE,
  "Status" STATUS('Not started':gray:to_do, 'In progress':blue:in_progress, 'Done':green:complete),
  "Phase" SELECT('Phase 0':gray, 'Phase 1':blue, 'Phase 2':purple, 'Phase 3':green),
  "Type" SELECT('Research':yellow, 'Feature':blue, 'Setup':gray),
  "Jira" URL,
  "ID" UNIQUE_ID PREFIX '<KEY>-TASK')
```

   Unique-ID prefixes must be unique in the workspace, so derive the prefix from the Jira key.
3. **Rows:** one per Jira task, created through the database's data source with `Name`, `Phase`, `Type`, `Status` and `Jira` = the issue URL.
4. **Links:** once all URLs are known, replace the placeholders in the page's Links section.
