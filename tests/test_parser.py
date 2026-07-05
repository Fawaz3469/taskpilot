from taskpilot.parser import parse_dump


def test_splits_on_commas_and_newlines():
    tasks = parse_dump("buy milk, call dentist\nfinish report")
    assert [t.title for t in tasks] == ["buy milk", "call dentist", "finish report"]


def test_deadline_pm():
    (t,) = parse_dump("finish slides by 3pm")
    assert t.deadline == "15:00"
    assert t.title == "finish slides"


def test_deadline_bare_small_hour_means_afternoon():
    (t,) = parse_dump("submit form by 3")
    assert t.deadline == "15:00"


def test_deadline_with_minutes():
    (t,) = parse_dump("send invoice by 11:45am")
    assert t.deadline == "11:45"


def test_optional_markers():
    tasks = parse_dump("gym??, read book maybe, write blog")
    assert [t.optional for t in tasks] == [True, True, False]


def test_duration_minutes_and_hours():
    a, b = parse_dump("call dentist 15min; deep work on report 2h")
    assert a.duration_min == 15
    assert b.duration_min == 120
    assert b.title == "deep work on report"


def test_default_duration_and_ids():
    tasks = parse_dump("one, two")
    assert all(t.duration_min == 30 for t in tasks)
    assert [t.id for t in tasks] == ["t1", "t2"]


def test_empty_input():
    assert parse_dump("  \n , ; ") == []
