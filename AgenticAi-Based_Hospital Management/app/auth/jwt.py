from datetime import datetime, timedelta
from jose import jwt


import os
SECRET_KEY = os.getenv("JWT_SECRET")
print("JWT_SECRET loaded:", bool(SECRET_KEY))
if not SECRET_KEY:
    raise RuntimeError("JWT_SECRET not set")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60 * 24 * 7  # 7 days


def create_access_token(data: dict):
    expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    payload = {
        "user_id": data["user_id"],
        "role": data["role"],
        "exp": expire
    }
    return jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)
