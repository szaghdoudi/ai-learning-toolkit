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

## Run 2: throwaway project (create path)

Pending confirmation (Checkpoint 4).
