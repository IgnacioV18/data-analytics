FROM python:3.12-slim

WORKDIR /app

# Instalar dependencias
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copiar el código del backend
COPY backend/ ./backend/

# Crear directorio para archivos cargados
RUN mkdir -p backend/uploads

# Exponer el puerto de FastAPI
EXPOSE 8000

# Iniciar el servidor
CMD ["uvicorn", "backend.app.main:app", "--host", "0.0.0.0", "--port", "8000"]
