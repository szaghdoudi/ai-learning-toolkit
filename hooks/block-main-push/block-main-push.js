#!/usr/bin/env node
// Claude Code PreToolUse hook: refuses commits and pushes to the default branch, and merging PRs.
// Reads the tool call as JSON on stdin. Prints a "deny" decision, or nothing to let the call through.
"use strict";

const { spawnSync } = require("child_process");
const fs = require("fs");
const os = require("os");
const path = require("path");

const ADVICE =
  "Work on a feature branch (git switch -c feature/<KEY>-<slug>), push that branch, open a PR and wait for the user's validation.";
const MERGE_REFUSED = "Merging a PR refused: only the user merges. Give them the PR link and stop, even if they approved the PR.";
const PREFIXES = new Set(["&", "!", "{", "command", "do", "else", "env", "exec", "nohup", "sudo", "then", "time"]);
const GIT_VALUE_OPTS = new Set(["-c", "--git-dir", "--work-tree", "--namespace", "--exec-path"]);
const PUSH_VALUE_OPTS = new Set(["-o", "--push-option", "--receive-pack", "--exec", "--repo"]);

function git(dir, ...args) {
  const r = spawnSync("git", args, { cwd: dir, encoding: "utf8", windowsHide: true, timeout: 4000 });
  return r.status === 0 ? r.stdout.trim() : null;
}

// Here-doc and here-string bodies are text (commit messages, files), not commands.
function stripTextBlocks(command, powershell) {
  if (powershell) return command.replace(/@'\r?\n[\s\S]*?\n'@/g, "''").replace(/@"\r?\n[\s\S]*?\n"@/g, '""');
  const lines = command.split(/\r?\n/);
  const out = [];
  for (let i = 0; i < lines.length; i++) {
    out.push(lines[i]);
    const m = /(?:^|[^<])<<-?\s*(['"]?)([A-Za-z_]\w*)\1/.exec(lines[i]);
    if (!m || /\b(?:ba|z|da)?sh\b[^|;&]*<</.test(lines[i])) continue; // a body fed to a shell is commands
    const end = lines.findIndex((l, j) => j > i && l.trim() === m[2]);
    if (end > 0) i = end;
  }
  return out.join("\n");
}

// Splits a command line into simple commands, each a list of words with the quotes removed.
function parse(command, powershell) {
  const text = stripTextBlocks(command, powershell);
  const escape = powershell ? "`" : "\\";
  const commands = [];
  let words = [];
  let word = null;
  let quote = null;
  const endWord = () => { if (word !== null) words.push(word); word = null; };
  const endCommand = () => { endWord(); if (words.length) commands.push(words); words = []; };
  for (let i = 0; i < text.length; i++) {
    const ch = text[i];
    if (quote) {
      if (ch === quote) quote = null;
      else if (ch === escape && quote === '"' && (powershell || /[$`"\\]/.test(text[i + 1] || ""))) word += text[++i] || "";
      else word += ch;
    } else if (ch === "'" || ch === '"') {
      quote = ch;
      word = word === null ? "" : word;
    } else if (ch === escape && i + 1 < text.length) {
      const next = text[++i];
      if (next === "\r" && text[i + 1] === "\n") i++;
      else if (next !== "\n") word = (word === null ? "" : word) + next;
    } else if (ch === "#" && word === null) {
      while (i + 1 < text.length && text[i + 1] !== "\n") i++;
    } else if (ch === "\n" || ch === ";" || ch === "|" || ch === "(" || ch === ")" || ch === "}") {
      endCommand();
    } else if (ch === "&") {
      if (/[<>]$/.test(word || "")) word += ch; // 2>&1
      else endCommand();
    } else if (/\s/.test(ch)) {
      endWord();
    } else {
      word = (word === null ? "" : word) + ch;
    }
  }
  endCommand();
  return commands;
}

function resolveDir(base, target) {
  if (base === undefined || /[$`%]/.test(target)) return undefined; // not knowable without running the command
  let t = target;
  if (t === "~" || /^~[\\/]/.test(t)) t = path.join(os.homedir(), t.slice(1));
  if (process.platform === "win32") t = t.replace(/^\/([A-Za-z])(?=\/|$)/, "$1:/");
  return path.resolve(base, t);
}

// True for "gh pr merge" and the API calls that do the same.
function isGhMerge(args) {
  if (args.includes("--help")) return false;
  const positional = [];
  let method = "";
  let hasFields = false;
  for (let i = 0; i < args.length; i++) {
    const a = args[i];
    const m = /^(?:-X=?|--method=)(.+)$/.exec(a);
    if (m) method = m[1];
    else if (a === "-X" || a === "--method") method = args[++i] || "";
    else if (a === "-R" || a === "--repo") i++;
    else if (/^(?:-[fF]|--(?:raw-)?field|--input)/.test(a)) hasFields = true;
    else if (!a.startsWith("-")) positional.push(a);
  }
  if (positional[0] === "pr") return positional[1] === "merge";
  if (positional[0] !== "api") return false;
  if (args.some((a) => /mergePullRequest|enablePullRequestAutoMerge|enqueuePullRequest|mergeBranch/.test(a))) return true;
  const writes = method ? method.toUpperCase() !== "GET" : hasFields;
  return writes && positional.some((a) => /\/pulls\/[^/]+\/merge$|\/merges$/.test(a));
}

class Guard {
  constructor(cwd) {
    this.cwd = cwd;
    this.branches = new Map(); // branch each repository will be on at this point of the command line
  }

  repo(dir) {
    if (!fs.existsSync(dir)) return null;
    return git(dir, "rev-parse", "--show-toplevel");
  }

  branch(dir) {
    const root = this.repo(dir);
    if (!root) return null;
    if (!this.branches.has(root)) this.branches.set(root, git(dir, "symbolic-ref", "--short", "-q", "HEAD"));
    return this.branches.get(root);
  }

  isProtected(dir, name) {
    if (!name) return false;
    if (name === "main" || name === "master") return true;
    const head = fs.existsSync(dir) ? git(dir, "symbolic-ref", "--short", "-q", "refs/remotes/origin/HEAD") : null;
    return head === `origin/${name}`;
  }

  switchBranch(dir, sub, args) {
    const root = this.repo(dir);
    if (!root || args.includes("--")) return;
    const has = (ref) => git(dir, "rev-parse", "--verify", "-q", ref) !== null;
    const create = args.findIndex((a) => /^(-[bBcC]|--create|--force-create|--orphan)$/.test(a));
    if (create >= 0) {
      const name = args[create + 1];
      const force = /^(-[BC]|--force-create)$/.test(args[create]);
      if (name && (force || !has(`refs/heads/${name}`))) this.branches.set(root, name); // else git fails and stays put
      return;
    }
    if (args.includes("--detach") || args.includes("-d")) return void this.branches.set(root, null);
    const target = args.find((a) => a === "-" || !a.startsWith("-"));
    if (!target) return;
    if (target === "-") return void this.branches.set(root, git(dir, "rev-parse", "--abbrev-ref", "@{-1}"));
    if (has(`refs/heads/${target}`) || has(`refs/remotes/origin/${target}`)) this.branches.set(root, target);
    else if (sub === "checkout" && has(`${target}^{commit}`)) this.branches.set(root, null); // detached HEAD
  }

  checkCommit(dir, args) {
    if (args.includes("--dry-run")) return null;
    const branch = this.branch(dir);
    if (!this.isProtected(dir, branch)) return null;
    if (git(dir, "rev-parse", "--verify", "-q", "HEAD") === null) return null; // first commit of a new repository
    return `Direct commit to "${branch}" refused.`;
  }

  checkPush(dir, args) {
    const refused = (name) => `Direct push to "${name}" refused.`;
    const positional = [];
    let repoOpt = null;
    for (let i = 0; i < args.length; i++) {
      const a = args[i];
      if (a === "--dry-run" || a === "-n") return null;
      if (a === "--all" || a === "--branches" || a === "--mirror") return `"git push ${a}" refused: it includes the default branch.`;
      if (a.startsWith("--repo=")) repoOpt = a.slice(7);
      else if (PUSH_VALUE_OPTS.has(a)) { if (a === "--repo") repoOpt = args[i + 1]; i++; }
      else if (/^\d*[<>]/.test(a)) { if (/[<>]$/.test(a)) i++; } // redirection
      else if (!a.startsWith("-")) positional.push(a);
    }
    const remote = positional[0] || repoOpt || "origin";
    const branch = this.branch(dir);
    // A remote that has no such branch yet is a new repository: its first push can't be a PR.
    const isFirstPush = (name) =>
      !/[/\\:]/.test(remote) && this.repo(dir) !== null &&
      git(dir, "rev-parse", "--verify", "-q", `refs/remotes/${remote}/${name}`) === null;
    const hits = (name) => this.isProtected(dir, name) && !isFirstPush(name);

    const refspecs = positional.slice(1);
    if (!refspecs.length) {
      if (args.includes("--tags")) return null; // pushes tags only
      if (hits(branch)) return refused(branch);
      const target = this.repo(dir) ? git(dir, "rev-parse", "--abbrev-ref", `${branch || "HEAD"}@{push}`) : null;
      const name = target && target.startsWith(`${remote}/`) ? target.slice(remote.length + 1) : null;
      return hits(name) ? refused(name) : null;
    }
    for (const spec of refspecs) {
      const s = spec.replace(/^\+/, "");
      if (s === ":" || s.includes("*")) return `"git push ${spec}" refused: it can include the default branch.`;
      let dst = s.includes(":") ? s.slice(s.lastIndexOf(":") + 1) : s;
      if (dst === "HEAD" || dst === "@" || /[$`]/.test(dst)) dst = branch; // variables: assume the current branch
      dst = (dst || "").replace(/^refs\/heads\//, "");
      if (hits(dst)) return refused(dst);
    }
    return null;
  }

  // Returns the reason to refuse, or null.
  check(command, powershell) {
    for (const all of parse(command, powershell)) {
      let i = 0;
      while (i < all.length && (PREFIXES.has(all[i]) || /^[A-Za-z_]\w*=/.test(all[i]))) i++;
      const words = all.slice(i);
      if (!words.length) continue;
      const name = words[0].split(/[\\/]/).pop().toLowerCase().replace(/\.exe$/, "");

      if (["cd", "pushd", "set-location", "sl", "push-location"].includes(name)) {
        const target = words.slice(1).find((w) => !/^-[A-Za-z]/.test(w));
        this.cwd = resolveDir(this.cwd, target || "~");
        continue;
      }
      if (/^(?:(?:ba|z|da)?sh|powershell|pwsh)$/.test(name)) {
        const c = words.findIndex((w) => /^-(?:[a-z]*c|command)$/i.test(w));
        const reason = c > 0 && words[c + 1] ? this.check(words.slice(c + 1).join(" "), /^p/.test(name)) : null;
        if (reason) return reason;
        continue;
      }
      if (name === "gh" && isGhMerge(words.slice(1))) return MERGE_REFUSED;
      if (name !== "git") continue;

      let dir = this.cwd;
      let j = 1;
      for (; j < words.length && words[j].startsWith("-"); j++) {
        if (words[j] === "-C") dir = resolveDir(dir, words[++j] || ".");
        else if (GIT_VALUE_OPTS.has(words[j])) j++;
      }
      const sub = words[j];
      const args = words.slice(j + 1);
      if (!["commit", "push", "switch", "checkout"].includes(sub)) continue;
      if (dir === undefined) {
        if (sub === "commit" || sub === "push") {
          return `Can't tell which repository this "git ${sub}" runs in: the folder depends on a variable. Use a literal path.`;
        }
        continue;
      }
      if (sub === "switch" || sub === "checkout") { this.switchBranch(dir, sub, args); continue; }
      const reason = sub === "commit" ? this.checkCommit(dir, args) : this.checkPush(dir, args);
      if (reason) return reason;
    }
    return null;
  }
}

function deny(reason) {
  process.stdout.write(JSON.stringify({
    hookSpecificOutput: {
      hookEventName: "PreToolUse",
      permissionDecision: "deny",
      permissionDecisionReason: `[block-main-push] ${reason}${reason === MERGE_REFUSED ? "" : ` ${ADVICE}`}`,
    },
  }));
}

function main() {
  const raw = fs.readFileSync(0, "utf8");
  if (!/git|gh/i.test(raw)) return; // no \b: in raw JSON a line break is the two characters "\\n"
  try {
    const input = JSON.parse(raw);
    const command = (input.tool_input && input.tool_input.command) || "";
    const reason = new Guard(input.cwd || process.cwd()).check(command, input.tool_name === "PowerShell");
    if (reason) deny(reason);
  } catch (e) {
    if (/\b(?:commit|push|pr merge)\b/.test(raw)) deny(`The check failed (${e.message}), so this command is refused.`);
  }
}

main();
