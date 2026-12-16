import uuid
from pathlib import Path
import json

from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    UploadFile,
    File,
    Query
)

from sqlalchemy.orm import Session

from backend.app.database.connection import get_db
from backend.app.models.uploaded_file import UploadedFile
from backend.app.schemas.uploaded_file import UploadedFileResponse
from backend.app.services.file_service import (
    UPLOAD_DIR,
    process_file,
    generate_stored_filename
)


router = APIRouter(
    prefix="/api/v1/files",
    tags=["Files"]
)


MAX_FILE_SIZE = 20 * 1024 * 1024  # 20 MB

ALLOWED_EXTENSIONS = {".csv", ".xlsx"}


@router.post(
    "/upload",
    response_model=UploadedFileResponse,
    status_code=201
)
async def upload_file(
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):

    if not file.filename:
        raise HTTPException(
            status_code=400,
            detail="No se proporcionó un nombre de archivo"
        )

    original_filename = Path(file.filename).name
    extension = Path(original_filename).suffix.lower()

    if extension not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail="Formato no permitido. Utiliza archivos CSV o XLSX."
        )

    UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

    stored_filename = generate_stored_filename(extension)
    file_path = UPLOAD_DIR / stored_filename

    file_size = 0

    try:

        with file_path.open("wb") as destination:

            while True:

                chunk = await file.read(1024 * 1024)

                if not chunk:
                    break

                file_size += len(chunk)

                if file_size > MAX_FILE_SIZE:
                    raise HTTPException(
                        status_code=413,
                        detail="El archivo supera el límite permitido de 20 MB."
                    )

                destination.write(chunk)

    except HTTPException:
        file_path.unlink(missing_ok=True)
        raise

    except Exception:
        file_path.unlink(missing_ok=True)

        raise HTTPException(
            status_code=500,
            detail="Error al guardar el archivo."
        )

    finally:
        await file.close()

    try:

        dataframe = process_file(
            str(file_path),
            extension
        )

        uploaded_file = UploadedFile(
            filename=original_filename,
            stored_filename=stored_filename,
            file_path=str(file_path),
            file_type=extension.replace(".", "").upper(),
            file_size_bytes=file_size,
            row_count=len(dataframe),
            column_count=len(dataframe.columns)
        )

        db.add(uploaded_file)
        db.commit()
        db.refresh(uploaded_file)

        return uploaded_file

    except ValueError as error:

        file_path.unlink(missing_ok=True)

        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except Exception:

        db.rollback()
        file_path.unlink(missing_ok=True)

        raise HTTPException(
            status_code=500,
            detail="Error al registrar el archivo en la base de datos."
        )


@router.get("/", response_model=list[UploadedFileResponse])
def get_files(db: Session = Depends(get_db)):

    files = (
        db.query(UploadedFile)
        .order_by(UploadedFile.uploaded_at.desc())
        .all()
    )

    return files


@router.get("/{file_id}", response_model=UploadedFileResponse)
def get_file(file_id: int, db: Session = Depends(get_db)):

    file = db.query(UploadedFile).filter(
        UploadedFile.id == file_id
    ).first()

    if file is None:
        raise HTTPException(
            status_code=404,
            detail="Archivo no encontrado"
        )

    return file


@router.get("/{file_id}/preview")
def preview_file(
    file_id: int,
    limit: int = Query(default=10, ge=1, le=100),
    db: Session = Depends(get_db)
):
    """
    Devuelve una vista previa de los registros de un archivo.
    """

    file = db.query(UploadedFile).filter(
        UploadedFile.id == file_id
    ).first()

    if file is None:
        raise HTTPException(
            status_code=404,
            detail="Archivo no encontrado."
        )

    file_path = Path(file.file_path)

    if not file_path.exists():
        raise HTTPException(
            status_code=404,
            detail="El archivo físico no está disponible."
        )

    extension = file_path.suffix.lower()

    try:

        dataframe = process_file(
            str(file_path),
            extension
        )

        preview_dataframe = dataframe.head(limit)

        # Convertir la muestra a JSON compatible
        preview_records = json.loads(
            preview_dataframe.to_json(
                orient="records",
                date_format="iso"
            )
        )

        return {
            "file_id": file.id,
            "filename": file.filename,
            "total_rows": len(dataframe),
            "total_columns": len(dataframe.columns),
            "preview_rows": len(preview_dataframe),
            "columns": dataframe.columns.tolist(),
            "data": preview_records
        }

    except ValueError as error:

        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except Exception:

        raise HTTPException(
            status_code=500,
            detail="No se pudo generar la vista previa del archivo."
        )


@router.get("/{file_id}/data")
def get_file_data(
    file_id: int,
    db: Session = Depends(get_db)
):
    """
    Devuelve todos los registros de un archivo.
    """

    file = db.query(UploadedFile).filter(
        UploadedFile.id == file_id
    ).first()

    if file is None:
        raise HTTPException(
            status_code=404,
            detail="Archivo no encontrado."
        )

    file_path = Path(file.file_path)

    if not file_path.exists():
        raise HTTPException(
            status_code=404,
            detail="El archivo físico no está disponible."
        )

    extension = file_path.suffix.lower()

    try:

        dataframe = process_file(
            str(file_path),
            extension
        )

        records = json.loads(
            dataframe.to_json(
                orient="records",
                date_format="iso"
            )
        )

        return {
            "file_id": file.id,
            "filename": file.filename,
            "total_rows": len(dataframe),
            "total_columns": len(dataframe.columns),
            "columns": dataframe.columns.tolist(),
            "data": records
        }

    except ValueError as error:

        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except Exception:

        raise HTTPException(
            status_code=500,
            detail="No se pudieron recuperar los datos del archivo."
        )
