"""Data models shared across TaskPilot."""

from __future__ import annotations

from dataclasses import dataclass, field, asdict
from datetime import datetime
from typing import Optional


@dataclass
class Task:
    id: str
    title: str
    deadline: Optional[str] = None  # "HH:MM", 24h
    duration_min: int = 30
    optional: bool = False
    score: float = 0.0
    done: bool = False

    def to_dict(self) -> dict:
        return asdict(self)

    @classmethod
    def from_dict(cls, d: dict) -> "Task":
        return cls(**d)


@dataclass
class Block:
    start: datetime
    end: datetime
    task: Task

    @property
    def label(self) -> str:
        return f"{self.start:%H:%M}–{self.end:%H:%M}"
