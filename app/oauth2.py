# # app/oauth2.py

# from fastapi.security import OAuth2PasswordBearer

# oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")

# app/oauth2.py
from fastapi.security import OAuth2PasswordBearer
from fastapi import Request
from typing import Optional

# Este es el esquema estándar para /auth/login
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")

def get_token_from_cookie(request: Request) -> Optional[str]:
    return request.cookies.get("access_token")