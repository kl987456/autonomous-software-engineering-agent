from datetime import datetime,timedelta,timezone
from fastapi import Depends,HTTPException
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError,jwt
from .config import Settings,get_settings

oauth2=OAuth2PasswordBearer(tokenUrl="/api/auth/token")
def authenticate(user:str,password:str)->bool: return user=="reviewer" and password=="reviewer-demo-password"
def issue_token(user:str,s:Settings)->str:
    return jwt.encode({"sub":user,"exp":datetime.now(timezone.utc)+timedelta(hours=1)},s.secret_key,algorithm="HS256")
def current_user(token:str=Depends(oauth2),s:Settings=Depends(get_settings))->str:
    try:
        subject=jwt.decode(token,s.secret_key,algorithms=["HS256"]).get("sub")
        if not subject: raise ValueError
        return str(subject)
    except (JWTError,ValueError) as exc: raise HTTPException(401,"Invalid token") from exc

