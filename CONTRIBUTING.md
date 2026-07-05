# Contributing to TaskPilot

Thanks for your interest! TaskPilot aims to stay small, dependency-light, and
cross-platform (macOS / Windows / Linux).

## Setup

```bash
git clone https://github.com/Fawaz3469/taskpilot
cd taskpilot
pip install -e ".[dev,ai]"
pytest
```

## Guidelines

- Keep dependencies minimal — new runtime deps need a strong reason.
- Everything must work **without** an API key (rule-engine fallback).
- Add tests for any parser/scheduler behavior change.
- Run `pytest` before opening a PR; CI runs on Ubuntu, macOS, and Windows.

## Reporting bugs

Open an issue with your OS, Python version, the exact command, and the input
that triggered the problem.
