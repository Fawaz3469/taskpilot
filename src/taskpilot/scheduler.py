"""Time-block tasks into a working day."""

from __future__ import annotations

from datetime import datetime, timedelta, date, time
from typing import List, Optional, Tuple

from .models import Block, Task


def _hhmm(s: str) -> time:
    hh, mm = map(int, s.split(":"))
    return time(hh, mm)


def build_schedule(
    tasks: List[Task],
    config: dict,
    day: Optional[date] = None,
) -> Tuple[List[Block], List[Task]]:
    """Deadline tasks first (earliest first), then by score; lunch protected.
    Whatever doesn't fit before work_end comes back as unscheduled."""
    day = day or datetime.now().date()
    cursor = datetime.combine(day, _hhmm(config["work_start"]))
    work_end = datetime.combine(day, _hhmm(config["work_end"]))
    lunch_start = datetime.combine(day, _hhmm(config["lunch_start"]))
    lunch_end = lunch_start + timedelta(minutes=int(config["lunch_minutes"]))
    break_min = int(config.get("break_minutes", 5))

    with_deadline = sorted((t for t in tasks if t.deadline), key=lambda t: t.deadline)
    without = sorted((t for t in tasks if not t.deadline), key=lambda t: -t.score)

    blocks: List[Block] = []
    unscheduled: List[Task] = []

    for task in with_deadline + without:
        dur = timedelta(minutes=task.duration_min)
        if cursor < lunch_end and cursor + dur > lunch_start:
            cursor = lunch_end
        if cursor + dur > work_end:
            unscheduled.append(task)
            continue
        blocks.append(Block(start=cursor, end=cursor + dur, task=task))
        cursor = cursor + dur + timedelta(minutes=break_min)

    return blocks, unscheduled
