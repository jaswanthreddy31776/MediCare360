import secrets
from datetime import datetime, timezone
from fastapi import HTTPException
from ..storage import Store
from ..models import Appointment

def create_booking(db: Store, patient_id: int, doctor_id: int, scheduled_at, reason: str, mode: str = "in_person"):
    if scheduled_at.minute not in (0, 30) or scheduled_at.second or scheduled_at.microsecond:
        raise HTTPException(400, "Choose a 30-minute appointment slot")
    scheduled_at = scheduled_at.astimezone(timezone.utc)
    if scheduled_at <= datetime.now(timezone.utc):
        raise HTTPException(400, "Appointment must be in the future")
    slot = scheduled_at.isoformat()
    if any(a.doctor_id == doctor_id and a.scheduled_at == slot and a.status in ("booked", "upcoming", "in_progress") for a in db.all(Appointment)):
        raise HTTPException(409, "This appointment slot is already booked")
    booking = Appointment(patient_id=patient_id, doctor_id=doctor_id, scheduled_at=slot, reason=reason, mode=mode, meeting_room="MediCare360-" + secrets.token_hex(24) if mode == "online" else None)
    db.add(booking); db.commit()
    return booking
