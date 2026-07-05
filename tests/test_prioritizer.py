from datetime import datetime

from taskpilot.models import Task
from taskpilot.prioritizer import prioritize, rule_scores


def _t(**kw):
    base = dict(id="t1", title="x")
    base.update(kw)
    return Task(**base)


def test_important_keywords_beat_plain_tasks():
    plain = _t(id="t1", title="water plants")
    urgent = _t(id="t2", title="email boss about urgent report")
    rule_scores([plain, urgent])
    assert urgent.score > plain.score


def test_near_deadline_scores_higher():
    now = datetime(2026, 7, 5, 9, 0)
    soon = _t(id="t1", title="thing a", deadline="10:00")
    late = _t(id="t2", title="thing b", deadline="17:00")
    rule_scores([soon, late], now=now)
    assert soon.score > late.score


def test_optional_penalized():
    a = _t(id="t1", title="walk dog")
    b = _t(id="t2", title="walk dog", optional=True)
    rule_scores([a, b])
    assert b.score < a.score


def test_prioritize_falls_back_without_api_key(monkeypatch):
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    tasks = [_t()]
    assert prioritize(tasks) == "rules"
    assert tasks[0].score > 0
