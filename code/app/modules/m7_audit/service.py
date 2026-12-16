"""M7 Event and audit log (US-7.1 to 7.3). Every module writes here."""
import uuid as uuidlib
from datetime import timedelta

from sqlalchemy import delete, select

from app import clock, security
from app.models import Capture, Event
from app.modules.m9_admin import settings


def record(db, type, source, *, at=None, event_uuid=None, **fields) -> Event:
    """Stores an event once; sending the same uuid again returns the first one."""
    if event_uuid:
        existing = db.scalar(select(Event).where(Event.uuid == event_uuid))
        if existing:
            return existing
    event = Event(uuid=event_uuid or str(uuidlib.uuid4()), type=type, source=source,
                  at=at or clock.now(db), **fields)
    db.add(event)
    db.flush()
    return event


def keep_capture(db, event: Event, description: str) -> None:
    days = settings.get(db, "refused_image_days")
    db.add(Capture(event_uuid=event.uuid, data=security.encrypt(description.encode()),
                   delete_at=event.at + timedelta(days=days)))


def purge(db) -> dict:
    now = clock.now(db)
    images = db.execute(delete(Capture).where(Capture.delete_at <= now)).rowcount
    cutoff = now - timedelta(days=settings.get(db, "audit_retention_days"))
    events = db.execute(delete(Event).where(Event.at < cutoff)).rowcount
    return {"images": images, "events": events}
