#!/usr/bin/env python3
"""List the work in progress in a git repository (read-only; prints JSON).

Usage:
  python wip_info.py [--repo PATH] [--no-fetch]

Collects uncommitted changes (in every worktree), unpushed commits on the default
branch, unmerged branches and open GitHub PRs, with the Jira keys each one mentions.
Reads .claude/post-merge.md for the Jira project key. Never writes anything except
`git fetch` (skip with --no-fetch). It doesn't call Jira or Notion.
"""
import argparse
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

GENERIC_KEY = r"[A-Z][A-Z0-9]{1,9}-\d+"
MAX_FILES = 30
ENV = {**os.environ, "GIT_TERMINAL_PROMPT": "0"}  # fail instead of asking for a password


def run(cmd, cwd):
    """Return (exit code, stdout). Keeps leading spaces, which git status needs."""
    try:
        p = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True,
                           encoding="utf-8", errors="replace", env=ENV)
        return p.returncode, p.stdout.rstrip()
    except OSError:
        return 127, ""


def find_gh():
    default = Path(os.environ.get("ProgramFiles", "")) / "GitHub CLI" / "gh.exe"
    return shutil.which("gh") or (str(default) if default.is_file() else None)


def parse_settings(root):
    f = root / ".claude" / "post-merge.md"
    if not f.is_file():
        return None
    out = {}
    for line in f.read_text(encoding="utf-8").splitlines():
        m = re.match(r"([A-Za-z_]+)\s*:\s*(.*)$", line.strip())
        if not m:
            continue
        val = re.split(r"(?:^|\s+)#", m.group(2), maxsplit=1)[0].strip()
        if val.lower() in ("on", "off", "yes", "no", "true", "false"):
            val = val.lower() in ("on", "yes", "true")
        out[m.group(1).lower()] = val
    return out


def key_finder(settings):
    """Return a function listing the unique keys in a text, in order of appearance."""
    proj = (settings or {}).get("jira_project")
    known = isinstance(proj, str) and proj
    pat = rf"{re.escape(proj)}-\d+" if known else GENERIC_KEY
    # With a known project, also accept lowercase keys (branch names like alt-13-foo).
    rx = re.compile(rf"(?<![A-Za-z0-9]){pat}(?!\d)", re.I if known else 0)
    return lambda text: list(dict.fromkeys(k.upper() for k in rx.findall(text or "")))


def default_branch(root):
    rc, out = run(["git", "symbolic-ref", "--short", "refs/remotes/origin/HEAD"], root)
    if rc == 0 and out:
        return out
    for b in ("origin/main", "origin/master", "main", "master"):
        if run(["git", "rev-parse", "--verify", "-q", b], root)[0] == 0:
            return b
    return None


def prs(gh, root, state, fields, limit):
    """Return a list of PRs, or None if GitHub couldn't be read."""
    if not gh:
        return None
    rc, out = run([gh, "pr", "list", "--state", state, "--limit", str(limit), "--json", fields], root)
    try:
        return json.loads(out or "[]") if rc == 0 else None
    except json.JSONDecodeError:
        return None


def worktrees(root):
    _, out = run(["git", "worktree", "list", "--porcelain"], root)
    trees = []
    for line in out.splitlines():
        if line.startswith("worktree "):
            trees.append({"path": line[9:], "branch": None})
        elif line.startswith("branch ") and trees:
            trees[-1]["branch"] = line[7:].removeprefix("refs/heads/")
    return trees


def main():
    ap = argparse.ArgumentParser(description="List the work in progress in a git repository.")
    ap.add_argument("--repo", default=".")
    ap.add_argument("--no-fetch", action="store_true")
    a = ap.parse_args()

    rc, top = run(["git", "rev-parse", "--show-toplevel"], a.repo)
    if rc != 0:
        print(json.dumps({"error": "not a git repository", "path": str(Path(a.repo).resolve())}))
        return 1
    root = Path(top)
    settings = parse_settings(root)
    keys_in = key_finder(settings)
    warnings, items = [], []

    _, remotes = run(["git", "remote"], root)
    if remotes and not a.no_fetch and run(["git", "fetch", "-q"], root)[0] != 0:
        warnings.append("git fetch failed; remote branches may be out of date")
    base = default_branch(root)
    base_name = base.removeprefix("origin/") if base else None
    if not base:
        warnings.append("no default branch found; unmerged branches were not checked")

    def branch_keys(ref, name):
        """Keys from the branch name, else from its unmerged commits."""
        if name == base_name:  # its commits may belong to other tasks
            return [], None
        found = keys_in(name)
        if found or not base or not ref:
            return found, "branch name" if found else None
        _, log = run(["git", "log", f"{base}..{ref}", "--format=%B"], root)
        found = keys_in(log)
        return found, "commits" if found else None

    # Uncommitted changes, in every worktree.
    for wt in worktrees(root):
        rc, out = run(["git", "-c", "core.quotepath=false", "status", "--porcelain"], wt["path"])
        if rc != 0:
            warnings.append(f"could not read worktree {wt['path']}")
            continue
        files = [line[3:] for line in out.splitlines()]
        if files:
            found, source = branch_keys(wt["branch"], wt["branch"] or "")
            items.append({"type": "uncommitted", "name": wt["path"], "branch": wt["branch"],
                          "keys": found, "key_source": source,
                          "file_count": len(files), "files": files[:MAX_FILES]})

    # Commits on the local default branch that aren't on the remote.
    if base and base != base_name:
        _, out = run(["git", "log", f"{base}..refs/heads/{base_name}", "--format=%h%x09%s"], root)
        for line in out.splitlines():
            sha, subject = line.split("\t", 1)
            _, body = run(["git", "log", "-1", "--format=%B", sha], root)
            found = keys_in(body)
            items.append({"type": "unpushed_commit", "name": f"{sha} {subject}", "branch": base_name,
                          "keys": found, "key_source": "commit" if found else None})

    # Unmerged branches. A squash-merged branch looks unmerged to git, so drop the
    # branches whose last commit is the head of a merged PR.
    gh = find_gh()
    merged = prs(gh, root, "merged", "headRefOid", 100)
    merged_heads = {p["headRefOid"] for p in merged or []}
    branches = {}
    if base:
        _, out = run(["git", "for-each-ref", f"--no-merged={base}",
                      "--format=%(refname)%09%(objectname)%09%(committerdate:short)%09%(authorname)",
                      "refs/heads", "refs/remotes/origin"], root)
        for line in out.splitlines():
            ref, oid, date, author = line.split("\t", 3)
            name = re.sub(r"^refs/(heads|remotes/origin)/", "", ref)
            if name in ("HEAD", base_name) or oid in merged_heads or name in branches:
                continue  # local refs sort first, so they win over the remote copy
            found, source = branch_keys(ref, name)
            branches[name] = {"type": "branch", "name": name, "branch": name, "keys": found,
                              "key_source": source, "last_commit": date, "author": author}
    items += branches.values()

    # Open PRs.
    open_prs = prs(gh, root, "open", "number,title,url,headRefName,body,isDraft,author", 100)
    if open_prs is None:
        warnings.append("open PRs were not checked (GitHub CLI missing, not logged in, or not a GitHub repo)")
    for p in open_prs or []:
        found, source = [], None
        for source_name, text in (("PR title", p["title"]), ("branch name", p["headRefName"]),
                                  ("PR body", p["body"])):
            found = keys_in(text)
            if found:
                source = source_name
                break
        items.append({"type": "pr", "name": f"#{p['number']} {p['title']}", "branch": p["headRefName"],
                      "keys": found, "key_source": source, "url": p["url"], "draft": p["isDraft"],
                      "author": (p.get("author") or {}).get("login")})

    _, current = run(["git", "branch", "--show-current"], root)
    print(json.dumps({
        "repo_root": str(root),
        "settings": settings,
        "branch": current or None,
        "default_branch": base,
        "items": items,
        "keys": sorted({k for i in items for k in i["keys"]}),
        "without_key": [f"{i['type']}: {i['name']}" for i in items if not i["keys"]],
        "warnings": warnings,
    }, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
