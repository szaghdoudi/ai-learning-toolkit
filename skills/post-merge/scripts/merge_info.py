#!/usr/bin/env python3
"""Collect post-merge facts for an issue key (read-only; prints JSON).

Usage:
  python merge_info.py [ISSUE-KEY] [--repo PATH] [--no-fetch]

Reads .claude/post-merge.md, works out the issue key (argument > branch > recent merged
PRs > recent commits), and checks whether the work is merged into the default branch,
via a merged GitHub PR (gh) or commits on the default branch mentioning the key.
Never writes anything except `git fetch` (skip with --no-fetch).
"""
import argparse
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

GENERIC_KEY = r"[A-Z][A-Z0-9]{1,9}-\d+"


def run(cmd, cwd):
    try:
        p = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, encoding="utf-8", errors="replace")
        return p.returncode, p.stdout.strip()
    except FileNotFoundError:
        return 127, ""


def parse_settings(root):
    f = root / ".claude" / "post-merge.md"
    if not f.is_file():
        return None
    out = {}
    for line in f.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith(("#", "```", "-")):
            continue
        m = re.match(r"([A-Za-z_]+)\s*:\s*(.*)$", line)
        if not m:
            continue
        val = re.split(r"\s+#", m.group(2), maxsplit=1)[0].strip()
        if val.lower() in ("on", "off", "yes", "no", "true", "false"):
            val = val.lower() in ("on", "yes", "true")
        out[m.group(1).lower()] = val
    return out


def key_regex(settings):
    proj = (settings or {}).get("jira_project")
    pat = rf"{re.escape(proj)}-\d+" if isinstance(proj, str) and proj else GENERIC_KEY
    return re.compile(rf"(?<![A-Za-z0-9]){pat}(?!\d)")


def mentions(text, key):
    return re.search(rf"(?<![A-Za-z0-9]){re.escape(key)}(?!\d)", text or "") is not None


def default_branch(root):
    rc, out = run(["git", "symbolic-ref", "--short", "refs/remotes/origin/HEAD"], root)
    if rc == 0 and out:
        return out  # e.g. origin/main
    for b in ("origin/main", "origin/master", "main", "master"):
        if run(["git", "rev-parse", "--verify", "-q", b], root)[0] == 0:
            return b
    return "HEAD"


def merged_prs(root, search, limit):
    if not shutil.which("gh"):
        return None
    fields = "number,title,url,mergedAt,mergeCommit,headRefName,baseRefName,body"
    cmd = ["gh", "pr", "list", "--state", "merged", "--limit", str(limit), "--json", fields]
    if search:
        cmd += ["--search", search]
    rc, out = run(cmd, root)
    if rc != 0:
        return None
    try:
        return json.loads(out or "[]")
    except json.JSONDecodeError:
        return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("key", nargs="?")
    ap.add_argument("--repo", default=".")
    ap.add_argument("--no-fetch", action="store_true")
    a = ap.parse_args()

    rc, top = run(["git", "rev-parse", "--show-toplevel"], a.repo)
    if rc != 0:
        print(json.dumps({"error": "not a git repository", "path": str(Path(a.repo).resolve())}))
        return 1
    root = Path(top)
    settings = parse_settings(root)
    rx = key_regex(settings)
    if not a.no_fetch:
        run(["git", "fetch", "-q"], root)
    base = default_branch(root)
    _, branch = run(["git", "rev-parse", "--abbrev-ref", "HEAD"], root)

    # Key candidates, in priority order.
    candidates, source = [], {}

    def add(k, src):
        if k and k not in candidates:
            candidates.append(k)
            source[k] = src

    if a.key:
        add(a.key.upper(), "argument")
    for k in rx.findall(branch or ""):
        add(k, "branch")
    recent_prs = merged_prs(root, None, 5) or []
    if not candidates:
        for pr in recent_prs:
            for k in rx.findall(f"{pr.get('title','')} {pr.get('headRefName','')}"):
                add(k, f"PR #{pr['number']}")
    if not candidates:
        _, log = run(["git", "log", base, "--format=%s", "-20"], root)
        for k in rx.findall(log):
            add(k, "recent commits")
            break  # newest only; older keys are likely already wrapped up

    key = candidates[0] if candidates else None
    result = {
        "repo_root": str(root),
        "settings": settings,
        "branch": branch,
        "default_branch": base,
        "key": key,
        "key_source": source.get(key),
        "key_candidates": candidates,
        "merged": False,
        "prs": [],
        "commits": [],
        "files_changed": [],
        "merge_date": None,
        "gh_available": shutil.which("gh") is not None,
    }
    if not key:
        result["note"] = "no issue key found; pass one as an argument"
        print(json.dumps(result, indent=2))
        return 0

    prs = [p for p in (merged_prs(root, key, 20) or [])
           if mentions(f"{p.get('title','')} {p.get('headRefName','')} {p.get('body','')}", key)]
    for p in prs:
        result["prs"].append({
            "number": p["number"], "title": p["title"], "url": p["url"],
            "merged_at": p.get("mergedAt"), "base": p.get("baseRefName"),
            "merge_commit": (p.get("mergeCommit") or {}).get("oid"),
        })

    _, log = run(["git", "log", base, "-E", f"--grep={re.escape(key)}([^0-9]|$)",
                  "--format=%H%x09%cI%x09%s"], root)
    for line in filter(None, log.splitlines()):
        sha, date, subj = line.split("\t", 2)
        result["commits"].append({"sha": sha, "date": date, "subject": subj})

    files = set()
    shas = [p["merge_commit"] for p in result["prs"] if p["merge_commit"]] or [c["sha"] for c in result["commits"]]
    for sha in shas:
        rc, out = run(["git", "diff", "--name-only", f"{sha}^1", sha], root)
        if rc == 0:
            files.update(filter(None, out.splitlines()))
    result["files_changed"] = sorted(files)

    result["merged"] = bool(result["prs"] or result["commits"])
    dates = [p["merged_at"] for p in result["prs"] if p["merged_at"]] or [c["date"] for c in result["commits"]]
    result["merge_date"] = max(dates)[:10] if dates else None
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
