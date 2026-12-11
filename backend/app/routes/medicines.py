from fastapi import APIRouter, Depends, HTTPException
from ..storage import Store, get_store
from ..models import Medicine, User
from ..schemas.dto import MedicineCreate, MedicineOut
from ..utils.dependencies import require_roles

router = APIRouter(prefix="/medicines", tags=["Medicines"])

@router.get("", response_model=list[MedicineOut])
def catalog(q: str | None = None, db: Store = Depends(get_store)):
    return [m for m in db.all(Medicine) if m.stock > 0 and (not q or q.casefold() in m.name.casefold())]

@router.post("", response_model=MedicineOut, status_code=201)
def add_medicine(data: MedicineCreate, user: User = Depends(require_roles("admin", "pharmacy")), db: Store = Depends(get_store)):
    item = Medicine(**data.model_dump()); db.add(item); db.commit(); db.refresh(item)
    return item

@router.patch("/{medicine_id}/stock", response_model=MedicineOut)
def update_stock(medicine_id: int, quantity: int, user: User = Depends(require_roles("admin", "pharmacy")), db: Store = Depends(get_store)):
    item = db.get(Medicine, medicine_id)
    if not item: raise HTTPException(404, "Medicine not found")
    if quantity < 0: raise HTTPException(400, "Stock cannot be negative")
    item.stock = quantity; db.commit(); db.refresh(item)
    return item

@router.get('/inventory', response_model=list[MedicineOut])
def inventory(user: User = Depends(require_roles('admin','pharmacy')), db: Store = Depends(get_store)):
    return db.all(Medicine)

@router.post('/demo-seed')
def demo_seed(user: User = Depends(require_roles('admin','pharmacy')), db: Store = Depends(get_store)):
    from ..services.catalog import seed
    seed(db)
    return {'message':'Demo catalog added'}

@router.get('/op/{appointment_id}', response_model=list[MedicineOut])
def op_matches(appointment_id: int, user: User = Depends(require_roles('patient')), db: Store = Depends(get_store)):
    from ..models import Appointment
    from ..services.catalog import matches
    a = db.get(Appointment, appointment_id)
    if not a or a.patient_id != user.id: raise HTTPException(404,'Appointment not found')
    if a.status != 'completed' or not a.report: raise HTTPException(409,'Completed OP required')
    return [m for m in db.all(Medicine) if matches(a.report.get('medicines',''),m)]
