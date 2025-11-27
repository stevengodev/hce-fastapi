import httpx
from app.config import settings


FHIR = settings.FHIR_URL

async def fhir_get(resource: str, id: str = None):
    url = f"{FHIR}/{resource}/{id}" if id else f"{FHIR}/{resource}"
    async with httpx.AsyncClient() as client:
        r = await client.get(url)
    return r.json()

async def fhir_post(resource: str, data: dict):
    url = f"{FHIR}/{resource}"
    async with httpx.AsyncClient() as client:
        r = await client.post(url, json=data)
        try:
            return r.json()  # intenta decodificar JSON
        except Exception:
            # Si falla, devuelve info del error para debugging
            return {"error": f"FHIR returned status {r.status_code}", "content": r.text}
        
async def fhir_put(resource: str, id: str, data: dict):
    url = f"{FHIR}/{resource}/{id}"
    async with httpx.AsyncClient() as client:
        r = await client.put(url, json=data)
        try:
            return r.json()
        except Exception:
            return {"error": f"FHIR returned status {r.status_code}", "content": r.text}