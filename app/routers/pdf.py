from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import HTMLResponse, Response
from fastapi.templating import Jinja2Templates
from app.database import get_db
from sqlalchemy import select
from datetime import datetime
import pdfkit
from app.models import Usuario
from app.routers.consultar_historia_clinica import get_historial_clinico

router = APIRouter()
templates = Jinja2Templates(directory="app/templates")

config = pdfkit.configuration()

@router.get("/paciente/{documento_id}/historia", response_class=HTMLResponse)
async def ver_historia_clinica(
    request: Request,
    documento_id: int,
    desde: str = None,
    hasta: str = None,
    db = Depends(get_db)
):
    # Obtener historial del service correcto
    historial = await get_historial_clinico(documento_id, desde, hasta, db)

    # Obtener datos del paciente
    paciente_query = await db.execute(
        select(Usuario).where(Usuario.documento_id == documento_id)
    )
    paciente = paciente_query.scalar_one_or_none()

    if not paciente:
        raise HTTPException(404, "Paciente no encontrado")

    return templates.TemplateResponse(
        "paciente.html",
        {
            "request": request,
            "paciente": paciente,
            "eventos": historial["eventos"],
            "desde": desde,
            "hasta": hasta,
        }
    )


@router.get("/paciente/{documento_id}/pdf")
async def descargar_pdf_historia(
    documento_id: int,
    desde: str = None,
    hasta: str = None,
    db = Depends(get_db)
):
    # Generar HTML usando la misma vista que arriba
    fake_request = Request({"type": "http", "path": "/", "headers": []})
    html_response = await ver_historia_clinica(fake_request, documento_id, desde, hasta, db)

    html = html_response.body.decode()

    pdf = pdfkit.from_string(
        html,
        False,
        configuration=config,
        options={
            "page-size": "A4",
            "encoding": "UTF-8",
            "margin-top": "10mm",
            "margin-bottom": "10mm",
            "margin-left": "10mm",
            "margin-right": "10mm",
            "quiet": ""
        }
    )

    nombre_pdf = f"Historia_{documento_id}_{datetime.now().strftime('%Y%m%d')}.pdf"

    return Response(
        content=pdf,
        media_type="application/pdf",
        headers={"Content-Disposition": f'attachment; filename="{nombre_pdf}"'}
    )
