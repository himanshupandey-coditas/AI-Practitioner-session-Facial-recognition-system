from datetime import date

from fastapi import APIRouter, Depends, Request
from fastapi.responses import Response
from sqlalchemy import select

from app import clock
from app.models import GateException, Notice
from app.modules.m8_reporting import service as reporting
from app.web.common import get_db, page, require

router = APIRouter()
viewers = require("admin", "recruiter")


def _day(db, text):
    try:
        return date.fromisoformat(text)
    except (TypeError, ValueError):
        return clock.now(db).date()


@router.get("/dashboard")
def dashboard(request: Request, day: str = "", user=Depends(viewers), db=Depends(get_db)):
    chosen = _day(db, day)
    return page(request, db, "dashboard.html", user, day=chosen,
                data=reporting.dashboard(db, chosen, user.role))


@router.get("/log")
def log(request: Request, day: str = "", person_type: str = "", result: str = "", search: str = "",
        user=Depends(viewers), db=Depends(get_db)):
    chosen = _day(db, day)
    events = reporting.attempts(db, chosen, user.role, person_type, result, search)
    return page(request, db, "log.html", user, day=chosen, person_type=person_type, result=result,
                search=search, rows=[reporting.row(e) for e in events], columns=reporting.COLUMNS,
                query=request.url.query)


@router.get("/log.csv")
def log_csv(day: str = "", person_type: str = "", result: str = "", search: str = "",
            user=Depends(viewers), db=Depends(get_db)):
    chosen = _day(db, day)
    events = reporting.attempts(db, chosen, user.role, person_type, result, search)
    body = reporting.export_csv(db, events, user.username)
    db.commit()
    return Response(body, media_type="text/csv", headers={
        "Content-Disposition": f'attachment; filename="entry-log-{chosen}.csv"'})


def _download(db, body, filename):
    db.commit()
    return Response(body, media_type="text/csv",
                    headers={"Content-Disposition": f'attachment; filename="{filename}"'})


@router.get("/summary.csv")
def summary_csv(day: str = "", user=Depends(viewers), db=Depends(get_db)):
    chosen = _day(db, day)
    rows = reporting.summary_rows(reporting.dashboard(db, chosen, user.role))
    body = reporting.table_csv(db, ("measure", "value"), rows, user.username, "summary")
    return _download(db, body, f"summary-{chosen}.csv")


@router.get("/exceptions.csv")
def exceptions_csv(user=Depends(require("admin")), db=Depends(get_db)):
    header = ("time", "lane", "reason", "person", "status", "guard", "approver", "why")
    rows = [(i.created_at.astimezone(clock.TZ).isoformat(timespec="seconds"), i.lane, i.reason,
             i.override_code or i.person_code, i.status, i.guard, i.approver, i.override_reason)
            for i in db.scalars(select(GateException).order_by(GateException.id))]
    body = reporting.table_csv(db, header, rows, user.username, "exceptions")
    return _download(db, body, "exceptions.csv")


@router.get("/notices")
def notices(request: Request, user=Depends(viewers), db=Depends(get_db)):
    today = clock.now(db).date()
    items = db.scalars(select(Notice).order_by(Notice.id.desc()).limit(200)).all()
    return page(request, db, "notices.html", user, items=items,
                noshows=reporting.dashboard(db, today, user.role)["noshows"])
