import csv
import io
from datetime import timedelta

import pytest
from sqlalchemy import select

from app.models import Event, Notice
from app.modules.m8_reporting import service as reporting
from app.modules.m9_admin import service as admin
from app.modules.m9_admin import settings

from .conftest import DAY, PASSWORD, at, candidate

tc = pytest.mark.tc


@tc("8.1.1")
def test_dashboard_totals(world):
    world.scan("E-1")
    world.scan("E-1")                      # the same person is counted once
    world.scan("C-1")
    world.scan("C-3")
    data = reporting.dashboard(world.db, DAY, "admin")
    assert (data["admitted"], data["employees"], data["candidates"]) == (2, 1, 1)
    assert (data["expected"], data["arrived"], data["refused"]) == (2, 1, 1)
    assert data["reasons"] == [("wrong_day", 1)] and data["hourly"] == [(10, 3)]


@tc("8.1.2")
def test_empty_day(world, login):
    data = reporting.dashboard(world.db, DAY + timedelta(days=30), "admin")
    assert data["admitted"] == data["expected"] == data["refused"] == 0
    assert login("admin").get("/dashboard?day=2027-03-20").status_code == 200


@tc("8.2.1", "8.2.2")
def test_filtered_export_is_logged(world, login):
    world.scan("E-1")
    world.scan("C-1")
    world.scan("C-3")
    response = login("admin").get("/log.csv?day=2027-02-15&person_type=candidate&result=admitted")
    rows = list(csv.DictReader(io.StringIO(response.text)))
    assert [r["person"] for r in rows] == ["C-1"]
    event = world.db.scalar(select(Event).where(Event.type == "report_export"))
    assert event.actor == "admin" and event.at


@tc("8.2.3")
def test_formula_injection_is_neutralised(world):
    world.scan("E-1")
    event = reporting.attempts(world.db, DAY, "admin")[0]
    world.db.expunge(event)          # stored events cannot be edited
    event.person_code = "=HYPERLINK(1)"
    assert "'=HYPERLINK(1)" in reporting.export_csv(world.db, [event], "admin")
    world.db.rollback()


@tc("8.3.1", "8.3.2")
def test_arrival_notice_only_on_admission(world):
    world.scan("C-3")
    assert not world.db.scalars(select(Notice)).all()
    world.scan("C-1")
    world.scan("C-1")
    assert [n.person_code for n in world.db.scalars(select(Notice))] == ["C-1"]


@tc("8.3.3")
def test_recruiter_sees_candidates_only(world, login):
    world.scan("E-1")
    world.scan("C-1")
    world.scan(None)
    client = login("recruiter")
    for url in ("/log", "/log.csv", "/dashboard", "/notices", "/log?person_type=employee"):
        text = client.get(url).text
        assert "E-1" not in text and "Unknown" not in text


@tc("8.4.1", "8.4.2")
def test_noshow_at_30_minutes(world):
    codes = lambda: [p.code for p in reporting.dashboard(world.db, DAY, "admin")["noshows"]]
    world.time(at(11, 29))
    assert "C-1" not in codes()
    world.time(at(11, 30))
    assert "C-1" in codes()


@tc("8.4.3")
def test_late_arrival_leaves_the_list(world):
    world.time(at(12, 0))
    world.scan("C-1")
    assert "C-1" not in [p.code for p in reporting.dashboard(world.db, DAY, "admin")["noshows"]]


@tc("9.1.1")
def test_each_role_sees_its_screens(world, login):
    expected = {"guard": {"/gate": 200, "/dashboard": 403, "/admin": 403},
                "recruiter": {"/dashboard": 200, "/gate": 403, "/admin": 403},
                "admin": {"/admin": 200, "/gate": 200, "/log": 200, "/admin/people": 200,
                          "/exceptions": 200, "/simulator": 200, "/notices": 200}}
    for role, pages in expected.items():
        client = login(role)
        for url, status in pages.items():
            assert client.get(url).status_code == status, (role, url)


@tc("9.1.2")
def test_user_without_role_gets_nothing(world, login):
    client = login("norole")
    for url in ("/dashboard", "/gate", "/log", "/admin"):
        response = client.get(url, follow_redirects=False)
        assert response.status_code == 303 and response.headers["location"] == "/login"


@tc("9.1.3")
def test_guard_cannot_open_admin_address(world, login):
    assert login("guard").get("/admin/people").status_code == 403


@tc("9.2.1")
def test_threshold_change_applies_and_is_recorded(world, login):
    client = login("admin")
    client.post("/admin/setting", data={"key": "match_threshold", "value": "0.97",
                                        "csrf_token": client.csrf})
    world.db.expire_all()
    assert settings.get(world.db, "match_threshold") == 0.97
    assert world.scan("E-1").reason == "no_match"
    event = world.db.scalar(select(Event).where(Event.type == "setting_changed"))
    assert event.actor == "admin" and event.at


@tc("9.2.2")
@pytest.mark.parametrize("value", ["1.5", "abc", "nan", "inf"])
def test_impossible_threshold_rejected(world, value):
    with pytest.raises(ValueError):
        admin.change_setting(world.db, "match_threshold", value, "admin")


@tc("9.2.3")
def test_guard_cannot_change_settings(world, login):
    client = login("guard")
    response = client.post("/admin/setting", data={"key": "match_threshold", "value": "0.5",
                                                   "csrf_token": client.csrf})
    assert response.status_code == 403


def test_forms_need_the_csrf_token(world, login):
    response = login("admin").post("/admin/setting", data={"key": "match_threshold", "value": "0.9"})
    assert response.status_code == 403


@tc("9.3.1", "9.3.2")
def test_outage_alert_and_recovery(world):
    admin.simulate_outage(world.db, "m5_gate", True, "admin")
    assert admin.alerts(world.db) == ["m5_gate is not responding"]
    admin.simulate_outage(world.db, "m5_gate", False, "admin")
    assert admin.alerts(world.db) == []


@tc("9.3.3")
def test_availability_matches_known_outage(world):
    for n in range(10):
        admin.simulate_outage(world.db, "m5_gate", n == 0, "admin")
        admin.sample_health(world.db)
    assert admin.availability(world.db) == 90.0


def test_consent_link_flow(world, login):
    world.apps.rows.append(candidate(5))
    world.sync()
    client = login("recruiter")
    url = f"/consent/{world.person('C-5').link_token}"
    token = client.get(url).text.split('name="csrf_token" value="')[1].split('"')[0]
    client.post(url, data={"action": "give", "csrf_token": token})
    assert "Your invite code" in client.get(url).text and "<svg" in client.get(url).text
    assert client.get("/consent/wrong-token").status_code == 404
