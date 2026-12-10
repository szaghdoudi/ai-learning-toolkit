# Phase 3: Dogfooding bootstrap-project

_Jira: [ALT-10](https://sofienezaghdoudi.atlassian.net/browse/ALT-10)_

## Run 1: on this project (reuse path), 2026-12-10

These are steps 1–2 of `skills/bootstrap-project/SKILL.md`, run read-only on "AI Learning Toolkit":

| Check | Result | Action the skill takes |
|---|---|---|
| `preflight.py --name "AI Learning Toolkit" --key ALT` | repo `szaghdoudi/ai-learning-toolkit` exists; key ALT valid; no blockers | reuse |
| Jira: list projects matching "ALT" | `ALT`, "AI Learning Toolkit" exists | reuse |
| Notion: search "AI Learning Toolkit" | exact page match, plus related pages (Roadmap rows and an unrelated "AI Software Factory") | reuse the exact match |
| `scaffold_repo.py` on a copy of the clone | 4 files skipped; only `docs/README.md` would be added | (optional) |
| Cross-links | README → Jira and Notion; Notion page → GitHub and Jira; ALT-5 → GitHub and Notion | nothing missing |

**Result:** nothing would be duplicated, and the run reduces to a link check. ✅

**Fixes applied to the skill:**
- Treat only an **exact Notion title match** as existing (search also returns related pages).
- When all three tools already exist, the run is a **link check** that creates nothing.

## Run 2: throwaway project (create path), 2026-12-10

Confirmed at Checkpoint 4, then every step of `SKILL.md` was run for "Bootstrap Test Sandbox":

| Step | Result |
|---|---|
| Preflight | slug `bootstrap-test-sandbox` free, key `BTS` free; no exact Notion match (search returned only unrelated pages) |
| GitHub | `scaffold_repo.py` → 5 files; `gh repo create --private --source . --push` → [szaghdoudi/bootstrap-test-sandbox](https://github.com/szaghdoudi/bootstrap-test-sandbox) (PRIVATE) |
| Jira project | browser wizard exactly as in `references/jira.md`: Kanban → Team-managed → key BTS → skip invite → Done (no apps connected). Verified through the connector (Epic, Story, Bug, Task, Subtask). Board id 7 read from the URL after Done. |
| Jira issues | epics BTS-1 (Phase 0: Setup) and BTS-2 (Phase 1: Build); tasks BTS-3 (parent BTS-1) and BTS-4 (parent BTS-2) |
| Notion | page "Bootstrap Test Sandbox" + inline Roadmap database (prefix `BTS-TASK`) + 2 rows with Jira URLs |
| Cross-links | README → Jira board and Notion; Notion page → GitHub and Jira; BTS-3 → GitHub and Notion; BTS-3 marked Done |

**Result:** the create path works end to end. ✅ The one manual dependency is that the browser must already be signed in to Atlassian (it was, from the earlier setup).

**Fix applied:** in the space-template picker, the Kanban card isn't exposed as text to accessibility lookups, so it had to be clicked from a screenshot. This is now noted in `references/jira.md`.

**Cleanup (2026-12-10, confirmed by the owner):**
- GitHub repo **archived**, not deleted: deleting needs the `delete_repo` scope, which the `gh` token doesn't have.
- Jira project BTS **moved to trash** from Space settings → More options → Move to trash. A Jira admin can restore it.
- Notion page **moved to trash** (restorable).
- Local scaffold folder removed.

## Follow-up: the Notion page didn't show under "My projects" (2026-12-10)

The skill created the project as a **top-level private page**, but the owner's workspace has a **Projects database** (Notion's Projects template), and "My projects" lists only its rows.
- **Fixed for this project:** the page was moved into the Projects database (content and Roadmap intact) with Status = In progress, Start date = 2026-12-10, Assignee = owner, Priority = Medium.
- **Fixed in the skill:** preflight now looks for an existing Projects database, and the page is created as a row in it, with its fields mapped (`references/notion.md`).
