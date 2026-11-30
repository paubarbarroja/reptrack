# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

Ver también `../CLAUDE.md` (red `cf-edge`, Cloudflare Tunnel, despliegue en el mini PC). Público en `reptrack.paubarbarroja.com`.

## Comandos

```bash
cp .env.example .env              # SECRET_KEY para firmar JWT
docker compose up -d --build      # db + api + frontend (requiere la red externa cf-edge)

# Sin Docker
cd backend && pip install -r requirements.txt
DATABASE_URL=postgresql://reptrack:reptrack@localhost:5432/reptrack uvicorn app.main:app --reload
cd frontend && npm install && npm run dev     # npm run build para producción
```

`SECRET_KEY` es obligatoria: compose falla sin ella y `app/auth.py` aborta el arranque si mide menos de 32 caracteres o es un valor de ejemplo.

Tests (pytest, solo en `backend/tests/`, sin dependencias de BD; la imagen no incluye pytest ni la carpeta de tests):

```bash
cd backend && docker build -t reptrack-api-test . && \
  docker run --rm -v "$PWD/tests:/app/tests:ro" reptrack-api-test sh -c "pip install -q pytest && python -m pytest -q tests"
```

No hay linter configurado. El compose no publica puertos al host (el README habla de `localhost:8080`, pero eso ya no aplica): para probar en local, añade temporalmente `ports:` o usa el modo sin Docker.

## Arquitectura

- **Routing `/api`**: el nginx del frontend (`frontend/nginx.conf`) hace `proxy_pass http://api:8000/` con barra final, así que **quita el prefijo `/api`**. Los routers de FastAPI se definen sin `/api`; el frontend se compila con `VITE_API_URL=/api` (build arg en compose). En dev sin nginx, el frontend apunta directo a `http://localhost:8000`.
- **Arranque del backend** (`backend/app/main.py`, a nivel de módulo): `migrate_legacy_exercise_table()` → `create_all()` → `seed_exercise_catalog()`. No hay Alembic: los cambios de esquema en tablas existentes se migran a mano con funciones idempotentes como las de `app/seed.py`, que se ejecutan en cada arranque y no deben tocar `workout_sessions`/`workout_sets`.
- **Catálogo global de ejercicios**: `exercises` ya no es por usuario (el README está desfasado en esto); se siembra desde `app/data/exercise_catalog.json` (solo texto, por la licencia no comercial del dataset original — no añadas imágenes/vídeos de ese dataset). Sesiones y series sí son por usuario (JWT en `app/auth.py`).
- **Frontend**: React + React Router; `src/api.js` es el cliente fetch que guarda y adjunta el token. Gráficos de progreso con Recharts sobre `routers/progress.py` (peso máximo y volumen por ejercicio).
