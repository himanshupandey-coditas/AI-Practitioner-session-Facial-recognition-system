from datetime import timedelta

import pytest
from sqlalchemy import select, text
from sqlalchemy.exc import DBAPIError

from app.models import Capture, Event
from app.modules.m2_enrolment import service as enrolment
from app.modules.m6_guard import service as guard
from app.modules.m7_audit import service as audit
from app.modules.m9_admin import service as admin

from .conftest import DAY, at

tc = pytest.mark.tc


def wrong_day(world):
    world.scan("C-3")
    return world.items("wrong_day")[0]


@tc("6.1.1")
def test_refusal_appears_with_reason_lane_and_time(world):
    item = wrong_day(world)
    assert item.lane == 1 and item.created_at and item in guard.open_items(world.db)


@tc("6.1.2")
def test_two_lanes_oldest_first(world):
    world.scan("C-3", lane=1)
    world.time(at(10, 32))
    world.scan("E-1", lane=2, kind="printed_photo")
    assert [i.lane for i in guard.open_items(world.db)] == [1, 2]


@tc("6.2.1", "7.2.1")
def test_override_needs_admin_then_opens(world):
    item = wrong_day(world)
    guard.request_override(world.db, item.id, "C-3", "Interview moved by phone", "guard", True)
    assert item.status == "pending" and world.lane().state == "closed"
    with pytest.raises(guard.NotAllowed):
        guard.approve(world.db, item.id, "guard", "guard")
    guard.approve(world.db, item.id, "admin", "admin")
    world.db.commit()
    assert item.status == "admitted" and world.lane().state == "open"
    event = world.db.scalar(select(Event).where(Event.override.is_(True)))
    assert event.detail["guard"] == "guard" and event.actor == "admin" and event.at


@tc("6.2.2")
def test_override_without_reason(world):
    item = wrong_day(world)
    with pytest.raises(guard.NotAllowed, match="reason"):
        guard.request_override(world.db, item.id, "C-3", "  ", "guard", True)
    with pytest.raises(guard.NotAllowed, match="photo ID"):
        guard.request_override(world.db, item.id, "C-3", "Moved", "guard", False)


@tc("6.2.3")
def test_nobody_outside_the_records_or_inactive(world):
    item = wrong_day(world)
    with pytest.raises(guard.NotAllowed, match="Not found"):
        guard.request_override(world.db, item.id, "X-99", "Visitor", "guard", True)
    world.hrms.rows[0]["status"] = "left"
    world.sync()
    with pytest.raises(guard.NotAllowed, match="Inactive"):
        guard.request_override(world.db, item.id, "E-1", "Says HR is wrong", "guard", True)


def test_leaver_cannot_be_approved_after_request(world):
    world.scan("E-1", kind="printed_photo")
    item = world.items("liveness_failed")[0]
    guard.request_override(world.db, item.id, "E-1", "Camera glare", "guard", True)
    world.hrms.rows[0]["status"] = "left"
    world.sync()
    with pytest.raises(guard.NotAllowed, match="Inactive"):
        guard.approve(world.db, item.id, "admin", "admin")


@tc("6.3.1")
def test_qr_invite(world):
    code = enrolment.invite_code(world.person("C-1"))
    assert guard.non_face_entry(world.db, 1, code, "guard", True) == (True, None)
    event = world.db.scalar(select(Event).where(Event.type == "attempt"))
    assert event.detail == {"method": "non_face"}


@tc("6.3.2")
def test_employee_id(world):
    assert guard.non_face_entry(world.db, 1, "e-2", "guard", True) == (True, None)


@tc("6.3.3")
def test_invite_for_another_day_or_forged(world):
    old = enrolment.invite_code(world.person("C-3"))
    assert guard.non_face_entry(world.db, 1, old, "guard", True) == (False, "wrong_day")
    assert guard.non_face_entry(world.db, 1, "C-1.20270215.0000000000000000", "guard", True) == (
        False, "invalid_invite")
    assert guard.non_face_entry(world.db, 1, "C-1", "guard", True) == (False, "unknown_id")


@tc("7.1.1")
def test_attempt_fields_are_stored(world):
    world.scan("E-1")
    world.scan("C-3", lane=2)
    stored = world.db.scalars(select(Event).where(Event.type == "attempt").order_by(Event.id)).all()
    assert [e.result for e in stored] == ["admitted", "refused"]
    assert stored[1].at and stored[1].lane == 2 and stored[1].reason == "wrong_day" and stored[1].score


@tc("7.1.2")
def test_duplicate_stored_once(db):
    first = audit.record(db, "attempt", "test", event_uuid="abc")
    assert audit.record(db, "attempt", "test", event_uuid="abc").id == first.id


@tc("7.1.3")
def test_late_event_keeps_original_time(world):
    event = audit.record(world.db, "attempt", "test", at=at(8), event_uuid="late")
    assert event.at == at(8)


@tc("7.2.2")
def test_setting_change_and_export_name_the_actor(world):
    from app.modules.m8_reporting import service as reporting
    admin.change_setting(world.db, "match_threshold", "0.9", "admin")
    reporting.export_csv(world.db, [], "recruiter")
    by_type = {e.type: e for e in world.db.scalars(select(Event))}
    assert by_type["setting_changed"].actor == "admin" and by_type["report_export"].actor == "recruiter"


@tc("7.2.3")
def test_audit_events_cannot_be_edited(world):
    with pytest.raises(DBAPIError, match="cannot be edited"):
        world.db.execute(text("UPDATE events SET result='admitted'"))
    world.db.rollback()


@tc("7.3.1")
def test_templates_and_captures_are_encrypted(world):
    world.scan(None)
    assert b"simulated" not in world.person("E-1").template.data
    assert b"simulated" not in world.db.scalar(select(Capture)).data


@tc("7.3.2")
def test_refused_images_deleted_after_7_days(world):
    world.scan(None)
    world.time(at(10, 0, DAY + timedelta(days=6)))
    assert audit.purge(world.db)["images"] == 0
    world.time(at(11, 0, DAY + timedelta(days=7)))
    assert audit.purge(world.db)["images"] == 1


def test_audit_records_deleted_after_a_year(world):
    world.scan("E-1")
    world.time(at(10, 0, DAY + timedelta(days=366)))
    assert audit.purge(world.db)["events"] > 0


@tc("6.1.3", "7.3.3")
def test_roles_cannot_read_beyond_their_screens(world, login):
    assert login("recruiter").get("/gate").status_code == 403
    assert login("guard").get("/log").status_code == 403
    assert login("guard").get("/log.csv").status_code == 403
