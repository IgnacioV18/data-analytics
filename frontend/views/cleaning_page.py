
import streamlit as st

import pandas as pd
from services.api_client import (
    get_files,
    get_file_preview,
    create_file_cleaning,
    download_cleaned_file
)

def show_cleaning_page():

    st.title("🧹 Limpieza de datos")
    st.markdown(
        "Gestiona y limpia tus archivos CSV y Excel "
        "mediante operaciones de procesamiento de datos."
    )

    st.divider()

    # Obtener archivos disponibles
    try:
        files = get_files()

        if not files:
            st.info(
                "Todavía no hay archivos disponibles. "
                "Primero debes cargar un archivo en el módulo Archivos."
            )
            return

    except Exception as error:
        st.error(f"No se pudieron cargar los archivos: {error}")
        return

    # Selección del archivo
    st.subheader("📁 Seleccionar archivo")

    file_options = {
        f"{file['filename']} (ID: {file['id']})": file["id"]
        for file in files
    }

    selected_file = st.selectbox(
        "Elige el archivo que deseas limpiar:",
        options=list(file_options.keys()),
        key="cleaning_selected_file"
    )

    file_id = file_options[selected_file]

    selected_file_data = next(
        file for file in files
        if file["id"] == file_id
    )

    st.success(
        f"Archivo seleccionado: {selected_file_data['filename']}"
    )


    st.divider()

    # Vista previa del archivo original
    st.subheader("👀 Vista previa de los datos originales")

    preview_limit = st.selectbox(
        "Cantidad de filas para visualizar:",
        options=[5, 10, 20, 50, 100],
        index=1,
        key="cleaning_preview_limit"
    )

    from services.api_client import get_file_preview

    try:
        preview_data = get_file_preview(
            file_id,
            limit=preview_limit
        )

        if preview_data and preview_data.get("data"):
            preview_dataframe = pd.DataFrame(
                preview_data["data"],
                columns=preview_data["columns"]
            )

            st.dataframe(
                preview_dataframe,
                use_container_width=True,
                hide_index=True
            )
        else:
            st.info("No hay datos disponibles para mostrar.")

    except Exception as error:
        st.error(f"No se pudo cargar la vista previa: {error}")

    
    st.divider()

    # Indicadores de calidad de datos
    st.subheader("📊 Calidad de los datos originales")

    try:
        total_rows = preview_data["total_rows"]
        total_columns = preview_data["total_columns"]

        total_missing = preview_dataframe.isnull().sum().sum()
        total_duplicates = preview_dataframe.duplicated().sum()


        col1, col2, col3, col4 = st.columns(4)

        col1.metric(
            "Registros totales",
            total_rows
        )

        col2.metric(
            "Columnas",
            total_columns
        )

        col3.metric(
            "Valores nulos",
            int(total_missing)
        )

        col4.metric(
            "Duplicados",
            int(total_duplicates)
        )

    except Exception as error:
        st.error(
            f"No se pudieron calcular los indicadores: {error}"
        )


    st.divider()

    # Detalle de valores nulos
    st.subheader("🔎 Detalle de valores nulos")

    missing_data = preview_dataframe.isnull().sum()

    missing_dataframe = pd.DataFrame({
        "Columna": missing_data.index,
        "Valores nulos": missing_data.values
    })

    missing_dataframe = missing_dataframe[
        missing_dataframe["Valores nulos"] > 0
    ]

    if not missing_dataframe.empty:
        st.dataframe(
            missing_dataframe,
            use_container_width=True,
            hide_index=True
        )
    else:
        st.success("No se encontraron valores nulos.")

    # Detalle de registros duplicados
    st.subheader("📑 Detalle de registros duplicados")

    duplicated_dataframe = preview_dataframe[
        preview_dataframe.duplicated(keep=False)
    ]

    if not duplicated_dataframe.empty:
        st.dataframe(
            duplicated_dataframe,
            use_container_width=True,
            hide_index=True
        )
    else:
        st.success("No se encontraron registros duplicados.")


    st.divider()

    st.subheader("🛠️ Configurar operaciones de limpieza")

    # Eliminar duplicados
    st.markdown("#### 1. Registros duplicados")

    remove_duplicates = st.checkbox(
        "Eliminar registros duplicados",
        value=True,
        key="cleaning_remove_duplicates"
    )

    # Gestionar valores nulos
    st.markdown("#### 2. Gestión de valores nulos")

    missing_strategy = st.selectbox(
        "Selecciona cómo gestionar los valores nulos:",
        options=[
            "Conservar valores nulos",
            "Eliminar filas con valores nulos",
            "Reemplazar valores nulos"
        ],
        key="cleaning_missing_strategy"
    )

    fill_value = None

    if missing_strategy == "Reemplazar valores nulos":

        fill_value = st.text_input(
            "Valor para reemplazar los valores nulos:",
            placeholder="Ejemplo: 0 o Desconocido",
            key="cleaning_fill_value"
        )

    # Conversión de tipos
    st.markdown("#### 3. Conversión de tipos de datos")

    change_types = st.checkbox(
        "Convertir el tipo de datos de una columna",
        value=False,
        key="cleaning_change_types"
    )

    if change_types:

        selected_column = st.selectbox(
            "Selecciona la columna:",
            options=preview_dataframe.columns.tolist(),
            key="cleaning_selected_column"
        )

        selected_type = st.selectbox(
            "Selecciona el nuevo tipo de dato:",
            options=[
                "string",
                "integer",
                "float",
                "datetime"
            ],
            key="cleaning_selected_type"
        )

    
    st.divider()

    st.subheader("🚀 Ejecutar limpieza")

    if st.button(
        "Ejecutar limpieza",
        type="primary",
        use_container_width=True
    ):
        
    # Validar el valor de reemplazo
        if (
            missing_strategy == "Reemplazar valores nulos"
            and fill_value == ""
        ):
            st.warning(
                "Debes introducir un valor para reemplazar los valores nulos."
            )

        else:

            # Preparar la estrategia de valores nulos
            missing_values_mapping = {
                "Conservar valores nulos": "keep",
                "Eliminar filas con valores nulos": "drop_rows",
                "Reemplazar valores nulos": "fill_value"
            }

            # Preparar los tipos de columnas
            column_types = {}

            if change_types:
                column_types[selected_column] = selected_type

            # Construir los datos para FastAPI
            cleaning_data = {
                "remove_duplicates": remove_duplicates,
                "missing_values": missing_values_mapping[missing_strategy],
                "fill_value": fill_value,
                "column_types": column_types
            }

            try:
                with st.spinner("Procesando archivo..."):

                    cleaning_result = create_file_cleaning(
                        file_id,
                        cleaning_data
                    )

                st.session_state["last_cleaning_result"] = cleaning_result
                st.session_state["last_cleaning_file_id"] = file_id

                st.success(
                    "¡El archivo se limpió correctamente!"
                )


                # Mostrar resumen de la limpieza
                st.divider()

                st.subheader("📊 Resumen de la limpieza")

                summary = cleaning_result["summary"]

                
                col1, col2, col3, col4 = st.columns(4)

                metrics = [
                    ("Filas iniciales", summary["initial_rows"]),
                    ("Filas finales", summary["final_rows"]),
                    ("Duplicados eliminados", summary["duplicates_removed"]),
                    ("Valores nulos restantes", summary["missing_values_after"])
                ]

                for column, (label, value) in zip(
                    [col1, col2, col3, col4],
                    metrics
                ):
                    with column:
                        st.markdown(
                            f"""
                            <div style="
                                background-color: #172B4D;
                                border-radius: 12px;
                                padding: 24px 20px;
                                height: 140px;
                                display: flex;
                                flex-direction: column;
                                justify-content: center;
                                box-sizing: border-box;
                            ">
                                <div style="
                                    color: #DCE6F5;
                                    font-size: 15px;
                                    margin-bottom: 14px;
                                ">
                                    {label}
                                </div>
                                <div style="
                                    color: #FFFFFF;
                                    font-size: 34px;
                                    font-weight: 600;
                                ">
                                    {value}
                                </div>
                            </div>
                            """,
                            unsafe_allow_html=True
                        )

                st.markdown("#### Detalle de operaciones")

                st.json(cleaning_result["operations"])


            except Exception as error:
                st.error(
                    f"No se pudo realizar la limpieza: {error}"
                )

    
    # Mostrar resultados de la última limpieza
    if (
        st.session_state.get("last_cleaning_file_id")
        == file_id
        and st.session_state.get("last_cleaning_result")
    ):

        cleaning_result = st.session_state["last_cleaning_result"]

        processed_file_id = cleaning_result["processed_file_id"]

        st.divider()

        st.subheader("✨ Vista previa del archivo limpio")

        try:
            cleaned_preview = get_file_preview(
                processed_file_id,
                limit=preview_limit
            )

            if cleaned_preview and cleaned_preview.get("data"):

                cleaned_dataframe = pd.DataFrame(
                    cleaned_preview["data"],
                    columns=cleaned_preview["columns"]
                )

                st.dataframe(
                    cleaned_dataframe,
                    use_container_width=True,
                    hide_index=True
                )

            else:
                st.info("No hay datos disponibles en el archivo procesado.")

        except Exception as error:
            st.error(
                f"No se pudo cargar el archivo limpio: {error}"
            )

    
    # Descargar archivo limpio
    st.divider()

    st.subheader("📥 Descargar archivo procesado")

    try:
        cleaning_id = cleaning_result["id"]

        original_filename = selected_file_data["filename"]
        extension = original_filename.rsplit(".", 1)[-1].lower()

        mime_type = (
            "text/csv"
            if extension == "csv"
            else "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        )

        cleaned_file = download_cleaned_file(cleaning_id)

        st.download_button(
            label="⬇️ Descargar archivo limpio",
            data=cleaned_file,
            file_name=f"limpio_{original_filename}",
            mime=mime_type,
            use_container_width=True
        )

    except Exception as error:
        st.error(
            f"No se pudo preparar la descarga: {error}"
        )





