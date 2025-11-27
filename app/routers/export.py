# from fastapi import APIRouter, Depends
# from fastapi.responses import FileResponse
# from app.pdf_service import generar_pdf
# from app.fhir_client import fhir_get
# from app.deps import get_current_user


# router = APIRouter()

# @router.get("/{patient_id}")
# async def export_pdf(patient_id: str, user=Depends(get_current_user)):
#     data = await fhir_get("Patient", patient_id)
#     output = f"patient_{patient_id}.pdf"
#     await generar_pdf("paciente.html", {"paciente": data}, output)
#     return FileResponse(output, media_type="application/pdf")

from fastapi import APIRouter

router = APIRouter(
    prefix="/export",
    tags=["Exportación"]
)

@router.get("/pdf")
async def export_pdf():
    return {"msg": "Exportando PDF"}
