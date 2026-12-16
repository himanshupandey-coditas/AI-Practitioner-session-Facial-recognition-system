import secrets
from pathlib import Path

from fastapi import Depends, Form, HTTPException, Request
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates

from app import clock, config
from app.db import SessionLocal
from app.models import User
from app.modules.m9_admin import service as admin

templates = Jinja2Templates(directory=Path(__file__).parent / "templates")


def get_db():
    with SessionLocal() as db:
        yield db


def current_user(request: Request, db=Depends(get_db)) -> User | None:
    name = request.session.get("user")
    return db.get(User, name) if name else None


def require(*roles):
    def check(user=Depends(current_user)) -> User:
        if user is None:
            raise HTTPException(303, headers={"Location": "/login"})
        if user.role not in roles:
            raise HTTPException(403, "Your role does not allow this")
        return user
    return check


def csrf_token(request: Request) -> str:
    return request.session.setdefault("csrf", secrets.token_urlsafe(24))


def csrf(request: Request, csrf_token: str = Form("")):
    expected = request.session.get("csrf", "")
    if not expected or not secrets.compare_digest(expected.encode(), csrf_token.encode()):
        raise HTTPException(403, "The form expired. Reload the page and try again")


def page(request, db, name, user=None, **context):
    response = templates.TemplateResponse(request, name, {
        "user": user, "csrf": csrf_token(request), "now": clock.now(db),
        "flash": request.session.pop("flash", None), "demo": config.DEMO_MODE,
        "alerts": admin.alerts(db) if user and user.role in ("admin", "guard") else [],
        **context})
    db.commit()
    return response


def done(request, db, url, message=None):
    db.commit()
    if message:
        request.session["flash"] = message
    return RedirectResponse(url, status_code=303)
