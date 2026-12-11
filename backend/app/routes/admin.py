from fastapi import APIRouter, Depends
from ..storage import Store, get_store
from ..models import User, Doctor, Appointment, Medicine, Order
from ..utils.dependencies import require_roles

router = APIRouter(prefix="/admin", tags=["Administration"])

@router.get("/stats")
def stats(user: User = Depends(require_roles("admin")), db: Store = Depends(get_store)):
    return {"users": len(db.all(User)), "doctors": len(db.all(Doctor)),
            "appointments": len(db.all(Appointment)), "medicines": len(db.all(Medicine)),
            "orders": len(db.all(Order)), "order_value": sum(o.total for o in db.all(Order))}

@router.get('/pharmacies')
def pharmacies(user: User = Depends(require_roles('admin')), db: Store = Depends(get_store)):
    return [dict(id=u.id, full_name=u.full_name, email=u.email, is_active=u.is_active) for u in db.all(User) if u.role=='pharmacy']

@router.patch('/pharmacies/{uid}')
def approve_pharmacy(uid:int, user: User = Depends(require_roles('admin')), db: Store = Depends(get_store)):
    from fastapi import HTTPException
    u=db.get(User,uid)
    if not u or u.role!='pharmacy': raise HTTPException(404,'Pharmacy not found')
    u.is_active=True; db.commit(); return {'approved':True}
