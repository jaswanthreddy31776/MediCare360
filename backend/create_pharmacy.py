"""Run locally to provision a pharmacy account; no public privileged signup."""
from getpass import getpass
from app.storage import Store
from app.models import User
from app.utils.security import hash_password
from app.schemas.dto import RegisterIn
from app.services.catalog import seed

def main():
    data = RegisterIn(full_name=input('Pharmacy name: '),email=input('Email: '),password=getpass('Password (8+ characters): '),role='pharmacy')
    db=Store()
    if db.first(User,email=data.email): raise SystemExit('Email already exists')
    db.add(User(full_name=data.full_name,email=data.email,hashed_password=hash_password(data.password),role='pharmacy'))
    seed(db)
    print('Pharmacy account created and demo catalog loaded. Sign in on the website.')
if __name__=='__main__': main()
