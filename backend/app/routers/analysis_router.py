
from pathlib import Path

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from backend.app.database.connection import get_db
from backend.app.models.uploaded_file import UploadedFile
from backend.app.models.analysis import Analysis
from backend.app.schemas.analysis import AnalysisResponse
from backend.app.services.analysis_service import generate_analysis


router = APIRouter(
    prefix="/api/v1/analyses",
    tags=["Analyses"]
)


@router.post(
    "/file/{file_id}",
    response_model=AnalysisResponse,
    status_code=201
)
def create_file_analysis(
    file_id: int,
    db: Session = Depends(get_db)
):

    uploaded_file = db.query(UploadedFile).filter(
        UploadedFile.id == file_id
    ).first()

    if uploaded_file is None:
        raise HTTPException(
            status_code=404,
            detail="Archivo no encontrado"
        )

    file_path = Path(uploaded_file.file_path)

    if not file_path.is_file():
        raise HTTPException(
            status_code=404,
            detail="El archivo físico no se encuentra disponible"
        )

    try:

        results = generate_analysis(
            str(file_path),
            f".{uploaded_file.file_type.lower()}"
        )

        analysis = Analysis(
            file_id=uploaded_file.id,
            analysis_type="descriptive",
            results=results
        )

        db.add(analysis)
        db.commit()
        db.refresh(analysis)

        return analysis

    except ValueError as error:

        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except Exception:

        db.rollback()

        raise HTTPException(
            status_code=500,
            detail="Error al realizar el análisis del archivo."
        )


@router.get(
    "/file/{file_id}",
    response_model=list[AnalysisResponse]
)
def get_file_analyses(
    file_id: int,
    db: Session = Depends(get_db)
):

    uploaded_file = db.query(UploadedFile).filter(
        UploadedFile.id == file_id
    ).first()

    if uploaded_file is None:
        raise HTTPException(
            status_code=404,
            detail="Archivo no encontrado"
        )

    analyses = (
        db.query(Analysis)
        .filter(Analysis.file_id == file_id)
        .order_by(Analysis.created_at.desc())
        .all()
    )

    return analyses
