"""Free-form task dump -> Task objects.

Syntax: "by 3pm" (deadline), "2h"/"15min" (duration), "??"/"maybe" (optional).
Items split on newlines, commas, semicolons.
"""

from __future__ import annotations

import re
from typing import List

from .models import Task

_MIN_RE = re.compile(r"\b(\d+)\s*(?:min|mins|minutes)\b", re.I)
_HOUR_RE = re.compile(r"\b(\d+(?:\.\d+)?)\s*(?:h|hr|hrs|hours)\b", re.I)
_DEADLINE_RE = re.compile(r"\bby\s+(\d{1,2})(?::(\d{2}))?\s*(am|pm)?\b", re.I)
_OPTIONAL_RE = re.compile(r"(\?\?+|\bmaybe\b|\bif time\b|\boptional\b)", re.I)
_SPLIT_RE = re.compile(r"[\n,;]+")

DEFAULT_DURATION_MIN = 30


def _extract_deadline(text: str):
    m = _DEADLINE_RE.search(text)
    if not m:
        return None, text
    hour = int(m.group(1))
    minute = int(m.group(2) or 0)
    ampm = (m.group(3) or "").lower()
    if ampm == "pm" and hour < 12:
        hour += 12
    elif ampm == "am" and hour == 12:
        hour = 0
    elif not ampm and hour <= 7:
        hour += 12  # bare "by 3" means 15:00, not 03:00
    if not (0 <= hour <= 23 and 0 <= minute <= 59):
        return None, text
    return f"{hour:02d}:{minute:02d}", _DEADLINE_RE.sub("", text)


def _extract_duration(text: str):
    m = _MIN_RE.search(text)
    if m:
        return int(m.group(1)), _MIN_RE.sub("", text)
    m = _HOUR_RE.search(text)
    if m:
        return int(float(m.group(1)) * 60), _HOUR_RE.sub("", text)
    return DEFAULT_DURATION_MIN, text


def _clean_title(text: str) -> str:
    text = _OPTIONAL_RE.sub("", text)
    text = re.sub(r"\s+", " ", text).strip(" -–—.!:")
    return text


def parse_dump(raw: str) -> List[Task]:
    tasks: List[Task] = []
    for i, chunk in enumerate(p for p in _SPLIT_RE.split(raw) if p.strip()):
        optional = bool(_OPTIONAL_RE.search(chunk))
        deadline, chunk = _extract_deadline(chunk)
        duration, chunk = _extract_duration(chunk)
        title = _clean_title(chunk)
        if not title:
            continue
        tasks.append(
            Task(
                id=f"t{len(tasks) + 1}",
                title=title,
                deadline=deadline,
                duration_min=duration,
                optional=optional,
            )
        )
    return tasks
