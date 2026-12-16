"""Personal consent page. The unguessable link is the only credential."""
import segno
from fastapi import APIRouter, Depends, Form, HTTPException, Request
from sqlalchemy import select

from app.models import Person
from app.modules.m2_enrolment import service as enrolment
from app.modules.m9_admin import settings
from app.web.common import csrf, done, get_db, page

router = APIRouter()


def _person(db, token) -> Person:
    person = db.scalar(select(Person).where(Person.link_token == token))
    if not person:
        raise HTTPException(404, "This link is not valid")
    return person


@router.get("/consent/{token}")
def show(token: str, request: Request, db=Depends(get_db)):
    person = _person(db, token)
    code = enrolment.invite_code(person) if person.type == "candidate" else None
    qr = segno.make(code).svg_inline(scale=5) if code else None
    return page(request, db, "consent.html", person=person, code=code, qr=qr,
                problem=enrolment.PHOTO_PROBLEMS.get(person.photo_flag),
                flags=["ok", *enrolment.PHOTO_PROBLEMS], notice=enrolment.NOTICE_VERSION,
                hours=settings.get(db, "candidate_template_hours"))


@router.post("/consent/{token}", dependencies=[Depends(csrf)])
def act(token: str, request: Request, action: str = Form(), flag: str = Form("ok"),
        db=Depends(get_db)):
    person = _person(db, token)
    if action == "give":
        problem = enrolment.give_consent(db, person)
        message = problem or "Consent recorded. You can use face entry"
    elif action == "refuse":
        enrolment.refuse_consent(db, person)
        message = "Recorded. No face data is kept; the guard will check your ID"
    elif action == "withdraw":
        enrolment.withdraw_consent(db, person)
        message = "Consent withdrawn and your face template deleted"
    elif action == "photo" and flag in ("ok", *enrolment.PHOTO_PROBLEMS):
        message = enrolment.replace_photo(db, person, flag) or "Photo accepted"
    else:
        raise HTTPException(400, "Unknown action")
    return done(request, db, f"/consent/{token}", message)
