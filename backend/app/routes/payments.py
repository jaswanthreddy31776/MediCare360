from datetime import datetime, timezone
from uuid import uuid4
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from ..storage import Store, get_store
from ..utils.dependencies import require_roles
from ..models import User, Order
from ..schemas.dto import OrderOut
router=APIRouter(prefix='/payments',tags=['Payments'])
class Checkout(BaseModel):
    order_id:int
    address:str=Field(min_length=10,max_length=500)
    method:str='demo_upi'
@router.post('/checkout-session',response_model=OrderOut)
def checkout(data:Checkout,user:User=Depends(require_roles('patient')),db:Store=Depends(get_store)):
    o=db.get(Order,data.order_id)
    if not o or o.user_id!=user.id: raise HTTPException(404,'Order not found')
    if o.payment: return o
    if o.status not in ('placed','approved'): raise HTTPException(409,'Order is not ready for payment')
    if len(data.address.strip())<10: raise HTTPException(400,'Enter a delivery address')
    if data.method not in ('demo_upi','demo_card'): raise HTTPException(400,'Demo methods only')
    now=datetime.now(timezone.utc).isoformat()
    o.payment=dict(reference='DEMO-'+uuid4().hex,amount=o.total,currency='INR',method=data.method,status='paid',paid_at=now,simulated=True)
    o.delivery_address=data.address.strip(); o.delivery_status='confirmed'; o.delivery_history=[dict(status='confirmed',at=now)]
    db.commit(); return o
