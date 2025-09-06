import csv
from pathlib import Path
from typing import Dict, List

BASE = Path(__file__).resolve().parent.parent
DATA = BASE / "data"

def read_patients() -> List[Dict]:
    with (DATA / "patients.csv").open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))

def read_schedule() -> List[Dict]:
    with (DATA / "schedule.csv").open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))

def read_appointments() -> List[Dict]:
    with (DATA / "appointments.csv").open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))

def write_appointments(rows: List[Dict]) -> None:
    cols = ["appointment_id","patient_id","patient_name","dob","doctor","date","time","duration_min","location","insurance_carrier","member_id","group_id","status","created_at","notes","forms_sent","confirmed"]
    with (DATA / "appointments.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        for r in rows:
            w.writerow({c: r.get(c,"") for c in cols})

def read_reminders() -> List[Dict]:
    with (DATA / "reminders.csv").open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))

def write_reminders(rows: List[Dict]) -> None:
    cols = ["reminder_id","appointment_id","send_at_iso","channel","kind","status","details"]
    with (DATA / "reminders.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        for r in rows:
            w.writerow({c: r.get(c,"") for c in cols})

def save_admin_export(xlsx_path: Path, appointments: List[Dict]) -> None:
    import pandas as pd
    df = pd.DataFrame(appointments)
    df.to_excel(xlsx_path, index=False)