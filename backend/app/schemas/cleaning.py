from datetime import datetime
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field


class CleaningRequest(BaseModel):

    # Indica si se deben eliminar los registros duplicados
    remove_duplicates: bool = False

    # Estrategia para tratar valores nulos
    missing_values: Literal[
        "keep",
        "drop_rows",
        "fill_value"
    ] = "keep"

    # Valor utilizado cuando se elige fill_value
    fill_value: Any = None

    # Tipos de datos que se aplicarán a determinadas columnas
    column_types: dict[
        str,
        Literal["string", "integer", "float", "datetime"]
    ] = Field(default_factory=dict)


class CleaningResponse(BaseModel):

    id: int
    original_file_id: int
    processed_file_id: int
    operations: dict[str, Any]
    summary: dict[str, Any]
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)