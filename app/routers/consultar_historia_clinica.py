# app/routers/consultar_historial_clinica.py
from fastapi import APIRouter, Depends
from app.database import get_db
from sqlalchemy import desc, select
from datetime import datetime
import pytz

from app.models import Atencion, Diagnostico, Observacion, TecnologiaSalud

router = APIRouter(prefix="/consultar-historia-clinica", tags=["historial"])

def to_utc_aware(dt):
    """Convierte cualquier datetime a UTC aware"""
    if dt is None:
        return None
    if dt.tzinfo is None:
        # Si es naive → asumir que es hora local (o UTC, según tu caso)
        dt = pytz.UTC.localize(dt)
    return dt.astimezone(pytz.UTC)

@router.get("/paciente/{documento_id}")
async def get_historial_clinico(
    documento_id: int,
    desde: str = None,
    hasta: str = None,
    db = Depends(get_db)
):
    fecha_desde = datetime.strptime(desde, "%Y-%m-%d").date() if desde else None
    fecha_hasta = datetime.strptime(hasta, "%Y-%m-%d").date() if hasta else None

    eventos = []

    query_at = select(Atencion).where(Atencion.documento_id == documento_id)
    if fecha_desde:
        query_at = query_at.where(Atencion.fecha_ingreso >= fecha_desde)
    if fecha_hasta:
        query_at = query_at.where(Atencion.fecha_ingreso <= fecha_hasta)

    query_at = query_at.order_by(desc(Atencion.fecha_ingreso))
    atenciones = await db.execute(query_at)

    for atencion in atenciones.scalars().all():
        fecha_ingreso = to_utc_aware(atencion.fecha_ingreso)

        eventos.append({
            "tipo": "ingreso",
            "icono": "fa-hospital text-primary",
            "titulo": f"Ingreso • {atencion.entidad_salud}",
            "detalle": f"{atencion.modalidad_entrega} • {atencion.entorno_atencion}",
            "fecha": fecha_ingreso,
            "color": "primary"
        })

        # Diagnósticos
        diags = await db.execute(
            select(Diagnostico).where(Diagnostico.atencion_id == atencion.atencion_id)
        )
        for d in diags.scalars().all():
            eventos.append({
                "tipo": "diagnostico",
                "icono": "fa-notes-medical text-danger",
                "titulo": d.diagnostico_ingreso or "Diagnóstico",
                "detalle": f"Tipo: {d.tipo_diagnostico_ingreso or 'Principal'}",
                "fecha": fecha_ingreso,
                "color": "danger"
            })

        # Observaciones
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

        # Medicamentos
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

    eventos.sort(key=lambda x: x["fecha"] or datetime.min)

    return {"eventos": eventos}
