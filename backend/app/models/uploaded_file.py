
from sqlalchemy import Column, Integer, String, BigInteger, DateTime
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship

from backend.app.database.connection import Base


class UploadedFile(Base):

    __tablename__ = "uploaded_files"

    id = Column(Integer, primary_key=True, index=True)

    filename = Column(String(255), nullable=False)

    stored_filename = Column(String(255), nullable=False, unique=True)

    file_path = Column(String(500), nullable=False)

    file_type = Column(String(10), nullable=False)

    file_size_bytes = Column(BigInteger, nullable=False)

    uploaded_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )

    row_count = Column(Integer, nullable=True)

    column_count = Column(Integer, nullable=True)

    analyses = relationship(
        "Analysis",
        back_populates="uploaded_file",
        cascade="all, delete-orphan"
    )
