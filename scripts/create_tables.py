# scripts/create_tables.py
import asyncio
from sqlalchemy.ext.asyncio import create_async_engine
from app.config import settings
from app.models import Base

async def create_all():
    engine = create_async_engine(settings.DB_URL, echo=True)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    await engine.dispose()

if __name__ == "__main__":
    asyncio.run(create_all())
    print("Tablas creadas exitosamente.")