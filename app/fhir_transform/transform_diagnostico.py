from datetime import datetime

def diagnostico_to_fhir(data: dict) -> dict:
    fecha = data.get("fecha")
    if isinstance(fecha, datetime):
        fecha = fecha.isoformat()

    return {
        "resourceType": "Condition",
        "clinicalStatus": {
            "coding": [{
                "system": "http://terminology.hl7.org/CodeSystem/condition-clinical",
                "code": data.get("estado_clinico")
            }]
        },
        "code": {
            "coding": [{
                "system": "http://hl7.org/fhir/sid/icd-10",
                "code": data.get("codigo")
            }],
            "text": data.get("diagnostico_ingreso")
        },
        "subject": {
            "reference": f"Patient/{data.get('paciente_fhir_id')}"
        },
        "encounter": {
            "reference": f"Encounter/{data.get('atencion_fhir_id')}"
        },
        "onsetDateTime": fecha
    }
