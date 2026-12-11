from datetime import datetime, timezone, timedelta
from ..models import User, Doctor, Appointment

GRACE = timedelta(minutes=30)
def utc(value):
    dt = datetime.fromisoformat(value) if isinstance(value, str) else value
    return dt.replace(tzinfo=timezone.utc) if dt.tzinfo is None else dt.astimezone(timezone.utc)

def refresh_status(db):
    changed = False
    for a in db.all(Appointment):
        if a.status in ('booked', 'upcoming') and datetime.now(timezone.utc) >= utc(a.scheduled_at) + GRACE:
            a.status = 'missed'; changed = True
    if changed: db.commit()

def view(db, a):
    patient = db.get(User, a.patient_id)
    doctor = db.get(Doctor, a.doctor_id)
    clinician = db.get(User, doctor.user_id) if doctor else None
    return {**vars(a), 'status': 'upcoming' if a.status == 'booked' else a.status,
            'patient_name': patient.full_name if patient else 'Unknown patient',
            'doctor_name': clinician.full_name if clinician else 'Unknown doctor'}
