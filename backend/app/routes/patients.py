from ..services.consultation import refresh_status, view
from fastapi import APIRouter, Depends
from ..storage import Store, get_store
from ..models import Appointment, User
from ..utils.dependencies import current_user, require_roles
from ..schemas.dto import AppointmentOut, UserOut

router = APIRouter(prefix="/patients", tags=["Patients"])

@router.get("/me", response_model=UserOut)
def patient_profile(user: User = Depends(require_roles("patient"))):
    return user

@router.get("/appointments", response_model=list[AppointmentOut])
def my_appointments(user: User = Depends(require_roles("patient")), db: Store = Depends(get_store)):
    refresh_status(db)
    return sorted((view(db, a) for a in db.all(Appointment) if a.patient_id == user.id), key=lambda a: a["scheduled_at"], reverse=True)
