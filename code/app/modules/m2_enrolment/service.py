"""M2 Enrolment and consent (US-2.1 to 2.4)."""
from datetime import datetime, time, timedelta

from sqlalchemy import select

from app import clock, security
from app.models import Person, Template
from app.modules.m3_recognition.engine import engine
from app.modules.m7_audit import service as audit
from app.modules.m9_admin import settings

NOTICE_VERSION = "draft-1 (not yet approved by legal)"
PHOTO_PROBLEMS = {"blurred": "The photo is blurred",
                  "multiple_faces": "The photo shows more than one face",
                  "covered": "The face is covered"}


def _log(db, person, type, **detail):
    audit.record(db, type, "m2_enrolment", person_code=person.code,
                 person_type=person.type, detail=detail)


def template_expiry(db, person) -> datetime | None:
    """Candidates only: within the set hours after their interview day ends."""
    if person.type == "employee" or not person.interview_date:
        return None
    visit_end = datetime.combine(person.interview_date + timedelta(days=1), time(), clock.TZ)
    # Purging runs periodically, so expire one interval early to stay inside the limit.
    return visit_end + timedelta(hours=settings.get(db, "candidate_template_hours"),
                                 minutes=-settings.get(db, "sync_interval_minutes"))


def enrol(db, person) -> str | None:
    """Creates a template if allowed. Returns the reason when it is not."""
    if person.consent != "given":
        return "Consent has not been given"
    if person.photo_flag != "ok":
        reason = PHOTO_PROBLEMS.get(person.photo_flag, "The photo cannot be used")
        _log(db, person, "photo_rejected", reason=reason)
        return reason
    expires = template_expiry(db, person)
    if expires and expires <= clock.now(db):
        return "The interview visit is over; no face data is kept"
    if person.template is None:
        person.template = Template(
            data=security.encrypt(engine.create_template(person.code)),
            created_at=clock.now(db), expires_at=expires)
        db.flush()
        _log(db, person, "template_created")
    return None


def delete_template(db, person, why) -> None:
    if person.template is not None:
        person.template = None
        db.flush()
        _log(db, person, "template_deleted", why=why)


def give_consent(db, person) -> str | None:
    person.consent, person.consent_at = "given", clock.now(db)
    person.notice_version = NOTICE_VERSION
    _log(db, person, "consent_given", notice=NOTICE_VERSION)
    return enrol(db, person)


def refuse_consent(db, person) -> None:
    person.consent, person.consent_at = "refused", clock.now(db)
    _log(db, person, "consent_refused")
    delete_template(db, person, "consent refused")


def withdraw_consent(db, person) -> None:
    person.consent, person.consent_at = "withdrawn", clock.now(db)
    _log(db, person, "consent_withdrawn")
    delete_template(db, person, "consent withdrawn")


def replace_photo(db, person, flag) -> str | None:
    if flag != "ok" and flag not in PHOTO_PROBLEMS:
        raise ValueError("Unknown photo condition")
    delete_template(db, person, "photo replaced")
    person.photo_flag = flag
    return enrol(db, person)


def purge_expired(db) -> int:
    expired = db.scalars(select(Person).join(Template).where(
        Template.expires_at <= clock.now(db))).all()
    for person in expired:
        delete_template(db, person, "retention period ended")
    return len(expired)


def gallery(db) -> dict[int, bytes]:
    return {t.person_id: security.decrypt(t.data) for t in db.scalars(select(Template))}


def invite_code(person) -> str | None:
    """Non-face entry code for a candidate, valid for the interview date only."""
    if not person.candidate_id or not person.interview_date or person.cancelled:
        return None
    body = f"{person.candidate_id}.{person.interview_date:%Y%m%d}"
    return f"{body}.{security.sign(body)}"
