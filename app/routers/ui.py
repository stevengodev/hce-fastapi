from datetime import datetime
from fastapi import APIRouter, Request, Depends
from fastapi.responses import HTMLResponse
import httpx
from app.config import templates
from app.deps import medico_only, medico_o_paciente, admisionista_only, paciente_only

router = APIRouter(prefix="/ui", tags=["UI"])


# ----------------------------
# Login
# ----------------------------
@router.get("/login", response_class=HTMLResponse)
async def ui_login(request: Request):
    return templates.TemplateResponse("login.html", {"request": request})


# ----------------------------
# Vista del Paciente (Historia Clínica)
# ----------------------------
# @router.get("/paciente/{patient_id}", response_class=HTMLResponse)
# async def ui_paciente(request: Request, patient_id: str, user = Depends(paciente_only)):
#     return templates.TemplateResponse("paciente.html", {
#         "request": request,
#         "patient_id": patient_id,
#         "now": datetime.now(),
#         "user": user
#     })


@router.get("/paciente/{documento_id}")
async def ui_paciente(request: Request, documento_id: str, desde: str, hasta: str):

    # Llamada a tu API interna
    url = f"http://127.0.0.1:8000/consultar-historia-clinica/paciente/{documento_id}?desde={desde}&hasta={hasta}"

    async with httpx.AsyncClient() as client:
        response = await client.get(url)
        data = response.json()

    # "data" contiene tu estructura: eventos[]
    eventos = data.get("eventos", [])

    # Convertir eventos API → estructura que tu HTML espera
    historial = convertir_eventos_a_historial(eventos)

    return templates.TemplateResponse(
        "paciente.html",
        {
            "request": request,
            "paciente": {"documento_id": documento_id},
            "desde": desde,
            "hasta": hasta,
            "historial": historial
        }
    )


def convertir_eventos_a_historial(eventos):
    historial = []

    for ev in eventos:
        entrada = {
            "fecha_ingreso": ev.get("fecha"),
            "entidad_salud": ev.get("titulo", ""),
            "diagnosticos": [],
            "tecnologia_salud": [],
            "observaciones": [],
        }

        if ev["tipo"] == "diagnostico":
            entrada["diagnosticos"].append({"diagnostico_ingreso": ev["detalle"]})

        if ev["tipo"] == "medicamento":
            entrada["tecnologia_salud"].append({
                "descripcion_medicamento": ev["titulo"],
                "dosis": ev["detalle"].split("•")[0],
                "frecuencia": ev["detalle"].split("•")[1] if "•" in ev["detalle"] else ""
            })

        if ev["tipo"] == "observacion":
            entrada["observaciones"].append({
                "fecha_observacion": ev["fecha"],
                "codigo": ev["titulo"],
                "valor_numero": ev["detalle"].split(" ")[0],
                "unidad": " ".join(ev["detalle"].split(" ")[1:])
            })

        historial.append(entrada)

    return historial


# ----------------------------
# Vista del Admisionista (Ingreso de pacientes)
# ----------------------------
@router.get("/admisionista", response_class=HTMLResponse)
async def ui_admisionista(request: Request, user = Depends(admisionista_only)):
    return templates.TemplateResponse("admisionista.html", {
        "request": request,
        "user": user
    })


# ----------------------------
# Vista del Médico (Observaciones / Antecedentes)
# ----------------------------
@router.get("/medico/{medico_id}", response_class=HTMLResponse)
async def ui_medico(request: Request, medico_id: str, user = Depends(medico_only)):
    return templates.TemplateResponse("medico.html", {
        "request": request,
        "medico_id": medico_id,
        "user": user
    })


@router.get("/historificacion", response_class=HTMLResponse)
async def ui_historificacion(request: Request, user = Depends(medico_o_paciente)):
    return templates.TemplateResponse("historificacion.html", {
        "request": request,
        "user": user
    })


