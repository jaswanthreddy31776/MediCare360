import base64, hashlib, hmac, secrets
from datetime import datetime,timedelta,timezone
import jwt
from ..config import settings
def enc(b): return base64.b64encode(b).decode().rstrip('=').replace('+','.')
def dec(s): return base64.b64decode(s.replace('.','+')+'='*(-len(s)%4))
def hash_password(password):
    salt=secrets.token_bytes(16); rounds=310000
    return f'$pbkdf2-sha256${rounds}${enc(salt)}${enc(hashlib.pbkdf2_hmac("sha256",password.encode(),salt,rounds))}'
def verify_password(password,hashed):
    try:
        _,kind,rounds,salt,digest=hashed.split('$')
        if kind!='pbkdf2-sha256' or not 1<=int(rounds)<=2000000:return False
        return hmac.compare_digest(enc(hashlib.pbkdf2_hmac('sha256',password.encode(),dec(salt),int(rounds))),digest)
    except (ValueError,TypeError):return False
def create_access_token(subject):
    return jwt.encode({'sub':subject,'exp':datetime.now(timezone.utc)+timedelta(minutes=settings.access_token_expire_minutes)},settings.secret_key,algorithm='HS256')
def decode_token(token):
    try:return jwt.decode(token,settings.secret_key,algorithms=['HS256'],options={'require':['exp','sub']}).get('sub')
    except jwt.PyJWTError:return None
