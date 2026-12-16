
from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import text

from backend.app.database.connection import Base, engine
from backend.app import models
from backend.app.routers import (
    file_router,
    analysis_router,
    cleaning_router
)

from backend.app.database.connection import get_db

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Data Analytics API",
    description="API para el análisis y visualización de datos mediante archivos CSV y Excel.",
    version="1.0.0"
)

app.include_router(file_router.router)
app.include_router(analysis_router.router)
app.include_router(cleaning_router.router)

@app.get("/")
def root():
    return {
        "application": "Data Analytics",
        "message": "API funcionando correctamente",
        "status": "success"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "message": "El servicio está operativo"
    }


@app.get("/health/db")
def database_health_check(db: Session = Depends(get_db)):

    try:
        db.execute(text("SELECT 1"))

        return {
            "status": "success",
            "message": "Conexión con PostgreSQL establecida"
        }

    except Exception:
        raise HTTPException(
            status_code=503,
            detail="No se pudo establecer conexión con la base de datos"
        )
