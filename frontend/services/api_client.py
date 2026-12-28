import os
import requests

API_BASE_URL = os.getenv(
    "API_BASE_URL",
    "http://127.0.0.1:8000"
)

def check_api_connection():
    """
    Comprueba la conexión con el backend.
    """

    try:
        response = requests.get(
            f"{API_BASE_URL}/health",
            timeout=5
        )

        response.raise_for_status()

        return True, response.json()

    except requests.exceptions.RequestException as error:
        return False, str(error)


def get_files():
    """
    Obtiene todos los archivos registrados.
    """

    response = requests.get(
        f"{API_BASE_URL}/api/v1/files/",
        timeout=10
    )

    response.raise_for_status()

    return response.json()


def get_file(file_id: int):
    """
    Obtiene los detalles de un archivo por su ID.
    """

    response = requests.get(
        f"{API_BASE_URL}/api/v1/files/{file_id}",
        timeout=10
    )

    response.raise_for_status()

    return response.json()


def upload_file(uploaded_file):
    """
    Envía un archivo CSV o XLSX al backend.
    """

    files = {
        "file": (
            uploaded_file.name,
            uploaded_file.getvalue(),
            uploaded_file.type or "application/octet-stream"
        )
    }

    response = requests.post(
        f"{API_BASE_URL}/api/v1/files/upload",
        files=files,
        timeout=60
    )

    response.raise_for_status()

    return response.json()


def get_file_preview(file_id: int, limit: int = 10):
    """
    Obtiene una muestra de los registros de un archivo.
    """

    response = requests.get(
        f"{API_BASE_URL}/api/v1/files/{file_id}/preview",
        params={"limit": limit},
        timeout=15
    )

    response.raise_for_status()

    return response.json()


def generate_file_analysis(file_id: int):
    """
    Genera un análisis estadístico para un archivo.
    """

    response = requests.post(
        f"{API_BASE_URL}/api/v1/analyses/file/{file_id}",
        timeout=60
    )

    response.raise_for_status()

    return response.json()


def get_file_analyses(file_id: int):
    """
    Obtiene el historial de análisis de un archivo.
    """

    response = requests.get(
        f"{API_BASE_URL}/api/v1/analyses/file/{file_id}",
        timeout=15
    )

    response.raise_for_status()

    return response.json()


def get_file_data(file_id: int):
    """
    Obtiene todos los registros de un archivo.
    """

    response = requests.get(
        f"{API_BASE_URL}/api/v1/files/{file_id}/data",
        timeout=60
    )

    response.raise_for_status()

    return response.json()


def create_file_cleaning(file_id: int, cleaning_data: dict):
    """
    Ejecuta las operaciones de limpieza de un archivo.
    """

    response = requests.post(
        f"{API_BASE_URL}/api/v1/cleanings/file/{file_id}",
        json=cleaning_data,
        timeout=60
    )

    response.raise_for_status()

    return response.json()


def download_cleaned_file(cleaning_id: int):
    """
    Descarga el archivo generado durante una limpieza.
    """

    response = requests.get(
        f"{API_BASE_URL}/api/v1/cleanings/download/{cleaning_id}",
        timeout=60
    )

    if not response.ok:
        try:
            error_detail = response.json().get(
                "detail",
                response.text
            )
        except ValueError:
            error_detail = response.text

        raise Exception(
            f"Error {response.status_code}: {error_detail}"
        )

    return response.content

def get_file_cleanings(file_id):
    response = requests.get(
        f"{API_BASE_URL}/api/v1/cleanings/file/{file_id}",
        timeout=15
    )

    if not response.ok:
        try:
            error_detail = response.json().get(
                "detail",
                "No se pudo obtener el historial de limpiezas."
            )
        except ValueError:
            error_detail = response.text

        raise Exception(
            f"Error {response.status_code}: {error_detail}"
        )

    return response.json()