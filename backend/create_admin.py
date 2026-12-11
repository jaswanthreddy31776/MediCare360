from getpass import getpass
from app.storage import Store
from app.models import User
from app.utils.security import hash_password
email=input('Admin email: ').strip().lower()
password=getpass('Password (8+ characters): ')
db=Store()
if len(password)<8 or '@' not in email or db.first(User,email=email): raise SystemExit('Invalid or existing account')
db.add(User(full_name='Administrator',email=email,hashed_password=hash_password(password),role='admin'));db.commit();print('Admin created')
