import os
import secrets
from datetime import datetime, timedelta, timezone

import jwt
from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

SECRET_KEY = os.getenv("SECRET_KEY") or secrets.token_hex(32)
ALGORITHM = "HS256"
bearer = HTTPBearer(auto_error=False)




def CreateToken(username, role):
    data = {
        "sub": username,
        "role": role,
        "exp": datetime.now(timezone.utc) + timedelta(minutes=30),
    }

    return jwt.encode(data, SECRET_KEY, algorithm=ALGORITHM)



def GetCurrentUser(credentials: HTTPAuthorizationCredentials | None = Depends(bearer)):
    error = HTTPException(
        status_code=401, detail="Missing, invalid or expired token",
        headers={"WWW-Authenticate": "Bearer"},
    )

    if credentials is None:
        raise error

    try:
        payload = jwt.decode(
            credentials.credentials, SECRET_KEY, algorithms=[ALGORITHM],
            options={"require": ["sub", "role", "exp"]},
        )
        username = payload.get("sub")
        role = payload.get("role")

        if not username or not isinstance(role, str) or not role:
            raise error

        return {"username": username, "role": role}
    except jwt.InvalidTokenError:
        raise error



def AdminOnly(user: dict = Depends(GetCurrentUser)):
    if user["role"] != "admin":
        raise HTTPException(status_code=403, detail="Admins only")

    return user

