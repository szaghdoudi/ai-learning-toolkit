#!/usr/bin/env python3
"""Search the official Anthropic, OpenAI and GitHub asset repos for existing assets.

Usage: python search_official.py <keyword> [<keyword> ...] [--all]

Matches keywords (case-insensitive) against asset names: skill folders, plugin
folders, agent / instruction / prompt files and hook folders. Shows the hits
that match the most keywords first. Needs the GitHub CLI (`gh`), logged in.
--all lists every hit instead of the first 15 for each repo.
"""
import json
import re
import subprocess
import sys

# (repo, ecosystem, regex that captures the asset path from a tree path)
SOURCES = [
    ("anthropics/skills", "Claude", r"^(skills/[^/]+)/SKILL\.md$"),
    ("anthropics/claude-plugins-official", "Claude Code",
     r"^((?:external_)?plugins/[^/]+(?:/(?:skills|agents|commands)/[^/]+?)?)(?:/SKILL\.md|\.md|/\.claude-plugin/plugin\.json)$"),
    ("anthropics/knowledge-work-plugins", "Claude/Cowork",
     r"^([^/.][^/]*/(?:skills|commands)/[^/]+?)(?:/SKILL\.md|\.md)$"),
    ("github/awesome-copilot", "Copilot",
     r"^((?:skills|plugins|hooks)/[^/]+|(?:agents|instructions)/[^/]+\.md)(?:/(?:SKILL\.md|plugin\.json|hooks\.json))?$"),
    ("openai/plugins", "Codex",
     r"^((?:plugins/[^/]+/skills|\.agents/skills)/[^/]+)/SKILL\.md$"),
    ("openai/skills", "Codex (deprecated)", r"^(skills/\.[a-z]+/[^/]+)/SKILL\.md$"),
]


CONTAINERS = {"skills", "plugins", "external_plugins", "agents", "commands", "instructions",
              "hooks", ".agents", ".system", ".curated", ".experimental"}


def tree(repo):
    out = subprocess.run(
        ["gh", "api", f"repos/{repo}/git/trees/HEAD?recursive=1"],
        capture_output=True, text=True, encoding="utf-8",
    )
    if out.returncode != 0:
        print(f"  ! could not read {repo}: {out.stderr.strip()[:120]}", file=sys.stderr)
        return []
    return [t["path"] for t in json.loads(out.stdout).get("tree", [])]


def main(argv):
    show_all = "--all" in argv
    keywords = [k.lower() for k in argv if not k.startswith("--")]
    if not keywords:
        print(__doc__)
        return 2
    total = 0
    for repo, eco, pattern in SOURCES:
        rx = re.compile(pattern)
        assets = sorted({m.group(1) for p in tree(repo) if (m := rx.match(p))})
        scored = []
        for a in assets:
            # match on asset/plugin names only, not container folders like "skills/"
            name = " ".join(s for s in a.lower().split("/") if s not in CONTAINERS)
            score = sum(1 for k in keywords if k in name)
            if score:
                scored.append((score, a))
        scored.sort(key=lambda x: (-x[0], x[1]))
        if not scored:
            continue
        print(f"\n## {repo}  [{eco}]  {len(scored)} hit(s)")
        for score, a in scored if show_all else scored[:15]:
            print(f"  {'*' * score:<4} {a}\n       https://github.com/{repo}/tree/HEAD/{a}")
        if not show_all and len(scored) > 15:
            print(f"  ... {len(scored) - 15} more (use --all)")
        total += len(scored)
    print(f"\n{total} hit(s) for: {' '.join(keywords)}")
    if total == 0:
        print('Nothing by name. Try synonyms or: gh search code "<keyword>" --filename SKILL.md')
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
