# app/routers/historial.py
from fastapi import APIRouter, Depends
from app.database import get_db
from sqlalchemy import desc, select
from datetime import datetime
import pytz

from app.models import Atencion, Diagnostico, Observacion, TecnologiaSalud

router = APIRouter(prefix="/historial", tags=["historial"])

def to_utc_aware(dt):
    """Convierte cualquier datetime a UTC aware"""
    if dt is None:
        return None
    if dt.tzinfo is None:
        # Si es naive → asumir que es hora local (o UTC, según tu caso)
        dt = pytz.UTC.localize(dt)
    return dt.astimezone(pytz.UTC)

@router.get("/paciente/{documento_id}")
async def get_historial_clinico(documento_id: int, db = Depends(get_db)):
    eventos = []

    # 1. Atenciones
    atenciones = await db.execute(
        select(Atencion)
        .where(Atencion.documento_id == documento_id)
        .order_by(desc(Atencion.fecha_ingreso))
    )

    for atencion in atenciones.scalars().all():
        fecha_ingreso = to_utc_aware(atencion.fecha_ingreso)

        # Evento: Ingreso
        eventos.append({
            "tipo": "ingreso",
            "icono": "fa-hospital text-primary",
            "titulo": f"Ingreso • {atencion.entidad_salud}",
            "detalle": f"{atencion.modalidad_entrega} • {atencion.entorno_atencion}",
            "fecha": fecha_ingreso,
            "color": "primary"
        })

        # 2. Diagnósticos
        diags = await db.execute(
            select(Diagnostico).where(Diagnostico.atencion_id == atencion.atencion_id)
        )
        for d in diags.scalars().all():
            eventos.append({
                "tipo": "diagnostico",
                "icono": "fa-notes-medical text-danger",
                "titulo": d.diagnostico_ingreso or "Diagnóstico sin descripción",
                "detalle": f"Tipo: {d.tipo_diagnostico_ingreso or 'Principal'}",
                "fecha": fecha_ingreso,  # o agregar campo fecha en diagnostico
                "color": "danger"
            })

        # 3. Observaciones clínicas
        obs = await db.execute(
            select(Observacion).where(Observacion.atencion_id == atencion.atencion_id)
        )
        for o in obs.scalars().all():
            eventos.append({
                "tipo": "observacion",
                "icono": "fa-heartbeat text-info",
                "titulo": o.descripcion or o.codigo,
                "detalle": f"{o.valor_numero} {o.unidad}" if o.valor_numero else "",
                "fecha": to_utc_aware(o.fecha_observacion),
                "color": "info"
            })

        # 4. Medicamentos
        meds = await db.execute(
            select(TecnologiaSalud).where(TecnologiaSalud.atencion_id == atencion.atencion_id)
        )
        for m in meds.scalars().all():
            dosis = f"{m.dosis} {m.unidad}" if m.dosis and m.unidad else str(m.dosis or "")
            eventos.append({
                "tipo": "medicamento",
                "icono": "fa-pills text-success",
                "titulo": m.descripcion_medicamento,
                "detalle": f"{dosis} • {m.frecuencia or ''}",
                "fecha": fecha_ingreso,
                "color": "success"
            })

    # Ordenar por fecha (ahora SÍ funciona)
    eventos.sort(key=lambda x: x["fecha"] or datetime.min.replace(tzinfo=pytz.UTC), reverse=True)

    return {"eventos": eventos}