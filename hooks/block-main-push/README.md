# block-main-push

**Type:** hook
**Ecosystems:** Claude Code
**Jira:** ALT-15

## Purpose

Refuses `git commit` and `git push` to the default branch when Claude Code runs them, so work goes through a feature
branch and a PR. It also refuses to merge PRs: only the user merges. Claude sees the reason and the way forward. Your own terminal is not affected.

Protected: `main`, `master`, and the branch `origin/HEAD` points to.

| Refused | Goes through |
|---|---|
| `git commit` or `git push` while on `main` | The same on a feature branch |
| `git push origin main`, `HEAD:main`, `--delete main` from any branch | `git switch -c feature/x && git commit ...` from `main` |
| `gh pr merge`, and the same through `gh api` | `gh pr create`, `gh pr view`, `gh pr ready` |
| `git push --all`, `--mirror` | `git push --tags`, `--dry-run` |
| `cd ../other-repo && git push` when that repo is on `main` | The first commit and first push of a new repository |

## Known limits

This is a guard against mistakes, not a security boundary. Only branch protection on GitHub blocks everything. Not covered:
- commands inside a script file, a git alias, or another program (`npm run release`)
- branch names held in a variable: the hook assumes the current branch
- merges made without `gh`: `curl`, a browser or a GitHub MCP server
- GitHub Copilot and Codex, which don't run Claude Code plugins

If the folder depends on a variable (`cd "$DIR" && git push`), the command is refused: use a literal path.

## Research verdict

**Build new**: no official hook checks the current branch.

| Candidate | Repo | License | Notes |
|---|---|---|---|
| [tool-guardian](https://github.com/github/awesome-copilot/tree/main/hooks/tool-guardian) | github/awesome-copilot | MIT | Copilot hook. Blocks only forced pushes to main/master |
| [hookify](https://github.com/anthropics/claude-plugins-official/tree/main/plugins/hookify) | anthropics/claude-plugins-official | Apache-2.0 | Matches the command text only, so a plain `git push` on `main` goes through. Rules are set per project |

## Install

Needs `git` and Node.js on the PATH. If Node.js is missing, the hook can't run and nothing is refused.

```
/plugin marketplace add szaghdoudi/ai-learning-toolkit
/plugin install block-main-push@ai-learning-toolkit
```

To turn it off in one project, set this in its `.claude/settings.json`:

```json
{ "enabledPlugins": { "block-main-push@ai-learning-toolkit": false } }
```

## Test

```bash
node --test hooks/block-main-push/block-main-push.test.js
```

## Credits and license

Original work, MIT (repository license). Hook format: [Claude Code hooks](https://code.claude.com/docs/en/hooks).
