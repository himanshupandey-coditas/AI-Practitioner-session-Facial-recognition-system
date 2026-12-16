"""Made-up HRMS and applicant database. Edit the JSON files to simulate changes."""
import json
from pathlib import Path

from fastapi import FastAPI

DATA = Path(__file__).parent / "data"
app = FastAPI(title="Mock source systems")


@app.get("/hrms/employees")
def employees():
    return json.loads((DATA / "hrms.json").read_text(encoding="utf-8"))


@app.get("/applicants/candidates")
def candidates():
    return json.loads((DATA / "applicants.json").read_text(encoding="utf-8"))
