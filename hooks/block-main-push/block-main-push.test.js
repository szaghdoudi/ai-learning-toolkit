// Run from the repo root: node --test hooks/block-main-push/block-main-push.test.js
"use strict";
const { test, before, after } = require("node:test");
const assert = require("node:assert");
const { spawnSync } = require("child_process");
const fs = require("fs");
const os = require("os");
const path = require("path");

const HOOK = path.join(__dirname, "block-main-push.js");
let tmp, onMain, onFeature, fresh, notRepo, trunk;

function sh(cwd, ...args) {
  const r = spawnSync("git", args, { cwd, encoding: "utf8" });
  assert.strictEqual(r.status, 0, `git ${args.join(" ")}: ${r.stderr}`);
}
function makeRepo(name, branch) {
  const bare = path.join(tmp, `${name}.git`);
  const dir = path.join(tmp, name);
  sh(tmp, "init", "-q", "--bare", "-b", branch, bare);
  sh(tmp, "init", "-q", "-b", branch, dir);
  for (const [k, v] of [["user.name", "t"], ["user.email", "t@example.com"], ["commit.gpgsign", "false"]]) sh(dir, "config", k, v);
  sh(dir, "remote", "add", "origin", bare);
  sh(dir, "commit", "-q", "--allow-empty", "-m", "init");
  sh(dir, "push", "-q", "-u", "origin", branch);
  sh(dir, "remote", "set-head", "origin", branch);
  return dir;
}
function run(cwd, command, tool = "Bash") {
  const input = JSON.stringify({ hook_event_name: "PreToolUse", tool_name: tool, tool_input: { command }, cwd });
  const r = spawnSync(process.execPath, [HOOK], { input, encoding: "utf8" });
  assert.strictEqual(r.status, 0, r.stderr);
  return r.stdout ? JSON.parse(r.stdout).hookSpecificOutput : null;
}
const denied = (cwd, cmd, tool) => assert.strictEqual(run(cwd, cmd, tool)?.permissionDecision, "deny", `should be refused: ${cmd}`);
const allowed = (cwd, cmd, tool) => assert.strictEqual(run(cwd, cmd, tool), null, `should go through: ${cmd}`);

before(() => {
  tmp = fs.mkdtempSync(path.join(os.tmpdir(), "bmp-"));
  onMain = makeRepo("on-main", "main");
  onFeature = makeRepo("on-feature", "main");
  sh(onFeature, "switch", "-q", "-c", "feature/ABC-1-x");
  trunk = makeRepo("on-trunk", "trunk");
  fresh = path.join(tmp, "fresh");
  sh(tmp, "init", "-q", "-b", "main", fresh);
  notRepo = path.join(tmp, "plain");
  fs.mkdirSync(notRepo);
});
after(() => fs.rmSync(tmp, { recursive: true, force: true }));

test("refuses commits and pushes while on main", () => {
  for (const c of [
    "git commit -m x", "git add . && git commit -q -F - <<'EOF'\nmessage\nEOF\ngit push 2>&1 | tail -2",
    "git push", "git push -u origin HEAD", "git push origin main", "git push --force origin main",
    "GIT_TRACE=1 git push", "git status; git push origin HEAD:main", "(git push)", "if true; then git push; fi",
    'bash -c "git push origin main"', "git push origin $(git branch --show-current)",
  ]) denied(onMain, c);
});

test("refuses pushes to main from a feature branch", () => {
  for (const c of [
    "git push origin main", "git push origin HEAD:main", "git push origin +HEAD:refs/heads/main", "git push origin :main",
    "git push origin --delete main", "git push --all", "git push --mirror", "git push origin 'refs/heads/*'",
    "git switch main && git commit -m x", "git checkout main && git push",
  ]) denied(onFeature, c);
});

test("lets feature branch work through", () => {
  for (const c of [
    "git commit -m 'fix push to main'", "git push", "git push -u origin HEAD", "git push -u origin feature/ABC-1-x",
    "git push --force-with-lease", "git push --tags", "git push -q -u origin HEAD 2>&1 | tail -2",
  ]) allowed(onFeature, c);
  allowed(onMain, "git switch -q -c feature/ABC-2 && git commit -m x && git push -u origin HEAD");
  allowed(onMain, "git checkout -b fix/y; git commit -m x");
});

test("a failed branch creation doesn't hide a commit on main", () => {
  sh(onMain, "branch", "taken");
  denied(onMain, "git switch -c taken; git commit -m x");
});

test("lets harmless commands through on main", () => {
  for (const c of [
    "git status", "git pull", "git log --oneline -5", "git push --dry-run", "git commit --dry-run", "git fetch origin main",
    "echo 'git push origin main'", "# git push origin main", "grep -rn 'git commit' .", "git checkout -- file.txt", "npm test",
    "cat > notes.md <<'EOF'\ngit push origin main\nEOF",
    "gh pr create --title x --body \"$(cat <<'EOF'\nIt's about \"git push\"\ngit push origin main\nEOF\n)\"",
  ]) allowed(onMain, c);
});

test("checks the repository the command really runs in", () => {
  const p = (d) => d.replace(/\\/g, "/");
  denied(notRepo, `cd "${p(onMain)}" && git commit -m x`);
  denied(notRepo, `git -C "${p(onMain)}" push`);
  allowed(onMain, `cd "${p(onFeature)}" && git commit -m x`);
  if (process.platform === "win32") {
    const msys = p(onMain).replace(/^([A-Za-z]):/, (_, d) => `/${d.toLowerCase()}`);
    denied(notRepo, `cd ${msys} && git push`);
    denied(notRepo, `cd "${onMain}" && git push`);
  }
  denied(onFeature, 'cd "$SOMEWHERE" && git push');
});

test("PowerShell commands", () => {
  denied(onMain, "git add .; if ($?) { git commit -m x }", "PowerShell");
  denied(onMain, "git commit -m @'\nit's a message\n'@; git push", "PowerShell");
  denied(onMain, "& 'C:\\Program Files\\Git\\cmd\\git.exe' push", "PowerShell");
  denied(notRepo, `Set-Location '${onMain}'; git push`, "PowerShell");
  allowed(onFeature, "git commit -m @'\ngit push origin main\n'@", "PowerShell");
});

test("refuses every way to merge a PR with gh", () => {
  for (const c of [
    "gh pr merge 1", "gh pr merge --squash --delete-branch", "gh pr merge 1 --auto", "gh -R o/r pr merge 1", "gh pr -R o/r merge 1",
    "GH_TOKEN=x gh pr merge", "gh pr view 1 && gh pr merge 1", "cd sub\ngh pr merge 1",
    "gh api -X PUT repos/o/r/pulls/1/merge", "gh api repos/o/r/pulls/1/merge --method=put", "gh api repos/o/r/merges -f base=main -f head=x",
    "gh api graphql -f query='mutation { mergePullRequest(input: {pullRequestId: \"x\"}) { clientMutationId } }'",
  ]) denied(onFeature, c);
  denied(notRepo, "& 'C:\\Program Files\\GitHub CLI\\gh.exe' pr merge 1", "PowerShell");
  assert.match(run(onFeature, "gh pr merge 1").permissionDecisionReason, /only the user merges/);
});

test("lets other gh commands through", () => {
  for (const c of [
    "gh pr create --title merge --body 'gh pr merge 1'", "gh pr view 1 --json mergeable", "gh pr list --search merge", "gh pr ready 1",
    "gh api repos/o/r/pulls/1/merge", "gh api repos/o/r/pulls/1", "gh pr merge --help",
  ]) allowed(onFeature, c);
});

test("a command right after a line break is checked", () => {
  denied(onMain, "echo x\ngit push");
});

test("a new repository can be initialised", () => {
  allowed(fresh, "git add . && git commit -m init");
  allowed(fresh, "git remote add origin https://example.com/x.git && git push -u origin main");
  allowed(notRepo, "git init -q && git commit -m init");
  denied(onMain, "git push https://example.com/x.git main");
});

test("a default branch with another name is protected", () => {
  denied(trunk, "git commit -m x");
  denied(trunk, "git push");
});

test("input it can't read is refused only for commits and pushes", () => {
  const raw = (input) => spawnSync(process.execPath, [HOOK], { input, encoding: "utf8" }).stdout;
  assert.match(raw("{bad git push"), /"deny"/);
  assert.strictEqual(raw("{bad git status"), "");
});
