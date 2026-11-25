#!/usr/bin/env python3
"""SessionStart hook: print the current migration phase and next open tasks.

Whatever this prints is added to Claude's context at session start.
"""
from __future__ import annotations

import os
import re
from pathlib import Path

project = Path(os.environ.get("CLAUDE_PROJECT_DIR", ".")).resolve()
progress = project / "docs" / "migration" / "PROGRESS.md"

if not progress.exists():
    print("Migration kit: docs/migration/PROGRESS.md not found. Run /migrate-status after installing the kit.")
    raise SystemExit(0)

text = progress.read_text(encoding="utf-8")
phase_match = re.search(r"^Current phase:\s*(.+)$", text, re.M)
phase = phase_match.group(1).strip() if phase_match else "unknown"

# Collect open checkboxes in the current phase section ("## Phase N ...").
number = re.match(r"(\d+)", phase)
open_tasks: list[str] = []
if number:
    section = re.search(rf"^## Phase {number.group(1)}\b.*?(?=^## |\Z)", text, re.M | re.S)
    if section:
        open_tasks = re.findall(r"^- \[ \] (.+)$", section.group(0), re.M)

pending = re.search(r"^## Pending user decisions\s*$(.*?)(?=^## |\Z)", text, re.M | re.S)
pending_items = re.findall(r"^- \[ \] (.+)$", pending.group(1), re.M) if pending else []

cutover = (project / ".claude" / "cutover-approved").exists()

print(f"Migration status — current phase: {phase}")
if open_tasks:
    print("Next open tasks in this phase:")
    for task in open_tasks[:5]:
        print(f"  - {task}")
else:
    print("No open tasks in this phase: run /migrate-verify to close it.")
if pending_items:
    print(f"Pending user decisions: {len(pending_items)} (see PROGRESS.md)")
print("Hugo paths are " + ("UNLOCKED (cutover approved)." if cutover else "read-only (cutover not approved)."))
