import os
from celery import Celery

celery_app = Celery("medicare360", broker=os.getenv("REDIS_URL", "redis://localhost:6379/0"))
celery_app.conf.task_serializer = "json"
celery_app.conf.accept_content = ["json"]
