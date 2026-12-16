"""M1 Data sync (US-1.1 to 1.3).

Person contract: employees {id, email, name, status, photo}
candidates {id, email, name, interview_date, slot, panel, cancelled, photo}
"""
import secrets
from datetime import date, time

from sqlalchemy import select

from app.models import Person
from app.modules.m1_data_sync.adapters import SourceError
from app.modules.m2_enrolment import service as enrolment
from app.modules.m7_audit import service as audit


def _parse(kind, row) -> dict:
    data = {"id": str(row["id"]).strip(), "email": row["email"].strip().lower(),
            "name": row["name"].strip(), "photo": row.get("photo", "ok")}
    if not all((data["id"], data["email"], data["name"])):
        raise ValueError("empty field")
    if kind == "hrms":
        if row["status"] not in ("active", "left"):
            raise ValueError("unknown status")
        data["active"] = row["status"] == "active"
    else:
        data.update(interview_date=date.fromisoformat(row["interview_date"]),
                    slot=time.fromisoformat(row["slot"]), panel=row.get("panel"),
                    cancelled=bool(row.get("cancelled", False)))
    return data


def _upsert(db, id_field, data) -> tuple[Person, bool]:
    by_id = db.scalar(select(Person).where(getattr(Person, id_field) == data["id"]))
    by_email = db.scalar(select(Person).where(Person.email == data["email"]))
    person = by_id or by_email
    changed = False
    if person is None:
        person = Person(email=data["email"], name=data["name"], link_token=secrets.token_urlsafe(24),
                        photo_flag=data["photo"], source_photo_flag=data["photo"])
        db.add(person)
        changed = True
    code_before = person.code
    updates = {id_field: data["id"]}
    if id_field == "employee_id":
        updates.update(name=data["name"], active=data["active"])
    else:
        updates.update({k: data[k] for k in ("interview_date", "slot", "panel", "cancelled")})
        if not person.employee_id:
            updates["name"] = data["name"]
    if by_email is None or by_email is person:
        updates["email"] = data["email"]
    for key, value in updates.items():
        if getattr(person, key) != value:
            setattr(person, key, value)
            changed = True
    if code_before and person.code != code_before:       # candidate was hired: enrol again
        enrolment.delete_template(db, person, "person ID changed")
    # The HRMS photo wins for people in both sources; act only when the source photo changes.
    owns_photo = id_field == "employee_id" or not person.employee_id
    if owns_photo and data["photo"] != person.source_photo_flag:
        person.photo_flag = person.source_photo_flag = data["photo"]
        enrolment.delete_template(db, person, "source photo changed")
        changed = True
    db.flush()
    return person, changed


def sync(db, hrms, applicants) -> dict:
    report = {"changed": 0, "errors": []}
    for source, id_field in ((hrms, "employee_id"), (applicants, "candidate_id")):
        try:
            rows = source.fetch()
        except SourceError as error:                     # keep the last good data
            report["errors"].append(str(error))
            continue
        seen, unreadable = set(), False
        for number, row in enumerate(rows, 1):
            try:
                data = _parse(source.name, row)
            except (KeyError, ValueError, TypeError, AttributeError) as error:
                report["errors"].append(f"{source.name} row {number} skipped: {error!r}")
                if isinstance(row, dict) and row.get("id"):
                    seen.add(str(row["id"]))
                else:
                    unreadable = True
                continue
            seen.add(data["id"])
            person, changed = _upsert(db, id_field, data)
            report["changed"] += changed
            if person.template is not None:
                person.template.expires_at = enrolment.template_expiry(db, person)
            elif person.consent == "given" and person.photo_flag == "ok":
                enrolment.enrol(db, person)
        if unreadable:                                   # cannot tell who is missing
            continue
        column = getattr(Person, id_field)
        for person in db.scalars(select(Person).where(column.is_not(None))).all():
            if getattr(person, id_field) in seen:
                continue
            field, gone = ("active", False) if id_field == "employee_id" else ("cancelled", True)
            if getattr(person, field) != gone:
                setattr(person, field, gone)
                report["changed"] += 1
    audit.record(db, "sync", "m1_data_sync", result="failed" if report["errors"] else "ok",
                 detail=report)
    return report
