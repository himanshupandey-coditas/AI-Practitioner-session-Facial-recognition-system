"""Writes docs/TEST_TRACEABILITY.md from the tc markers in the tests."""
import re
from pathlib import Path

root = Path(__file__).resolve().parent.parent
AUTOMATED_NOTE = {
    "3.1.1": "Simulated matcher only", "3.2.1": "Simulated; does not prove anti-spoofing",
    "3.2.2": "Simulated; does not prove anti-spoofing", "3.2.3": "Simulated; does not prove anti-spoofing",
    "5.3.1": "Simulated barrier", "5.3.2": "Simulated barrier",
    "2.2.1": "Simulated photo flags", "2.2.2": "Simulated photo flags",
    "7.3.1": "PARTIAL: templates and captures only. Event rows are not field-encrypted and there is no TLS",
}
MANUAL = {
    "2.4.4": "Not applicable: there is no separate gate server holding a copy",
    "3.1.2": "Needs a real face engine", "3.1.3": "Needs a real face engine",
    "3.1.4": "Needs a real face engine", "3.1.5": "Needs a real face engine",
    "3.2.4": "Needs a real camera and person", "3.3.1": "Needs a real face engine and volunteers",
    "3.3.2": "Needs a real face engine and volunteers", "3.3.3": "Needs a real camera",
    "5.1.4": "Needs gate hardware",
}


def main(plan_ids):
    found = {}
    for path in sorted((root / "tests").glob("test_*.py")):
        pending = []
        for line in path.read_text().splitlines():
            if line.startswith("@tc("):
                pending = re.findall(r'"([\d.]+)"', line)
            elif line.startswith("def test_") and pending:
                for case in pending:
                    found.setdefault(case, []).append(f"{path.name}::{line[4:line.index('(')]}")
                pending = []
    unknown = sorted(set(found) - set(plan_ids))
    missing = [i for i in plan_ids if i not in found and i not in MANUAL]
    assert not unknown and not missing, (unknown, missing)
    rows = []
    for i in plan_ids:
        status = "Automated" if i in found else "Manual"
        note = AUTOMATED_NOTE.get(i, "") if i in found else MANUAL[i]
        rows.append(f"| TC-{i} | {status} | {', '.join(found.get(i, []))} | {note} |")
    (root / "docs" / "TEST_TRACEABILITY.md").write_text(
        f"# Test traceability\n\n{len(found)} of {len(plan_ids)} test cases from the module test plans are "
        f"automated; {len(plan_ids) - len(found)} are manual.\n\n| Case | How | Test | Note |\n| --- | --- | --- | --- |\n"
        + "\n".join(rows) + "\n")
    print(len(found), "automated of", len(plan_ids))


if __name__ == "__main__":
    ids = (root / "docs" / "test_case_ids.txt").read_text().split()
    main(ids)
