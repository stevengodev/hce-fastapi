from datetime import datetime

def tratamiento_to_fhir(data: dict) -> dict:

    fecha = data.get("fecha")
    if isinstance(fecha, datetime):
        fecha = fecha.isoformat()

    return {
        "resourceType": "MedicationAdministration",
        "status": "completed",
        "subject": {
            "reference": f"Patient/{data.get('paciente_fhir_id')}"
        },
        "encounter": {
            "reference": f"Encounter/{data.get('atencion_fhir_id')}"
        },
        "medicationCodeableConcept": {
            "text": data.get("medicamento")
        },
        "dosage": {
            "text": f"{data.get('dosis')} {data.get('unidad_dosis')}",
            "method": {
                "text": data.get("via_administracion")
            }
        },
        "effectiveDateTime": fecha
    }
