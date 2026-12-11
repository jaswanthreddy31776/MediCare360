from fastapi import APIRouter, Depends, HTTPException
from ..storage import Store, get_store
from ..models import Medicine, Order, OrderItem, User, Appointment
from ..schemas.dto import OrderCreate, OrderOut
from ..utils.dependencies import require_roles

router = APIRouter(prefix="/orders", tags=["Orders"])

@router.post("", response_model=OrderOut, status_code=201)
def place_order(data: OrderCreate, user: User = Depends(require_roles("patient")), db: Store = Depends(get_store)):
    from ..services.catalog import matches
    appointment = db.get(Appointment, data.appointment_id) if data.appointment_id else None
    if data.appointment_id and (not appointment or appointment.patient_id != user.id or appointment.status != "completed" or not appointment.report):
        raise HTTPException(403, "Your completed OP report is required")
    # Validate every line before decrementing inventory.
    lines, total = [], 0.0
    quantities = {}
    for line in data.items:
        medicine = db.get(Medicine, line.medicine_id)
        if not medicine: raise HTTPException(404, f"Medicine {line.medicine_id} not found")
        quantities[medicine.id] = quantities.get(medicine.id, 0) + line.quantity
        if medicine.stock < quantities[medicine.id]: raise HTTPException(409, f"Insufficient stock for {medicine.name}")
        if appointment and not matches(appointment.report.get("medicines", ""), medicine):
            raise HTTPException(400, "Medicine does not match OP report")
        if medicine.requires_prescription and not appointment:
            raise HTTPException(400, "Select medicine from your completed OP report")
        lines.append((medicine, line.quantity)); total += medicine.price * line.quantity
    order = Order(user_id=user.id, total=round(total, 2), status="pending_review" if appointment else "placed", appointment_id=data.appointment_id, items=[])
    for medicine, quantity in lines:
        medicine.stock -= quantity
        order.items.append(dict(medicine_id=medicine.id, quantity=quantity, unit_price=medicine.price))
    db.add(order); db.commit(); db.refresh(order)
    return order

@router.get("/mine", response_model=list[OrderOut])
def my_orders(user: User = Depends(require_roles("patient")), db: Store = Depends(get_store)):
    return sorted((o for o in db.all(Order) if o.user_id == user.id), key=lambda o: o.created_at, reverse=True)

@router.get("", response_model=list[OrderOut])
def all_orders(user: User = Depends(require_roles("admin", "pharmacy")), db: Store = Depends(get_store)):
    return sorted(db.all(Order), key=lambda o: o.created_at, reverse=True)

@router.get('/{order_id}/review')
def review(order_id: int, user: User = Depends(require_roles('pharmacy','admin')), db: Store = Depends(get_store)):
    o = db.get(Order, order_id)
    if not o: raise HTTPException(404,'Order not found')
    a = db.get(Appointment, getattr(o,'appointment_id',None))
    return {'prescribed_medicines': a.report.get('medicines','') if a and a.report else '', 'items': [dict(line, name=getattr(db.get(Medicine,line['medicine_id']),'name','Unknown')) for line in o.items]}

@router.patch('/{order_id}/decision', response_model=OrderOut)
def decide(order_id: int, approve: bool, user: User = Depends(require_roles('pharmacy','admin')), db: Store = Depends(get_store)):
    o = db.get(Order,order_id)
    if not o: raise HTTPException(404,'Order not found')
    if o.status != 'pending_review': raise HTTPException(409,'Already reviewed')
    if not approve:
        for line in o.items:
            m = db.get(Medicine,line['medicine_id'])
            if m: m.stock += line['quantity']
    o.status = 'approved' if approve else 'rejected'
    db.commit(); return o

@router.patch('/{order_id}/delivery',response_model=OrderOut)
def advance_delivery(order_id:int,user:User=Depends(require_roles('pharmacy','admin')),db:Store=Depends(get_store)):
    from datetime import datetime, timezone
    o=db.get(Order,order_id)
    if not o: raise HTTPException(404,'Order not found')
    stages=['confirmed','packed','shipped','out_for_delivery','delivered']
    if not o.payment or o.delivery_status not in stages[:-1]: raise HTTPException(409,'Order cannot advance')
    o.delivery_status=stages[stages.index(o.delivery_status)+1]
    o.delivery_history=[*(o.delivery_history or []),dict(status=o.delivery_status,at=datetime.now(timezone.utc).isoformat())]
    db.commit(); return o
