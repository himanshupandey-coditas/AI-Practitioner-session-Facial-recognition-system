from fastapi import APIRouter, Depends, Form, Request
from fastapi.responses import RedirectResponse

from app.modules.m9_admin import service as admin
from app.web.common import csrf, current_user, done, get_db, page

router = APIRouter()
HOME = {"admin": "/dashboard", "recruiter": "/dashboard", "guard": "/gate"}


@router.get("/")
def home(user=Depends(current_user)):
    return RedirectResponse(HOME.get(user.role if user else None, "/login"), 303)


@router.get("/login")
def login_form(request: Request, db=Depends(get_db)):
    return page(request, db, "login.html")


@router.post("/login", dependencies=[Depends(csrf)])
def login(request: Request, username: str = Form(), password: str = Form(), db=Depends(get_db)):
    user = admin.authenticate(db, username, password)
    if not user or user.role not in HOME:
        return done(request, db, "/login", "Wrong username or password, or no role assigned")
    request.session.clear()
    request.session["user"] = user.username
    return done(request, db, HOME[user.role])


@router.post("/logout", dependencies=[Depends(csrf)])
def logout(request: Request, db=Depends(get_db)):
    request.session.clear()
    return done(request, db, "/login")
