import pandas as pd


def clean_dataframe(
    dataframe: pd.DataFrame,
    remove_duplicates: bool = False,
    missing_values: str = "keep",
    fill_value=None,
    column_types: dict | None = None
) -> tuple[pd.DataFrame, dict]:
    """
    Limpia y transforma un DataFrame sin modificar el original.

    Operaciones disponibles:
    - Eliminación de registros duplicados.
    - Tratamiento de valores nulos.
    - Conversión de tipos de datos.

    Retorna el DataFrame procesado y un resumen.
    """

    # Crear una copia para conservar los datos originales
    cleaned_dataframe = dataframe.copy(deep=True)

    if column_types is None:
        column_types = {}

    # Estadísticas iniciales
    initial_rows = len(cleaned_dataframe)

    duplicates_before = int(
        cleaned_dataframe.duplicated().sum()
    )

    missing_before = int(
        cleaned_dataframe.isna().sum().sum()
    )

    # 1. Eliminar registros duplicados
    if remove_duplicates:
        cleaned_dataframe = cleaned_dataframe.drop_duplicates()

    duplicates_removed = 0

    # Calcular duplicados eliminados
    if remove_duplicates:
        duplicates_removed = initial_rows - len(cleaned_dataframe)

    # 2. Tratar valores nulos
    if missing_values == "drop_rows":

        rows_before_missing = len(cleaned_dataframe)

        cleaned_dataframe = cleaned_dataframe.dropna()

        missing_rows_removed = (
            rows_before_missing - len(cleaned_dataframe)
        )

    elif missing_values == "fill_value":

        if fill_value is None:
            raise ValueError(
                "Debes proporcionar un valor para reemplazar los datos nulos."
            )

        try:
            cleaned_dataframe = cleaned_dataframe.fillna(fill_value)

        except (TypeError, ValueError) as error:
            raise ValueError(
                "No se pudieron reemplazar los valores nulos con el valor indicado."
            ) from error

        missing_rows_removed = 0

    elif missing_values == "keep":

        missing_rows_removed = 0

    else:

        raise ValueError(
            "La estrategia para tratar valores nulos no es válida."
        )

    # 3. Convertir tipos de datos
    converted_columns = {}

    supported_types = {
        "string": "string",
        "integer": "Int64",
        "float": "float64"
    }

    for column, data_type in column_types.items():

        if column not in cleaned_dataframe.columns:
            raise ValueError(
                f"La columna '{column}' no existe en el archivo."
            )

        try:

            
            if data_type == "integer":

                cleaned_dataframe[column] = (
                    pd.to_numeric(
                        cleaned_dataframe[column],
                        errors="raise"
                    ).astype("Int64")
                )

            elif data_type == "float":

                cleaned_dataframe[column] = (
                    pd.to_numeric(
                        cleaned_dataframe[column],
                        errors="raise"
                    ).astype("float64")
                )

            elif data_type == "string":

                cleaned_dataframe[column] = (
                    cleaned_dataframe[column]
                    .astype("string")
                )

            elif data_type == "datetime":

                cleaned_dataframe[column] = pd.to_datetime(
                    cleaned_dataframe[column],
                    errors="raise"
                )

            else:

                raise ValueError(
                    f"El tipo de dato '{data_type}' no es compatible."
                )

            converted_columns[column] = data_type

        except (ValueError, TypeError, OverflowError) as error:

            raise ValueError(
                f"No se pudo convertir la columna '{column}' al tipo '{data_type}'. "
                "Verifica que sus valores sean compatibles."
            ) from error

    # Estadísticas finales
    summary = {
        "initial_rows": initial_rows,
        "final_rows": len(cleaned_dataframe),
        "initial_columns": len(dataframe.columns),
        "final_columns": len(cleaned_dataframe.columns),
        "duplicates_before": duplicates_before,
        "duplicates_removed": duplicates_removed,
        "duplicates_after": int(
            cleaned_dataframe.duplicated().sum()
        ),
        "missing_values_before": missing_before,
        "missing_values_after": int(
            cleaned_dataframe.isna().sum().sum()
        ),
        "missing_rows_removed": missing_rows_removed,
        "converted_columns": converted_columns
    }

    # Configuración aplicada
    operations = {
        "remove_duplicates": remove_duplicates,
        "missing_values": missing_values,
        "fill_value": fill_value,
        "column_types": converted_columns
    }

    return cleaned_dataframe, {
        "operations": operations,
        "summary": summary
    }