from pathlib import Path

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from backend.app.database.connection import get_db
from backend.app.models.uploaded_file import UploadedFile
from backend.app.models.cleaning import Cleaning
from backend.app.schemas.cleaning import (
    CleaningRequest,
    CleaningResponse
)
from backend.app.services.file_service import (
    UPLOAD_DIR,
    process_file,
    generate_stored_filename
)
from fastapi.responses import FileResponse
from backend.app.services.cleaning_service import clean_dataframe


router = APIRouter(
    prefix="/api/v1/cleanings",
    tags=["Cleanings"]
)


@router.post(
    "/file/{file_id}",
    response_model=CleaningResponse,
    status_code=201
)
def create_file_cleaning(
    file_id: int,
    request: CleaningRequest,
    db: Session = Depends(get_db)
):

    # 1. Buscar el archivo original
    original_file = db.query(UploadedFile).filter(
        UploadedFile.id == file_id
    ).first()

    if original_file is None:
        raise HTTPException(
            status_code=404,
            detail="Archivo no encontrado"
        )

    original_path = Path(original_file.file_path)

    if not original_path.is_file():
        raise HTTPException(
            status_code=404,
            detail="El archivo físico no se encuentra disponible"
        )

    extension = f".{original_file.file_type.lower()}"

    if extension not in {".csv", ".xlsx"}:
        raise HTTPException(
            status_code=400,
            detail="El formato del archivo no es compatible"
        )

    # Preparar la ruta del nuevo archivo
    UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

    stored_filename = generate_stored_filename(extension)
    processed_path = UPLOAD_DIR / stored_filename

    try:

        # 2. Leer el archivo original
        dataframe = process_file(
            str(original_path),
            extension
        )

        # 3. Aplicar las operaciones de limpieza
        cleaned_dataframe, cleaning_result = clean_dataframe(
            dataframe=dataframe,
            remove_duplicates=request.remove_duplicates,
            missing_values=request.missing_values,
            fill_value=request.fill_value,
            column_types=request.column_types
        )

        if cleaned_dataframe.empty:
            raise ValueError(
                "La limpieza eliminó todos los registros. "
                "No se puede generar un archivo sin datos."
            )

        # 4. Guardar el nuevo archivo
        if extension == ".csv":

            cleaned_dataframe.to_csv(
                processed_path,
                index=False,
                encoding="utf-8-sig"
            )

        else:

            cleaned_dataframe.to_excel(
                processed_path,
                index=False,
                engine="openpyxl"
            )

        # 5. Registrar el archivo procesado
        processed_file = UploadedFile(
            filename=f"processed_{Path(original_file.filename).stem}{extension}",
            stored_filename=stored_filename,
            file_path=str(processed_path),
            file_type=original_file.file_type,
            file_size_bytes=processed_path.stat().st_size,
            row_count=len(cleaned_dataframe),
            column_count=len(cleaned_dataframe.columns)
        )

        db.add(processed_file)

        # Obtener el ID del archivo antes de registrar la limpieza
        db.flush()

        # 6. Registrar el historial de limpieza
        cleaning = Cleaning(
            original_file_id=original_file.id,
            processed_file_id=processed_file.id,
            operations=cleaning_result["operations"],
            summary=cleaning_result["summary"]
        )

        db.add(cleaning)

        # Guardar ambos registros en una sola transacción
        db.commit()
        db.refresh(cleaning)

        return cleaning

    except ValueError as error:

        db.rollback()
        processed_path.unlink(missing_ok=True)

        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except Exception:

        db.rollback()
        processed_path.unlink(missing_ok=True)

        raise HTTPException(
            status_code=500,
            detail="Error al realizar la limpieza del archivo."
        )

@router.get(
    "/file/{file_id}",
    response_model=list[CleaningResponse]
)
def get_file_cleanings(
    file_id: int,
    db: Session = Depends(get_db)
):

    # Verificar que el archivo original exista
    original_file = db.query(UploadedFile).filter(
        UploadedFile.id == file_id
    ).first()

    if original_file is None:
        raise HTTPException(
            status_code=404,
            detail="Archivo no encontrado"
        )

    # Consultar el historial de limpiezas
    cleanings = (
        db.query(Cleaning)
        .filter(Cleaning.original_file_id == file_id)
        .order_by(Cleaning.created_at.desc())
        .all()
    )

    return cleanings

@router.get("/download/{cleaning_id}")
def download_cleaned_file(
    cleaning_id: int,
    db: Session = Depends(get_db)
):

    # Buscar el registro de limpieza
    cleaning = db.query(Cleaning).filter(
        Cleaning.id == cleaning_id
    ).first()

    if cleaning is None:
        raise HTTPException(
            status_code=404,
            detail="Registro de limpieza no encontrado"
        )

    # Buscar el archivo procesado
    processed_file = db.query(UploadedFile).filter(
        UploadedFile.id == cleaning.processed_file_id
    ).first()

    if processed_file is None:
        raise HTTPException(
            status_code=404,
            detail="Archivo procesado no encontrado"
        )

    file_path = Path(processed_file.file_path)

    if not file_path.is_file():
        raise HTTPException(
            status_code=404,
            detail="El archivo físico no se encuentra disponible"
        )

    # Determinar el tipo de contenido
    media_type = (
        "text/csv"
        if processed_file.file_type == "CSV"
        else "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )

    return FileResponse(
        path=str(file_path),
        filename=processed_file.filename,
        media_type=media_type
    )