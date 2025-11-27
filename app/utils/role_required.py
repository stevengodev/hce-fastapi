from fastapi import Request, HTTPException, status
from functools import wraps
from app.deps import get_current_user

def role_required(required_role: str):
    def decorator(func):
        @wraps(func)
        async def wrapper(request: Request, *args, **kwargs):

            # Obtener token desde cookie
            token = request.cookies.get("access_token")
            if not token:
                raise HTTPException(status.HTTP_401_UNAUTHORIZED, "No autenticado")

            # Usar decode del JWT
            user = await get_current_user(token=token)

            if user.get("role") != required_role:
                raise HTTPException(status.HTTP_403_FORBIDDEN,
                                    detail=f"Se requiere el rol {required_role}")

            return await func(request, *args, **kwargs)

        return wrapper
    return decorator
