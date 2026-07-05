"""User configuration: ~/.taskpilot/config.yaml, merged over defaults."""

from __future__ import annotations

from pathlib import Path

import yaml

DEFAULTS = {
    "work_start": "09:00",
    "work_end": "17:30",
    "lunch_start": "12:30",
    "lunch_minutes": 45,
    "break_minutes": 5,
}

CONFIG_DIR = Path.home() / ".taskpilot"
CONFIG_PATH = CONFIG_DIR / "config.yaml"


def load_config() -> dict:
    cfg = dict(DEFAULTS)
    if CONFIG_PATH.exists():
        with open(CONFIG_PATH, encoding="utf-8") as fh:
            user = yaml.safe_load(fh) or {}
        cfg.update({k: v for k, v in user.items() if k in DEFAULTS})
    return cfg


def write_default_config() -> Path:
    CONFIG_DIR.mkdir(parents=True, exist_ok=True)
    if not CONFIG_PATH.exists():
        with open(CONFIG_PATH, "w", encoding="utf-8") as fh:
            yaml.safe_dump(DEFAULTS, fh, sort_keys=False)
    return CONFIG_PATH
