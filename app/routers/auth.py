from fastapi import APIRouter, HTTPException, Form, Request, Response
from fastapi.responses import RedirectResponse
from app.security import create_access_token, hash_password, verify_password

router = APIRouter()

# ================================
# USUARIOS POR DEFECTO
# ================================
default_users = {
    "paciente": {
        "username": "paciente1",
        "password": hash_password("1234"),
        "role": "paciente"
    },
    "admisionista": {
        "username": "admin1",
        "password": hash_password("1234"),
        "role": "admisionista"
    },
    "medico": {
        "username": "medico1",
        "password": hash_password("1234"),
        "role": "medico"
    }
}

# Para fácil búsqueda por username
users_by_username = {u["username"]: u for u in default_users.values()}

# ================================
# LOGIN
# ================================
@router.post("/login")
def login(request: Request, username: str = Form(...), password: str = Form(...)):
    user = users_by_username.get(username)
    if not user or not verify_password(password, user["password"]):
        raise HTTPException(status_code=401, detail="Credenciales inválidas")

    token = create_access_token({"sub": username, "role": user["role"]})

    # Ruta para cada rol
    dashboard_routes = {
        "paciente": "/ui/paciente/1103739024?desde=1900-01-01&hasta=2023-01-12",
        "admisionista": "/ui/admisionista",
        "medico": "/ui/medico/1"
    }

    redirect_url = dashboard_routes[user["role"]]
    response = RedirectResponse(redirect_url, status_code=302)

    # Guardamos token en cookie
    response.set_cookie(
        key="access_token",
        value=token,
        httponly=True,
        secure=False,     # True en producción
        samesite="lax",
        max_age=3600
    )

    return response

@router.get("/logout")
def logout(response: Response):
    response.delete_cookie("access_token")
    return RedirectResponse("/ui/login", status_code=302)