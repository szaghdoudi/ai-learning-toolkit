# GitHub details

- Auth check: `gh auth status`. The token needs the `repo` scope (and `workflow` to push Actions files).
- Existence check: `gh repo view <owner>/<slug>` exits non-zero when the repo doesn't exist.
- Create and push in one step: `gh repo create <owner>/<slug> --private --source . --push --description "..."`.
- Existing repo: `gh repo clone <owner>/<slug>`, add only the missing scaffold files, and commit "Add project links".
- Optional extras (only if asked): labels (`gh label create`), issue templates in `.github/ISSUE_TEMPLATE/`, branch protection.
- Don't install the Jira GitHub app or other integrations without the user's own approval: that is an OAuth grant.
