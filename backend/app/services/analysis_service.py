import math

import numpy as np
import pandas as pd

from backend.app.services.file_service import process_file


def clean_value(value):
    """
    Convierte valores de Pandas y NumPy
    a tipos compatibles con JSON.
    """

    # Primero procesar diccionarios
    if isinstance(value, dict):
        return {
            str(key): clean_value(item)
            for key, item in value.items()
        }

    # Procesar listas y arreglos
    if isinstance(value, (list, tuple, np.ndarray)):
        return [clean_value(item) for item in value]

    # Procesar valores nulos
    if value is None or pd.isna(value):
        return None

    # Convertir enteros de NumPy
    if isinstance(value, np.integer):
        return int(value)

    # Convertir decimales de NumPy
    if isinstance(value, np.floating):
        value = float(value)

    # Evitar valores no compatibles con JSON
    if isinstance(value, float):
        return value if math.isfinite(value) else None

    # Convertir booleanos de NumPy
    if isinstance(value, np.bool_):
        return bool(value)

    return value


def generate_analysis(file_path: str, extension: str) -> dict:
    """
    Genera estadísticas generales y descriptivas
    de un archivo CSV o Excel.
    """

    dataframe = process_file(file_path, extension)

    # Estadísticas generales
    general_statistics = {
        "total_records": len(dataframe),
        "total_columns": len(dataframe.columns),
        "total_missing_values": int(
            dataframe.isna().sum().sum()
        ),
        "duplicate_records": int(
            dataframe.duplicated().sum()
        ),
        "columns": {}
    }

    # Información individual de cada columna
    for column in dataframe.columns:

        general_statistics["columns"][str(column)] = {
            "data_type": str(dataframe[column].dtype),
            "missing_values": int(
                dataframe[column].isna().sum()
            ),
            "unique_values": int(
                dataframe[column].nunique()
            )
        }

    # Identificar columnas numéricas
    numeric_columns = dataframe.select_dtypes(
        include="number"
    )

    descriptive_statistics = {}

    for column in numeric_columns.columns:

        series = numeric_columns[column].dropna()

        if series.empty:
            continue

        modes = series.mode()

        descriptive_statistics[str(column)] = {
            "mean": clean_value(series.mean()),
            "median": clean_value(series.median()),
            "mode": clean_value(modes.iloc[0]) if not modes.empty else None,
            "standard_deviation": clean_value(series.std()),
            "minimum": clean_value(series.min()),
            "maximum": clean_value(series.max()),
            "q1": clean_value(series.quantile(0.25)),
            "q2": clean_value(series.quantile(0.50)),
            "q3": clean_value(series.quantile(0.75))
        }

    # Frecuencias de valores categóricos
    categorical_columns = dataframe.select_dtypes(
        exclude="number"
    )

    categorical_statistics = {}

    for column in categorical_columns.columns:

        frequencies = (
            dataframe[column]
            .dropna()
            .value_counts()
            .head(10)
        )

        categorical_statistics[str(column)] = [
            {
                "value": str(value),
                "count": int(count)
            }
            for value, count in frequencies.items()
        ]


    # Correlación entre variables numéricas
    correlation_matrix = {}

    if len(numeric_columns.columns) >= 2:

        correlation_matrix = (
            numeric_columns
            .corr()
            .round(4)
            .to_dict()
        )

    # Preparar resultados
    results = {
        "general_statistics": general_statistics,
        "descriptive_statistics": descriptive_statistics,
        "categorical_statistics": categorical_statistics,
        "correlation_matrix": correlation_matrix
    }

    return clean_value(results)
