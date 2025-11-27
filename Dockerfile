FROM python:3.11-slim

LABEL maintainer="Sistema Interoperabilidad Sanitaria"
LABEL version="2.1"
LABEL description="FastAPI + FHIR + PDF con wkhtmltopdf (compatible Trixie)"

ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PIP_NO_CACHE_DIR=1

# Dependencias del sistema necesarias SOLO para wkhtmltopdf
RUN apt-get update && apt-get install -y --no-install-recommends \
    wget \
    gnupg2 \
    ca-certificates \
    libx11-6 libxext6 libxrender1 libxtst6 libxi6 \
    libfontconfig1 libjpeg62-turbo \
    fontconfig \
    xfonts-75dpi \
    xfonts-base \
    fonts-liberation \
    fonts-dejavu-core \
    && rm -rf /var/lib/apt/lists/*

# Instalar wkhtmltopdf (versión Bookworm compatible con Trixie)
RUN wget -q https://github.com/wkhtmltopdf/packaging/releases/download/0.12.6.1-3/wkhtmltox_0.12.6.1-3.bookworm_amd64.deb \
    && dpkg -i wkhtmltox_0.12.6.1-3.bookworm_amd64.deb || true \
    && apt-get update && apt-get install -f -y \
    && rm wkhtmltox_0.12.6.1-3.bookworm_amd64.deb

# Verificar la instalación
RUN wkhtmltopdf --version && which wkhtmltopdf

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app/ ./app/

RUN useradd -m -u 1000 appuser && chown -R appuser:appuser /app
USER appuser

EXPOSE 8000

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
