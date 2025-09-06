import datetime as dt

IST = dt.timezone(dt.timedelta(hours=5, minutes=30))

def now_ist() -> dt.datetime:
    return dt.datetime.now(tz=IST)

def combine_date_time_iso(date_str: str, time_str: str) -> str:
    y, m, d = map(int, date_str.split("-"))
    hh, mm = map(int, time_str.split(":"))
    return dt.datetime(y, m, d, hh, mm, tzinfo=IST).isoformat()

def pretty_dt(date_str: str, time_str: str) -> str:
    y, m, d = map(int, date_str.split("-"))
    hh, mm = map(int, time_str.split(":"))
    return dt.datetime(y, m, d, hh, mm, tzinfo=IST).strftime("%a %d %b %Y, %I:%M %p IST")

def appt_duration_minutes(is_new: bool) -> int:
    return 60 if is_new else 30

def make_appointment_id(patient_id: str, date_str: str, time_str: str) -> str:
    return f"A-{patient_id}-{date_str.replace('-', '')}-{time_str.replace(':','')}"