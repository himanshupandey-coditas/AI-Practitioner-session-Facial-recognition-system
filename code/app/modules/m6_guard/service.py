"""M6 Guard console (US-6.1 to 6.3). Every override needs a second approval by an admin."""
from datetime import datetime

from sqlalchemy import or_, select

from app import clock, security
from app.models import GateException, Person
from app.modules.m4_decision.rules import refusal_reason
from app.modules.m5_gate import service as gate
from app.modules.m7_audit import service as audit
from app.modules.m8_reporting import notices


class NotAllowed(ValueError):
    pass


def find_person(db, code) -> Person | None:
    code = (code or "").strip().upper()
    if not code:
        return None
    return db.scalar(select(Person).where(or_(Person.employee_id == code,
                                              Person.candidate_id == code)))


def open_items(db):
    return db.scalars(select(GateException).where(GateException.status.in_(["open", "pending"]))
                      .order_by(GateException.created_at, GateException.id)).all()


def _get(db, exception_id, status):
    item = db.get(GateException, exception_id, with_for_update=True)
    if item is None or item.status != status:
        raise NotAllowed("This item has already been handled")
    return item


def _eligible(db, code) -> Person:
    person = find_person(db, code)
    if person is None:
        raise NotAllowed("Not found in the HRMS or applicant records. Nobody else may be admitted")
    if person.type == "employee" and not person.active:
        raise NotAllowed("Inactive employees can never be admitted")
    return person


def request_override(db, exception_id, code, reason, guard, id_checked: bool):
    item = _get(db, exception_id, "open")
    if item.reason == "tailgating":
        raise NotAllowed("A tailgating alert cannot be overridden; acknowledge it instead")
    if not (reason or "").strip():
        raise NotAllowed("A reason is required")
    if not id_checked:
        raise NotAllowed("Confirm that you checked a photo ID")
    person = _eligible(db, code)
    item.status, item.guard = "pending", guard
    item.override_code, item.override_reason = person.code, reason.strip()
    audit.record(db, "override_requested", "m6_guard", lane=item.lane, actor=guard,
                 person_code=person.code, person_type=person.type, reason=item.reason,
                 detail={"why": reason.strip()})


def approve(db, exception_id, approver, role):
    if role != "admin":
        raise NotAllowed("Only an admin can approve an override")
    item = _get(db, exception_id, "pending")
    if approver == item.guard:
        raise NotAllowed("The person who asked cannot also approve")
    person = _eligible(db, item.override_code)          # status may have changed since
    if not gate.open_gate(db, item.lane, f"override-{item.id}"):
        raise NotAllowed("The lane is released; no gate command is needed")
    item.status, item.approver, item.resolved_at = "admitted", approver, clock.now(db)
    audit.record(db, "attempt", "m6_guard", lane=item.lane, actor=approver, override=True,
                 person_code=person.code, person_type=person.type, result="admitted",
                 reason=item.reason, score=item.score,
                 detail={"guard": item.guard, "approver": approver, "why": item.override_reason})
    notices.arrival(db, person)


def close(db, exception_id, actor, note=""):
    """Keep the gate closed (or acknowledge an alert, or reject a pending override)."""
    item = db.get(GateException, exception_id, with_for_update=True)
    if item is None or item.status not in ("open", "pending"):
        raise NotAllowed("This item has already been handled")
    item.status, item.resolved_at = "closed", clock.now(db)
    audit.record(db, "exception_closed", "m6_guard", lane=item.lane, actor=actor,
                 reason=item.reason, detail={"note": note})


def _read_credential(db, credential):
    """An employee ID, or a signed candidate invite code. Returns (person, problem)."""
    parts = (credential or "").strip().split(".")
    if len(parts) == 3:
        candidate_id, day, signature = parts
        if security.sign(f"{candidate_id}.{day}") != signature.lower():
            return None, "invalid_invite"
        person = find_person(db, candidate_id)
        try:
            invite_date = datetime.strptime(day, "%Y%m%d").date()
        except ValueError:
            return None, "invalid_invite"
        if person and person.type == "candidate" and invite_date != person.interview_date:
            return person, "old_invite"
        return person, None if person else "invalid_invite"
    person = find_person(db, credential)
    if person is None or person.employee_id != (credential or "").strip().upper():
        return None, "unknown_id"
    return person, None


def non_face_entry(db, lane, credential, guard, id_checked: bool):
    """Returns (admitted, reason)."""
    if not id_checked:
        raise NotAllowed("Confirm that you checked a photo ID")
    person, problem = _read_credential(db, credential)
    reason = problem or refusal_reason(db, person, clock.now(db))
    audit.record(db, "attempt", "m6_guard", lane=lane, actor=guard,
                 person_code=person.code if person else None,
                 person_type=person.type if person else None,
                 result="refused" if reason else "admitted", reason=reason,
                 detail={"method": "non_face"})
    if reason:
        gate.refuse(db, lane)
        if person:
            db.add(GateException(lane=lane, reason=reason, person_code=person.code,
                                 created_at=clock.now(db)))
    else:
        gate.open_gate(db, lane, "non-face")
        notices.arrival(db, person)
    return reason is None, reason
