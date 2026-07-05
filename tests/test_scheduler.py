from datetime import date

from taskpilot.models import Task
from taskpilot.scheduler import build_schedule

CFG = {
    "work_start": "09:00",
    "work_end": "17:30",
    "lunch_start": "12:30",
    "lunch_minutes": 45,
    "break_minutes": 5,
}
DAY = date(2026, 7, 5)


def _t(i, **kw):
    base = dict(id=f"t{i}", title=f"task {i}")
    base.update(kw)
    return Task(**base)


def test_blocks_do_not_overlap_and_stay_in_hours():
    tasks = [_t(i, duration_min=60) for i in range(1, 6)]
    blocks, _ = build_schedule(tasks, CFG, day=DAY)
    for a, b in zip(blocks, blocks[1:]):
        assert a.end <= b.start
    assert blocks[0].start.strftime("%H:%M") >= "09:00"
    assert blocks[-1].end.strftime("%H:%M") <= "17:30"


def test_lunch_is_protected():
    tasks = [_t(i, duration_min=90) for i in range(1, 5)]
    blocks, _ = build_schedule(tasks, CFG, day=DAY)
    for b in blocks:
        assert not (b.start.strftime("%H:%M") < "13:15"
                    and b.end.strftime("%H:%M") > "12:30")


def test_deadline_tasks_come_first():
    tasks = [
        _t(1, score=99),
        _t(2, deadline="15:00", score=1),
    ]
    blocks, _ = build_schedule(tasks, CFG, day=DAY)
    assert blocks[0].task.id == "t2"


def test_overflow_goes_to_unscheduled():
    tasks = [_t(i, duration_min=240) for i in range(1, 5)]  # 16h of work
    blocks, unscheduled = build_schedule(tasks, CFG, day=DAY)
    assert unscheduled
    assert len(blocks) + len(unscheduled) == 4
