"""Writes the made-up demo records: 20 employees and 20 candidates."""
import json
from pathlib import Path

out = Path(__file__).resolve().parent.parent / "mock_sources" / "data"
employees = [{"id": f"E-{n:04}", "email": f"employee{n:02}@example.com", "name": f"Demo Employee {n:02}",
              "status": "left" if n == 18 else "active", "photo": "blurred" if n == 17 else "ok"}
             for n in range(1, 21)]
panels = ("Engineering", "Quality assurance", "Support and operations")
candidates = []
for n in range(1, 21):
    day = "2027-02-15" if n <= 14 or n >= 19 else "2027-02-16"
    candidates.append({
        "id": f"C-{n:04}", "email": f"candidate{n:02}@example.com", "name": f"Demo Candidate {n:02}",
        "interview_date": day, "slot": f"{9 + (n - 1) % 8:02}:30", "panel": panels[n % 3],
        "cancelled": n == 13, "photo": {11: "covered", 12: "multiple_faces"}.get(n, "ok")})
candidates[13]["email"] = "employee05@example.com"      # one person in both sources
(out / "hrms.json").write_text(json.dumps(employees, indent=1) + "\n")
(out / "applicants.json").write_text(json.dumps(candidates, indent=1) + "\n")
