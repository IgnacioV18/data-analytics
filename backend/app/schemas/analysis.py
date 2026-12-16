from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict


class AnalysisResponse(BaseModel):

    id: int
    file_id: int
    analysis_type: str
    results: dict[str, Any]
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
