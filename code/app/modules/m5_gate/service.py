"""M5 Gate control (US-5.1 to 5.3). A simulated barrier; replace with a hardware driver.

The gate screen only ever shows "Enter", "See the guard" or nothing.
"""
from datetime import timedelta

from app import clock
from app.models import GateException, Lane
from app.modules.m7_audit import service as audit
from app.modules.m9_admin import settings

ENTER, SEE_GUARD = "Enter", "See the guard"


def lane(db, number) -> Lane:
    """Current lane state; an open barrier that nobody used closes after the set time."""
    state = db.get(Lane, number, with_for_update=True)
    if state is None:
        raise ValueError("Unknown lane")
    if state.state == "open":
        limit = timedelta(seconds=settings.get(db, "barrier_close_seconds"))
        if clock.now(db) - state.opened_at >= limit:
            _close(state)
    return state


def _close(state):
    state.state, state.message, state.opened_at = "closed", "", None


def _log(db, number, result, **detail):
    audit.record(db, "gate", "m5_gate", lane=number, result=result, detail=detail)


def open_gate(db, number, request_id) -> bool:
    state = lane(db, number)
    if state.state == "released":
        return False
    state.state, state.message, state.opened_at = "open", ENTER, clock.now(db)
    _log(db, number, "opened", request_id=request_id)
    return True


def refuse(db, number) -> None:
    state = lane(db, number)
    if state.state != "released":
        _close(state)
        state.message = SEE_GUARD


def walk_through(db, number, people=1) -> str:
    state = lane(db, number)
    if state.state == "closed":
        return "The barrier is closed"
    released = state.state == "released"
    if not released:
        _close(state)
    if people > 1 and not released:
        _log(db, number, "tailgating")
        db.add(GateException(lane=number, reason="tailgating", created_at=clock.now(db)))
        return "Tailgating alert raised"
    _log(db, number, "passage")
    return "One person passed"


def release(db, number, why) -> None:
    """Fire alarm or power loss: people can always get out."""
    state = lane(db, number)
    state.state, state.message = "released", ""
    _log(db, number, "released", why=why)


def restore(db, number) -> None:
    state = lane(db, number)
    _close(state)
    _log(db, number, "restored")


def exit_gate(db, number) -> str:
    """Exit never uses face recognition and works even if FaceGate's decisions do not."""
    _log(db, number, "exit")
    return "Exit allowed"
