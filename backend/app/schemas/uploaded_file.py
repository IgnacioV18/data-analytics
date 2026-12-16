from datetime import datetime

from pydantic import BaseModel, ConfigDict


class UploadedFileResponse(BaseModel):

    id: int
    filename: str
    file_type: str
    file_size_bytes: int
    uploaded_at: datetime
    row_count: int | None
    column_count: int | None

    model_config = ConfigDict(from_attributes=True)
