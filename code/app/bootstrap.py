import os
from datetime import datetime

from sqlalchemy import select

from app import clock, config
from app.models import Lane, Person, Setting, User
from app.modules.m1_data_sync.adapters import default_sources
from app.modules.m1_data_sync.service import sync
from app.modules.m2_enrolment import service as enrolment
from app.modules.m9_admin import service as admin

# Left without consent so the consent screens and the guard route can be shown.
NO_DEMO_CONSENT = {"E-0019", "E-0020", "C-0019", "C-0020"}


def check_config():
    if not config.SECRET_KEY or not config.DATA_KEY:
        raise RuntimeError("SECRET_KEY and DATA_KEY must be set. Run setup.ps1 to create .env")


def bootstrap(db, sources=None):
    for number in config.LANES:
        if not db.get(Lane, number):
            db.add(Lane(id=number))
    db.flush()
    if config.DEMO_MODE and not db.get(Setting, "clock_offset_seconds"):
        clock.set_now(db, datetime.fromisoformat(config.DRIVE_START + "T09:00:00"))
    for role in admin.ROLES:
        name, password = role, os.getenv(f"{role.upper()}_PASSWORD")
        if password and not db.get(User, name):
            admin.create_user(db, name, password, role)
    first_run = db.scalar(select(Person.id).limit(1)) is None
    sync(db, *(sources or default_sources()))
    if first_run and os.getenv("DEMO_SEED_CONSENT", "false").lower() == "true":
        for person in db.scalars(select(Person)).all():
            if person.code not in NO_DEMO_CONSENT:
                enrolment.give_consent(db, person)
