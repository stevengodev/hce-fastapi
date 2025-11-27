from datetime import datetime

def observacion_to_fhir(data: dict) -> dict:

    fecha = data.get("fecha")
    if isinstance(fecha, datetime):
        fecha = fecha.isoformat()

    return {
        "resourceType": "Observation",
        "status": "final",
        "code": {
            "text": data.get("descripcion")
        },
        "subject": {
            "reference": f"Patient/{data.get('paciente_fhir_id')}"
        },
        "encounter": {
            "reference": f"Encounter/{data.get('atencion_fhir_id')}"
        },
        "effectiveDateTime": fecha,
        "valueQuantity": {
            "value": float(data.get("valor")),
            "unit": data.get("unidad")
        }
    }
