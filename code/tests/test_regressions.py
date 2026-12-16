from sqlalchemy import select

from app.models import Event

from .conftest import DAY, at, candidate, employee


def test_expired_template_is_not_recreated_by_sync(world):
    from app.modules.m2_enrolment import service as enrolment
    world.time(at(12, 0, DAY.replace(day=20)))
    enrolment.purge_expired(world.db)
    world.sync()
    assert world.person("C-1").template is None


def test_different_photos_in_both_sources_do_not_churn(world):
    world.apps.rows.append(candidate(9, email="e1@example.com", photo="covered"))
    world.sync()
    before = len(world.db.scalars(select(Event)).all())
    world.sync()
    assert world.person("E-1").template
    assert len(world.db.scalars(select(Event)).all()) == before + 1       # only the sync event


def test_hired_candidate_is_recognised_by_employee_id(world):
    world.hrms.rows.append(employee(9, email="c1@example.com"))
    world.sync()
    assert world.scan("E-9").admitted


def test_summary_and_exception_exports(world, login):
    world.scan("C-3")
    admin = login("admin")
    assert "refused: wrong_day" in admin.get("/summary.csv").text
    assert "wrong_day" in admin.get("/exceptions.csv").text
    assert login("guard").get("/exceptions.csv").status_code == 403
