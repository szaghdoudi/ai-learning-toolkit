#!/usr/bin/env python3
"""Validate a skill folder against the open Agent Skills spec and this repo's conventions.

Usage: python validate_skill.py <skill-folder> [<skill-folder> ...] [--strict]

Errors (spec): SKILL.md exists; frontmatter present; name format and match with
the folder; description length; only spec fields; compatibility length; metadata
is a string map.
Warnings (conventions): body over 500 lines; metadata keys ecosystems, verdict,
source and jira missing; README.md missing. --strict turns warnings into errors.
"""
import re
import sys
from pathlib import Path

SPEC_FIELDS = {"name", "description", "license", "compatibility", "metadata", "allowed-tools"}
REPO_METADATA = {"ecosystems", "verdict", "source", "jira"}
NAME_RX = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")


def parse_frontmatter(text):
    """Small YAML subset parser: top-level scalars plus one level of nested maps."""
    if not text.startswith("---"):
        return None, text
    parts = re.split(r"^---\s*$", text, maxsplit=2, flags=re.M)
    if len(parts) < 3:
        return None, text
    try:
        import yaml  # optional, handles full YAML when installed
        return yaml.safe_load(parts[1]) or {}, parts[2]
    except ImportError:
        pass
    data, current = {}, None
    for line in parts[1].splitlines():
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        indented = line[:1] in (" ", "\t")
        key, _, value = line.strip().partition(":")
        value = value.strip().strip('"').strip("'")
        if indented and current is not None:
            data[current][key.strip()] = value
        elif not indented:
            if value == "":
                data[key.strip()] = {}
                current = key.strip()
            else:
                data[key.strip()] = value
                current = None
    return data, parts[2]


def validate(folder, strict):
    folder = Path(folder)
    errors, warnings = [], []
    skill = folder / "SKILL.md"
    if not skill.is_file():
        return [f"{skill}: missing"], []
    fm, body = parse_frontmatter(skill.read_text(encoding="utf-8"))
    if fm is None:
        return ["SKILL.md: no YAML frontmatter (--- ... ---)"], []

    name = str(fm.get("name") or "")
    if not name:
        errors.append("name: required")
    else:
        if len(name) > 64 or not NAME_RX.match(name):
            errors.append(f"name '{name}': 1-64 chars of a-z, 0-9 and single hyphens")
        if name != folder.resolve().name:
            errors.append(f"name '{name}' must equal folder name '{folder.resolve().name}'")

    desc = str(fm.get("description") or "").strip()
    if not desc:
        errors.append("description: required")
    elif len(desc) > 1024:
        errors.append(f"description: {len(desc)} chars (max 1024)")

    extra = set(fm) - SPEC_FIELDS
    if extra:
        errors.append(f"non-spec fields (rejected by claude.ai / Skills API): {', '.join(sorted(extra))}")

    if len(str(fm.get("compatibility") or "")) > 500:
        errors.append("compatibility: max 500 chars")

    meta = fm.get("metadata") or {}
    if meta and not (isinstance(meta, dict) and all(isinstance(v, str) for v in meta.values())):
        errors.append("metadata: must be a map of string to string")

    lines = body.count("\n")
    if lines > 500:
        warnings.append(f"body is {lines} lines (keep under 500; move detail to references/)")
    missing = REPO_METADATA - set(meta if isinstance(meta, dict) else {})
    if missing:
        warnings.append(f"metadata missing repo keys: {', '.join(sorted(missing))}")
    if not (folder / "README.md").is_file():
        warnings.append("README.md missing (research verdict, install, credits)")

    if strict:
        errors, warnings = errors + warnings, []
    return errors, warnings


def main(argv):
    strict = "--strict" in argv
    folders = [a for a in argv if not a.startswith("--")]
    if not folders:
        print(__doc__)
        return 2
    failed = False
    for f in folders:
        errors, warnings = validate(f, strict)
        status = "FAIL" if errors else "OK"
        print(f"[{status}] {f}")
        for e in errors:
            print(f"   error:   {e}")
        for w in warnings:
            print(f"   warning: {w}")
        failed |= bool(errors)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
