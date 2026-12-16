
import streamlit as st

from services.api_client import (
    get_files,
    get_file_analyses,
    get_file_cleanings,
    download_cleaned_file
)

def show_history_page():

    st.title("📋 Historial de operaciones")

    st.markdown(
        "Consulta las operaciones de análisis y limpieza "
        "realizadas sobre tus archivos."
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

    # Seleccionar archivo
    st.subheader("📁 Seleccionar archivo")

    file_options = {
        f"{file['filename']} (ID: {file['id']})": file["id"]
        for file in files
    }

    selected_file = st.selectbox(
        "Selecciona un archivo para consultar su historial:",
        options=list(file_options.keys()),
        key="history_selected_file"
    )

    file_id = file_options[selected_file]

    st.success(f"Archivo seleccionado: {selected_file}")

    st.divider()

    # Historial de análisis
    st.subheader("📊 Historial de análisis")

    try:
        analyses = get_file_analyses(file_id)

        if analyses:
            analysis_data = []

            for analysis in analyses:
                analysis_data.append({
                    "ID": analysis["id"],
                    "Tipo": analysis["analysis_type"],
                    "Fecha": analysis["created_at"]
                })

            st.dataframe(
                analysis_data,
                use_container_width=True,
                hide_index=True
            )

            selected_analysis_id = st.selectbox(
                "Consultar resultados de un análisis:",
                options=[analysis["id"] for analysis in analyses],
                format_func=lambda analysis_id: f"Análisis #{analysis_id}",
                key="history_selected_analysis"
            )

            selected_analysis = next(
                analysis for analysis in analyses
                if analysis["id"] == selected_analysis_id
            )

            with st.expander("Ver resultados del análisis"):
                st.json(selected_analysis["results"])

        else:
            st.info("Este archivo todavía no tiene análisis registrados.")

    except Exception as error:
        st.error(f"No se pudo cargar el historial de análisis: {error}")


    st.divider()

    # Historial de limpiezas
    st.subheader("🧹 Historial de limpieza")

    try:
        cleanings = get_file_cleanings(file_id)

        if cleanings:
            cleaning_data = []

            for cleaning in cleanings:
                cleaning_data.append({
                    "ID": cleaning["id"],
                    "Archivo procesado": cleaning["processed_file_id"],
                    "Fecha": cleaning["created_at"],
                    "Filas iniciales": cleaning["summary"].get("original_rows"),
                    "Filas finales": cleaning["summary"].get("final_rows")
                })

            st.dataframe(
                cleaning_data,
                use_container_width=True,
                hide_index=True
            )

            selected_cleaning_id = st.selectbox(
                "Consultar detalles de una limpieza:",
                options=[cleaning["id"] for cleaning in cleanings],
                format_func=lambda cleaning_id: f"Limpieza #{cleaning_id}",
                key="history_selected_cleaning"
            )

            selected_cleaning = next(
                cleaning for cleaning in cleanings
                if cleaning["id"] == selected_cleaning_id
            )

            with st.expander("Dercargar archivo limpio, y ver operaciones y resumen de limpieza"):
                st.write("**Operaciones realizadas:**")
                st.json(selected_cleaning["operations"])

                st.write("**Resumen:**")
                st.json(selected_cleaning["summary"])

                st.divider()

                st.write("**Descargar archivo procesado:**")

                try:
                    file_content = download_cleaned_file(
                        selected_cleaning["id"]
                    )

                    original_filename = selected_file.split(" (ID:")[0]

                    file_extension = original_filename.rsplit(".", 1)[-1].lower()

                    mime_types = {
                        "csv": "text/csv",
                        "xlsx": "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
                    }

                    st.download_button(
                        label="📥 Descargar archivo limpio",
                        data=file_content,
                        file_name=f"limpio_{original_filename}",
                        mime=mime_types.get(file_extension, "application/octet-stream"),
                        key=f"download_cleaning_{selected_cleaning['id']}"
                    )

                except Exception as error:
                    st.error(f"No se pudo preparar la descarga: {error}")

        else:
            st.info("Este archivo todavía no tiene limpiezas registradas.")

    except Exception as error:
        st.error(f"No se pudo cargar el historial de limpieza: {error}")
