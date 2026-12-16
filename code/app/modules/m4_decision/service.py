"""M4 Access decision (US-4.1 to 4.3). Reads only the local copy of people and templates."""
import logging
import uuid
from dataclasses import dataclass
from datetime import timedelta

from app import clock
from app.models import GateException, Person
from app.modules.m2_enrolment import service as enrolment
from app.modules.m3_recognition import engine as recognition
from app.modules.m4_decision.rules import refusal_reason
from app.modules.m5_gate import service as gate
from app.modules.m7_audit import service as audit
from app.modules.m8_reporting import notices
from app.modules.m9_admin import service as admin
from app.modules.m9_admin import settings

log = logging.getLogger(__name__)


@dataclass
class Decision:
    admitted: bool
    reason: str | None = None
    person_code: str | None = None
    score: float | None = None
    request_id: str = ""


def evaluate(db, capture) -> tuple[Person | None, str | None, float | None]:
    if not recognition.engine.is_live(capture):
        return None, "liveness_failed", None
    matches = recognition.engine.match(capture, enrolment.gallery(db))
    top = matches[0][1] if matches else 0.0
    if top < settings.get(db, "match_threshold"):
        return None, "no_match", top
    if len(matches) > 1 and round(top - matches[1][1], 6) < settings.get(db, "close_match_gap"):
        return None, "close_match", top
    person = db.get(Person, matches[0][0])
    return person, refusal_reason(db, person, clock.now(db)), top


def _retry_limit_reached(db, lane) -> bool:
    now = clock.now(db)
    state = gate.lane(db, lane)
    if state.missed_at is None or now - state.missed_at > timedelta(seconds=60):
        state.misses = 0
    state.misses, state.missed_at = state.misses + 1, now
    if state.misses > settings.get(db, "max_retries"):
        state.misses = 0
        return True
    return False


def _decide(db, lane, capture) -> Decision:
    if admin.is_down(db, "m4_decision") or admin.is_down(db, "m3_recognition"):
        raise RuntimeError("decision service unavailable")
    person, reason, score = evaluate(db, capture)
    decision = Decision(reason is None, reason, person.code if person else None, score,
                        str(uuid.uuid4()))
    event = audit.record(
        db, "attempt", "m4_decision", lane=lane, person_code=decision.person_code,
        person_type=person.type if person else None, score=score, reason=reason,
        result="admitted" if decision.admitted else "refused",
        event_uuid=decision.request_id)
    if decision.admitted:
        gate.lane(db, lane).misses = 0
        gate.open_gate(db, lane, decision.request_id)
        notices.arrival(db, person)
        return decision
    gate.refuse(db, lane)
    audit.keep_capture(db, event, f"simulated capture: {capture.kind}")
    if reason != "no_match" or _retry_limit_reached(db, lane):
        db.add(GateException(lane=lane, reason=reason, person_code=decision.person_code,
                             score=score, created_at=clock.now(db)))
    return decision


def decide(db, lane, capture) -> Decision:
    """Any failure leaves the gate closed; guards then check identity manually."""
    try:
        with db.begin_nested():
            return _decide(db, lane, capture)
    except Exception:
        log.exception("Decision failed on lane %s", lane)
        gate.refuse(db, lane)
        audit.record(db, "attempt", "m4_decision", lane=lane, result="refused",
                     reason="system_failure")
        return Decision(False, "system_failure")
