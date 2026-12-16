
import streamlit as st
import pandas as pd
import plotly.express as px

from services.api_client import (
    get_files,
    generate_file_analysis,
    get_file_analyses,
    get_file_data
)


def show_analysis_page():

    st.title("📈 Análisis de datos")

    st.write(
        "Genera análisis estadísticos y visualiza "
        "información relevante de tus archivos."
    )

    st.divider()

    # Obtener archivos disponibles
    try:
        files = get_files()

    except Exception as error:
        st.error(
            f"No se pudieron obtener los archivos: {error}"
        )
        return

    if not files:
        st.info(
            "Todavía no hay archivos cargados. "
            "Dirígete al módulo ARCHIVOS para cargar uno."
        )
        return

    # Selector de archivos
    file_options = {
        f"{file['filename']} (ID: {file['id']})": file["id"]
        for file in files
    }

    selected_file = st.selectbox(
        "Selecciona un archivo para analizar",
        options=list(file_options.keys())
    )

    file_id = file_options[selected_file]

    st.divider()

    # Generar análisis
    if st.button(
        "🔍 Generar análisis",
        type="primary",
        use_container_width=True
    ):

        try:
            with st.spinner("Analizando archivo..."):

                analysis = generate_file_analysis(file_id)

                st.session_state["current_analysis"] = analysis
                st.session_state["current_analysis_file_id"] = file_id

            st.success("Análisis generado correctamente.")

        except Exception as error:
            st.error(
                f"No se pudo generar el análisis: {error}"
            )

    # Recuperar análisis de la sesión
    current_analysis = st.session_state.get(
        "current_analysis"
    )

    current_file_id = st.session_state.get(
        "current_analysis_file_id"
    )

    if current_analysis and current_file_id == file_id:

        results = current_analysis["results"]

        general = results["general_statistics"]

        # ==========================================
        # ESTADÍSTICAS GENERALES
        # ==========================================

        st.subheader("📊 Estadísticas generales")

        col1, col2, col3, col4 = st.columns(4)

        col1.metric(
            "Registros",
            general["total_records"]
        )

        col2.metric(
            "Columnas",
            general["total_columns"]
        )

        col3.metric(
            "Valores nulos",
            general["total_missing_values"]
        )

        col4.metric(
            "Duplicados",
            general["duplicate_records"]
        )

        st.divider()

        # ==========================================
        # INFORMACIÓN DE COLUMNAS
        # ==========================================

        st.subheader("📋 Información de las columnas")

        columns_data = []

        for column, information in general["columns"].items():

            columns_data.append({
                "Columna": column,
                "Tipo de dato": information["data_type"],
                "Valores nulos": information["missing_values"],
                "Valores únicos": information["unique_values"]
            })

        columns_dataframe = pd.DataFrame(columns_data)

        st.dataframe(
            columns_dataframe,
            use_container_width=True,
            hide_index=True
        )

        st.divider()

        # ==========================================
        # ESTADÍSTICAS DESCRIPTIVAS
        # ==========================================

        st.subheader("📐 Estadísticas descriptivas")

        descriptive = results["descriptive_statistics"]

        if descriptive:

            for column, statistics in descriptive.items():

                with st.expander(
                    f"📊 Columna: {column}",
                    expanded=True
                ):

                    statistics_dataframe = pd.DataFrame(
                        [
                            {
                                "Indicador": "Media",
                                "Valor": statistics["mean"]
                            },
                            {
                                "Indicador": "Mediana",
                                "Valor": statistics["median"]
                            },
                            {
                                "Indicador": "Moda",
                                "Valor": statistics["mode"]
                            },
                            {
                                "Indicador": "Desviación estándar",
                                "Valor": statistics["standard_deviation"]
                            },
                            {
                                "Indicador": "Mínimo",
                                "Valor": statistics["minimum"]
                            },
                            {
                                "Indicador": "Máximo",
                                "Valor": statistics["maximum"]
                            },
                            {
                                "Indicador": "Primer cuartil (Q1)",
                                "Valor": statistics["q1"]
                            },
                            {
                                "Indicador": "Segundo cuartil (Q2)",
                                "Valor": statistics["q2"]
                            },
                            {
                                "Indicador": "Tercer cuartil (Q3)",
                                "Valor": statistics["q3"]
                            }
                        ]
                    )

                    st.dataframe(
                        statistics_dataframe,
                        use_container_width=True,
                        hide_index=True
                    )

        else:
            st.info(
                "El archivo no contiene columnas numéricas "
                "para realizar estadísticas descriptivas."
            )

        st.divider()

        # ==========================================
        # ANÁLISIS CATEGÓRICO
        # ==========================================

        st.subheader("🏷️ Análisis de datos categóricos")

        categorical = results["categorical_statistics"]

        if categorical:

            for column, frequencies in categorical.items():

                with st.expander(
                    f"📋 Columna: {column}",
                    expanded=True
                ):

                    if frequencies:

                        frequencies_dataframe = pd.DataFrame(
                            frequencies
                        )

                        frequencies_dataframe = (
                            frequencies_dataframe.rename(
                                columns={
                                    "value": "Valor",
                                    "count": "Frecuencia"
                                }
                            )
                        )

                        st.dataframe(
                            frequencies_dataframe,
                            use_container_width=True,
                            hide_index=True
                        )

                    else:
                        st.info(
                            "No hay valores disponibles "
                            "para esta columna."
                        )

        else:
            st.info(
                "El archivo no contiene columnas categóricas "
                "para analizar."
            )


        st.divider()

        # ==========================================
        # MATRIZ DE CORRELACIÓN
        # ==========================================

        st.subheader("🔗 Matriz de correlación")

        correlation = results["correlation_matrix"]

        if correlation:

            correlation_dataframe = pd.DataFrame(correlation)

            figure = px.imshow(
                correlation_dataframe,
                text_auto=".2f",
                aspect="auto",
                color_continuous_scale="RdBu_r",
                zmin=-1,
                zmax=1,
                title="Correlación entre variables numéricas"
            )

            figure.update_layout(
                height=550,
                xaxis_title="Variables",
                yaxis_title="Variables",
                coloraxis_colorbar_title="Correlación"
            )

            st.plotly_chart(
                figure,
                use_container_width=True
            )

            st.caption(
                "Los valores cercanos a 1 indican correlación positiva; "
                "los cercanos a -1 indican correlación negativa y "
                "los cercanos a 0 indican poca correlación lineal."
            )

        else:

            st.info(
                "Se necesitan al menos dos columnas numéricas "
                "para calcular la matriz de correlación."
            )

        
        st.divider()

        # ==========================================
        # DISTRIBUCIÓN DE VARIABLES NUMÉRICAS
        # ==========================================

        st.subheader("📊 Distribución de variables numéricas")

        if descriptive:

            selected_numeric_column = st.selectbox(
                "Selecciona una variable numérica",
                options=list(descriptive.keys()),
                key="selected_numeric_column"
            )

            try:

                with st.spinner("Cargando datos completos..."):

                    file_data = get_file_data(file_id)

                dataframe = pd.DataFrame(
                    file_data["data"],
                    columns=file_data["columns"]
                )

                dataframe[selected_numeric_column] = pd.to_numeric(
                    dataframe[selected_numeric_column],
                    errors="coerce"
                )

                dataframe = dataframe.dropna(
                    subset=[selected_numeric_column]
                )

                if not dataframe.empty:

                    figure = px.histogram(
                        dataframe,
                        x=selected_numeric_column,
                        nbins=20,
                        title=f"Distribución de {selected_numeric_column}",
                        labels={
                            selected_numeric_column: selected_numeric_column,
                            "count": "Frecuencia"
                        }
                    )

                    figure.update_layout(
                        height=450,
                        xaxis_title=selected_numeric_column,
                        yaxis_title="Frecuencia"
                    )

                    st.plotly_chart(
                        figure,
                        use_container_width=True
                    )

                else:

                    st.info(
                        "No hay datos numéricos disponibles "
                        "para generar este gráfico."
                    )

            except Exception as error:

                st.error(
                    f"No se pudo generar el gráfico: {error}"
                )

        else:

            st.info(
                "No existen variables numéricas para visualizar."
            )

        
        st.divider()

        # ==========================================
        # GRÁFICOS DE FRECUENCIAS CATEGÓRICAS
        # ==========================================

        st.subheader("📊 Distribución de datos categóricos")

        if categorical:

            selected_categorical_column = st.selectbox(
                "Selecciona una columna categórica",
                options=list(categorical.keys()),
                key="selected_categorical_column"
            )

            try:

                frequencies = (
                    dataframe[selected_categorical_column]
                    .dropna()
                    .astype(str)
                    .value_counts()
                    .head(10)
                    .reset_index()
                )

                frequencies.columns = [
                    "Valor",
                    "Frecuencia"
                ]

                if not frequencies.empty:

                    figure = px.bar(
                        frequencies,
                        x="Valor",
                        y="Frecuencia",
                        title=(
                            f"Frecuencia de "
                            f"{selected_categorical_column}"
                        ),
                        text="Frecuencia"
                    )

                    figure.update_layout(
                        height=450,
                        xaxis_title=selected_categorical_column,
                        yaxis_title="Frecuencia"
                    )

                    st.plotly_chart(
                        figure,
                        use_container_width=True
                    )

                else:

                    st.info(
                        "No hay valores categóricos disponibles."
                    )

            except Exception as error:

                st.error(
                    f"No se pudo generar el gráfico: {error}"
                )

        else:

            st.info(
                "No existen columnas categóricas para visualizar."
            )

        
        st.divider()

        # ==========================================
        # HISTORIAL DE ANÁLISIS
        # ==========================================

        st.subheader("📋 Historial de análisis")

        try:

            analyses = get_file_analyses(file_id)

            if analyses:

                st.caption(
                    f"Se encontraron {len(analyses)} "
                    "análisis registrados para este archivo."
                )

                history_data = []

                for analysis in analyses:

                    history_data.append({
                        "ID": analysis["id"],
                        "Tipo": analysis["analysis_type"],
                        "Fecha": pd.to_datetime(
                            analysis["created_at"]
                        ).strftime("%d/%m/%Y %H:%M:%S")
                    })

                history_dataframe = pd.DataFrame(history_data)

                st.dataframe(
                    history_dataframe,
                    use_container_width=True,
                    hide_index=True
                )

                # Seleccionar análisis anterior
                analysis_options = {
                    (
                        f"Análisis #{analysis['id']} - "
                        f"{pd.to_datetime(analysis['created_at']).strftime('%d/%m/%Y %H:%M:%S')}"
                    ): analysis["id"]
                    for analysis in analyses
                }

                selected_history = st.selectbox(
                    "Selecciona un análisis para consultar sus resultados",
                    options=list(analysis_options.keys()),
                    key="selected_history_analysis"
                )

                selected_analysis_id = analysis_options[
                    selected_history
                ]

                selected_analysis = next(
                    (
                        analysis
                        for analysis in analyses
                        if analysis["id"] == selected_analysis_id
                    ),
                    None
                )

                if selected_analysis:

                    with st.expander(
                        "🔍 Consultar resultados del análisis",
                        expanded=False
                    ):

                        st.json(
                            selected_analysis["results"]
                        )

            else:

                st.info(
                    "Todavía no existen análisis registrados "
                    "para este archivo."
                )

        except Exception as error:

            st.error(
                f"No se pudo consultar el historial: {error}"
            )
