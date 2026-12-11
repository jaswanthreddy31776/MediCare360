from datetime import datetime, timedelta, timezone
from app import storage
from app.models import Appointment, User, Doctor
from app.services.consultation import refresh_status, view

def test_status_and_legacy(tmp_path, monkeypatch):
    monkeypatch.setattr(storage, 'DATA_FILE', tmp_path / 'store.json')
    db = storage.Store()
    now = datetime.now(timezone.utc)
    for minutes, status in [(-31,'booked'), (30,'booked'), (-60,'in_progress'), (-60,'completed')]:
        db.add(Appointment(patient_id=1, doctor_id=1, scheduled_at=(now+timedelta(minutes=minutes)).isoformat(), status=status))
    db.commit(); refresh_status(db)
    assert [view(db,a)['status'] for a in db.all(Appointment)] == ['missed','upcoming','in_progress','completed']
    assert storage.Store().all(Appointment)[0].status == 'missed'
    assert db.all(Appointment)[0].mode == 'in_person'
