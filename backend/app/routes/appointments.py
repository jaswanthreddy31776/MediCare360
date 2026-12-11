import secrets
from datetime import datetime, timezone, timedelta
from fastapi import APIRouter, Depends, HTTPException
from ..storage import Store, get_store
from ..models import Doctor, Appointment, User
from ..schemas.dto import AppointmentCreate, AppointmentOut, OPReport, RescheduleIn, ApprovalDecision
from ..utils.dependencies import require_roles, current_user
from ..services.booking import create_booking
from ..services.consultation import refresh_status, view, utc
router = APIRouter(prefix='/appointments', tags=['Appointments'])

def owned(db, user, id):
    refresh_status(db)
    a = db.get(Appointment, id)
    if not a: raise HTTPException(404, 'Appointment not found')
    d = db.get(Doctor, a.doctor_id)
    if not ((user.role == 'patient' and a.patient_id == user.id) or (user.role == 'doctor' and d and d.user_id == user.id)):
        raise HTTPException(403, 'Not allowed')
    return a

@router.post('', response_model=AppointmentOut, status_code=201)
def book(data: AppointmentCreate, user: User = Depends(require_roles('patient')), db: Store = Depends(get_store)):
    if not db.get(Doctor, data.doctor_id): raise HTTPException(404, 'Doctor not found')
    return view(db, create_booking(db, user.id, data.doctor_id, data.scheduled_at, data.reason, data.mode))

@router.get('/{appointment_id}', response_model=AppointmentOut)
def detail(appointment_id: int, user: User = Depends(current_user), db: Store = Depends(get_store)):
    return view(db, owned(db, user, appointment_id))

def eligible(a):
    if a.status not in ('booked', 'upcoming', 'missed'):
        raise HTTPException(409, 'Appointment is already active or closed')

def no_pending(a):
    if a.approval_request and a.approval_request['status'] == 'pending':
        raise HTTPException(409, 'Resolve the existing patient request first')

def check_slot(db, a, slot):
    if slot <= datetime.now(timezone.utc) or slot.minute not in (0, 30) or slot.second or slot.microsecond:
        raise HTTPException(400, 'Choose a future 30-minute slot')
    if any(b.id != a.id and b.doctor_id == a.doctor_id and utc(b.scheduled_at) == slot and b.status in ('booked','upcoming','in_progress') for b in db.all(Appointment)):
        raise HTTPException(409, 'Slot already booked')

def request(a, kind, proposed=None):
    a.approval_request = dict(id=secrets.token_hex(16), kind=kind, status='pending', requested_at=datetime.now(timezone.utc).isoformat(), proposed_at=proposed, decided_at=None)

def begin(a):
    a.status = 'in_progress'
    a.started_at = datetime.now(timezone.utc).isoformat()

@router.patch('/{appointment_id}/start', response_model=AppointmentOut)
def start(appointment_id: int, user: User = Depends(require_roles('doctor')), db: Store = Depends(get_store)):
    a = owned(db, user, appointment_id)
    eligible(a); no_pending(a)
    now = datetime.now(timezone.utc)
    if utc(a.scheduled_at) <= now < utc(a.scheduled_at) + timedelta(minutes=1) and a.status != 'missed':
        begin(a)
    else:
        request(a, 'start')
    db.commit(); return view(db, a)

@router.patch('/{appointment_id}/reschedule', response_model=AppointmentOut)
def reschedule(appointment_id: int, data: RescheduleIn, user: User = Depends(require_roles('doctor')), db: Store = Depends(get_store)):
    a = owned(db, user, appointment_id)
    eligible(a); no_pending(a)
    slot = utc(data.scheduled_at)
    check_slot(db, a, slot)
    if slot == utc(a.scheduled_at): raise HTTPException(400, 'Choose a different time')
    request(a, 'reschedule', slot.isoformat())
    db.commit(); return view(db, a)

@router.patch('/{appointment_id}/decision', response_model=AppointmentOut)
def decision(appointment_id: int, data: ApprovalDecision, user: User = Depends(require_roles('patient')), db: Store = Depends(get_store)):
    a = owned(db, user, appointment_id)
    eligible(a)
    r = a.approval_request
    if not r or r['id'] != data.request_id or r['status'] != 'pending': raise HTTPException(409, 'Request is no longer pending')
    if data.approve:
        if r['kind'] == 'reschedule':
            slot = utc(r['proposed_at']); check_slot(db, a, slot)
            a.scheduled_at = slot.isoformat(); a.status = 'upcoming'
        else:
            begin(a)
    r['status'] = 'approved' if data.approve else 'rejected'
    r['decided_at'] = datetime.now(timezone.utc).isoformat()
    db.commit(); return view(db, a)

@router.patch('/{appointment_id}/withdraw', response_model=AppointmentOut)
def withdraw(appointment_id: int, user: User = Depends(require_roles('doctor')), db: Store = Depends(get_store)):
    a = owned(db, user, appointment_id)
    eligible(a)
    r = a.approval_request
    if not r or r['status'] != 'pending': raise HTTPException(409, 'No pending request')
    r['status'] = 'withdrawn'; r['decided_at'] = datetime.now(timezone.utc).isoformat()
    db.commit(); return view(db, a)

@router.patch('/{appointment_id}/complete', response_model=AppointmentOut)
def complete(appointment_id: int, report: OPReport, user: User = Depends(require_roles('doctor')), db: Store = Depends(get_store)):
    a = owned(db, user, appointment_id)
    if a.status != 'in_progress': raise HTTPException(409, 'Start the consultation first')
    if not report.diagnosis.strip(): raise HTTPException(422, 'Diagnosis is required')
    a.report = report.model_dump(); a.status = 'completed'; a.completed_at = datetime.now(timezone.utc).isoformat(); db.commit()
    return view(db, a)

@router.patch('/{appointment_id}/missed', response_model=AppointmentOut)
def missed(appointment_id: int, user: User = Depends(require_roles('doctor')), db: Store = Depends(get_store)):
    a = owned(db, user, appointment_id)
    if a.status not in ('booked', 'upcoming', 'in_progress') or datetime.now(timezone.utc) < utc(a.scheduled_at): raise HTTPException(409, 'Cannot mark this appointment missed')
    no_pending(a)
    a.status = 'missed'; db.commit(); return view(db, a)

@router.patch('/{appointment_id}/cancel', response_model=AppointmentOut)
def cancel(appointment_id: int, user: User = Depends(current_user), db: Store = Depends(get_store)):
    a = owned(db, user, appointment_id)
    if a.status not in ('booked', 'upcoming'): raise HTTPException(409, 'Only upcoming appointments can be cancelled')
    no_pending(a)
    a.status = 'cancelled'; db.commit(); return view(db, a)
