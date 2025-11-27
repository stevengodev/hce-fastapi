from fastapi import APIRouter, Depends, HTTPException
from app.deps import get_current_user
from app.fhir_client import fhir_get, fhir_post
from app.fhir_transform.transform_tratamiento import tratamiento_to_fhir
from app.models import Atencion, TecnologiaSalud
from app.utils.role_required import role_required
from app.database import get_db
from sqlalchemy.future import select

router = APIRouter(prefix="/tratamientos", tags=["tratamientos"])


@router.get("/")
async def list_medication_administration():
    return await fhir_get("MedicationAdministration")


@router.post("/")
async def create_medication_administration(data: dict, db = Depends(get_db)):

    fhir_payload = tratamiento_to_fhir(data)
    print("MedicationAdministration Payload:", fhir_payload)
    response = await fhir_post("MedicationAdministration", fhir_payload)

    # 1. Validar atencion_fhir_id
    atencion_fhir_id = data.get("atencion_fhir_id")
    if not atencion_fhir_id:
        raise HTTPException(status_code=400, detail="atencion_fhir_id es obligatorio")

    # 2. Buscar atención local
    result = await db.execute(
        select(Atencion).where(Atencion.atencion_fhir_id == atencion_fhir_id)
    )
    atencion_local = result.scalars().first()
    if not atencion_local:
        raise HTTPException(status_code=404, detail="Atención no encontrada")
    

    try:
        tratamiento = TecnologiaSalud(
            atencion_id=atencion_local.atencion_id,
            descripcion_medicamento=data.get("medicamento"),
            dosis=int(data.get("dosis")),
            unidad=data.get("unidad"),
            via_administracion=data.get("via"),
            frecuencia=data.get("frecuencia"),
            dias_tratamiento=data.get("duracion"),
            medication_administration_fhir_id=response.get("id"),
        )
        db.add(tratamiento)
        await db.commit()
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al guardar en la base de datos: {str(e)}")

    return response