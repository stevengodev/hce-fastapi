from app.fhir_client import fhir_get, fhir_post
from app.fhir_transform.transform_atencion import atencion_to_fhir
from app.models import Atencion
from app.database import get_db
from fastapi import APIRouter, Body, Depends
from datetime import datetime


router = APIRouter(prefix="/atenciones", tags=["atenciones"])

@router.get("/")
async def list_admissions():
    return await fhir_get("Encounter")

@router.post("/")
async def create_admission(data: dict = Body(...), db = Depends(get_db)):
    """
    Registra un ingreso/encounter en FHIR.
    data: dict con los campos de ingreso.
    """
    fhir_payload = atencion_to_fhir(data)
    result = await fhir_post("Encounter", fhir_payload)

    print("FHIR Encounter Payload:", fhir_payload)

    fecha_ingreso = data.get("fecha_ingreso")
    if isinstance(fecha_ingreso, str):
    # Parseamos correctamente con Z → UTC
        fecha_ingreso = datetime.fromisoformat(fecha_ingreso.replace("Z", "+00:00"))
    
    # Convertimos a naive (removemos el tzinfo) pero manteniendo el valor en UTC
        fecha_ingreso = fecha_ingreso.replace(tzinfo=None)  # ¡Esto es clave!
        data["fecha_ingreso"] = fecha_ingreso

    # Aquí podrías guardar también en tu DB local usando tu ORM:
    atencion = Atencion(
        documento_id = data["documento_id"],           
        entidad_salud = data["entidad_salud"],
        fecha_ingreso = fecha_ingreso,
        modalidad_entrega = data["modalidad_entrega"],
        entorno_atencion = data["entorno_atencion"],
        via_ingreso = data.get("via_ingreso"),
        causa_atencion = data.get("causa_atencion"),
        # si luego agregas triage, también
        fecha_triage = None,
        clasificacion_triage = None,
        atencion_fhir_id = result.get("id")
    )

    db.add(atencion)
    await db.commit()

    return result
