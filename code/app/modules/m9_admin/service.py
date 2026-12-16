"""M9 Admin and security (US-9.1 to 9.3)."""
from datetime import timedelta

from sqlalchemy import select

from app import clock, config, security
from app.models import HealthSample, Setting, User
from app.modules.m7_audit import service as audit
from app.modules.m9_admin import settings

ROLES = ("guard", "recruiter", "admin")


def create_user(db, username, password, role, actor="system"):
    if role not in ROLES + ("",):
        raise ValueError("Unknown role")
    if not username or len(password) < 10:
        raise ValueError("Username required and password of at least 10 characters")
    if db.get(User, username):
        raise ValueError("That username already exists")
    db.add(User(username=username, password_hash=security.hash_password(password), role=role))
    audit.record(db, "user_created", "m9_admin", actor=actor, detail={"user": username, "role": role})


def authenticate(db, username, password) -> User | None:
    user = db.get(User, username)
    if user and security.check_password(password, user.password_hash):
        return user
    return None


def change_setting(db, key, value, actor):
    old = settings.get(db, key)
    new = settings.put(db, key, value)
    audit.record(db, "setting_changed", "m9_admin", actor=actor,
                 detail={"setting": key, "from": old, "to": new})


def is_down(db, module) -> bool:
    row = db.get(Setting, f"outage_{module}")
    return bool(row and row.value == "1")


def simulate_outage(db, module, down: bool, actor):
    if module not in config.MODULES:
        raise ValueError("Unknown module")
    row = db.get(Setting, f"outage_{module}") or Setting(key=f"outage_{module}", value="0")
    row.value = "1" if down else "0"
    db.merge(row)
    db.flush()
    audit.record(db, "health", "m9_admin", actor=actor,
                 result="down" if down else "up", detail={"module": module})


def sample_health(db):
    now = clock.now(db)
    for module in config.MODULES:
        db.add(HealthSample(module=module, ok=not is_down(db, module), at=now))


def alerts(db) -> list[str]:
    return [f"{m} is not responding" for m in config.MODULES if is_down(db, m)]


def availability(db, module="m5_gate", days=30) -> float | None:
    """Share of health samples that were healthy, as a percentage."""
    since = clock.now(db) - timedelta(days=days)
    values = db.scalars(select(HealthSample.ok).where(
        HealthSample.module == module, HealthSample.at >= since)).all()
    return round(100 * sum(values) / len(values), 2) if values else None
