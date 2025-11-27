# app/utils/pdf_generator.py
import pdfkit
from datetime import datetime
import logging
from typing import Dict, Any

logger = logging.getLogger(__name__)

# Configuración global (en Docker funciona porque wkhtmltopdf está en PATH)
config = pdfkit.configuration()  # ← ¡Funciona si tienes wkhtmltopdf instalado!

def generate_patient_report_pdf(patient_data: Dict[str, Any], observations: list) -> bytes:
    """
    Generar PDF con información del paciente y observaciones FHIR
    Mismo diseño hermoso que hizo tu amigo, pero con pdfkit (estable en producción)
    """
    # === Extraer datos del paciente (igual que tu amigo) ===
    name = ""
    if patient_data.get("name"):
        name_obj = patient_data["name"][0]
        given = " ".join(name_obj.get("given", []))
        family = name_obj.get("family", "")
        name = f"{given} {family}".strip() or "Paciente sin nombre"

    identifier = patient_data.get("identifier", [{}])[0].get("value", "N/A")
    birth_date = patient_data.get("birthDate", "N/A")
    gender = patient_data.get("gender", "N/A").title()

    # === HTML hermoso (100% igual al de tu amigo) ===
    html_content = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="UTF-8">
        <title>Informe Médico - {name}</title>
        <style>
            @page {{ size: A4; margin: 2cm; }}
            body {{ font-family: Arial, sans-serif; font-size: 12pt; line-height: 1.6; color: #333; }}
            .header {{ text-align: center; border-bottom: 3px solid #0066cc; padding-bottom: 20px; margin-bottom: 30px; }}
            .header h1 {{ color: #0066cc; margin: 0; font-size: 28pt; }}
            .patient-info {{ background-color: #f8f9fa; padding: 20px; border-radius: 8px; margin-bottom: 30px; border-left: 5px solid #0066cc; }}
            .patient-info table {{ width: 100%; }}
            .patient-info td:first-child {{ font-weight: bold; width: 180px; color: #0066cc; }}
            .observations h2 {{ color: #0066cc; border-bottom: 2px solid #0066cc; padding-bottom: 8px; }}
            .observation {{ border: 1px solid #ddd; padding: 15px; margin-bottom: 15px; border-radius: 8px; background: #fdfdfd; }}
            .observation-header {{ font-weight: bold; color: #0066cc; font-size: 14pt; }}
            .observation-value {{ font-size: 20pt; font-weight: bold; color: #222; margin: 8px 0; }}
            .footer {{ margin-top: 60px; text-align: center; font-size: 10pt; color: #666; border-top: 1px solid #ddd; padding-top: 15px; }}
        </style>
    </head>
    <body>
        <div class="header">
            <h1>Informe Médico</h1>
            <p>Sistema de Interoperabilidad Sanitaria</p>
        </div>

        <div class="patient-info">
            <h2>Información del Paciente</h2>
            <table>
                <tr><td>Nombre:</td><td>{name}</td></tr>
                <tr><td>Identificador:</td><td>{identifier}</td></tr>
                <tr><td>Fecha de Nacimiento:</td><td>{birth_date}</td></tr>
                <tr><td>Género:</td><td>{gender}</td></tr>
                <tr><td>ID FHIR:</td><td>{patient_data.get('id', 'N/A')}</td></tr>
            </table>
        </div>

        <div class="observations">
            <h2>Observaciones Médicas</h2>
    """

    if observations:
        for obs in observations:
            code_display = obs.get("code", {}).get("coding", [{}])[0].get("display", "Sin descripción")
            value_str = "N/A"
            if obs.get("valueQuantity"):
                v = obs["valueQuantity"]
                value_str = f"{v.get('value')} {v.get('unit', '')}".strip()
            elif obs.get("valueString"):
                value_str = obs["valueString"]

            issued = obs.get("effectiveDateTime") or obs.get("issued", "N/A")
            if isinstance(issued, str):
                try:
                    issued = datetime.fromisoformat(issued.replace("Z", "+00:00")).strftime("%d/%m/%Y %H:%M")
                except:
                    issued = issued

            html_content += f"""
            <div class="observation">
                <div class="observation-header">{code_display}</div>
                <div class="observation-value">{value_str}</div>
                <div style="font-size: 11pt; color: #555;">
                    <strong>Fecha:</strong> {issued}<br>
                    <strong>ID FHIR:</strong> {obs.get('id', 'N/A')}
                </div>
            </div>
            """
    else:
        html_content += "<p><em>No hay observaciones registradas.</em></p>"

    html_content += f"""
        </div>

        <div class="footer">
            <p>Documento generado el {datetime.now().strftime('%d/%m/%Y a las %H:%M:%S')}</p>
            <p>Estándares: HL7 FHIR R4 • Sistema certificado para interoperabilidad sanitaria</p>
        </div>
    </body>
    </html>
    """

    # === Generar PDF con pdfkit (estable, rápido y funcional en Docker) ===
    try:
        pdf_bytes = pdfkit.from_string(
            html_content,
            False,
            configuration=config,
            options={
                "page-size": "A4",
                "margin-top": "0.75in",
                "margin-right": "0.75in",
                "margin-bottom": "0.75in",
                "margin-left": "0.75in",
                "encoding": "UTF-8",
                "quiet": ""
            }
        )
        logger.info(f"PDF generado exitosamente para paciente {identifier}")
        return pdf_bytes
    except Exception as e:
        logger.error(f"Error generando PDF: {e}")
        raise RuntimeError(f"No se pudo generar el PDF: {e}")