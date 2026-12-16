from datetime import datetime

from fastapi import APIRouter, Depends, Form, Request
from sqlalchemy import select

from app import clock, config
from app.models import Person, User
from app.modules.m2_enrolment import service as enrolment
from app.modules.m7_audit import service as audit
from app.modules.m9_admin import service as admin
from app.modules.m9_admin import settings
from app.scheduler import run_jobs
from app.web.common import csrf, done, get_db, page, require

router = APIRouter()
only_admin = require("admin")


@router.get("/admin")
def index(request: Request, user=Depends(only_admin), db=Depends(get_db)):
    return page(request, db, "admin.html", user,
                settings=[(k, settings.get(db, k), lo, hi) for k, (_, lo, hi) in config.SETTINGS.items()],
                users=db.scalars(select(User).order_by(User.username)).all(), roles=admin.ROLES,
                modules=[(m, admin.is_down(db, m), admin.availability(db, m)) for m in config.MODULES])


@router.get("/admin/people")
def people(request: Request, user=Depends(only_admin), db=Depends(get_db)):
    everyone = sorted(db.scalars(select(Person)).all(), key=lambda p: p.code)
    return page(request, db, "people.html", user,
                people=[(p, enrolment.invite_code(p)) for p in everyone])


def _act(request, db, action, success):
    try:
        action()
    except ValueError as error:
        db.rollback()
        return done(request, db, "/admin", str(error))
    return done(request, db, "/admin", success)


@router.post("/admin/setting", dependencies=[Depends(csrf)])
def setting(request: Request, key: str = Form(), value: str = Form(), user=Depends(only_admin),
            db=Depends(get_db)):
    return _act(request, db, lambda: admin.change_setting(db, key, value, user.username),
                f"{key} saved")


@router.post("/admin/user", dependencies=[Depends(csrf)])
def new_user(request: Request, username: str = Form(), password: str = Form(), role: str = Form(""),
             user=Depends(only_admin), db=Depends(get_db)):
    return _act(request, db, lambda: admin.create_user(db, username.strip(), password, role,
                                                       user.username), "User added")


@router.post("/admin/outage", dependencies=[Depends(csrf)])
def outage(request: Request, module: str = Form(), down: bool = Form(False),
           user=Depends(only_admin), db=Depends(get_db)):
    return _act(request, db, lambda: admin.simulate_outage(db, module, down, user.username),
                "Health state changed")


@router.post("/admin/sync", dependencies=[Depends(csrf)])
def sync_now(request: Request, user=Depends(only_admin), db=Depends(get_db)):
    return _act(request, db, lambda: run_jobs(db), "Sync finished; see the audit events for errors")


@router.post("/admin/clock", dependencies=[Depends(csrf)])
def set_clock(request: Request, moment: str = Form(), user=Depends(only_admin), db=Depends(get_db)):
    if not config.DEMO_MODE:
        return done(request, db, "/admin", "The clock can only be changed in demo mode")

    def change():
        clock.set_now(db, datetime.fromisoformat(moment))
        audit.record(db, "demo_clock_changed", "m9_admin", actor=user.username,
                     detail={"to": moment})
    return _act(request, db, change, "Demo clock changed")
