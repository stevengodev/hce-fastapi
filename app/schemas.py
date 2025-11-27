# # app/schemas.py
# from datetime import date, datetime
# from typing import Optional, List, Any
# from pydantic import BaseModel, Field


# # ---------- Usuario (Paciente) ----------
# class UsuarioBase(BaseModel):
#     documento_id: int
#     pais_nacionalidad: str
#     nombre_completo: str
#     fecha_nacimiento: date
#     sexo: str
#     genero: Optional[str] = None
#     ocupacion: Optional[str] = None
#     voluntad_anticipada: Optional[bool] = False
#     pais_residencia: Optional[str] = None
#     municipio_residencia: Optional[str] = None
#     zona_residencia: Optional[str] = None


# class UsuarioCreate(UsuarioBase):
#     pass


# class UsuarioRead(UsuarioBase):
#     class Config:
#         orm_mode = True


# # ---------- Atencion (Encounter) ----------
# class AtencionBase(BaseModel):
#     documento_id: int
#     entidad_salud: str
#     fecha_ingreso: datetime
#     modalidad_entrega: str
#     entorno_atencion: str
#     via_ingreso: Optional[str] = None
#     causa_atencion: Optional[str] = None


# class AtencionCreate(AtencionBase):
#     pass


# class AtencionRead(AtencionBase):
#     atencion_id: int

#     class Config:
#         orm_mode = True


# # ---------- Diagnostico ----------
# class DiagnosticoBase(BaseModel):
#     atencion_id: int
#     tipo_diagnostico_ingreso: Optional[str] = None
#     diagnostico_ingreso: str
#     tipo_diagnostico_egreso: Optional[str] = None
#     diagnostico_egreso: Optional[str] = None


# class DiagnosticoCreate(DiagnosticoBase):
#     pass


# class DiagnosticoRead(DiagnosticoBase):
#     diagnostico_id: int

#     class Config:
#         orm_mode = True


# # ---------- TecnologiaSalud ----------
# class TecnologiaBase(BaseModel):
#     atencion_id: int
#     descripcion_medicamento: str
#     dosis: Optional[str] = None
#     via_administracion: Optional[str] = None
#     frecuencia: Optional[str] = None


# class TecnologiaCreate(TecnologiaBase):
#     pass


# class TecnologiaRead(TecnologiaBase):
#     tecnologia_id: str

#     class Config:
#         orm_mode = True


# # ---------- Egreso ----------
# class EgresoBase(BaseModel):
#     atencion_id: int
#     fecha_salida: datetime
#     condicion_salida: str


# class EgresoCreate(EgresoBase):
#     pass


# class EgresoRead(EgresoBase):
#     egreso_id: int

#     class Config:
#         orm_mode = True


# # ---------- Observacion (basado en FHIR simplified) ----------
# class ValueQuantity(BaseModel):
#     value: Optional[float] = None
#     unit: Optional[str] = None
#     system: Optional[str] = None
#     code: Optional[str] = None


# class Coding(BaseModel):
#     system: Optional[str] = None
#     code: Optional[str] = None
#     display: Optional[str] = None


# class CodeableConcept(BaseModel):
#     coding: Optional[List[Coding]] = None
#     text: Optional[str] = None


# class ObservationInFHIR(BaseModel):
#     resourceType: str = Field("Observation", const=True)
#     status: Optional[str] = None
#     category: Optional[List[CodeableConcept]] = None
#     code: CodeableConcept
#     subject: Optional[Any] = None
#     encounter: Optional[Any] = None
#     effectiveDateTime: Optional[datetime] = None
#     valueQuantity: Optional[ValueQuantity] = None
#     component: Optional[List[CodeableConcept]] = None


# class ObservacionCreate(BaseModel):
#     atencion_id: int
#     codigo: str
#     descripcion: Optional[str] = None
#     categoria: Optional[str] = None
#     fecha_observacion: datetime
#     valor_numero: Optional[float] = None
#     unidad: Optional[str] = None
#     sistema_unidad: Optional[str] = None
#     codigo_unidad: Optional[str] = None
#     componente_raw: Optional[str] = None


# class ObservacionRead(ObservacionCreate):
#     observacion_id: str

#     class Config:
#         orm_mode = True
