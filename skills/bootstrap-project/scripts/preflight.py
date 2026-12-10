#!/usr/bin/env python3
"""Read-only preflight for bootstrap-project: GitHub checks plus slug and Jira key suggestions.

Usage: python preflight.py --name "Project Name" [--owner OWNER] [--slug SLUG] [--key KEY]

Prints a JSON summary. Jira and Notion existence checks are done by the agent
through their MCP connectors (see SKILL.md step 2). Exits 1 if a blocker is found.
"""
import argparse
import json
import re
import subprocess


def run(cmd):
    p = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8")
    return p.returncode, (p.stdout or "").strip(), (p.stderr or "").strip()


def slugify(name):
    return re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")


def suggest_key(name):
    words = [w for w in re.split(r"[^A-Za-z0-9]+", name) if w]
    key = "".join(w[0] for w in words).upper() if len(words) > 1 else name[:4].upper()
    key = re.sub(r"[^A-Z0-9]", "", key)
    if not key or not key[0].isalpha():
        key = "P" + key
    return key[:10] if len(key) >= 2 else (key + "X")[:2]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--name", required=True)
    ap.add_argument("--owner")
    ap.add_argument("--slug")
    ap.add_argument("--key")
    a = ap.parse_args()

    out = {"name": a.name, "slug": a.slug or slugify(a.name), "blockers": [], "notes": []}

    key = (a.key or suggest_key(a.name)).upper()
    if not re.fullmatch(r"[A-Z][A-Z0-9]{1,9}", key):
        out["blockers"].append(f"Jira key '{key}' must be 2-10 chars: an uppercase letter, then letters or digits")
    out["jira_key"] = key

    code, _, err = run(["gh", "auth", "status"])
    if code != 0:
        out["blockers"].append("gh is not logged in: run `gh auth login`")
    else:
        owner = a.owner or run(["gh", "api", "user", "--jq", ".login"])[1]
        out["github_owner"] = owner
        repo = f"{owner}/{out['slug']}"
        code, _, _ = run(["gh", "repo", "view", repo, "--json", "name"])
        out["github_repo"] = repo
        out["github_repo_exists"] = code == 0
        if code == 0:
            out["notes"].append(f"{repo} already exists: reuse it (clone and add missing files) or pick another slug")
        if "'repo'" not in (err + run(["gh", "auth", "status"])[1]):
            out["notes"].append("token scopes don't list 'repo': creating repos may fail")

    out["next"] = [
        f"Jira: list projects and check that key {key} and name are free",
        f"Notion: search for a page titled '{a.name}'",
        "Show the plan (references/plan-template.md) and wait for confirmation",
    ]
    print(json.dumps(out, indent=2))
    return 1 if out["blockers"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
