import os
import secrets
from datetime import date, datetime, time, timedelta

from cryptography.fernet import Fernet
from sqlalchemy import create_engine, text
from sqlalchemy.engine import make_url

URL = os.environ.get("TEST_DATABASE_URL", "postgresql+psycopg://facegate@127.0.0.1:5433/facegate_test")
assert make_url(URL).database.endswith("_test"), "Tests erase the database; use one ending in _test"
os.environ.update(DATABASE_URL=URL, SCHEDULER="off", DEMO_MODE="true",
                  SECRET_KEY=secrets.token_hex(16), DATA_KEY=Fernet.generate_key().decode())

_admin = create_engine(make_url(URL).set(database="postgres"), isolation_level="AUTOCOMMIT")
with _admin.connect() as conn:
    name = make_url(URL).database
    if not conn.scalar(text("SELECT 1 FROM pg_database WHERE datname=:n"), {"n": name}):
        conn.execute(text(f'CREATE DATABASE "{name}"'))
_admin.dispose()

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select

from app import clock
from app.db import Base, SessionLocal, engine, init_db
from app.main import app
from app.models import GateException, Lane, Person
from app.modules.m1_data_sync.adapters import SourceError
from app.modules.m1_data_sync.service import sync
from app.modules.m2_enrolment import service as enrolment
from app.modules.m3_recognition.engine import Capture
from app.modules.m4_decision import service as decision
from app.modules.m9_admin import service as admin

DAY = date(2027, 2, 15)


def at(hour, minute=0, day=DAY):
    return datetime.combine(day, time(hour, minute), clock.TZ)


def employee(n, status="active", photo="ok", email=None):
    return {"id": f"E-{n}", "email": email or f"e{n}@example.com", "name": f"Employee {n}",
            "status": status, "photo": photo}


def candidate(n, day=DAY, slot="11:00", photo="ok", cancelled=False, email=None):
    return {"id": f"C-{n}", "email": email or f"c{n}@example.com", "name": f"Candidate {n}",
            "interview_date": day.isoformat(), "slot": slot, "panel": "Engineering",
            "cancelled": cancelled, "photo": photo}


class Fake:
    def __init__(self, name, rows):
        self.name, self.rows, self.down = name, rows, False

    def fetch(self):
        if self.down:
            raise SourceError(f"{self.name} unavailable")
        return [dict(r) for r in self.rows]


class World:
    """A seeded database with stand-ins for both source systems."""

    def __init__(self, db):
        self.db = db
        self.hrms = Fake("hrms", [employee(1), employee(2), employee(3)])
        self.apps = Fake("applicants", [candidate(1), candidate(2, slot="14:00"),
                                        candidate(3, day=DAY + timedelta(days=1))])

    def sync(self):
        report = sync(self.db, self.hrms, self.apps)
        self.db.commit()
        return report

    def person(self, code) -> Person:
        column = Person.employee_id if code.startswith("E") else Person.candidate_id
        return self.db.scalar(select(Person).where(column == code))

    def enrol_all(self):
        for person in self.db.scalars(select(Person)).all():
            enrolment.give_consent(self.db, person)
        self.db.commit()

    def time(self, moment):
        clock.set_now(self.db, moment)
        self.db.commit()

    def scan(self, code=None, lane=1, **kwargs):
        result = decision.decide(self.db, lane, Capture(code, **kwargs))
        self.db.commit()
        return result

    def lane(self, number=1) -> Lane:
        return self.db.get(Lane, number)

    def items(self, reason=None):
        query = select(GateException).order_by(GateException.id)
        if reason:
            query = query.where(GateException.reason == reason)
        return self.db.scalars(query).all()


@pytest.fixture
def db():
    engine.dispose()
    with engine.begin() as conn:
        conn.execute(text("DROP SCHEMA public CASCADE"))
        conn.execute(text("CREATE SCHEMA public"))
    init_db()
    with SessionLocal() as session:
        yield session


@pytest.fixture
def world(db):
    w = World(db)
    db.add_all([Lane(id=1), Lane(id=2)])
    clock.set_now(db, at(10, 30))
    w.sync()
    w.enrol_all()
    return w


PASSWORD = secrets.token_urlsafe(12)


@pytest.fixture
def login(world):
    for role in ("admin", "guard", "recruiter"):
        admin.create_user(world.db, role, PASSWORD, role)
    admin.create_user(world.db, "norole", PASSWORD, "")
    world.db.commit()

    def sign_in(name):
        client = TestClient(app)
        client.get("/login")
        token = client.get("/login").text.split('name="csrf_token" value="')[1].split('"')[0]
        client.post("/login", data={"username": name, "password": PASSWORD, "csrf_token": token})
        page = client.get("/login").text
        client.csrf = page.split('name="csrf_token" value="')[1].split('"')[0]
        return client

    return sign_in
