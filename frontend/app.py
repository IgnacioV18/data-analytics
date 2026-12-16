
import streamlit as st

from services.api_client import check_api_connection
from views.files_page import show_files_page
from views.analysis_page import show_analysis_page
from views.cleaning_page import show_cleaning_page
from views.history_page import show_history_page

# Configuración general
st.set_page_config(
    page_title="Data Analytics",
    page_icon="📊",
    layout="wide"
)

# Estilos personalizados
st.markdown(
    """
    <style>

        /* Fondo del sidebar */
        [data-testid="stSidebar"] {
            background-color: #172B4D;
        }

        [data-testid="stSidebar"] * {
            color: white;
        }

        /* Botones del sidebar */
        [data-testid="stSidebar"] button {
            border-radius: 8px;
            min-height: 42px;
            text-align: left;
        }

        /* Espaciado principal */
        .stMainBlockContainer {
            padding-top: 2rem;
        }

        /* Tarjetas de métricas */
        div[data-testid="stMetric"] {
            background-color: #F3F6FA;
            padding: 18px;
            border-radius: 10px;
        }

        /* Texto de las métricas */
        div[data-testid="stMetric"] label,
        div[data-testid="stMetric"] [data-testid="stMetricLabel"],
        div[data-testid="stMetric"] [data-testid="stMetricValue"],
        div[data-testid="stMetric"] [data-testid="stMetricDelta"] {
            color: #172B4D !important;
        }

    </style>
    """,
    unsafe_allow_html=True
)


# Menú lateral
st.sidebar.markdown(
    """
    <div style="padding: 10px 0 20px 0;">
        <h2 style="color: white; margin-bottom: 0;">
            📊 Data Analytics
        </h2>
        <p style="color: #B8C7DC; font-size: 13px;">
            Sistema de análisis de datos
        </p>
    </div>
    """,
    unsafe_allow_html=True
)

st.sidebar.markdown(
    "<p style='color:#AABBD0; font-size:12px;'>MENÚ PRINCIPAL</p>",
    unsafe_allow_html=True
)


# Inicializar sección seleccionada
if "menu_actual" not in st.session_state:
    st.session_state.menu_actual = "Inicio"


# Cambiar de sección
def cambiar_pagina(pagina):
    st.session_state.menu_actual = pagina


# Opciones de navegación
opciones = {
    "Inicio": "⌂  Inicio",
    "Archivos": "📁  Archivos",
    "Análisis": "📈  Análisis",
    "Limpieza": "🧹  Limpieza",
    "Historial": "📋  Historial"
}


# Crear botones
for pagina, etiqueta in opciones.items():

    seleccionado = st.session_state.menu_actual == pagina

    st.sidebar.button(
        etiqueta,
        key=f"menu_{pagina}",
        use_container_width=True,
        type="primary" if seleccionado else "secondary",
        on_click=cambiar_pagina,
        args=(pagina,)
    )


menu = st.session_state.menu_actual

st.sidebar.markdown("---")

st.sidebar.caption("Data Analytics | Versión 1.0")

# Página de inicio
if menu == "Inicio":

    st.title("📊 Data Analytics")

    st.markdown(
        """
        ### Sistema de análisis y visualización de datos

        Plataforma para cargar, analizar, limpiar y visualizar
        conjuntos de datos mediante herramientas de análisis estadístico.
        """
    )

    st.divider()

    # Estado del backend
    st.subheader("Estado del sistema")

    connected, response = check_api_connection()

    if connected:

        st.success("Backend conectado correctamente.")

        with st.expander("Detalles de conexión"):

            st.json(response)

    else:

        st.error(
            "No se pudo establecer conexión con el backend."
        )

        st.warning(
            "Verifica que FastAPI esté ejecutándose."
        )

    st.divider()

    # Módulos disponibles
    st.subheader("Módulos disponibles")

    col1, col2, col3, col4 = st.columns(4)

    with col1:

        st.markdown("### 📁 Archivos")

        st.write(
            "Carga y consulta archivos CSV y Excel."
        )

    with col2:

        st.markdown("### 📈 Análisis")

        st.write(
            "Obtén estadísticas y visualizaciones de tus datos."
        )

    with col3:

        st.markdown("### 🧹 Limpieza")

        st.write(
            "Limpia y transforma conjuntos de datos."
        )

    with col4:
    
            st.markdown("### 📋 Historial")
    
            st.write(
                "Consulta las operaciones realizadas sobre tus archivos."
            )


# Página de archivos
elif menu == "Archivos":

    show_files_page()

# Página de análisis
elif menu == "Análisis":

    show_analysis_page()

# Página de limpieza
elif menu == "Limpieza":

    show_cleaning_page()


# Página de historial
elif menu == "Historial":

    show_history_page()
