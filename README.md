# 📊 Data Analytics

Aplicación web para la carga, procesamiento, análisis estadístico y limpieza de datos mediante archivos CSV y Excel.

Data Analytics permite visualizar información, obtener estadísticas descriptivas, identificar problemas de calidad de datos y generar archivos procesados mediante una interfaz interactiva.

El proyecto está desarrollado con Python, FastAPI, PostgreSQL, Streamlit y Docker, integrando herramientas de análisis y visualización de datos.

## 🖥️ Vista previa

<!-- Captura principal de la aplicación -->
![Dashboard principal](docs/screenshots/dashboard.png)

## ✨ Características principales

### 📁 Gestión de archivos
- Carga de archivos CSV y XLSX.
- Validación de formatos y tamaño de archivos.
- Consulta de archivos almacenados.
- Vista previa de los datos cargados.

### 📊 Análisis estadístico
- Estadísticas generales del conjunto de datos.
- Estadísticas descriptivas de columnas numéricas.
- Análisis de frecuencias de variables categóricas.
- Matriz de correlación.
- Histogramas y gráficos de barras interactivos.
- Historial de análisis realizados.

### 🧹 Limpieza de datos
- Identificación y eliminación de registros duplicados.
- Detección y tratamiento de valores nulos.
- Reemplazo de valores faltantes.
- Conversión de tipos de datos.
- Vista previa de los datos procesados.
- Descarga de archivos limpios en CSV o XLSX.

### 📋 Historial
- Consulta de análisis anteriores.
- Consulta de operaciones de limpieza.
- Visualización de resultados y resúmenes.
- Descarga de archivos procesados anteriormente.

## 🛠️ Tecnologías utilizadas

| Tecnología | Uso |
|---|---|
| Python | Lenguaje principal |
| FastAPI | Desarrollo de API REST |
| Streamlit | Interfaz web |
| PostgreSQL | Base de datos relacional |
| SQLAlchemy | ORM y acceso a datos |
| Pandas | Procesamiento y análisis de datos |
| NumPy | Operaciones numéricas |
| Plotly | Visualización interactiva |
| OpenPyXL | Procesamiento de archivos Excel |
| Pydantic | Validación de datos |
| Pytest | Pruebas automatizadas |
| Docker | Contenerización de servicios |
| Docker Compose | Orquestación de contenedores |

## 🏗️ Arquitectura

El proyecto utiliza una arquitectura separada en dos componentes principales:

- **Backend:** API REST desarrollada con FastAPI, responsable de la lógica de negocio, procesamiento de archivos, análisis, limpieza y persistencia de información.
- **Frontend:** interfaz desarrollada con Streamlit, encargada de la interacción con el usuario y la visualización de resultados.

PostgreSQL almacena la información de los archivos cargados y las operaciones realizadas.

Docker Compose permite ejecutar los tres servicios de forma independiente y coordinada: frontend, backend y base de datos.

## 📂 Estructura del proyecto

```text
data-analytics/
├── backend/
│   ├── app/
│   │   ├── config/
│   │   ├── database/
│   │   ├── models/
│   │   ├── routers/
│   │   ├── schemas/
│   │   ├── services/
│   │   ├── utils/
│   │   └── main.py
│   ├── tests/
│   ├── uploads/
│   └── Dockerfile
├── frontend/
│   ├── services/
│   ├── views/
│   ├── app.py
│   └── Dockerfile
├── docs/
│   └── screenshots/
├── reports/
├── .dockerignore
├── .env.example
├── .gitignore
├── docker-compose.yml
├── pytest.ini
├── requirements.txt
└── README.md
```

## ⚙️ Requisitos previos

Para ejecutar el proyecto localmente:

- Python 3.12.
- PostgreSQL.
- Git.
- pip.

Para ejecutar el proyecto mediante Docker:

- Docker Desktop.
- Docker Compose.

## 🚀 Instalación y configuración

### 1. Clonar el repositorio

```bash
git clone https://github.com/IgnacioV18/data-analytics.git
cd data-analytics
```

### 2. Crear el entorno virtual

```bash
python -m venv venv
```

Activar el entorno virtual en Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

### 3. Instalar dependencias

```bash
python -m pip install -r requirements.txt
```

### 4. Configurar las variables de entorno

Crear un archivo `.env` a partir de `.env.example`:

```powershell
Copy-Item .env.example .env
```

Configurar la conexión a PostgreSQL en el archivo `.env`:

```env
DATABASE_URL=postgresql+psycopg2://usuario:contraseña@localhost:5432/data_analytics_db
```

Crear previamente la base de datos `data_analytics_db` en PostgreSQL.

**Importante:** configurar las credenciales correspondientes a tu instalación local. No publicar el archivo `.env`.

## 🐳 Ejecución con Docker

Docker Compose permite iniciar PostgreSQL, FastAPI y Streamlit sin necesidad de instalar manualmente sus dependencias en el equipo.

### 1. Construir e iniciar los servicios

Desde la raíz del proyecto, ejecutar:

```powershell
docker compose up -d --build
```

Este comando construye las imágenes e inicia los tres contenedores.

### 2. Verificar los contenedores

```powershell
docker compose ps
```

Los servicios disponibles son:

| Servicio | Dirección |
|---|---|
| Streamlit | http://localhost:8501 |
| FastAPI | http://localhost:8000 |
| Documentación de la API | http://localhost:8000/docs |
| PostgreSQL | localhost:5432 |

### 3. Detener los servicios

```powershell
docker compose down
```

Este comando detiene y elimina los contenedores, pero conserva los datos almacenados en los volúmenes.

**Importante:** no utilizar `docker compose down -v` si se desea conservar la información de PostgreSQL.

### 4. Persistencia de datos

El proyecto utiliza volúmenes de Docker para conservar la información:

- **PostgreSQL:** los registros se mantienen mediante el volumen `postgres_data`.
- **Archivos cargados:** se almacenan en `backend/uploads`, mediante un volumen compartido con el equipo local.

Los valores predeterminados de las credenciales de PostgreSQL en `docker-compose.yml` están destinados exclusivamente al desarrollo local. Deben cambiarse antes de utilizar el proyecto en un entorno de despliegue.

## ▶️ Ejecución local sin Docker

El backend y el frontend deben ejecutarse en terminales independientes.

### Backend - FastAPI

```powershell
uvicorn backend.app.main:app --reload
```

API disponible en:

```text
http://127.0.0.1:8000
```

Documentación interactiva:

```text
http://127.0.0.1:8000/docs
```

### Frontend - Streamlit

En otra terminal, con el entorno virtual activado:

```powershell
streamlit run frontend/app.py
```

Streamlit mostrará la dirección local para acceder a la aplicación.

## 🧪 Pruebas automatizadas

Ejecutar las pruebas desde la raíz del proyecto:

```bash
pytest -v
```

Las pruebas actuales verifican funcionalidades del servicio de limpieza, incluyendo tratamiento de valores nulos, eliminación de duplicados, conversión de tipos y validaciones.

## 📸 Capturas de pantalla

### Dashboard

![Dashboard](docs/screenshots/dashboard.png)

### Gestión de archivos

![Gestión de archivos](docs/screenshots/archivos_1.png)

![Detalles y vista previa del archivo](docs/screenshots/archivos_2.png)

### Análisis estadístico

![Estadísticas descriptivas](docs/screenshots/analisis_1.png)

![Gráfico de distribución de datos](docs/screenshots/analisis_2.png)

### Limpieza de datos

![Limpieza de datos](docs/screenshots/limpieza.png)

### Historial de operaciones

![Historial](docs/screenshots/historial.png)

## 👨‍💻 Autor

**Ignacio Vera (IgnacioV18)**

Licenciado en Informática con mención en Ingeniería de Sistemas.

GitHub: https://github.com/IgnacioV18