
from datetime import datetime

def atencion_to_fhir(data: dict) -> dict:

    fhir_encounter = {
        "resourceType": "Encounter",
        "status": "planned",  # por defecto, FHIR requiere un status: planned, arrived, in-progress, finished
        "class": {
            "system": "http://terminology.hl7.org/CodeSystem/v3-ActCode",
            "code": "AMB",  # código de tipo de encuentro, ejemplo: Ambulatorio
            "display": data.get("modalidad_entrega")
        },
        "subject": {
            "reference": f"Patient/{data.get('paciente_fhir_id')}"
        },
        "period": {
            "start": data.get("fecha_ingreso").isoformat() 
                if isinstance(data.get("fecha_ingreso"), datetime) else str(data.get("fecha_ingreso"))
        },
        "serviceProvider": {
            "display": data.get("entidad_salud") 
        },
        "reasonCode": [{
            "text": data.get("causa_atencion") 
        }],
        "location": [{
            "location": {
                "display": data.get("entorno_atencion")
            }
        }],
        
    }

    return fhir_encounter

