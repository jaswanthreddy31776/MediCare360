from types import SimpleNamespace
from datetime import datetime, timezone

class Record(SimpleNamespace):
    defaults = {}
    def __init__(self, **values):
        super().__init__(**{**self.defaults, **values})

class User(Record):
    defaults = dict(role="patient", is_active=True)
class Doctor(Record):
    defaults = dict(experience_years=0, consultation_fee=500, bio="")
class Appointment(Record):
    defaults = dict(reason="", status="booked", mode="in_person", meeting_room=None, report=None, started_at=None, completed_at=None, approval_request=None)
class Medicine(Record):
    defaults = dict(category="General", description="", stock=0, requires_prescription=False)
class Order(Record):
    defaults = dict(status="placed", total=0, payment=None, delivery_status="not_started", delivery_history=None, delivery_address="", appointment_id=None, items=None)
class OrderItem(Record):
    pass
class Prescription(Record):
    defaults = dict(doctor_id=None, notes="", status="pending_review")
