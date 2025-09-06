from typing import Dict, List
import uuid
from . import data_access as da
from .utils import now_ist
from .communications import send_email, send_sms

def schedule_reminders_for(appt: Dict, patient: Dict) -> List[Dict]:
    '''Create three reminders: 24h, 6h, 2h before the appt.'''
    import datetime as dt
    send_times = []
    # Parse into aware datetime
    y, m, d = map(int, appt["date"].split("-"))
    hh, mm = map(int, appt["time"].split(":"))
    appt_dt = dt.datetime(y, m, d, hh, mm, tzinfo=dt.timezone(dt.timedelta(hours=5, minutes=30)))
    deltas = [dt.timedelta(hours=24), dt.timedelta(hours=6), dt.timedelta(hours=2)]
    for delta in deltas:
        send_times.append(appt_dt - delta)

    reminders = da.read_reminders()
    new = []
    for i, st in enumerate(send_times, start=1):
        new.append({
            "reminder_id": uuid.uuid4().hex[:10].upper(),
            "appointment_id": appt["appointment_id"],
            "send_at_iso": st.isoformat(),
            "channel": "email_sms",
            "kind": f"reminder_{i}",
            "status": "scheduled",
            "details": "Forms? Confirmed? If not, ask reason."
        })
    reminders.extend(new)
    da.write_reminders(reminders)
    return new

def process_due_reminders(now_iso: str = None) -> List[Dict]:
    '''Simulate sending of any reminders that are due.'''
    import datetime as dt
    now = dt.datetime.fromisoformat(now_iso) if now_iso else now_ist()
    rems = da.read_reminders()
    appts = {a["appointment_id"]: a for a in da.read_appointments()}

    sent = []
    for r in rems:
        if r["status"] == "scheduled":
            send_at = dt.datetime.fromisoformat(r["send_at_iso"])
            if send_at <= now:
                appt = appts.get(r["appointment_id"])
                if not appt:
                    continue
                # Build messages (simulated)
                patient_name = appt["patient_name"]
                subject = f"Reminder: your appointment on {appt['date']} at {appt['time']}"
                msg = (
                    f"Hi {patient_name}, this is your automated reminder for your visit "
                    f"with {appt['doctor']} on {appt['date']} at {appt['time']}.\n"
                    f"1) Have you filled the forms?\n"
                    f"2) Are you confirming the visit? If cancelling, please reply with the reason."
                )
                # In a real system we'd use patient email/phone; here we just mark as sent.
                r["status"] = "sent"
                sent.append(r)
    da.write_reminders(rems)
    return sent