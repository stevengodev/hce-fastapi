# app/models.py
import uuid
from datetime import datetime
from typing import Optional

from sqlalchemy import (
    Column, String, Integer, BigInteger, Date, DateTime, TIMESTAMP, Text,
    Boolean, Numeric, ForeignKey
)
from sqlalchemy.orm import relationship, declarative_base
from sqlalchemy import TIMESTAMP
from sqlalchemy.dialects.postgresql import TIMESTAMP as PG_TIMESTAMP
Base = declarative_base()


def gen_uuid():
    return str(uuid.uuid4())


class ProfesionalSalud(Base):
    __tablename__ = "profesional_salud"

    id_personal_salud = Column(String(36), primary_key=True, default=gen_uuid)
    nombre = Column(String(255), nullable=False)
    especialidad = Column(String(100), nullable=False)

    tecnologia_salud = relationship("TecnologiaSalud", back_populates="profesional")


class Usuario(Base):
    __tablename__ = "usuario"

    documento_id = Column(BigInteger, primary_key=True)
    pais_nacionalidad = Column(String(100), nullable=False)
    nombre_completo = Column(String(255), nullable=False)
    fecha_nacimiento = Column(Date, nullable=False)
    edad = Column(Integer)
    sexo = Column(String(10), nullable=False)
    genero = Column(String(20))
    ocupacion = Column(String(100))
    voluntad_anticipada = Column(Boolean, default=False)
    categoria_discapacidad = Column(String(50))
    pais_residencia = Column(String(100))
    municipio_residencia = Column(String(100))
    etnia = Column(String(50))
    comunidad_etnica = Column(String(100))
    zona_residencia = Column(String(50))
    paciente_fhir_id = Column(String, nullable=True)

class Atencion(Base):
    __tablename__ = "atencion"

    atencion_id = Column(Integer, primary_key=True, autoincrement=True)
    documento_id = Column(BigInteger, ForeignKey("usuario.documento_id"), nullable=False)
    entidad_salud = Column(String(255), nullable=False)
    fecha_ingreso = Column(TIMESTAMP, nullable=False)
    modalidad_entrega = Column(String(50), nullable=False)
    entorno_atencion = Column(String(50), nullable=False)
    via_ingreso = Column(String(50))
    causa_atencion = Column(Text)
    fecha_triage = Column(TIMESTAMP)
    clasificacion_triage = Column(String(10))
    atencion_fhir_id = Column(String, nullable=True)

    usuario = relationship("Usuario", backref="atenciones")
    diagnosticos = relationship("Diagnostico", back_populates="atencion")
    tecnologia_salud = relationship("TecnologiaSalud", back_populates="atencion")
    egreso = relationship("Egreso", uselist=False, back_populates="atencion")
    observaciones = relationship("Observacion", back_populates="atencion")


class TecnologiaSalud(Base):
    __tablename__ = "tecnologia_salud"

    tecnologia_id = Column(String(36), primary_key=True, default=gen_uuid)
    atencion_id = Column(Integer, ForeignKey("atencion.atencion_id"), nullable=False)
    descripcion_medicamento = Column(String(255), nullable=False)
    dosis = Column(Integer)
    via_administracion = Column(String(50))
    frecuencia = Column(String(50))
    dias_tratamiento = Column(Integer)
    unidad = Column(String)
    id_personal_salud = Column(String(36), ForeignKey("profesional_salud.id_personal_salud"))
    finalidad_tecnologia = Column(String(255))
    
    medication_administration_fhir_id = Column(String, nullable=True)

    atencion = relationship("Atencion", back_populates="tecnologia_salud")
    profesional = relationship("ProfesionalSalud", back_populates="tecnologia_salud")


class Diagnostico(Base):
    __tablename__ = "diagnostico"

    diagnostico_id = Column(Integer, primary_key=True, autoincrement=True)
    atencion_id = Column(Integer, ForeignKey("atencion.atencion_id"), nullable=False)
    tipo_diagnostico_ingreso = Column(String(50))
    diagnostico_ingreso = Column(String(255), nullable=False)
    tipo_diagnostico_egreso = Column(String(50))
    diagnostico_egreso = Column(String(255))
    diagnostico_rel1 = Column(String(255))
    diagnostico_rel2 = Column(String(255))
    diagnostico_rel3 = Column(String(255))
    condition_fhir_id = Column(String, nullable=True)

    atencion = relationship("Atencion", back_populates="diagnosticos")


class Egreso(Base):
    __tablename__ = "egreso"

    egreso_id = Column(Integer, primary_key=True, autoincrement=True)
    atencion_id = Column(Integer, ForeignKey("atencion.atencion_id"), nullable=False)
    fecha_salida = Column(TIMESTAMP, nullable=False)
    condicion_salida = Column(String(100), nullable=False)
    diagnostico_muerte = Column(String(255))
    codigo_prestador = Column(String(20))
    tipo_incapacidad = Column(String(100))
    dias_incapacidad = Column(Integer)
    dias_lic_maternidad = Column(Integer)
    alergias = Column(Text)
    antecedente_familiar = Column(Text)
    riesgos_ocupacionales = Column(Text)
    responsable_egreso = Column(String(255))

    atencion = relationship("Atencion", back_populates="egreso")


class Observacion(Base):
    __tablename__ = "observacion"

    observacion_id = Column(String(36), primary_key=True, default=gen_uuid)
    atencion_id = Column(Integer, ForeignKey("atencion.atencion_id"), nullable=False)

    codigo = Column(String(50), nullable=False)         # LOINC or code
    descripcion = Column(String(255))
    categoria = Column(String(50))

    fecha_observacion = Column(PG_TIMESTAMP(timezone=True), nullable=False)

    valor_numero = Column(Numeric(10, 2))
    unidad = Column(String(20))
    sistema_unidad = Column(String(200))
    codigo_unidad = Column(String(50))
    observation_fhir_id = Column(String, nullable=True)

    # componente JSON simplificado: stored as text if needed, alternatively create child table
    componente_raw = Column(Text)

    atencion = relationship("Atencion", back_populates="observaciones")
