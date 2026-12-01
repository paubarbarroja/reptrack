import os

# app.auth y app.database validan su configuración al importarse.
os.environ.setdefault("SECRET_KEY", "x" * 64)
os.environ.setdefault("DATABASE_URL", "postgresql://u:p@localhost:5432/db")
