from fastapi import APIRouter, Body, Depends, HTTPException
from app.deps import get_current_user
from app.fhir_client import fhir_post, fhir_get
from app.fhir_transform.transform_diagnostico import diagnostico_to_fhir
from app.models import Atencion, Diagnostico
from app.database import get_db
from sqlalchemy.future import select

router = APIRouter()

router = APIRouter(prefix="/diagnosticos", tags=["diagnosticos"])

@router.get("/{id}")
async def get_condition(id: str):
    return await fhir_get("Condition", id)


@router.post("/")
async def create_condition(data: dict = Body(...), db = Depends(get_db)):

    fhir_payload = diagnostico_to_fhir(data)
    print("Condition Payload:", fhir_payload)
    # Enviar a HAPI FHIR
    response = await fhir_post("Condition", fhir_payload)
    condition_fhir_id = response.get("id")

    # 1. Obtener atencion_fhir_id del frontend
    atencion_fhir_id = data.get("atencion_fhir_id")
    if not atencion_fhir_id:
        raise HTTPException(status_code=400, detail="atencion_fhir_id es obligatorio")

    # 2. Buscar la atención local usando el ID de HAPI FHIR
    result = await db.execute(
        select(Atencion).where(Atencion.atencion_fhir_id == atencion_fhir_id)
    )
    atencion_local = result.scalars().first()

    if not atencion_local:
        raise HTTPException(
            status_code=404,
            detail=f"No se encontró la atención local con atencion_fhir_id={atencion_fhir_id}"
        )
    
    # 3. Crear diagnóstico local usando el ID LOCAL de la tabla Atencion
    try:
        diagnostico = Diagnostico(
            atencion_id=atencion_local.atencion_id,  # ← ¡Este es el ID local autoincremental!
            tipo_diagnostico_ingreso=data.get("tipo_diagnostico_ingreso"),
            diagnostico_ingreso=data.get("diagnostico_ingreso"),
            tipo_diagnostico_egreso=data.get("codigo"),
            diagnostico_egreso=data.get("diagnostico_egreso"),
            diagnostico_rel1=data.get("diagnostico_rel1"),
            diagnostico_rel2=data.get("diagnostico_rel2"),
            diagnostico_rel3=data.get("diagnostico_rel3"),
            condition_fhir_id=condition_fhir_id
        )

        db.add(diagnostico)
        await db.commit()
        # await db.refresh(diagnostico)
    except Exception as e:
        await db.rollback()
        raise HTTPException(status_code=500, detail=f"Error al guardar diagnóstico local: {str(e)}")

    return response

