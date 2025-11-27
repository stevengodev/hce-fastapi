from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware

from app.database import test_connection
from app.config import templates

from app.routers import atencion, auth, consultar_historia_clinica, diagnostico, historial, medication_administration, patients, observations, export, pdf ,ui

app = FastAPI(title="HCE Interoperable")

app.mount("/static", StaticFiles(directory="app/static"), name="static")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def root(request: Request):
    return templates.TemplateResponse("base.html", {"request": request})

app.include_router(atencion.router)
app.include_router(auth.router)
app.include_router(consultar_historia_clinica.router)
app.include_router(diagnostico.router)
app.include_router(export.router)
app.include_router(historial.router)
app.include_router(medication_administration.router)
app.include_router(observations.router)
app.include_router(patients.router)
app.include_router(pdf.router)
app.include_router(ui.router)

