from ..services.consultation import refresh_status, view
from fastapi import APIRouter, Depends, HTTPException
from ..storage import Store, get_store
from ..models import Doctor, User, Appointment
from ..schemas.dto import DoctorCreate, DoctorOut, AppointmentOut
from ..utils.dependencies import current_user, require_roles

router = APIRouter(prefix="/doctors", tags=["Doctors"])

@router.get("", response_model=list[DoctorOut])
def list_doctors(q: str | None = None, db: Store = Depends(get_store)):
    return [{**vars(d), "user": db.get(User, d.user_id)} for d in db.all(Doctor) if not q or q.casefold() in d.specialization.casefold()]

@router.post("/profile", response_model=DoctorOut)
def create_doctor_profile(data: DoctorCreate, user: User = Depends(require_roles("doctor")), db: Store = Depends(get_store)):
    existing = db.first(Doctor, user_id=user.id)
    if existing: raise HTTPException(409, "Doctor profile already exists")
    doctor = Doctor(user_id=user.id, **data.model_dump())
    db.add(doctor); db.commit(); db.refresh(doctor)
    return {**vars(doctor), "user": user}

@router.get("/appointments", response_model=list[AppointmentOut])
def doctor_appointments(user: User = Depends(require_roles("doctor")), db: Store = Depends(get_store)):
    doctor = db.first(Doctor, user_id=user.id)
    if not doctor: raise HTTPException(404, "Create your doctor profile first")
    refresh_status(db)
    return sorted((view(db, a) for a in db.all(Appointment) if a.doctor_id == doctor.id), key=lambda a: a["scheduled_at"])
