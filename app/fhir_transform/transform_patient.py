# app/fhir_transform.py

from datetime import date

def patient_to_fhir(patient: dict) -> dict:

    nombres = patient.get("nombre_completo", "").split()
    nombre = nombres[0] if nombres else ""
    apellido = " ".join(nombres[1:]) if len(nombres) > 1 else ""
    
    fhir_id = ""

    if patient.get(""):
        fhir_id = patient.get("")

    return {
        "resourceType": "Patient",
        "id": str(fhir_id),
        "identifier": [
            {"system": "http://example.org/patient-ids", "value": str(patient.get("documento_id"))}
        ],
        "name": [{"given": [nombre], "family": apellido}],
        "gender": "male" if patient.get("sexo") == "M" else "female",
        "birthDate": str(patient.get("fecha_nacimiento")),
        "address": [
            {
                "country": patient.get("pais_residencia"),
                "city": patient.get("municipio_residencia"),
                "district": patient.get("zona_residencia")
            }
        ],
        "extension": [
            {
                "url": "http://hl7.org/fhir/StructureDefinition/patient-disability",
                "valueString": patient.get("categoria_discapacidad", "None")
            }
        ]
    }

def fhir_to_patient(fhir: dict) -> dict:
    """
    Convierte un recurso FHIR Patient a nuestro esquema interno.
    """
    name = fhir.get("name", [{}])[0]
    given = name.get("given", [""])[0]
    family = name.get("family", "")

    return {
        "nombre_completo": f"{given} {family}".strip(),
        "sexo": "M" if fhir.get("gender") == "male" else "F",
        "fecha_nacimiento": fhir.get("birthDate"),
        "documento_id": fhir.get("identifier", [{}])[0].get("value"),
        "pais_residencia": fhir.get("address", [{}])[0].get("country"),
        "municipio_residencia": fhir.get("address", [{}])[0].get("city"),
        "zona_residencia": fhir.get("address", [{}])[0].get("district"),
        "categoria_discapacidad": fhir.get("extension", [{}])[0].get("valueString", "None")
    }
