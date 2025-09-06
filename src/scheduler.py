from typing import Dict, List, Optional
from . import data_access as da
from .utils import make_appointment_id, appt_duration_minutes, now_ist

def find_patient(first_name: str, last_name: str, dob: str) -> Optional[Dict]:
    for p in da.read_patients():
        if p["first_name"].strip().lower() == first_name.strip().lower() and p["last_name"].strip().lower() == last_name.strip().lower() and p["dob"].strip() == dob.strip():
            return p
    return None

def available_slots(doctor: str, date: str) -> List[str]:
    slots = []
    for row in da.read_schedule():
        if row["doctor"] == doctor and row["date"] == date and row["is_available"] == "True":
            slots.append(row["time"])
    return sorted(slots)

def book_slot(patient: Dict, doctor: str, date: str, time: str, location: str,
              insurance: Dict, is_new: bool, notes: str = "") -> Dict:
    appts = da.read_appointments()
    # Mark the schedule slot unavailable
    sched = da.read_schedule()
    changed = False
    for s in sched:
        if s["doctor"] == doctor and s["date"] == date and s["time"] == time:
            s["is_available"] = "False"
            changed = True
            break
    # Rewrite schedule
    if changed:
        import csv, pathlib
        DATA = pathlib.Path(__file__).resolve().parent.parent / "data"
        with (DATA / "schedule.csv").open("w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=["doctor","date","time","is_available"])
            w.writeheader()
            for r in sched:
                w.writerow(r)

    appt_id = make_appointment_id(patient["patient_id"], date, time)
    rec = {
        "appointment_id": appt_id,
        "patient_id": patient["patient_id"],
        "patient_name": f"{patient['first_name']} {patient['last_name']}",
        "dob": patient["dob"],
        "doctor": doctor,
        "date": date,
        "time": time,
        "duration_min": str(appt_duration_minutes(is_new)),
        "location": location,
        "insurance_carrier": insurance.get("carrier",""),
        "member_id": insurance.get("member_id",""),
        "group_id": insurance.get("group_id",""),
        "status": "scheduled",
        "created_at": now_ist().isoformat(),
        "notes": notes,
        "forms_sent": "False",
        "confirmed": "False"
    }
    appts.append(rec)
    da.write_appointments(appts)
    return rec