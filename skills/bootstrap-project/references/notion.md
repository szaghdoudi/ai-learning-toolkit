# Notion details

1. **Page:** create it with title = project name, an icon, and sections Overview / Links / Goals / Roadmap.
   - **Prefer the user's existing Projects database.** Many workspaces use Notion's Projects template, and views like "My projects" list only its rows. Find it with a search for "Projects" (type database), fetch its `collection://` data source, and create the page with that data source as parent.
   - Map the fields by type, not by exact name. In the standard template these are: title (`Project name`), `Status` = In progress, `Start date` = today, `Assignee` = the connected user (from the connector's "get self"), and `Priority` if the user gave one. Leave the other fields empty.
   - If there is no Projects database, use the parent page the user names, or else a private top-level page. Tell the user it won't appear in any project views.
   - To fix an existing standalone page, move it into the data source (move pages with `missing_properties: omit`), then set the fields. Its content and inline databases move with it. It inherits the database's sharing, so mention that to the user first.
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
