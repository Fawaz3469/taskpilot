"""Task scoring: Claude when ANTHROPIC_API_KEY is set, rule engine otherwise."""

from __future__ import annotations

import json
import os
import re
from datetime import datetime
from typing import List, Optional

from .models import Task

IMPORTANT_WORDS = {
    "boss": 25, "manager": 20, "client": 25, "deadline": 25, "urgent": 30,
    "report": 15, "pay": 20, "bill": 20, "tax": 25, "doctor": 20,
    "dentist": 15, "interview": 30, "submit": 20, "presentation": 20,
    "slides": 15, "meeting": 15, "email": 10, "review": 10, "fix": 15,
}


def rule_scores(tasks: List[Task], now: Optional[datetime] = None) -> None:
    now = now or datetime.now()
    for t in tasks:
        score = 10.0
        lowered = t.title.lower()
        for word, weight in IMPORTANT_WORDS.items():
            if re.search(rf"\b{word}\w*", lowered):
                score += weight
        if t.deadline:
            hh, mm = map(int, t.deadline.split(":"))
            minutes_left = (hh * 60 + mm) - (now.hour * 60 + now.minute)
            if minutes_left <= 0:
                score += 50
            elif minutes_left <= 120:
                score += 40
            elif minutes_left <= 360:
                score += 25
            else:
                score += 10
        if t.optional:
            score -= 20
        t.score = max(score, 0.0)


def ai_scores(tasks: List[Task], model: str = "claude-haiku-4-5-20251001") -> bool:
    """Returns False on any failure so the caller can fall back to rules."""
    if not os.environ.get("ANTHROPIC_API_KEY"):
        return False
    try:
        import anthropic
    except ImportError:
        return False
    try:
        payload = [
            {"id": t.id, "title": t.title, "deadline": t.deadline,
             "optional": t.optional}
            for t in tasks
        ]
        client = anthropic.Anthropic()
        msg = client.messages.create(
            model=model,
            max_tokens=1024,
            messages=[{
                "role": "user",
                "content": (
                    "Score each task 0-100 for how early in the workday it "
                    "should be done (urgency x importance; optional tasks "
                    "lower). Respond with ONLY a JSON object mapping task id "
                    f"to score. Tasks: {json.dumps(payload)}"
                ),
            }],
        )
        text = msg.content[0].text
        match = re.search(r"\{.*\}", text, re.S)
        scores = json.loads(match.group(0) if match else text)
        for t in tasks:
            if t.id in scores:
                t.score = float(scores[t.id])
        return True
    except Exception:
        return False


def prioritize(tasks: List[Task]) -> str:
    """Score with the best available engine; returns "ai" or "rules"."""
    if ai_scores(tasks):
        return "ai"
    rule_scores(tasks)
    return "rules"
