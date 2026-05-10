class Patient:
    def __init__(self, patient_id, name, age, contact):
        self.patient_id = patient_id
        self.name = name
        self.age = age
        self.contact = contact
        self.records = []
        self.appointments = []

    def add_appointment(self, appointment):
        self.appointments.append(appointment)

    def get_appointments(self):
        return self.appointments

class Doctor:
    def __init__(self, doctor_id, name, specialization):
        self.doctor_id = doctor_id
        self.name = name
        self.specialization = specialization
        self.schedule = []

class Appointment:
    def __init__(self, appointment_id, patient, doctor, date, status="Booked"):
        self.appointment_id = appointment_id
        self.patient = patient
        self.doctor = doctor
        self.date = date
        self.status = status

    def __str__(self):
        return f"Appointment {self.appointment_id}: {self.date} with Dr. {self.doctor.name} ({self.doctor.specialization}) - Status: {self.status}"
