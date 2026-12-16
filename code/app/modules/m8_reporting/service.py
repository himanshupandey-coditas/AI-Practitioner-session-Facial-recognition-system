"""M8 Reporting and notifications (US-8.1 to 8.4). Recruiters see candidate data only."""
import csv
import io
from collections import Counter
from datetime import datetime, time, timedelta

from sqlalchemy import select

from app import clock
from app.models import Event, Person
from app.modules.m7_audit import service as audit
from app.modules.m9_admin import settings

COLUMNS = ("time", "lane", "person", "type", "score", "result", "reason", "override", "decided_by")


def attempts(db, day, role, person_type="", result="", search=""):
    start = datetime.combine(day, time(), clock.TZ)
    query = select(Event).where(Event.type == "attempt", Event.at >= start,
                                Event.at < start + timedelta(days=1))
    if role == "recruiter":
        query = query.where(Event.person_type == "candidate")
    elif role != "admin" and role != "guard":
        return []
    if person_type:
        query = query.where(Event.person_type == person_type)
    if result:
        query = query.where(Event.result == result)
    if search:
        query = query.where(Event.person_code == search.strip().upper())
    return db.scalars(query.order_by(Event.at.desc(), Event.id.desc())).all()


def row(event) -> dict:
    return {"time": event.at.astimezone(clock.TZ).strftime("%H:%M:%S"), "lane": event.lane,
            "person": event.person_code or "Unknown", "type": event.person_type or "Not found",
            "score": "" if event.score is None else f"{event.score:.2f}", "result": event.result,
            "reason": event.reason or "", "override": "yes" if event.override else "",
            "decided_by": event.actor or "System"}


def _safe(value):
    text = str(value if value is not None else "")
    return "'" + text if text[:1] in ("=", "+", "-", "@", "\t", "\r") else text


def export_csv(db, events, user) -> str:
    out = io.StringIO()
    writer = csv.writer(out)
    writer.writerow(COLUMNS)
    for event in events:
        writer.writerow([_safe(row(event)[c]) for c in COLUMNS])
    audit.record(db, "report_export", "m8_reporting", actor=user, detail={"rows": len(events)})
    return out.getvalue()


def table_csv(db, header, rows, user, report) -> str:
    out = io.StringIO()
    writer = csv.writer(out)
    writer.writerow(header)
    writer.writerows([[_safe(v) for v in r] for r in rows])
    audit.record(db, "report_export", "m8_reporting", actor=user,
                 detail={"report": report, "rows": len(rows)})
    return out.getvalue()


def summary_rows(data) -> list[tuple]:
    rows = [(k.replace("_", " "), data[k]) for k in
            ("admitted", "employees", "candidates", "expected", "arrived", "attempts",
             "refused", "overrides")]
    rows += [(f"refused: {reason}", n) for reason, n in data["reasons"]]
    return rows


def expected_candidates(db, day):
    return db.scalars(select(Person).where(
        Person.employee_id.is_(None), Person.interview_date == day,
        Person.cancelled.is_(False)).order_by(Person.slot)).all()


def dashboard(db, day, role) -> dict:
    events = attempts(db, day, role)
    admitted = [e for e in events if e.result == "admitted"]
    refused = [e for e in events if e.result == "refused"]
    arrived = {e.person_code for e in admitted if e.person_type == "candidate"}
    expected = expected_candidates(db, day)
    now = clock.now(db)
    late = timedelta(minutes=settings.get(db, "noshow_minutes"))
    missing = [p for p in expected if p.code not in arrived]
    noshows = [p for p in missing if now >= datetime.combine(day, p.slot, clock.TZ) + late]
    panels = {}
    for person in expected:
        panel = panels.setdefault(person.panel or "-", {"expected": 0, "arrived": 0})
        panel["expected"] += 1
        panel["arrived"] += person.code in arrived
    unique = {e.person_code: e.person_type for e in admitted}
    return {
        "admitted": len(unique),
        "employees": sum(t == "employee" for t in unique.values()),
        "candidates": sum(t == "candidate" for t in unique.values()),
        "expected": len(expected), "arrived": sum(p.code in arrived for p in expected),
        "refused": len(refused), "attempts": len(events),
        "overrides": sum(e.override for e in admitted),
        "reasons": Counter(e.reason for e in refused).most_common(),
        "hourly": sorted(Counter(e.at.astimezone(clock.TZ).hour for e in admitted).items()),
        "panels": panels, "noshows": noshows,
    }
