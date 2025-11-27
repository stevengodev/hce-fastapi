# HCE Interoperable - FHIR Clinical System

Sistema de Historia Clínica Electrónica (HCE) interoperable basado en estándares FHIR (Fast Healthcare Interoperability Resources) con soporte para múltiples roles de usuario (paciente, médico, admisionista).

## 📁 Estructura del Proyecto

```
fhir-clinical-system/
├── app/                              # Código principal de la aplicación
│   ├── main.py                       # Punto de entrada de FastAPI
│   ├── config.py                     # Configuración y settings de la aplicación
│   ├── database.py                   # Configuración de conexión a la base de datos
│   ├── models.py                     # Modelos ORM de SQLAlchemy
│   ├── schemas.py                    # Esquemas Pydantic para validación de datos
│   ├── deps.py                       # Dependencias inyectables (BD, usuario actual)
│   ├── security.py                   # Funciones de seguridad y validación
│   ├── oauth2.py                     # Configuración OAuth2 y JWT
│   ├── fhir_client.py                # Cliente HTTP para conectar con servidor FHIR
│   ├── pdf_service.py                # Servicio para generar documentos PDF
│   │
│   ├── fhir_transform/               # Transformadores FHIR
│   │   ├── transform_patient.py      # Transforma datos de pacientes a recursos FHIR
│   │   ├── transform_atencion.py     # Transforma encuentros/atenciones a Encounter FHIR
│   │   ├── transform_diagnostico.py  # Transforma diagnósticos a Condition FHIR
│   │   ├── transform_observacion.py  # Transforma observaciones a Observation FHIR
│   │   └── transform_tratamiento.py  # Transforma tratamientos/medicamentos a MedicationStatement FHIR
│   │
│   ├── routers/                      # Rutas de API REST
│   │   ├── auth.py                   # Endpoints de autenticación y login
│   │   ├── ui.py                     # Endpoints de interfaz web
│   │   ├── patients.py               # Endpoints CRUD para pacientes
│   │   ├── atencion.py               # Endpoints para encuentros/atenciones clínicas
│   │   ├── diagnostico.py            # Endpoints para diagnósticos
│   │   ├── observations.py           # Endpoints para observaciones clínicas
│   │   ├── medication_administration.py # Endpoints para medicamentos
│   │   └── export.py                 # Endpoints para exportar datos a FHIR
│   │
│   ├── utils/                        # Funciones utilitarias
│   │   ├── calculate_age.py          # Calcula edad a partir de fecha de nacimiento
│   │   └── role_required.py          # Decorador para validar roles de usuario
│   │
│   ├── templates/                    # Templates HTML Jinja2
│   │   ├── base.html                 # Template base con navegación común
│   │   ├── login.html                # Página de login
│   │   ├── paciente.html             # Dashboard para pacientes
│   │   ├── medico.html               # Dashboard para médicos
│   │   ├── admisionista.html         # Dashboard para admisionistas
│   │   └── historificacion.html      # Página de historial clínico
│   │
│   ├── static/                       # Archivos estáticos
│   │   ├── css/                      # Hojas de estilo CSS
│   │   └── img/                      # Imágenes y recursos gráficos
│   │
│   └── __pycache__/                  # Caché de Python compilado
│
├── scripts/                          # Scripts utilitarios
│   ├── create_tables.py              # Script para inicializar base de datos
│
├── docker/                           # Configuración Docker
│   └── init.sql                      # Script SQL inicial para PostgreSQL
│
├── k8s/                              # Configuración Kubernetes (opcional)
│
├── docker-compose.yml                # Composición de servicios Docker
├── Dockerfile                        # Imagen Docker para la aplicación
├── requirements.txt                  # Dependencias de Python
├── x.py                              # Script auxiliar o de prueba
└── README.md                         # Este archivo

```

## 🚀 Componentes Principales

### Core de la Aplicación

| Archivo | Propósito |
|---------|-----------|
| `main.py` | Punto de entrada de FastAPI. Configura middleware CORS, monta archivos estáticos y registra rutas |
| `config.py` | Gestiona configuración global (DB_URL, FHIR_URL, SECRET_KEY, tokens) |
| `database.py` | Establece conexión asincrónica con PostgreSQL |
| `models.py` | Define modelos ORM para tablas de base de datos |
| `schemas.py` | Define esquemas Pydantic para validación de entrada/salida |
| `deps.py` | Proporciona dependencias inyectables (sesión DB, usuario actual) |
| `security.py` | Funciones para hash de contraseñas y validación de datos |
| `oauth2.py` | Implementa autenticación JWT y OAuth2 |
| `fhir_client.py` | Cliente HTTP para comunicarse con servidor FHIR externo |
| `pdf_service.py` | Servicio para generar reportes en formato PDF |

### Transformadores FHIR

Convierte datos del sistema a recursos estándar FHIR:

| Archivo | Transforma A |
|---------|-------------|
| `transform_patient.py` | Patient resource (información del paciente) |
| `transform_atencion.py` | Encounter resource (encuentros clínicos) |
| `transform_diagnostico.py` | Condition resource (diagnósticos) |
| `transform_observacion.py` | Observation resource (observaciones clínicas) |
| `transform_tratamiento.py` | MedicationStatement resource (medicamentos) |

### Routers (API Endpoints)

| Archivo | Funcionalidad |
|---------|--------------|
| `auth.py` | Login, logout, refresh tokens, validación de credenciales |
| `ui.py` | Renderiza páginas HTML según rol del usuario |
| `patients.py` | CRUD de pacientes, búsqueda, historial |
| `atencion.py` | Gestión de encuentros/consultas clínicas |
| `diagnostico.py` | Registro y consulta de diagnósticos |
| `observations.py` | Registro de signos vitales y observaciones |
| `medication_administration.py` | Registro de medicamentos administrados |
| `export.py` | Exporta datos a formato FHIR JSON |

### Templates Web

| Archivo | Contenido |
|---------|----------|
| `base.html` | Plantilla base con navegación, estilos comunes |
| `login.html` | Formulario de inicio de sesión |
| `paciente.html` | Vista para pacientes (ver su historial) |
| `medico.html` | Vista para médicos (registrar encuentros, diagnósticos) |
| `admisionista.html` | Vista para admisionistas (gestionar pacientes) |
| `historificacion.html` | Historial clínico completo del paciente |

### Utilitarios

| Archivo | Función |
|---------|---------|
| `calculate_age.py` | Calcula edad a partir de fecha de nacimiento |
| `role_required.py` | Decorador para validar permisos por rol |

## 🛠️ Stack Tecnológico

- **Backend**: FastAPI (Python web framework)
- **ORM**: SQLAlchemy (async)
- **Base de Datos**: PostgreSQL
- **Autenticación**: JWT + OAuth2
- **Estándar Interoperabilidad**: FHIR (Fast Healthcare Interoperability Resources)
- **Contenedorización**: Docker & Docker Compose
- **Orquestación**: Kubernetes (opcional)
- **Templating**: Jinja2
- **Reportes**: PDF generation service

## 📋 Variables de Entorno

```
DB_URL=postgresql+asyncpg://user:password@localhost:5432/hce
FHIR_URL=http://localhost:8080/fhir
SECRET_KEY=supersecretkey
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=60
```

## 🚀 Inicio Rápido

### Con Docker Compose
```bash
docker-compose up -d
```

### Sin Docker
```bash
pip install -r requirements.txt
python -m uvicorn app.main:app --reload
```

La aplicación estará disponible en `http://localhost:8000`

## 👥 Roles de Usuario

- **Paciente**: Acceso de lectura a su propia historia clínica
- **Médico**: Acceso completo para registrar encuentros, diagnósticos, tratamientos
- **Admisionista**: Gestión de registro de pacientes y administración

## 🔐 Características de Seguridad

- Autenticación JWT con tokens con expiración
- Validación de roles mediante decoradores
- CORS configurado para seguridad
- Encriptación de contraseñas
- Validación de entrada mediante Pydantic schemas

## 📊 Base de Datos

PostgreSQL con tablas para:
- Usuarios y autenticación
- Pacientes
- Encuentros clínicos
- Diagnósticos
- Observaciones
- Medicamentos

## 🔄 Flujo de Interoperabilidad FHIR

1. Los datos se almacenan en PostgreSQL
2. Los transformadores convierten datos locales a recursos FHIR
3. Se pueden exportar/sincronizar con servidores FHIR externos
4. Los clientes FHIR pueden consumir los datos en formato estándar
