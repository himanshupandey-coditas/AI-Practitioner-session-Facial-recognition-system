"""Business rules, shared by face entry and non-face entry."""
from datetime import datetime, timedelta

from app.modules.m9_admin import settings


def refusal_reason(db, person, now) -> str | None:
    """None means the person may enter now."""
    if person.type == "employee":
        return None if person.active else "inactive_employee"
    if person.cancelled or person.interview_date is None:
        return "no_active_interview"
    if now.date() != person.interview_date:
        return "wrong_day"
    start = datetime.combine(person.interview_date, person.slot, now.tzinfo)
    if now < start - timedelta(minutes=settings.get(db, "early_entry_minutes")):
        return "too_early"
    return None                                  # valid until the end of that day
