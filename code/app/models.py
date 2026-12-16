from datetime import date, datetime, time

from sqlalchemy import JSON, DateTime, ForeignKey, LargeBinary
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db import Base

TS = DateTime(timezone=True)


class Person(Base):
    __tablename__ = "people"
    id: Mapped[int] = mapped_column(primary_key=True)
    email: Mapped[str] = mapped_column(unique=True)
    name: Mapped[str]
    employee_id: Mapped[str | None] = mapped_column(unique=True)
    candidate_id: Mapped[str | None] = mapped_column(unique=True)
    active: Mapped[bool] = mapped_column(default=True)          # HRMS status
    interview_date: Mapped[date | None]
    slot: Mapped[time | None]
    panel: Mapped[str | None]
    cancelled: Mapped[bool] = mapped_column(default=False)
    photo_flag: Mapped[str] = mapped_column(default="ok")       # simulated photo quality
    source_photo_flag: Mapped[str] = mapped_column(default="ok")
    consent: Mapped[str] = mapped_column(default="none")        # none|given|refused|withdrawn
    consent_at: Mapped[datetime | None] = mapped_column(TS)
    notice_version: Mapped[str | None]
    link_token: Mapped[str] = mapped_column(unique=True)
    template: Mapped["Template | None"] = relationship(cascade="all, delete-orphan", uselist=False)

    @property
    def type(self) -> str:                                      # in both sources -> employee
        return "employee" if self.employee_id else "candidate"

    @property
    def code(self) -> str:
        return self.employee_id or self.candidate_id


class Template(Base):
    __tablename__ = "templates"
    id: Mapped[int] = mapped_column(primary_key=True)
    person_id: Mapped[int] = mapped_column(ForeignKey("people.id"), unique=True)
    data: Mapped[bytes] = mapped_column(LargeBinary)            # encrypted
    created_at: Mapped[datetime] = mapped_column(TS)
    expires_at: Mapped[datetime | None] = mapped_column(TS)


class Event(Base):
    __tablename__ = "events"
    id: Mapped[int] = mapped_column(primary_key=True)
    uuid: Mapped[str] = mapped_column(unique=True)
    type: Mapped[str] = mapped_column(index=True)
    at: Mapped[datetime] = mapped_column(TS, index=True)
    source: Mapped[str]
    person_code: Mapped[str | None]
    person_type: Mapped[str | None]
    lane: Mapped[int | None]
    result: Mapped[str | None]
    reason: Mapped[str | None]
    score: Mapped[float | None]
    override: Mapped[bool] = mapped_column(default=False)
    actor: Mapped[str | None]
    detail: Mapped[dict] = mapped_column(JSON, default=dict)


class Capture(Base):
    """Stand-in for the image of a refused person; encrypted and short-lived."""
    __tablename__ = "captures"
    id: Mapped[int] = mapped_column(primary_key=True)
    event_uuid: Mapped[str]
    data: Mapped[bytes] = mapped_column(LargeBinary)
    delete_at: Mapped[datetime] = mapped_column(TS)


class GateException(Base):
    __tablename__ = "exceptions"
    id: Mapped[int] = mapped_column(primary_key=True)
    lane: Mapped[int]
    reason: Mapped[str]
    person_code: Mapped[str | None]
    score: Mapped[float | None]
    created_at: Mapped[datetime] = mapped_column(TS)
    status: Mapped[str] = mapped_column(default="open")         # open|pending|admitted|closed
    override_code: Mapped[str | None]
    override_reason: Mapped[str | None]
    guard: Mapped[str | None]
    approver: Mapped[str | None]
    resolved_at: Mapped[datetime | None] = mapped_column(TS)


class Lane(Base):
    __tablename__ = "lanes"
    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=False)
    state: Mapped[str] = mapped_column(default="closed")        # closed|open|released
    message: Mapped[str] = mapped_column(default="")
    opened_at: Mapped[datetime | None] = mapped_column(TS)
    misses: Mapped[int] = mapped_column(default=0)
    missed_at: Mapped[datetime | None] = mapped_column(TS)


class User(Base):
    __tablename__ = "users"
    username: Mapped[str] = mapped_column(primary_key=True)
    password_hash: Mapped[str]
    role: Mapped[str]                                           # guard|recruiter|admin|""


class Setting(Base):
    __tablename__ = "settings"
    key: Mapped[str] = mapped_column(primary_key=True)
    value: Mapped[str]


class Notice(Base):
    __tablename__ = "notices"
    id: Mapped[int] = mapped_column(primary_key=True)
    kind: Mapped[str]
    person_code: Mapped[str]
    message: Mapped[str]
    at: Mapped[datetime] = mapped_column(TS)


class HealthSample(Base):
    __tablename__ = "health_samples"
    id: Mapped[int] = mapped_column(primary_key=True)
    module: Mapped[str]
    ok: Mapped[bool]
    at: Mapped[datetime] = mapped_column(TS)
