import os

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from . import models
from .database import engine
from .seed import migrate_legacy_exercise_table, seed_exercise_catalog
from .routers import auth as auth_router
from .routers import exercises as exercises_router
from .routers import workouts as workouts_router
from .routers import progress as progress_router

migrate_legacy_exercise_table()
models.Base.metadata.create_all(bind=engine)
seed_exercise_catalog()

# /docs y /openapi.json solo si se piden explícitamente (desarrollo).
_docs_enabled = os.getenv("ENABLE_DOCS", "").lower() in {"1", "true", "yes"}
app = FastAPI(
    title="RepTrack API",
    version="1.0.0",
    docs_url="/docs" if _docs_enabled else None,
    redoc_url=None,
    openapi_url="/openapi.json" if _docs_enabled else None,
)

# En producción frontend y API comparten origen (nginx proxea /api), así que no
# hace falta CORS. Para `npm run dev` contra la API: CORS_ORIGINS=http://localhost:5173
_cors_origins = [o.strip() for o in os.getenv("CORS_ORIGINS", "").split(",") if o.strip()]
if _cors_origins:
    app.add_middleware(
        CORSMiddleware,
        allow_origins=_cors_origins,
        allow_credentials=False,
        allow_methods=["GET", "POST", "DELETE"],
        allow_headers=["Authorization", "Content-Type"],
    )

app.include_router(auth_router.router)
app.include_router(exercises_router.router)
app.include_router(workouts_router.router)
app.include_router(progress_router.router)


@app.get("/health")
def health():
    return {"status": "ok"}
