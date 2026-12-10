#!/usr/bin/env python3
"""Create a local starter repository folder (no git, no network).

Usage:
  python scaffold_repo.py --name "Project Name" --slug project-name --description "..." \
      [--license MIT|none] [--author "Name"] [--phases "Phase 0: ..." ...] --out PARENT_DIR

Writes README.md (with "Project links" placeholders), LICENSE, .gitignore, AGENTS.md
and docs/README.md into PARENT_DIR/SLUG. Existing files are never overwritten: they are
reported as skipped, so the script is safe to run on an existing clone.
"""
import argparse
import datetime
from pathlib import Path

MIT = """MIT License

Copyright (c) {year} {author}

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
"""

GITIGNORE = """.DS_Store
Thumbs.db
.env
.env.*
node_modules/
__pycache__/
.venv/
*.log
"""


def readme(a):
    phases = "\n".join(f"- **{p}**" for p in a.phases) or "- _to be defined_"
    lic = "" if a.license == "none" else f"\n## License\n\n[{a.license}](LICENSE)\n"
    return f"""# {a.name}

{a.description}

## Roadmap

{phases}

## Project links

- Jira: _to be added_
- Notion: _to be added_
{lic}"""


def agents_md(a):
    return f"""# AGENTS.md

Instructions for AI coding agents working in **{a.name}**.

- Purpose: {a.description}
- Track work in Jira (see README "Project links") and put the issue key in commit messages.
- Keep docs in `docs/`.
"""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--name", required=True)
    ap.add_argument("--slug", required=True)
    ap.add_argument("--description", required=True)
    ap.add_argument("--license", default="MIT", choices=["MIT", "none"])
    ap.add_argument("--author", default="")
    ap.add_argument("--phases", nargs="*", default=[])
    ap.add_argument("--out", required=True)
    a = ap.parse_args()

    root = Path(a.out) / a.slug
    files = {
        "README.md": readme(a),
        ".gitignore": GITIGNORE,
        "AGENTS.md": agents_md(a),
        "docs/README.md": f"# {a.name} docs\n",
    }
    if a.license == "MIT":
        files["LICENSE"] = MIT.format(year=datetime.date.today().year, author=a.author or a.name)

    for rel, text in files.items():
        path = root / rel
        if path.exists():
            print(f"skip   {path} (exists)")
            continue
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8", newline="\n")
        print(f"create {path}")
    print(f"\nScaffold ready in {root}")


if __name__ == "__main__":
    main()
