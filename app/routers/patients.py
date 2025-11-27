# app/routers/patients.py

from datetime import datetime
from fastapi import APIRouter, Body, Depends
from app.fhir_client import fhir_get, fhir_post, fhir_put
from app.fhir_transform.transform_patient import patient_to_fhir
from app.database import get_db
from app.models import Usuario  
from sqlalchemy.future import select
from app.deps import medico_only, paciente_only, admisionista_only

from app.utils.calculate_age import calcular_edad

router = APIRouter(prefix="/patients", tags=["patients"])

@router.get("/{documento_id}")
async def get_patient(documento_id: str, db = Depends(get_db)):

    documento_id = int(documento_id)
    query = await db.execute(select(Usuario).where(Usuario.documento_id == documento_id))
    paciente = query.scalars().first()

    if not paciente:
        return {"error": "Paciente no encontrado en la base de datos local."}

    print("Paciente encontrado en DB local:", paciente)
    return paciente

@router.post("/")
async def create_patient(data: dict = Body(...), db = Depends(get_db), user = Depends(admisionista_only)):

    fhir_payload = patient_to_fhir(data)


    documento_id = int(data.get("documento_id"))
    query = await db.execute(select(Usuario).where(Usuario.documento_id == documento_id))
    paciente = query.scalars().first()

    # Conseguir el ID FHIR del paciente existente
    fhir_id = data.get("fhir_id")
    fhir_payload["id"] = fhir_id

    print(fhir_id)
    print("FHIR Payload:", fhir_payload)
    print("DATA", data)

    if fhir_id and paciente:
        # Si existe, actualizar el paciente en HAPI FHIR
        await fhir_put("Patient", paciente.paciente_fhir_id, fhir_payload)
        # result = await fhir_put("Patient", fhir_id, fhir_payload)

        fecha_nac = data.get("fecha_nacimiento")
        edad = 0
        if isinstance(fecha_nac, str):
            fecha_nac = datetime.strptime(fecha_nac, "%Y-%m-%d").date()
            edad = calcular_edad(fecha_nac) if fecha_nac else None

        voluntad = data.get("voluntad_anticipada")
        if isinstance(voluntad, str):
            voluntad = voluntad.lower() == "true"

        sexo = data.get("sexo")
        if sexo:
            sexo_lower = sexo.lower()
            if sexo_lower == "m":
                sexo = "Masculino"
            elif sexo_lower == "f":
                sexo = "Femenino"
            else:
                sexo = sexo_lower

        # También actualizar en la DB local usando tu ORM:
        paciente.nombre_completo = data.get("nombre_completo")
        paciente.pais_nacionalidad = data.get("pais_nacionalidad")
        paciente.fecha_nacimiento = fecha_nac
        paciente.edad = edad
        paciente.sexo = sexo
        paciente.genero = data.get("genero")
        paciente.ocupacion = data.get("ocupacion")
        paciente.voluntad_anticipada = voluntad
        paciente.categoria_discapacidad = data.get("categoria_discapacidad")
        paciente.pais_residencia = data.get("pais_residencia")
        paciente.municipio_residencia = data.get("municipio_residencia")
        paciente.etnia = data.get("etnia")
        paciente.comunidad_etnica = data.get("comunidad_etnica")
        paciente.zona_residencia = data.get("zona_residencia")

        db.add(paciente)
        await db.commit()

    else:
        # Si no existe, crear un nuevo paciente en HAPI FHIR
        result = await fhir_post("Patient", fhir_payload)

        edad = 0
        # ---- 2. Convertir tipos para SQLAlchemy ----
        try:
            fecha_nac = data.get("fecha_nacimiento")
            if isinstance(fecha_nac, str):
                fecha_nac = datetime.strptime(fecha_nac, "%Y-%m-%d").date()  # string -> date
                edad = calcular_edad(fecha_nac) if fecha_nac else None



            voluntad = data.get("voluntad_anticipada")
            if isinstance(voluntad, str):
                voluntad = voluntad.lower() == "true"

            sexo = data.get("sexo")
            if sexo:
                # convertir al formato de FHIR si quieres guardar como 'male'/'female'
                sexo = sexo.lower()
                if sexo == "m":
                    sexo = "Masculino"
                elif sexo == "f":
                    sexo = "Femenino"

            # Aquí podrías guardar también en tu DB local usando tu ORM:
            paciente = Usuario(
                documento_id=int(data.get("documento_id")),
                pais_nacionalidad=data.get("pais_nacionalidad"),
                nombre_completo=data.get("nombre_completo"),
                fecha_nacimiento=fecha_nac,
                edad=edad,
                sexo=sexo,
                genero=data.get("genero"),
                ocupacion=data.get("ocupacion"),
                voluntad_anticipada=voluntad,
                categoria_discapacidad=data.get("categoria_discapacidad"),
                pais_residencia=data.get("pais_residencia"),
                municipio_residencia=data.get("municipio_residencia"),
                etnia=data.get("etnia"),
                comunidad_etnica=data.get("comunidad_etnica"),
                zona_residencia=data.get("zona_residencia"),
                paciente_fhir_id=result.get("id")
            )

            db.add(paciente)
            await db.commit()

        except Exception as e:
            await db.rollback()
            return {"error": str(e)}

    return {"message": "Paciente guardado en HAPI y en DB local"}


@router.get("/{patient_id}")
async def get_patient(patient_id: str):
    return await fhir_get("Patient", patient_id)