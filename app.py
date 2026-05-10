import streamlit as st
from models import Patient, Doctor, Appointment
import json
import os
import pandas as pd
from datetime import datetime, timedelta

# Set deep blue background (#002366)
st.markdown(
    """
    <style>
    body {
        background-color: #002366;
    }
    .stApp {
        background-color: #002366;
    }
    </style>
    """,
    unsafe_allow_html=True
)

def save_patients(patients, filename="patients.json"):
    data = []
    for p in patients:
        patient_dict = {
            "patient_id": p.patient_id,
            "name": p.name,
            "age": p.age,
            "contact": p.contact,
            "appointments": []
        }
        for appt in p.appointments:
            patient_dict["appointments"].append({
                "appointment_id": appt.appointment_id,
                "doctor_id": appt.doctor.doctor_id,
                "date": appt.date.isoformat()
            })
        data.append(patient_dict)
    with open(filename, "w") as f:
        json.dump(data, f, indent=2)

def load_patients_safe(default_patients, st_doctors=None, filename="patients.json"):
    patients = []
    if os.path.exists(filename):
        try:
            with open(filename, "r") as f:
                data = json.load(f)
                if data:
                    for item in data:
                        p = Patient(item['patient_id'], item['name'], item['age'], item['contact'])
                        if st_doctors and "appointments" in item:
                            for appt_item in item["appointments"]:
                                doctor_obj = next((d for d in st_doctors if d.doctor_id == appt_item["doctor_id"]), None)
                                if doctor_obj:
                                    appt_date = datetime.fromisoformat(appt_item["date"])
                                    appt_obj = Appointment(appt_item["appointment_id"], p, doctor_obj, appt_date)
                                    p.add_appointment(appt_obj)
                        patients.append(p)
                else:
                    patients = default_patients
        except Exception as e:
            st.error(f"Error loading patients data: {e}. Using default patients.")
            patients = default_patients
    else:
        patients = default_patients
    return patients

st.markdown(
    "<h1 style='text-align: center; color: #ffffff;'>💙 Patient Management System </h1>",
    unsafe_allow_html=True
)
col_header1, col_header2 = st.columns([2,2])
with col_header1:
    st.image("logo.png", width=100)  # update filename as needed
with col_header2:
    st.info("Welcome! Quickly register patients, book appointments, and manage records easily! 👩‍⚕️")

default_patients = [
    Patient("P001", "Alice", 30, "1234567890"),
    Patient("P002", "Bob", 40, "0987654321"),
    Patient("P003", "Charlie", 25, "1112223333"),
]

if "doctors" not in st.session_state:
    st.session_state.doctors = [
        Doctor("D001", "Smith", "Cardiology"),
        Doctor("D002", "Jones", "Neurology"),
        Doctor("D003", "Taylor", "Dermatology"),
        Doctor("D004", "Brown", "Pediatrics"),
        Doctor("D005", "Lee", "Orthopedics"),
        Doctor("D006", "Patel", "General Surgery"),
        Doctor("D007", "Singh", "Radiology"),
        Doctor("D008", "Gupta", "Oncology"),
    ]

if "patients" not in st.session_state or not st.session_state.patients:
    st.session_state.patients = load_patients_safe(default_patients, st.session_state.doctors)
    save_patients(st.session_state.patients)

st.markdown("---")
st.subheader("✨ Register a New Patient")
with st.form("patient_form"):
    patient_id = st.text_input("Patient ID")
    name = st.text_input("Name")
    age = st.number_input("Age", min_value=0, max_value=120, step=1)
    contact = st.text_input("Contact Number")
    submitted = st.form_submit_button("Register Patient")
    if submitted:
        if patient_id and name and contact:
            new_patient = Patient(patient_id, name, age, contact)
            st.session_state.patients.append(new_patient)
            save_patients(st.session_state.patients)
            st.success(f"🎉 Patient {name} registered successfully!")
        else:
            st.error("Please fill in all required fields.")

st.markdown("---")
st.subheader("📋 Registered Patients")
if st.session_state.patients:
    patient_table = pd.DataFrame([{
        "ID": p.patient_id, "Name": p.name, "Age": p.age, "Contact": p.contact
    } for p in st.session_state.patients])
    st.table(patient_table)
else:
    st.info("No patients registered yet. Start by adding one above!")

st.markdown("---")
st.subheader("📅 Book an Appointment")
if st.session_state.patients and st.session_state.doctors:
    patient_names = [p.name for p in st.session_state.patients]
    doctor_names = [f"Dr. {d.name} ({d.specialization})" for d in st.session_state.doctors]

    col_app1, col_app2 = st.columns(2)
    with col_app1:
        selected_patient = st.selectbox("Select Patient", patient_names)
    with col_app2:
        selected_doctor = st.selectbox("Select Doctor", doctor_names)

    # Calendar mode, only next 2 weeks. Validate not Sunday.
    today = datetime.today().date()
    max_date = today + timedelta(days=14)
    selected_date = st.date_input("Select Appointment Date (next 2 weeks)", value=today, min_value=today, max_value=max_date)

    if selected_date.weekday() == 6:
        st.error("Sundays cannot be booked. Please select another day.")
    else:
        # Presentable time slots using radio buttons.
        time_slots_morning = [f"🌅 {hour:02d}:00 AM" for hour in range(9, 12)]
        time_slots_afternoon = [f"🌞 {hour-12:02d}:00 PM" for hour in range(12, 17)]
        all_slots = time_slots_morning + time_slots_afternoon

        selected_time = st.radio("Select Time Slot", all_slots, index=0)
        # Extract hour and adjust for AM/PM
        slot_hour = int(selected_time.split()[1].split(":")[0])
        if "PM" in selected_time:
            slot_hour += 12 if slot_hour != 12 else 0
        slot_time_str = f"{slot_hour:02d}:00"

        if st.button("Book Appointment"):
            datetime_str = f"{selected_date} {slot_time_str}"
            appointment_datetime = datetime.strptime(datetime_str, "%Y-%m-%d %H:%M")
            patient_obj = next((p for p in st.session_state.patients if p.name == selected_patient), None)
            doctor_index = doctor_names.index(selected_doctor)
            doctor_obj = st.session_state.doctors[doctor_index]

            appointment_id = f"A{len(patient_obj.appointments)+1:03d}"
            new_appointment = Appointment(appointment_id, patient_obj, doctor_obj, appointment_datetime)
            patient_obj.add_appointment(new_appointment)
            save_patients(st.session_state.patients)  # Save with updated appointments!
            st.success(f"🗓️ Appointment booked with {selected_doctor} for {selected_patient} on {selected_date.strftime('%A, %d-%m-%Y')} at {selected_time}")

st.markdown("---")
st.subheader("🗂️ Patient Details and Appointments")
if st.session_state.patients:
    patient_names = [p.name for p in st.session_state.patients]
    selected_patient_view = st.selectbox("View Patient Details", patient_names)
    patient_obj_view = next((p for p in st.session_state.patients if p.name == selected_patient_view), None)

    if patient_obj_view:
        st.markdown(f"**ID:** {patient_obj_view.patient_id} &nbsp;&nbsp; **Name:** {patient_obj_view.name}")
        st.markdown(f"**Age:** {patient_obj_view.age} &nbsp;&nbsp; **Contact:** {patient_obj_view.contact}")

        st.markdown("**Appointments:**")
        if patient_obj_view.get_appointments():
            for appt in patient_obj_view.get_appointments():
                st.info(str(appt))
        else:
            st.write("No appointments yet.")
    else:
        st.error("No patient selected or found.")
else:
    st.info("Register a patient to view details and appointments.")

# New Section to show all doctors' booked appointments in a table
st.markdown("---")
st.subheader("📑 All Doctors' Booked Appointments")

appointments_data = []
for doctor in st.session_state.doctors:
    for patient in st.session_state.patients:
        for appt in getattr(patient, "appointments", []):
            if appt.doctor.doctor_id == doctor.doctor_id:
                appointments_data.append({
                    "Doctor": f"Dr. {doctor.name} ({doctor.specialization})",
                    "Patient": patient.name,
                    "Date": appt.date.strftime("%d-%m-%Y"),
                    "Time": appt.date.strftime("%I:%M %p")
                })

if appointments_data:
    appointments_df = pd.DataFrame(appointments_data)
    st.table(appointments_df)
else:
    st.info("No appointments have been booked yet.")

st.markdown("---")
st.markdown("<div style='text-align: center; color: #ffffff;'>Made with ❤️ using Streamlit & Python</div>", unsafe_allow_html=True)
