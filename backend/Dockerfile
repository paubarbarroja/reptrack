FROM python:3.12-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app ./app

# Sin privilegios: la API no escribe en disco. El chmod garantiza que el usuario
# pueda leer el código aunque los ficheros del host tengan permisos restrictivos.
RUN useradd --system --no-create-home app && chmod -R a+rX /app
USER app

EXPOSE 8000

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
