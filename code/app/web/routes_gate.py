"""Gate monitor, override approvals, the gate simulator and the gate screen."""
from fastapi import APIRouter, Depends, Form, Request
from sqlalchemy import select

from app import config
from app.models import GateException, Person
from app.modules.m3_recognition.engine import Capture
from app.modules.m4_decision import service as decision
from app.modules.m5_gate import service as gate
from app.modules.m6_guard import service as guard
from app.modules.m8_reporting import service as reporting
from app.web.common import csrf, done, get_db, page, require

router = APIRouter()
staff = require("guard", "admin")


@router.get("/gate")
def monitor(request: Request, user=Depends(staff), db=Depends(get_db)):
    lanes = [gate.lane(db, n) for n in config.LANES]
    events = reporting.attempts(db, _today(db), user.role)[:10]
    return page(request, db, "gate.html", user, lanes=lanes, items=guard.open_items(db),
                latest=[reporting.row(e) for e in events])


def _today(db):
    from app import clock
    return clock.now(db).date()


def _act(request, db, action, success):
    try:
        action()
    except ValueError as error:
        db.rollback()
        return done(request, db, "/gate", str(error))
    return done(request, db, "/gate", success)


@router.post("/gate/override", dependencies=[Depends(csrf)])
def override(request: Request, item: int = Form(), code: str = Form(""), reason: str = Form(""),
             id_checked: bool = Form(False), user=Depends(require("guard")), db=Depends(get_db)):
    return _act(request, db, lambda: guard.request_override(
        db, item, code, reason, user.username, id_checked), "Sent to an admin for approval")


@router.post("/gate/approve", dependencies=[Depends(csrf)])
def approve(request: Request, item: int = Form(), user=Depends(require("admin")), db=Depends(get_db)):
    return _act(request, db, lambda: guard.approve(db, item, user.username, user.role),
                "Override approved and gate opened")


@router.post("/gate/close", dependencies=[Depends(csrf)])
def close(request: Request, item: int = Form(), user=Depends(staff), db=Depends(get_db)):
    return _act(request, db, lambda: guard.close(db, item, user.username), "Item closed")


@router.post("/gate/entry", dependencies=[Depends(csrf)])
def non_face(request: Request, lane: int = Form(), credential: str = Form(""),
             id_checked: bool = Form(False), user=Depends(require("guard")), db=Depends(get_db)):
    try:
        admitted, reason = guard.non_face_entry(db, lane, credential, user.username, id_checked)
    except ValueError as error:
        db.rollback()
        return done(request, db, "/gate", str(error))
    return done(request, db, "/gate", "Admitted" if admitted else f"Not admitted: {reason}")


@router.get("/exceptions")
def history(request: Request, user=Depends(staff), db=Depends(get_db)):
    items = db.scalars(select(GateException).order_by(GateException.id.desc()).limit(200)).all()
    photos = [p for p in db.scalars(select(Person).order_by(Person.id)) if p.photo_flag != "ok"]
    return page(request, db, "exceptions.html", user, items=items, photos=photos)


@router.get("/simulator")
def simulator(request: Request, user=Depends(staff), db=Depends(get_db)):
    people = sorted(db.scalars(select(Person)).all(), key=lambda p: p.code)
    return page(request, db, "simulator.html", user, people=people,
                lanes=[gate.lane(db, n) for n in config.LANES])


@router.post("/simulator/attempt", dependencies=[Depends(csrf)])
def attempt(request: Request, lane: int = Form(), person: str = Form(""), kind: str = Form("live"),
            score: float = Form(0.96), lookalike: str = Form(""), lookalike_score: float = Form(0.0),
            user=Depends(staff), db=Depends(get_db)):
    result = decision.decide(db, lane, Capture(person or None, kind, score,
                                               lookalike or None, lookalike_score))
    message = "Admitted" if result.admitted else f"Refused: {result.reason}"
    return done(request, db, "/simulator", f"Lane {lane}. {message}")


@router.post("/simulator/walk", dependencies=[Depends(csrf)])
def walk(request: Request, lane: int = Form(), people: int = Form(1), user=Depends(staff),
         db=Depends(get_db)):
    return done(request, db, "/simulator", gate.walk_through(db, lane, people))


@router.post("/simulator/signal", dependencies=[Depends(csrf)])
def signal(request: Request, lane: int = Form(), action: str = Form(), user=Depends(staff),
           db=Depends(get_db)):
    if action == "exit":
        return done(request, db, "/simulator", gate.exit_gate(db, lane))
    if action in ("fire_alarm", "power_loss"):
        gate.release(db, lane, action)
    else:
        gate.restore(db, lane)
    return done(request, db, "/simulator", f"Lane {lane}: {action.replace('_', ' ')}")


@router.get("/screen/{number}")
def screen(number: int, request: Request, db=Depends(get_db)):
    """Public gate display: no names, IDs, photos or reasons."""
    return page(request, db, "screen.html", message=gate.lane(db, number).message)
