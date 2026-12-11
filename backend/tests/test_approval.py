from datetime import datetime, timedelta, timezone
import pytest
from fastapi import HTTPException
from app import storage
from app.models import Appointment, Doctor, User
from app.routes.appointments import start, reschedule, decision
from app.schemas.dto import RescheduleIn, ApprovalDecision

def test_approval(tmp_path, monkeypatch):
    monkeypatch.setattr(storage, 'DATA_FILE', tmp_path/'store.json')
    db=storage.Store()
    patient=User(id=1,role='patient',full_name='Patient'); doctor=User(id=2,role='doctor',full_name='Doctor')
    db.add(patient); db.add(doctor); d=Doctor(user_id=doctor.id); db.add(d)
    slot=(datetime.now(timezone.utc)+timedelta(days=1)).replace(minute=0,second=0,microsecond=0)
    a=Appointment(patient_id=patient.id,doctor_id=d.id,scheduled_at=slot.isoformat()); db.add(a); db.commit()
    new=slot+timedelta(hours=1)
    reschedule(a.id,RescheduleIn(scheduled_at=new),doctor,db)
    assert a.scheduled_at==slot.isoformat()
    decision(a.id,ApprovalDecision(request_id=a.approval_request['id'],approve=True),patient,db)
    assert a.scheduled_at==new.isoformat()
    start(a.id,doctor,db); assert a.status=='upcoming'
    decision(a.id,ApprovalDecision(request_id=a.approval_request['id'],approve=False),patient,db)
    assert a.status=='upcoming'
    start(a.id,doctor,db)
    decision(a.id,ApprovalDecision(request_id=a.approval_request['id'],approve=True),patient,db)
    assert storage.Store().get(Appointment,a.id).status=='in_progress'
