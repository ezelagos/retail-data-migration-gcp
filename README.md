# Cloud Data Migration Pipeline (On-Premise to GCP)

## 📌 Descripción del Proyecto
Este proyecto simula un escenario real de migración de datos para una empresa de Retail. El objetivo fue diseñar una arquitectura híbrida que extrae datos transaccionales desde un entorno **On-Premise (PostgreSQL en Docker)**, aplica controles de **Data Quality**, y los disponibiliza en un Data Warehouse en la nube (**Google BigQuery**) para analítica avanzada.

## 🏗 Arquitectura
El flujo de datos (Pipeline) sigue una estrategia ELT/ETL moderna:

1. **Ingesta:** Extracción de datos desde PostgreSQL (corriendo en Docker).
2. **Quality Gate:** Script en Python (Pandas) que audita los datos:
   - ✅ Separa registros válidos (`Clean Data`).
   - ❌ Detecta y segrega registros corruptos (`Rejected Data`) para auditoría.
3. **Data Lake:** Carga automática a **Google Cloud Storage (GCS)**.
4. **Data Warehouse:** Ingesta final en **BigQuery** para consumo de BI.

## 🛠 Tecnologías Utilizadas
* **Lenguaje:** Python (Pandas, SQLAlchemy, Google Cloud SDK).
* **Contenedores:** Docker & Docker Compose.
* **Base de Datos Origen:** PostgreSQL 15.
* **Cloud Platform:** Google Cloud Platform (GCP).
    * Cloud Storage (Data Lake).
    * BigQuery (Data Warehouse).
    * IAM (Gestión de permisos y Service Accounts).

## 🚀 Cómo ejecutarlo

### 1. Requisitos
* Docker Desktop instalado.
* Cuenta de Google Cloud con permisos de BigQuery y Storage.
* Python 3.9+

### 2. Setup y Ejecución
```bash
# Levantar base de datos simulada
docker compose up -d

# Instalar dependencias
pip install -r requirements.txt

# Ejecutar Pipeline Completo
python data_generator.py
python etl_pipeline.py
python load_to_bigquery.py
