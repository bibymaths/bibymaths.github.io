#!/usr/bin/env python3
"""PreToolUse hook: block edits to protected paths during the Hugo -> Astro migration.

Claude Code passes the tool call as JSON on stdin. Exit code 2 blocks the call and
shows stderr to Claude. Exit code 0 allows it.

Rules
- Always blocked: config/private-repositories.txt, .git/, .claude/cutover-approved
  (only the user creates the cutover marker, by hand).
- Blocked while hugo.toml exists and the user has not created .claude/cutover-approved:
  every Hugo-only path. After cutover (hugo.toml removed) only the always-blocked rules apply.
"""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path

ALWAYS_BLOCKED = (
    "config/private-repositories.txt",
    ".git/",
    ".claude/cutover-approved",
)

HUGO_ONLY = (
    "hugo.toml",
    ".gitmodules",
    "archetypes/",
    "assets/",
    "content/",
    "layouts/",
    "static/",
    "themes/",
    "signal/",
    "scripts/",  # the Hugo-era Ruby/Python scripts at the repo root (site/scripts/ is allowed)
    ".github/workflows/hugo.yaml",
)


def main() -> int:
    try:
        payload = json.load(sys.stdin)
    except json.JSONDecodeError:
        return 0  # never break the session on malformed input

    tool_input = payload.get("tool_input") or {}
    raw = tool_input.get("file_path") or tool_input.get("notebook_path")
    if not raw:
        return 0

    project = Path(os.environ.get("CLAUDE_PROJECT_DIR") or payload.get("cwd") or ".").resolve()
    target = Path(raw)
    if not target.is_absolute():
        target = project / target
    target = target.resolve()

    try:
        rel = target.relative_to(project).as_posix()
    except ValueError:
        return 0  # outside the repository: not this hook's concern

    for prefix in ALWAYS_BLOCKED:
        if rel == prefix.rstrip("/") or rel.startswith(prefix):
            print(
                f"Blocked: '{rel}' is protected. Only the user edits this path. "
                "Explain what change you need and ask the user to make it.",
                file=sys.stderr,
            )
            return 2

    cutover = (project / ".claude" / "cutover-approved").exists()
    hugo_present = (project / "hugo.toml").exists()  # gone after cutover: the Hugo lock ends
    if hugo_present and not cutover:
        for prefix in HUGO_ONLY:
            if rel == prefix.rstrip("/") or rel.startswith(prefix):
                print(
                    f"Blocked: '{rel}' belongs to the live Hugo site, which is read-only until cutover "
                    "(Phase 7). Put new work under site/, migration/ or docs/migration/. If this task "
                    "really needs a Hugo change, stop and ask the user.",
                    file=sys.stderr,
                )
                return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
