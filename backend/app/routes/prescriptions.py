from pathlib import Path
from uuid import uuid4
from fastapi import APIRouter, Depends, UploadFile, File, Form, HTTPException
from ..storage import Store, get_store
from ..models import Prescription, User
from ..schemas.dto import PrescriptionOut
from ..utils.dependencies import require_roles

router = APIRouter(prefix="/prescriptions", tags=["Prescriptions"])
UPLOAD_DIR = Path(__file__).resolve().parents[2] / "uploads" / "prescriptions"
ALLOWED = {"application/pdf", "image/jpeg", "image/png"}

@router.post("/upload", response_model=PrescriptionOut, status_code=201)
def upload(file: UploadFile = File(...), notes: str = Form(""),
                 user: User = Depends(require_roles("patient")), db: Store = Depends(get_store)):
    if file.content_type not in ALLOWED: raise HTTPException(415, "Only PDF, JPG or PNG files are accepted")
    content = file.file.read(5 * 1024 * 1024 + 1)
    if len(content) > 5 * 1024 * 1024: raise HTTPException(413, "Maximum file size is 5 MB")
    UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
    safe_name = f"{uuid4().hex}_{Path(file.filename or 'prescription').name}"
    (UPLOAD_DIR / safe_name).write_bytes(content)
    record = Prescription(patient_id=user.id, file_name=safe_name, notes=notes)
    db.add(record); db.commit(); db.refresh(record)
    return record

@router.get("/mine", response_model=list[PrescriptionOut])
def mine(user: User = Depends(require_roles("patient")), db: Store = Depends(get_store)):
    return sorted((r for r in db.all(Prescription) if r.patient_id == user.id), key=lambda r: r.created_at, reverse=True)
