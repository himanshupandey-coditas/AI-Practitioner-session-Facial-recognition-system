"""All business time goes through here, so the demo can be moved to the drive dates."""
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo

from app import config
from app.models import Setting

TZ = ZoneInfo(config.TIMEZONE)


def now(db) -> datetime:
    row = db.get(Setting, "clock_offset_seconds")
    offset = timedelta(seconds=float(row.value)) if row else timedelta()
    return (datetime.now(timezone.utc) + offset).astimezone(TZ)


def set_now(db, moment: datetime) -> None:
    if moment.tzinfo is None:
        moment = moment.replace(tzinfo=TZ)
    seconds = str((moment - datetime.now(timezone.utc)).total_seconds())
    row = db.get(Setting, "clock_offset_seconds")
    if row:
        row.value = seconds
    else:
        db.add(Setting(key="clock_offset_seconds", value=seconds))
    db.flush()
