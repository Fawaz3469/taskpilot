"""Local persistence: ~/.taskpilot/plan.json."""

from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path
from typing import List, Optional, Tuple

from .config import CONFIG_DIR
from .models import Block, Task

PLAN_PATH = CONFIG_DIR / "plan.json"


def save_plan(blocks: List[Block], unscheduled: List[Task]) -> None:
    CONFIG_DIR.mkdir(parents=True, exist_ok=True)
    data = {
        "date": datetime.now().date().isoformat(),
        "blocks": [
            {"start": b.start.isoformat(), "end": b.end.isoformat(),
             "task": b.task.to_dict()}
            for b in blocks
        ],
        "unscheduled": [t.to_dict() for t in unscheduled],
    }
    with open(PLAN_PATH, "w", encoding="utf-8") as fh:
        json.dump(data, fh, indent=2)


def load_plan() -> Optional[dict]:
    if not PLAN_PATH.exists():
        return None
    with open(PLAN_PATH, encoding="utf-8") as fh:
        return json.load(fh)


def mark_done(task_id: str) -> bool:
    data = load_plan()
    if not data:
        return False
    found = False
    for entry in data["blocks"]:
        if entry["task"]["id"] == task_id:
            entry["task"]["done"] = True
            found = True
    for t in data["unscheduled"]:
        if t["id"] == task_id:
            t["done"] = True
            found = True
    if found:
        with open(PLAN_PATH, "w", encoding="utf-8") as fh:
            json.dump(data, fh, indent=2)
    return found


def rollover_tasks() -> List[Task]:
    """Unfinished tasks from a previous day's plan."""
    data = load_plan()
    if not data or data.get("date") == datetime.now().date().isoformat():
        return []
    leftovers = [
        Task.from_dict(e["task"]) for e in data.get("blocks", [])
        if not e["task"].get("done")
    ] + [
        Task.from_dict(t) for t in data.get("unscheduled", [])
        if not t.get("done")
    ]
    for t in leftovers:
        t.deadline = None  # stale clock times
    return leftovers
