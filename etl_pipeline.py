import pandas as pd
from sqlalchemy import create_engine
import os
from google.cloud import storage
from google.oauth2 import service_account

# --- CONFIGURACIÓN ---
# Base de datos (Origen)
DB_URI = "postgresql://admin:adminpassword@localhost:5434/retail_db"

# Google Cloud (Destino)
KEY_PATH = 'credentials.json'  # Tu llave descargada
BUCKET_NAME = 'datalake-retail-eze'  # <--- ¡CAMBIAME!

def extract_data():
    print("--- 1. EXTRACCIÓN (Postgres) ---")
    try:
        engine = create_engine(DB_URI)
        df = pd.read_sql("SELECT * FROM ventas;", engine)
        print(f"-> Datos extraídos: {len(df)} registros.")
        return df
    except Exception as e:
        print(f"Error crítico en extracción: {e}")
        return None

def validate_data(df):
    print("--- 2. CALIDAD DE DATOS (Pandas) ---")
    rule_monto = df['monto'] > 0
    rule_cliente = df['cliente_id'].notnull()

    df_clean = df[rule_monto & rule_cliente].copy()
    df_dirty = df[~(rule_monto & rule_cliente)].copy()
    
    # Agregamos metadata útil para auditoría
    df_dirty['error_type'] = 'Validation Fail'
    df_dirty['ingestion_date'] = pd.Timestamp.now()

    print(f"-> Aprobados: {len(df_clean)} | Rechazados: {len(df_dirty)}")
    return df_clean, df_dirty

def upload_to_gcs(file_path, destination_blob_name):
    """
    Sube un archivo local al Bucket de GCS.
    """
    try:
        # 1. Autenticación con tu JSON
        creds = service_account.Credentials.from_service_account_file(KEY_PATH)
        client = storage.Client(credentials=creds)
        
        # 2. Conexión al Bucket
        bucket = client.bucket(BUCKET_NAME)
        
        # 3. Crear el "Blob" (el objeto archivo en la nube)
        blob = bucket.blob(destination_blob_name)
        
        # 4. Subir
        blob.upload_from_filename(file_path)
        print(f"-> SUBIDO: {file_path} subido a gs://{BUCKET_NAME}/{destination_blob_name}")
        
    except Exception as e:
        print(f"Error subiendo a GCS: {e}")

def run_pipeline():
    # Paso 1: Extraer
    df = extract_data()
    if df is None: return

    # Paso 2: Validar
    df_clean, df_dirty = validate_data(df)

    # Paso 3: Guardar temporalmente en local (Staging)
    os.makedirs('staging', exist_ok=True)
    path_clean = 'staging/ventas_limpias.csv'
    path_dirty = 'staging/ventas_errores.csv'
    
    df_clean.to_csv(path_clean, index=False)
    df_dirty.to_csv(path_dirty, index=False)

    # Paso 4: Cargar a la Nube (Load)
    print("--- 3. CARGA A LA NUBE (Google Cloud Storage) ---")
    
    # Subimos Clean a la carpeta 'raw'
    upload_to_gcs(path_clean, f"raw/ventas_limpias.csv")
    
    # Subimos Dirty a la carpeta 'rejected' (Cuarentena)
    upload_to_gcs(path_dirty, f"rejected/ventas_errores.csv")
    
    print("\n--- ¡MIGRACIÓN COMPLETADA! ---")

if __name__ == "__main__":
    run_pipeline()