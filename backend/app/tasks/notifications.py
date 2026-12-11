from .celery_app import celery_app

@celery_app.task
def send_appointment_reminder(email: str, appointment_id: int):
    # Connect an email/SMS provider here. Never log patient health details.
    return {"queued_for": email, "appointment_id": appointment_id}
