# app/routers/observations.py
from fastapi import APIRouter, Body, Depends, HTTPException, status
from app.deps import medico_only
from app.fhir_client import fhir_post, fhir_get
from app.fhir_transform.transform_observacion import observacion_to_fhir
from app.models import Atencion, Observacion
from app.database import get_db
from sqlalchemy.future import select
from datetime import datetime
import pytz

router = APIRouter(prefix="/observaciones", tags=["observaciones"])

@router.get("/{obs_id}")
async def get_observation(obs_id: str):
    return await fhir_get(f"Observation/{obs_id}")

@router.post("/", status_code=status.HTTP_201_CREATED)
async def create_obs(
    data: dict = Body(...),
    db = Depends(get_db)
):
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

    # 3. Convertir fecha ISO string → datetime object (con zona horaria o naive)
    fecha_iso = data.get("fecha")
    if not fecha_iso:
        raise HTTPException(status_code=400, detail="fecha es obligatoria")

    try:
        # Si viene con Z → es UTC
        if fecha_iso.endswith("Z"):
            fecha_iso = fecha_iso.replace("Z", "+00:00")
        fecha_dt = datetime.fromisoformat(fecha_iso)
        
        # Si tu columna es TIMESTAMP WITH TIME ZONE → deja con tzinfo
        # Si es TIMESTAMP → hazlo naive (sin zona)
        # Recomiendo: deja con UTC
        if fecha_dt.tzinfo is None:
            fecha_dt = pytz.UTC.localize(fecha_dt)  # o simplemente no hagas nada si tu DB lo maneja
    except ValueError as e:
        raise HTTPException(status_code=400, detail=f"Formato de fecha inválido: {str(e)}")

    # 4. Enviar a HAPI FHIR
    fhir_payload = observacion_to_fhir(data)
    print("Observation Payload → HAPI:", fhir_payload)
    
    try:
        fhir_response = await fhir_post("Observation", fhir_payload)
        observation_fhir_id = fhir_response.get("id")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error HAPI FHIR: {str(e)}")

    # 5. Guardar en DB local (ahora SÍ funciona)
    try:
        observacion = Observacion(
            atencion_id=atencion_local.atencion_id,
            observation_fhir_id=observation_fhir_id,

            # Campos del frontend (ajusta nombres si es necesario)
            codigo=data.get("codigo_observacion") or data.get("tipo_observacion") or "N/A",
            descripcion=data.get("descripcion") or data.get("tipo_observacion"),
            categoria=data.get("categoria", "vital-signs"),
            fecha_observacion=fecha_dt,  # ← ¡Ahora es datetime, no str!
            valor_numero=data.get("valor") or data.get("valor_numero"),
            unidad=data.get("unidad", "mmHg"),
            sistema_unidad=data.get("sistema_unidad", "http://unitsofmeasure.org"),
            codigo_unidad=data.get("codigo_unidad", "mm[Hg]"),
            componente_raw=data.get("componente_raw")
        )

        db.add(observacion)
        await db.commit()
        await db.refresh(observacion)

        return {
            "message": "Observación creada correctamente"
        }

    except Exception as e:
        await db.rollback()
        raise HTTPException(status_code=500, detail=f"Error al guardar observación local: {str(e)}")