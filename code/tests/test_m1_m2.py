from datetime import timedelta

import pytest
from sqlalchemy import select

from app.models import Event, Person
from app.modules.m2_enrolment import service as enrolment
from app.modules.m9_admin import settings

from .conftest import DAY, at, candidate, employee

tc = pytest.mark.tc


def events(world, type):
    return world.db.scalars(select(Event).where(Event.type == type).order_by(Event.id)).all()


@tc("1.1.1")
def test_new_joiner_syncs(world):
    world.hrms.rows.append(employee(9))
    world.sync()
    assert world.person("E-9").type == "employee"
    assert settings.get(world.db, "sync_interval_minutes") <= 15


@tc("1.1.2")
def test_leaver_is_deactivated_and_refused(world):
    world.hrms.rows[0]["status"] = "left"
    world.sync()
    assert not world.person("E-1").active
    assert world.scan("E-1").reason == "inactive_employee"


@tc("1.1.3")
def test_person_in_both_sources_is_one_employee(world):
    world.apps.rows.append(candidate(9, email="e1@example.com"))
    world.sync()
    person = world.person("E-1")
    assert person.type == "employee" and person.candidate_id == "C-9"
    assert len(world.db.scalars(select(Person).where(Person.email == "e1@example.com")).all()) == 1


@tc("1.2.1")
def test_new_interview_syncs(world):
    world.apps.rows.append(candidate(8, slot="15:00"))
    world.sync()
    assert world.person("C-8").slot.hour == 15


@tc("1.2.2")
def test_moved_interview(world):
    world.apps.rows[0]["interview_date"] = (DAY + timedelta(days=2)).isoformat()
    world.sync()
    assert world.scan("C-1").reason == "wrong_day"


@tc("1.2.3")
def test_cancelled_interview_removes_access(world):
    world.apps.rows[0]["cancelled"] = True
    world.sync()
    assert world.scan("C-1").reason == "no_active_interview"


@tc("1.3.1")
def test_source_outage_alerts_and_keeps_data(world):
    world.hrms.down = True
    report = world.sync()
    assert "hrms unavailable" in report["errors"][0]
    assert world.person("E-1").active
    assert events(world, "sync")[-1].result == "failed"


@tc("1.3.2")
def test_partial_run_loads_valid_rows(world):
    world.hrms.rows += [{"id": "E-7"}, employee(8)]
    report = world.sync()
    assert world.person("E-8") and any("row 4" in e for e in report["errors"])


@tc("1.3.3")
def test_recovery_without_duplicates(world):
    world.hrms.down = True
    world.hrms.rows.append(employee(9))
    world.sync()
    world.hrms.down = False
    world.sync()
    world.sync()
    assert len(world.db.scalars(select(Person).where(Person.employee_id == "E-9")).all()) == 1


def fresh(world, **candidate_fields):
    world.apps.rows.append(candidate(5, **candidate_fields))
    world.sync()
    return world.person("C-5")


@tc("2.1.1")
def test_consent_is_stored_with_notice_version(world):
    person = fresh(world)
    assert enrolment.give_consent(world.db, person) is None
    assert person.consent == "given" and person.consent_at and person.notice_version
    assert person.template


@tc("2.1.2", "2.1.4")
def test_no_template_without_consent(world):
    person = fresh(world)
    assert enrolment.enrol(world.db, person) and person.template is None
    enrolment.refuse_consent(world.db, person)
    assert person.template is None


@tc("2.1.3")
def test_notice_states_purpose_retention_and_alternative(world, login):
    client = login("admin")
    html = client.get(f"/consent/{fresh(world).link_token}").text
    for words in ("Purpose:", "Retention:", "You do not have to agree", "24 hours"):
        assert words in html


@tc("2.2.1", "2.2.2")
@pytest.mark.parametrize("flag,words", [("blurred", "blurred"), ("multiple_faces", "more than one"),
                                        ("covered", "covered")])
def test_bad_photo_is_rejected_with_reason(world, flag, words):
    person = fresh(world, photo=flag)
    assert words in enrolment.give_consent(world.db, person)
    assert person.template is None


@tc("2.2.3")
def test_replacement_photo(world):
    person = fresh(world, photo="blurred")
    enrolment.give_consent(world.db, person)
    assert enrolment.replace_photo(world.db, person, "ok") is None and person.template
    world.sync()                       # unchanged source photo must not undo the replacement
    assert person.photo_flag == "ok" and person.template


@tc("2.3.1", "2.3.3")
def test_withdrawal_deletes_template_and_stops_matching(world):
    person = world.person("E-1")
    assert world.scan("E-1").admitted
    enrolment.withdraw_consent(world.db, person)
    assert person.template is None
    assert events(world, "consent_withdrawn") and events(world, "template_deleted")
    assert world.scan("E-1").reason == "no_match"


@tc("2.3.2")
def test_guard_route_after_withdrawal(world):
    from app.modules.m6_guard import service as guard
    enrolment.withdraw_consent(world.db, world.person("E-1"))
    assert guard.non_face_entry(world.db, 1, "E-1", "guard", True) == (True, None)


@tc("2.4.1", "2.4.3")
def test_candidate_template_expires(world):
    world.time(at(0, 0, DAY + timedelta(days=2)))
    assert enrolment.purge_expired(world.db) >= 2
    assert world.person("C-1").template is None and world.person("E-1").template
    assert events(world, "template_deleted")[-1].detail["why"] == "retention period ended"
    assert world.scan("C-1").reason == "no_match"


@tc("2.4.2")
def test_deleted_within_24_hours_not_before_visit_ends(world):
    world.time(at(23, 0))
    enrolment.purge_expired(world.db)
    assert world.person("C-1").template
    end_of_visit = at(0, 0, DAY + timedelta(days=1))
    assert world.person("C-1").template.expires_at <= end_of_visit + timedelta(hours=24)
