from sqlalchemy import Column, Integer, DateTime, ForeignKey, JSON
from sqlalchemy.sql import func

from backend.app.database.connection import Base


class Cleaning(Base):

    __tablename__ = "cleanings"

    id = Column(Integer, primary_key=True, index=True)

    # Archivo original utilizado para la limpieza
    original_file_id = Column(
        Integer,
        ForeignKey("uploaded_files.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    # Nuevo archivo generado después de la limpieza
    processed_file_id = Column(
        Integer,
        ForeignKey("uploaded_files.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    # Configuración aplicada durante la limpieza
    operations = Column(JSON, nullable=False)

    # Resumen de los cambios realizados
    summary = Column(JSON, nullable=False)

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )