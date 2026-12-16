import time as timer
from datetime import timedelta

import pytest
from sqlalchemy import select

from app.models import Event
from app.modules.m5_gate import service as gate
from app.modules.m9_admin import service as admin

from .conftest import DAY, at

tc = pytest.mark.tc


@tc("3.1.1", "4.2.4")
def test_enrolled_employee_is_admitted_and_logged(world):
    result = world.scan("E-1")
    assert result.admitted and result.person_code == "E-1" and result.request_id
    event = world.db.scalar(select(Event).where(Event.uuid == result.request_id))
    assert event.result == "admitted" and event.score >= 0.85


@tc("3.2.1", "3.2.2", "3.2.3")
@pytest.mark.parametrize("kind", ["printed_photo", "phone_photo", "phone_video"])
def test_spoof_is_refused_and_guard_alerted(world, kind):
    assert world.scan("E-1", kind=kind).reason == "liveness_failed"
    assert world.items("liveness_failed") and world.lane().state == "closed"


@tc("4.1.1")
def test_exactly_60_minutes_early(world):
    world.time(at(10, 0))
    assert world.scan("C-1").admitted


@tc("4.1.2")
def test_61_minutes_early(world):
    world.time(at(9, 59))
    assert world.scan("C-1").reason == "too_early"
    assert world.items("too_early")


@tc("4.1.3")
def test_day_before_interview(world):
    assert world.scan("C-3").reason == "wrong_day"


@tc("4.1.4")
def test_session_ends_at_end_of_day(world):
    world.time(at(23, 58))
    assert world.scan("C-1").admitted
    world.time(at(0, 5, DAY + timedelta(days=1)))
    assert world.scan("C-1").reason == "wrong_day"


@tc("4.2.1")
def test_stranger_refused_and_guard_alerted_after_two_retries(world):
    for expected in (0, 0, 1):
        assert world.scan(None).reason == "no_match"
        assert len(world.items("no_match")) == expected
    assert world.lane().message == "See the guard"


@tc("4.2.2")
def test_inactive_employee_refused(world):
    world.hrms.rows[0]["status"] = "left"
    world.sync()
    assert world.scan("E-1").reason == "inactive_employee"


@tc("4.2.3")
def test_close_match_goes_to_guard(world):
    result = world.scan("E-1", score=0.95, lookalike_code="E-2", lookalike_score=0.91)
    assert result.reason == "close_match" and world.items("close_match")
    assert world.scan("E-1", score=0.96, lookalike_code="E-2", lookalike_score=0.91).admitted


def test_score_below_threshold_is_no_match(world):
    assert world.scan("E-1", score=0.84).reason == "no_match"
    assert world.scan("E-1", score=0.85).admitted


@tc("4.2.5")
def test_500_decisions_under_100_ms(world):
    slowest = 0.0
    for _ in range(500):
        start = timer.perf_counter()
        world.scan("E-1")
        slowest = max(slowest, timer.perf_counter() - start)
    assert slowest <= 0.1, f"slowest decision took {slowest:.3f}s"


@tc("4.3.1", "4.3.2")
def test_entry_continues_when_sources_are_down_all_day(world):
    world.hrms.down = world.apps.down = True
    for hour in (11, 15, 19):
        world.time(at(hour))
        world.sync()
        assert world.scan("E-1").admitted and world.scan("C-1").admitted


@tc("4.3.3")
def test_gate_stays_closed_when_decision_fails(world):
    admin.simulate_outage(world.db, "m4_decision", True, "admin")
    assert world.scan("E-1").reason == "system_failure"
    assert world.lane().state == "closed" and world.lane().message == "See the guard"


@tc("5.1.1")
def test_one_passage_then_closed(world):
    world.scan("E-1")
    assert world.lane().state == "open"
    assert gate.walk_through(world.db, 1) == "One person passed"
    assert world.lane().state == "closed"
    assert gate.walk_through(world.db, 1) == "The barrier is closed"


@tc("5.1.2")
def test_tailgating_raises_alert(world):
    world.scan("E-1")
    assert gate.walk_through(world.db, 1, people=2) == "Tailgating alert raised"
    assert world.items("tailgating")


@tc("5.1.3")
def test_barrier_closes_if_nobody_passes(world):
    world.scan("E-1")
    world.time(at(10, 31))
    assert gate.lane(world.db, 1).state == "closed"


@tc("5.2.1", "5.2.2")
def test_screen_messages(world, login):
    client = login("guard")
    world.scan("E-1")
    assert "Enter" in client.get("/screen/1").text
    world.scan(None, lane=2)
    assert "See the guard" in client.get("/screen/2").text


@tc("5.2.3")
def test_screen_shows_no_personal_data(world, login):
    client = login("guard")
    for code, kwargs in (("E-1", {}), ("C-3", {}), ("E-2", {"kind": "printed_photo"})):
        world.scan(code, **kwargs)
        html = client.get("/screen/1").text.split("<main>")[1]
        for secret in (code, "Employee", "Candidate", "wrong", "liveness"):
            assert secret not in html


@tc("5.3.1", "5.3.2", "5.3.4")
@pytest.mark.parametrize("signal", ["fire_alarm", "power_loss"])
def test_barrier_releases_and_restores(world, signal):
    gate.release(world.db, 1, signal)
    world.db.commit()
    assert world.lane().state == "released"
    world.scan(None)                                   # a refusal must not close it
    assert world.lane().state == "released"
    gate.restore(world.db, 1)
    assert world.lane().state == "closed"


@tc("5.3.3")
def test_exit_works_with_facegate_stopped(world):
    admin.simulate_outage(world.db, "m4_decision", True, "admin")
    admin.simulate_outage(world.db, "m3_recognition", True, "admin")
    assert gate.exit_gate(world.db, 1) == "Exit allowed"
