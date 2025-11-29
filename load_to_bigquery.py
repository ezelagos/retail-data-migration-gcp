from google.cloud import bigquery
from google.oauth2 import service_account
import pandas as pd
import os

# CONFIGURACION
KEY_PATH = 'credentials.json'

#tu ID de proyecto (lo ves en la URL de la consola o arriba a la izquierda)
#OJO: No es el nombre del Bucket es el "Project ID" (ej: my-project-12345)
PROJECT_ID = 'data-migration-479417'

DATASET_ID = 'retail_warehouse'
TABLE_ID = 'fact_ventas'

def create_dataset_if_not_exists(client):
    dataset_ref = f"{PROJECT_ID}.{DATASET_ID}"
    try:
        client.get_dataset(dataset_ref)
        print(f"Dataset {DATASET_ID} ya existe")
    except Exception:
        print(f"Creando dataset {DATASET_ID}...")
        dataset = bigquery.Dataset(dataset_ref)
        client.create_dataset(dataset)
        print("DataSet Creado")

def load_local_csv_to_bq():
    print("--- INICIO CARGA A BIGQUERY ---")

    # 1. leemos el CSV limpio que genero el paso anterior
    csv_path = 'staging/ventas_limpias.csv'
    if not os.path.exists(csv_path):
        print("Error: No encuentro el archivo local, corre etl_pipeline.py primero")
        return
    
    df = pd.read_csv(csv_path)

    # 2. Conexion
    credentials = service_account.Credentials.from_service_account_file(KEY_PATH)

    #3. Carga directa usando pandas
    # pandas-gbq se encarga de crear la tabla y mapear tipos de datos
    destination_table = f"{DATASET_ID}.{TABLE_ID}"

    print(f"Cargando {len(df)} filas a {destination_table}...")

    df.to_gbq(
        destination_table=destination_table,
        project_id=PROJECT_ID,
        credentials=credentials,
        if_exists='replace' # 'replace' = TRUNCATE (Borra y crea), 'append' = Agrega
    )

    print("--- CARGA EXITOSA ---")
    print("Ahora podes ir a BigQuery y ejecutar SQL sobre tus datos")

if __name__ == "__main__":
    #Cliente basico para crear el dataset
    creds = service_account.Credentials.from_service_account_file(KEY_PATH)
    bq_client = bigquery.Client(credentials=creds, project=PROJECT_ID)

    create_dataset_if_not_exists(bq_client)
    load_local_csv_to_bq()