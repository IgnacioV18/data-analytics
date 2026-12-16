import uuid
from pathlib import Path

import pandas as pd


UPLOAD_DIR = Path(__file__).resolve().parents[2] / "uploads"


def process_file(file_path: str, extension: str) -> pd.DataFrame:
    """
    Lee y procesa un archivo CSV o Excel utilizando Pandas.
    """

    try:

        if extension == ".csv":
            dataframe = pd.read_csv(file_path)

        elif extension == ".xlsx":
            dataframe = pd.read_excel(
                file_path,
                engine="openpyxl"
            )

        else:
            raise ValueError("Formato de archivo no permitido")

        if dataframe.empty:
            raise ValueError("El archivo no contiene registros")

        if len(dataframe.columns) == 0:
            raise ValueError("El archivo no contiene columnas")

        return dataframe

    except ValueError:
        raise

    except Exception as error:
        raise ValueError(
            "No se pudo leer el archivo. Verifica que no esté dañado y tenga un formato válido."
        ) from error


def generate_stored_filename(extension: str) -> str:
    """
    Genera un nombre único para almacenar el archivo.
    """

    return f"{uuid.uuid4().hex}{extension}"
