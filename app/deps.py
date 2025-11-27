# app/deps.py
from fastapi import Depends, HTTPException, Request, status
from app.security import decode_access_token
from typing import List

# ================================
# USUARIOS FALSOS (exactamente como los tienes tú)
# ================================
default_users = {
    "paciente1": {
        "username": "paciente1",
        "role": "paciente",        # ← "role" en inglés
    },
    "admin1": {
        "username": "admin1",
        "role": "admisionista",
    },
    "medico1": {
        "username": "medico1",
        "role": "medico",
    }
}

# ================================
# get_current_user (corregido y seguro)
# ================================
async def get_current_user(request: Request):
    token = request.cookies.get("access_token")
    if not token:
        raise HTTPException(status_code=401, detail="No autenticado")

    payload = decode_access_token(token)
    if not payload:
        raise HTTPException(status_code=401, detail="Token inválido o expirado")

    username = payload.get("sub")  # ← esto es "paciente1", "admin1", medico1.
    if not username:
        raise HTTPException(status_code=401, detail="Token corrupto")

    user_data = default_users.get(username)
    if not user_data:
        raise HTTPException(status_code=401, detail="Usuario no encontrado")

    # Clase dinámica que simula tu modelo Usuario
    class User:
        def __init__(self, **entries):
            self.__dict__.update(entries)
        
        # Esto es clave: tu decorador busca user.rol, pero el dato se llama "role"
        @property
        def rol(self):
            # Mapeamos "role" (inglés) → "rol" (español) automáticamente
            mapping = {
                "paciente": "Paciente",
                "medico": "Medico",
                "admisionista": "Admisionista"
            }
            return mapping.get(self.role, self.role)

    return User(**user_data)


# ================================
# DECORADORES DE ROL (ahora funcionan perfecto)
# ================================
def role_required(required_role: str):
    async def checker(user = Depends(get_current_user)):
        if user.rol != required_role:
            raise HTTPException(
                status_code=403,
                detail=f"Acceso denegado. Rol requerido: {required_role}"
            )
        return user
    return checker

def roles_required(allowed_roles: List[str]):
    async def checker(user = Depends(get_current_user)):
        if user.rol not in allowed_roles:
            raise HTTPException(
                status_code=403,
                detail=f"Acceso denegado. Roles permitidos: {', '.join(allowed_roles)}"
            )
        return user
    return checker

# Atajos listos para usar
paciente_only     = role_required("Paciente")
medico_only       = role_required("Medico")
admisionista_only = role_required("Admisionista")

# Atajos rápidos (muy útiles)
medico_o_admisionista = roles_required(["Medico", "Admisionista"])
medico_o_paciente     = roles_required(["Medico", "Paciente"])
cualquier_usuario     = roles_required(["Medico", "Paciente", "Admisionista"])
solo_medico_paciente  = roles_required(["Medico", "Paciente"])