from fastapi.testclient import TestClient
from app.main import app
from app import storage
from app.models import User
from app.utils.security import hash_password

def test_commerce(tmp_path,monkeypatch):
    monkeypatch.setattr(storage,'DATA_FILE',tmp_path/'store.json')
    db=storage.Store(); db.add(User(full_name='Admin',email='admin@example.com',hashed_password=hash_password('password123'),role='admin')); db.commit()
    with TestClient(app) as c:
        def register(role):
            r=c.post('/api/auth/register',json=dict(full_name=role,email=role+'@example.com',password='password123',role=role)); assert r.status_code==201,r.text; return r.json()['id']
        def login(role):
            r=c.post('/api/auth/login',data=dict(username=role+'@example.com',password='password123')); assert r.status_code==200,r.text; return {'Authorization':'Bearer '+r.json()['access_token']}
        pid=register('pharmacy'); register('patient'); admin=login('admin'); patient=login('patient')
        assert c.post('/api/auth/login',data=dict(username='pharmacy@example.com',password='password123')).status_code==401
        assert c.patch(f'/api/admin/pharmacies/{pid}',headers=patient).status_code==403
        assert c.patch(f'/api/admin/pharmacies/{pid}',headers=admin).status_code==200
        pharmacy=login('pharmacy'); assert c.post('/api/medicines/demo-seed',headers=pharmacy).status_code==200
        med=next(m for m in c.get('/api/medicines').json() if not m['requires_prescription'])
        r=c.post('/api/orders',headers=patient,json={'items':[{'medicine_id':med['id'],'quantity':2}]}); assert r.status_code==201,r.text; oid=r.json()['id']
        assert c.patch(f'/api/orders/{oid}/delivery',headers=pharmacy).status_code==409
        payload=dict(order_id=oid,address='Demo address 123',method='demo_upi')
        r=c.post('/api/payments/checkout-session',headers=patient,json=payload); assert r.status_code==200,r.text; ref=r.json()['payment']['reference']; assert r.json()['payment']['amount']==med['price']*2
        assert c.post('/api/payments/checkout-session',headers=patient,json=payload).json()['payment']['reference']==ref
        assert c.patch(f'/api/orders/{oid}/delivery',headers=patient).status_code==403
        for stage in ['packed','shipped','out_for_delivery','delivered']:
            r=c.patch(f'/api/orders/{oid}/delivery',headers=pharmacy); assert r.status_code==200,r.text; assert r.json()['delivery_status']==stage
        assert c.patch(f'/api/orders/{oid}/delivery',headers=pharmacy).status_code==409
        assert c.get('/api/orders/mine',headers=patient).json()[0]['delivery_status']=='delivered'
