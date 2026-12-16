
import streamlit as st
import pandas as pd
import requests

from services.api_client import (
    get_files,
    get_file,
    get_file_preview,
    upload_file
)

def format_file_size(size_bytes):
    """
    Convierte bytes a una unidad legible.
    """

    if size_bytes < 1024:
        return f"{size_bytes} B"

    elif size_bytes < 1024 ** 2:
        return f"{size_bytes / 1024:.2f} KB"

    else:
        return f"{size_bytes / (1024 ** 2):.2f} MB"


def show_files_page():

    st.title("📁 Gestión de archivos")

    st.markdown(
        """
        Carga y administra tus conjuntos de datos.
        Puedes trabajar con archivos CSV y Excel.
        """
    )

    st.divider()

    # ==========================================
    # 1. CARGAR ARCHIVOS
    # ==========================================

    st.subheader("📤 Cargar un archivo")

    uploaded_file = st.file_uploader(
        "Selecciona un archivo CSV o Excel",
        type=["csv", "xlsx"],
        max_upload_size=20
    )

    if uploaded_file is not None:

        file_size = uploaded_file.size

        col1, col2 = st.columns(2)

        with col1:
            st.write(f"**Nombre:** {uploaded_file.name}")

        with col2:
            st.write(
                f"**Tamaño:** {format_file_size(file_size)}"
            )

        if st.button(
            "Cargar archivo",
            type="primary",
            use_container_width=True
        ):

            try:

                with st.spinner("Cargando archivo..."):

                    response = upload_file(uploaded_file)

                st.success(
                    f"Archivo '{response['filename']}' cargado correctamente."
                )

                st.session_state["refresh_files"] = True

                st.rerun()

            except requests.exceptions.HTTPError as error:

                try:
                    detail = error.response.json().get(
                        "detail",
                        "No se pudo cargar el archivo."
                    )
                except Exception:
                    detail = "No se pudo cargar el archivo."

                st.error(f"Error: {detail}")

            except requests.exceptions.RequestException:

                st.error(
                    "No se pudo establecer comunicación con el backend."
                )

            except Exception as error:

                st.error(
                    f"Ocurrió un error inesperado: {error}"
                )

    st.divider()

    # ==========================================
    # 2. LISTAR ARCHIVOS
    # ==========================================

    st.subheader("📋 Archivos registrados")

    if st.button("🔄 Actualizar listado"):

        st.session_state["refresh_files"] = True
        st.rerun()

    try:

        with st.spinner("Consultando archivos..."):

            files = get_files()

        if not files:

            st.info(
                "Todavía no hay archivos registrados."
            )

        else:

            # Resumen general
            total_files = len(files)

            total_rows = sum(
                file["row_count"] or 0
                for file in files
            )

            col1, col2 = st.columns(2)

            with col1:
                st.metric(
                    "Total de archivos",
                    total_files
                )

            with col2:
                st.metric(
                    "Total de registros",
                    total_rows
                )

            st.divider()

            # Tabla de archivos
            table_data = []

            for file in files:

                table_data.append({
                    "ID": file["id"],
                    "Nombre": file["filename"],
                    "Formato": file["file_type"],
                    "Tamaño": format_file_size(
                        file["file_size_bytes"]
                    ),
                    "Filas": file["row_count"],
                    "Columnas": file["column_count"],
                    "Fecha de carga": file["uploaded_at"]
                })

            dataframe = pd.DataFrame(table_data)

            st.dataframe(
                dataframe,
                use_container_width=True,
                hide_index=True
            )

            st.divider()

            # ==========================================
            # 3. DETALLES DEL ARCHIVO
            # ==========================================

            st.subheader("🔎 Consultar detalles")

            archivos_disponibles = {
                f"{file['filename']} (ID: {file['id']})": file["id"]
                for file in files
            }

            archivo_seleccionado = st.selectbox(
                "Selecciona un archivo",
                options=list(archivos_disponibles.keys()),
                key="selected_file"
            )

            if archivo_seleccionado:

                file_id = archivos_disponibles[
                    archivo_seleccionado
                ]

                try:

                    detalle = get_file(file_id)

                    st.markdown(
                        f"### 📄 {detalle['filename']}"
                    )

                    col1, col2, col3 = st.columns(3)

                    with col1:
                        st.metric(
                            "Filas",
                            detalle["row_count"] or 0
                        )

                    with col2:
                        st.metric(
                            "Columnas",
                            detalle["column_count"] or 0
                        )

                    with col3:
                        st.metric(
                            "Tamaño",
                            format_file_size(
                                detalle["file_size_bytes"]
                            )
                        )

                    col1, col2 = st.columns(2)

                    with col1:
                        st.write(
                            f"**Formato:** {detalle['file_type'].upper()}"
                        )

                    with col2:
                        st.write(
                            f"**Fecha de carga:** {detalle['uploaded_at']}"
                        )

                    
                    st.divider()

                    # ==========================================
                    # 4. VISTA PREVIA DE LOS DATOS
                    # ==========================================

                    st.subheader("👁️ Vista previa de los datos")

                    cantidad_registros = st.selectbox(
                        "Cantidad de registros para visualizar",
                        options=[5, 10, 20, 50, 100],
                        index=1,
                        key=f"preview_limit_{file_id}"
                    )

                    with st.spinner("Cargando vista previa..."):

                        preview = get_file_preview(
                            file_id,
                            cantidad_registros
                        )

                    st.caption(
                        f"Mostrando {preview['preview_rows']} "
                        f"de {preview['total_rows']} registros."
                    )

                    preview_dataframe = pd.DataFrame(
                        preview["data"],
                        columns=preview["columns"]
                    )

                    st.dataframe(
                        preview_dataframe,
                        use_container_width=True,
                        hide_index=True
                    )

                except requests.exceptions.RequestException:

                    st.error(
                        "No se pudieron consultar los detalles del archivo."
                    )


    except requests.exceptions.RequestException:

        st.error(
            "No se pudo obtener la lista de archivos. "
            "Verifica que el backend esté funcionando."
        )

    except Exception as error:

        st.error(
            f"Ocurrió un error al consultar los archivos: {error}"
        )
