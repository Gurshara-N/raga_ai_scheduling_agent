import streamlit as st
import pandas as pd
from pathlib import Path
from src import data_access as da
from src import scheduler
from src.utils import pretty_dt, now_ist
from src.reminder_engine import schedule_reminders_for, process_due_reminders
from src.communications import send_email, send_sms, compose_confirmation_email

st.set_page_config(page_title="Medical Scheduling AI (Demo)", page_icon="🩺", layout="centered")

st.title("🩺 AI Scheduling Agent — Demo (Streamlit)")
st.caption("MVP: greeting → lookup → schedule → confirmation → reminders → export")

# Patient Greeting
st.header("1) Patient Greeting")
with st.form("greet_form"):
    col1, col2 = st.columns(2)
    first_name = col1.text_input("First name*", "")
    last_name = col2.text_input("Last name*", "")
    dob = st.date_input("Date of birth*", value=None, min_value=dt.date(1900, 1, 1), max_value=dt.date.today(), format="YYYY-MM-DD")
    location = st.selectbox("Location / Clinic*", ["Bengaluru Main", "Delhi South", "Mumbai West"])
    doctor = st.selectbox("Preferred Doctor*", ["Dr_Ahmed","Dr_Basu","Dr_Chen"])
    st.subheader("Insurance Details")
    col3, col4, col5 = st.columns(3)
    carrier = col3.text_input("Carrier", "Star Health")
    member_id = col4.text_input("Member ID", "")
    group_id = col5.text_input("Group ID", "")
    notes = st.text_area("Notes", "")
    submitted = st.form_submit_button("Continue →")

if submitted:
    if not (first_name and last_name and dob and location and doctor):
        st.error("Please fill all required fields marked with *")
        st.stop()
    dob_str = dob.strftime("%Y-%m-%d")
    patient = scheduler.find_patient(first_name, last_name, dob_str)
    is_new = patient is None
    if is_new:
        patient = {
            "patient_id": "NEW-000",
            "first_name": first_name,
            "last_name": last_name,
            "dob": dob_str,
            "phone": "N/A",
            "email": "N/A",
            "insurance_carrier": carrier,
            "member_id": member_id,
            "group_id": group_id,
        }
        st.info("No existing record found. Treating as **New Patient** (60 min slot).")
    else:
        st.success(f"Found returning patient **{patient['first_name']} {patient['last_name']}** (30 min slot).")

    st.session_state["patient"] = patient
    st.session_state["is_new"] = is_new
    st.session_state["location"] = location
    st.session_state["doctor"] = doctor
    st.session_state["insurance"] = {"carrier": carrier, "member_id": member_id, "group_id": group_id}
    st.session_state["notes"] = notes

# Smart Scheduling
if "patient" in st.session_state:
    st.header("2) Smart Scheduling")
    date_choice = st.date_input("Choose date", value=now_ist().date())
    if date_choice:
        date_str = date_choice.strftime("%Y-%m-%d")
        slots = scheduler.available_slots(st.session_state["doctor"], date_str)
        if not slots:
            st.warning("No slots available for this date/doctor. Try another date.")
        else:
            time_choice = st.selectbox("Available slots", slots, index=0)
            if st.button("Book Appointment"):
                appt = scheduler.book_slot(
                    st.session_state["patient"],
                    st.session_state["doctor"],
                    date_str,
                    time_choice,
                    st.session_state["location"],
                    st.session_state["insurance"],
                    st.session_state["is_new"],
                    st.session_state.get("notes","")
                )
                st.session_state["appt"] = appt
                st.success(f"Booked: {appt['doctor']} — {pretty_dt(appt['date'], appt['time'])}")

# Confirmation & Forms
if "appt" in st.session_state:
    st.header("3) Confirmation & Forms")
    appt = st.session_state["appt"]
    if st.button("Send Confirmation (Email & SMS) + Forms"):
        email_path = send_email(
            to_email="patient@example.com",
            subject="Appointment Confirmation",
            body=compose_confirmation_email(appt),
            attachments=[Path("forms/patient_intake_form.html"), Path("forms/hipaa_acknowledgment.html")]
        )
        sms_path = send_sms(to_phone="+910000000000", text=f"Your appointment is set for {appt['date']} {appt['time']} with {appt['doctor']}. Check email for forms.")
        appts = da.read_appointments()
        for a in appts:
            if a["appointment_id"] == appt["appointment_id"]:
                a["forms_sent"] = "True"
                break
        da.write_appointments(appts)
        st.success(f"Confirmation queued. Wrote files: {email_path.name}, {sms_path.name}")
        created = schedule_reminders_for(appt, st.session_state["patient"])
        st.caption(f"Created {len(created)} automated reminders.")

# Reminders
st.header("4) Reminders Engine")
colA, colB = st.columns(2)
if colA.button("Process Due Reminders (Now)"):
    sent = process_due_reminders()
    st.write(f"Processed reminders: {len(sent)}")
if colB.button("Show Reminders Table"):
    st.dataframe(pd.DataFrame(da.read_reminders()))

# Export
st.header("5) Export for Admin Review")
if st.button("Export to Excel"):
    out = Path("exports/admin_review.xlsx")
    da.save_admin_export(out, da.read_appointments())
    st.success(f"Exported to {out}")

with st.expander("Raw Data (patients, schedule, appointments)"):
    st.subheader("Patients (sample)")
    st.dataframe(pd.DataFrame(da.read_patients()).head())
    st.subheader("Schedule (today onwards)")
    st.dataframe(pd.DataFrame(da.read_schedule()).head(20))
    st.subheader("Appointments")
    st.dataframe(pd.DataFrame(da.read_appointments()))

st.caption("Note: Communications are simulated by writing text files to ./outbox")