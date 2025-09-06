from pathlib import Path
from typing import Dict, List
from .utils import now_ist, pretty_dt

BASE = Path(__file__).resolve().parent.parent
OUTBOX = BASE / "outbox"
FORMS = BASE / "forms"

def send_email(to_email: str, subject: str, body: str, attachments: List[Path] = None) -> Path:
    OUTBOX.mkdir(exist_ok=True, parents=True)
    ts = now_ist().strftime("%Y%m%d-%H%M%S")
    path = OUTBOX / f"email-{ts}.txt"
    att_lines = ""
    attachments = attachments or []
    if attachments:
        att_lines = "\n".join([f"ATTACH: {a.name}" for a in attachments])
    path.write_text(f"TO: {to_email}\nSUBJECT: {subject}\n\n{body}\n\n{att_lines}", encoding="utf-8")
    return path

def send_sms(to_phone: str, text: str) -> Path:
    OUTBOX.mkdir(exist_ok=True, parents=True)
    ts = now_ist().strftime("%Y%m%d-%H%M%S")
    path = OUTBOX / f"sms-{ts}.txt"
    path.write_text(f"TO: {to_phone}\n{text}", encoding="utf-8")
    return path

def compose_confirmation_email(appt: Dict) -> str:
    when = pretty_dt(appt["date"], appt["time"])
    return (
        f"Hello {appt['patient_name']},\n\n"
        f"Your appointment with {appt['doctor']} is scheduled for {when} at {appt['location']}.\n"
        f"Duration: {appt['duration_min']} minutes.\n\n"
        f"Please complete the attached intake forms before your visit.\n\n"
        f"Thanks,\nClinic Admin"
    )