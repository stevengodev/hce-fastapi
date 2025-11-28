# DOCUMENTACIÓN TÉCNICA
## Sistema HCE Interoperable — Proyecto local

---

## 📋 Tabla de contenido

1. [Resumen Ejecutivo](#resumen-ejecutivo)
2. [Arquitectura General](#arquitectura-general)
3. [Diagrama de Flujo de Interoperabilidad (FHIR ↔ SQL)](#diagrama-de-flujo-de-interoperabilidad)
4. [Esquema de Mapeo Semántico (resumen)](#esquema-de-mapeo-semántico)
5. [Justificación de Estándares](#justificacion-de-estandares)
6. [Componentes del Sistema (archivos clave)](#componentes-del-sistema)
7. [Modelo de Datos / Esquema SQL](#modelo-de-datos--esquema-sql)
8. [API y Endpoints (resumen)](#api-y-endpoints)
9. [Seguridad](#seguridad)
10. [Despliegue y ejecución local](#despliegue-y-ejecucion-local)
11. [Referencias y notas]

---

## 1. Resumen Ejecutivo

**Descripción:** Este repositorio implementa una pequeña Historia Clínica Electrónica (HCE) interoperable que almacena datos clínicos en una base de datos PostgreSQL local y sincroniza (crea/actualiza) recursos FHIR en un servidor HAPI FHIR.

**Características principales:**
- Interfaz web con plantillas Jinja2 (carpeta `app/templates`).
- API REST construida con `FastAPI` (`app/main.py` y `app/routers/*`).
- Persistencia en PostgreSQL (async SQLAlchemy, `app/models.py`, `init/schema.sql`).
- Cliente FHIR simple (`app/fhir_client.py`) y transformaciones (`app/fhir_transform/*`).
- Generación/consulta de recursos FHIR: `Patient`, `Encounter`, `Observation`, `Condition`, `MedicationAdministration` (parcial).
- Autenticación básica con JWT y usuarios por defecto (`app/auth.py`, `app/security.py`).

**Tecnologías (extraídas de `requirements.txt` y `docker-compose.yml`):**
- **Backend:** `FastAPI`, `uvicorn`.
- **ORM/BD:** `SQLAlchemy` (async), `asyncpg`, `PostgreSQL 15` (docker image usado).
- **Interoperabilidad:** HAPI FHIR (docker image `hapiproject/hapi`).
- **Cliente HTTP:** `httpx`.
- **Autenticación:** `python-jose`, `passlib[bcrypt]`.
- **Plantillas:** `Jinja2`.

---

## 2. Arquitectura General

**Diagrama (alta-nivel):**

```
┌──────────────┐    ┌──────────────┐    ┌──────────────┐
│  Browser/UI  │───▶│  FastAPI App │───▶│  PostgreSQL  │
│ (Jinja2)     │    │ (app/main.py)│    │  (postgres)  │
└──────────────┘    └──────────────┘    └──────────────┘
													 │
													 ▼
											┌────────┐
											│ HAPI   │
											│ FHIR   │
											│ Server │
											└────────┘
```

**Patrón:** Aplicación en 3 capas con un componente adicional de interoperabilidad FHIR:
- Capa presentación: plantillas en `app/templates` + estáticos `app/static`.
- Capa aplicación: rutas y lógica en `app/routers/*`, `app/main.py`.
- Capa datos: PostgreSQL con tablas descritas en `app/models.py` y `init/schema.sql`.
- Componente interoperabilidad: cliente FHIR (`app/fhir_client.py`) + funciones de transformación (`app/fhir_transform/*`).

---

## 3. Diagrama de Flujo de Interoperabilidad

**Flujo principal SQL → FHIR (ejemplo:crear paciente):**

1. El frontend envía POST a `POST /patients/` con datos del paciente.
2. `app/routers/patients.py` usa `patient_to_fhir()` (`app/fhir_transform/transform_patient.py`) para armar el recurso FHIR.
3. `app/fhir_client.fhir_post("Patient", payload)` realiza `POST` al servidor HAPI FHIR (`settings.FHIR_URL`).
4. Si se crea correctamente, el `id` FHIR retornado se guarda en la columna `paciente_fhir_id` de la tabla `usuario`.

**Flujo SQL → FHIR (encuentro / atencion):**

1. `POST /atenciones/` → `atencion_to_fhir()` crea `Encounter`.
2. `fhir_post("Encounter", payload)` envía a HAPI.
3. `atencion.atencion_fhir_id` guarda el `id` devuelto por HAPI para rastreo bidireccional.

**Flujo Observaciones / Diagnósticos:**

- `POST /observaciones/` → valida `atencion_fhir_id`, crea `Observation` en HAPI usando `observacion_to_fhir()` y luego inserta fila en `observacion` con `observation_fhir_id`.
- `POST /diagnosticos/` → crea `Condition` en HAPI y guarda `condition_fhir_id` en la tabla `diagnostico`.

---

## 4. Esquema de Mapeo Semántico (resumen)

Los archivos en `app/fhir_transform/` muestran transformaciones simples entre las entidades SQL y recursos FHIR.

- Usuario (`usuario` SQL) → `Patient` (FHIR):
	- `documento_id` → `identifier[0].value`
	- `nombre_completo` → `name.given` + `name.family` (split simple)
	- `sexo` → `gender` (`M`/`F` → `male`/`female`)
	- `fecha_nacimiento` → `birthDate`
	- `pais_residencia`, `municipio_residencia`, `zona_residencia` → `address` fields

- Atención (`atencion`) → `Encounter` (FHIR):
	- `atencion_fhir_id` guarda el `id` devuelto por HAPI.
	- `fecha_ingreso` → `period.start`
	- `entidad_salud` → `serviceProvider.display`
	- `causa_atencion` → `reasonCode.text`

- Observación (`observacion`) → `Observation` (FHIR):
	- `codigo`/`descripcion` → `code.text`
	- `fecha_observacion` → `effectiveDateTime`
	- `valor_numero` + `unidad` → `valueQuantity`
	- `observation_fhir_id` guarda el `id` devuelto por HAPI.

- Diagnóstico (`diagnostico`) → `Condition` (FHIR):
	- `diagnostico_ingreso` → `code.text`
	- `codigo` → `code.coding[0].code` (el código se espera tipo ICD-10 en transform)
	- `condition_fhir_id` guarda el `id` en la tabla local.

Notas: las transformaciones son directas y minimalistas; se pueden enriquecer con codificaciones SNOMED/LOINC cuando se disponga de tablas de mapeo.

---

## 5. Justificación de Estándares

- **FHIR R4:** elección natural para interoperabilidad en salud; HAPI FHIR se usa como servidor de referencia para pruebas.
- **LOINC / UCUM / SNOMED CT:** recomendados para codificar observaciones, unidades y diagnósticos. Actualmente el código guarda texto y campos `codigo` que pueden mapearse a LOINC/SNOMED/ICD.
- **OAuth2 / JWT:** Se usa JWT para autenticación en las rutas web (cookie con token) — escalable y stateless.

---

## 6. Componentes del Sistema (archivos clave)

- **Entrypoint app:** `app/main.py` (monta rutas, estáticos y CORS).
- **Rutas / API:** `app/routers/` (p. ej. `patients.py`, `atencion.py`, `observations.py`, `diagnostico.py`, `auth.py`, `pdf.py`, `export.py`, `ui.py`).
- **Modelos ORM:** `app/models.py` (SQLAlchemy declarative, async-ready).
- **Base de datos:** `init/schema.sql` (creación de tablas usadas por la app).
- **Cliente FHIR:** `app/fhir_client.py` (funciones `fhir_get`, `fhir_post`, `fhir_put`).
- **Transformaciones FHIR ↔ SQL:** `app/fhir_transform/*.py`.
- **Seguridad:** `app/security.py` (hashing con `passlib`, creación y decodificación JWT).
- **Configuración:** `app/config.py` (variables `FHIR_URL`, `DATABASE_URL`, `SECRET_KEY`, plantillas).
- **Conexión BD async:** `app/database.py` (engine `create_async_engine`, `get_db`).

---

## 7. Modelo de Datos / Esquema SQL (resumen)

Tablas principales (ver `init/schema.sql` y `app/models.py`):

- `usuario` (documento_id PK, nombre_completo, fecha_nacimiento, sexo, paciente_fhir_id, ...)
- `atencion` (atencion_id PK, documento_id FK → usuario, fecha_ingreso, entidad_salud, atencion_fhir_id)
- `diagnostico` (diagnostico_id PK, atencion_id FK, diagnostico_ingreso, condition_fhir_id)
- `observacion` (observacion_id PK, atencion_id FK, codigo, descripcion, fecha_observacion, valor_numero, unidad, observation_fhir_id)
- `tecnologia_salud` (medicación/administración) y `profesional_salud` (personal) para registrar tratamientos y profesionales.

Relaciones clave:
- `usuario` 1:N `atencion`
- `atencion` 1:N `diagnostico`, 1:N `observacion`, 1:N `tecnologia_salud`

---

## 8. API y Endpoints (resumen)

- **Autenticación / UI**
	- `POST /login` → formulario login (devuelve cookie con JWT). Implementado en `app/routers/auth.py`.
	- `GET /logout` → elimina cookie.

- **Pacientes** (`app/routers/patients.py`)
	- `GET /patients/{documento_id}` → consulta paciente en DB local.
	- `POST /patients/` → crea/actualiza paciente en HAPI FHIR y en DB local.
	- `GET /patients/{patient_id}` → proxy a `GET Patient/{id}` en HAPI FHIR (última función del archivo).

- **Atenciones / Encuentros** (`/atenciones`)
	- `GET /atenciones/` → lista `Encounter` desde HAPI FHIR.
	- `POST /atenciones/` → crea `Encounter` en HAPI y guarda `atencion` local.

- **Observaciones** (`/observaciones`)
	- `POST /observaciones/` → crea `Observation` en HAPI; guarda registro en `observacion` local (requiere `atencion_fhir_id`).
	- `GET /observaciones/{obs_id}` → proxy a `Observation/{id}` en HAPI.

- **Diagnósticos** (`/diagnosticos`)
	- `POST /diagnosticos/` → crea `Condition` en HAPI; guarda `diagnostico` local con `condition_fhir_id`.
	- `GET /diagnosticos/{id}` → proxy a `Condition/{id}` en HAPI.

Otros routers: `export`, `pdf`, `ui` — manejan exportación a PDF y renderizado de vistas.

Ejemplos de cuerpo (resumido):

POST `/observaciones/` JSON mínimo:

```
{
	"atencion_fhir_id": "enc-123",
	"paciente_fhir_id": "pat-3003",
	"fecha": "2025-11-27T12:00:00Z",
	"descripcion": "Frecuencia Cardíaca",
	"valor": 78,
	"unidad": "mmHg"
}
```

---

## 9. Seguridad

- **JWT**: creado con `create_access_token()` en `app/security.py` usando `jose` y `settings.SECRET_KEY`.
- **Contraseñas:** hashing con `passlib`/`bcrypt` (funciones `hash_password`, `verify_password`).
- **Cookies:** `auth.py` guarda token en cookie `access_token` (httpOnly en desarrollo `secure=False`).

Recomendaciones de producción:
- Usar HTTPS y `secure=True` en cookies.
- Rotación y almacenamiento seguro de `SECRET_KEY` (Secrets manager / env vars).
- Limitar `allow_origins` en CORS a orígenes de confianza.

---

## 10. Despliegue y ejecución local

Archivo `docker-compose.yml` presente en la raíz levanta:
- Servicio `app` (imagen `middleware-citus:1.0`, expone 8000)
- `postgres` (puerto 5432) con `init/` montado para creación de tablas.
- `postgres-fhir` y `hapi` (HAPI FHIR en el puerto 8080)

Comandos rápidos (PowerShell):

```powershell
# Construir y levantar
docker compose up -d --build

# Ver logs de la app
docker compose logs -f app

# Detener
docker compose down
```

Variables de entorno importantes (definidas en `docker-compose.yml` o `app/config.py`):
- `DATABASE_URL` (p. ej. `postgresql+asyncpg://postgres:postgres@postgres:5432/hce_db`)
- `FHIR_URL` (p. ej. `http://hapi:8080/fhir`)
- `SECRET_KEY` para JWT

---

## 11. Referencias y notas

- FHIR R4: https://hl7.org/fhir/R4/
- HAPI FHIR: https://hapifhir.io/
- FastAPI: https://fastapi.tiangolo.com/
- LOINC / SNOMED / UCUM: recomendaciones para codificación clínico-lab.

---

### Observaciones finales

He analizado los módulos clave y he generado este documento inicial. Puedo:
- A) Enriquecer el mapeo semántico con ejemplos reales (ej. tablas de codificación LOINC/SNOMED).
- B) Añadir diagramas gráficos (mermaid o imágenes) si los deseas.
- C) Comprobar endpoints adicionales y generar ejemplos Postman/OpenAPI.

¿Qué siguiente paso prefieres? (A/B/C u otra cosa)
