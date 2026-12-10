# Notion updates

## Find the task row
- Query `notion_roadmap` (a `collection://` data source) for rows whose **Jira** (URL) property ends with `/browse/<KEY>`.
  Database-query tools usually take a SQL `WHERE "Jira" LIKE '%/browse/ALT-12'`. Other tools take a filter on the URL property with `ends_with`.
- Watch out: `ALT-1` must not match `ALT-12`. Match the whole URL ending, not a substring.
- If no row matches, look for a row title that contains the key. If that fails too, report "no row" and don't create one unless the user asks.

## Properties to set
| Page | Property (by type) | Value |
|---|---|---|
| Task row | status-type `Status` | `Done`, or the status in the group named "complete" |
| Task row | date-type `Done`, `Completed` or `Merged` (if one exists) | the merge date |
| Task row | URL-type `PR` (if one exists) | the PR URL |
| Project row | `Status` | `In progress` if it was `Not started`. `Done` only when every roadmap row is Done **and** `ongoing` isn't `yes` |
| Project row | `End date` (if it exists) | the merge date, only when the Status becomes Done |

Use the option names the schema actually has. Fetch the data source first, and never add options or columns.

## Progress
If the project row has a number or percent property such as `Progress`, set it to done rows ÷ total rows.
Otherwise, mention the count only in the plan and the report.
