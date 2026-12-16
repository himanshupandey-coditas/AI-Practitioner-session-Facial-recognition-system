from sqlalchemy import select

from app import clock
from app.models import Notice


def arrival(db, person) -> None:
    """One in-app notice per candidate per day."""
    if person.type != "candidate":
        return
    now = clock.now(db)
    existing = db.scalars(select(Notice).where(Notice.person_code == person.code,
                                               Notice.kind == "arrival")).all()
    if any(n.at.astimezone(clock.TZ).date() == now.date() for n in existing):
        return
    db.add(Notice(kind="arrival", person_code=person.code, at=now,
                  message=f"{person.name} ({person.code}) has arrived, panel {person.panel}"))
