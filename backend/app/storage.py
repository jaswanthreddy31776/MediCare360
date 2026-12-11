"""Single-process JSON storage. One atomic snapshot per write."""
import json
import os
from pathlib import Path
from asyncio import Lock
from datetime import datetime, timezone
from fastapi.encoders import jsonable_encoder
from .models import User, Doctor, Appointment, Medicine, Order, Prescription

DATA_FILE = Path(__file__).resolve().parents[1] / "data" / "store.json"
LOCK = Lock()
TABLES = {User: "users", Doctor: "doctors", Appointment: "appointments", Medicine: "medicines", Order: "orders", Prescription: "prescriptions"}

class Store:
    def __init__(self):
        raw = json.loads(DATA_FILE.read_text(encoding="utf-8")) if DATA_FILE.exists() else {}
        self.rows = {model: [model(**row) for row in raw.get(name, [])] for model, name in TABLES.items()}
    def all(self, model):
        return self.rows[model]
    def get(self, model, id):
        return next((row for row in self.all(model) if row.id == id), None)
    def first(self, model, **fields):
        return next((row for row in self.all(model) if all(getattr(row, k) == v for k,v in fields.items())), None)
    def add(self, row):
        rows = self.all(type(row))
        row.id = max((r.id for r in rows), default=0) + 1
        if isinstance(row, (Appointment, Order, Prescription)):
            row.created_at = datetime.now(timezone.utc).isoformat()
        rows.append(row)
    def commit(self):
        DATA_FILE.parent.mkdir(parents=True, exist_ok=True)
        tmp = DATA_FILE.with_suffix(".tmp")
        with tmp.open("w", encoding="utf-8") as f:
            json.dump(jsonable_encoder({name: [vars(r) for r in self.rows[model]] for model,name in TABLES.items()}), f, indent=2, ensure_ascii=False)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp, DATA_FILE)
    def refresh(self, row):
        pass

async def get_store():
    async with LOCK:
        yield Store()
