import psycopg2
import random
from faker import Faker
from datetime import datetime

# 1. Configuracion de conexion (Coincide con tu docker-compose)
DB_CONFIG = {
    "dbname": "retail_db",
    "user": "admin",
    "password":"adminpassword",
    "host":"localhost",
    "port": "5434"
}

# Inicializamos Faker en español para mas realismo
fake = Faker('es_AR')

def create_table(cursor):
    """
    Borra la tabla vieja y crea una nueva para asegurar que el esquema coincida.
    """
    # 1. BORRAR SI EXISTE (El cambio clave)
    cursor.execute("DROP TABLE IF EXISTS ventas;")
    
    # 2. CREAR DE CERO
    sql = """
    CREATE TABLE ventas (
        transaction_id VARCHAR(50) PRIMARY KEY,
        fecha TIMESTAMP,
        cliente_id INT,
        producto VARCHAR(100),
        cantidad INT,
        monto DECIMAL(10, 2),
        tienda_origen VARCHAR(50)
    );
    """
    cursor.execute(sql)
    print("Tabla 'ventas' recreada desde cero.")

def generate_dirty_data(n_records=1000):
    data = []
    print(f"Generando {n_records} registros simulados")

    for _ in range(n_records):
        #Datos base (Caso Feliz)
        t_id  = fake.uuid4()
        fecha = fake.date_time_between(start_date='-1y', end_date='now')
        c_id  = random.randint(1000, 9999)
        prod = random.choice(['Paleta Bullpadel', 'Pelotas x 3', 'Zapatillas Wilson', 'Grip', 'Remera Tecnica'])
        cant = random.randint(1, 5)
        #Precio Base simulado
        precio_unitario = random.uniform(10.0, 300.0)
        monto = round(precio_unitario * cant, 2)
        tienda = random.choice(['Buenos Aires Centro', 'Cordoba Capital', 'Rosario Norte', 'Online'])

        # INYECCION DE CAOS (Data Quality)
        # Tiramos un dado del 1 al 100
        dice = random.randint(1, 100)

        # Caso 1. Venta Negativa (5% de probabilidad) - Error de sistema
        if dice <= 5:
            monto = monto *-1
        
        # Caso 2. Cliente Fantasma (5% de probabilidad) - Error de integridad
        elif dice > 5 and dice <= 10:
            c_id = None
        
        # Agregamos la tupla a la lista
        data.append((t_id, fecha, c_id, prod, cant, monto, tienda))
    
    return data

def insert_data(conn, data):
    cursor = conn.cursor()
    
    # 7 COLUMNAS = 7 PLACEHOLDERS (%s)
    insert_query = """
    INSERT INTO ventas (
        transaction_id,  -- 1
        fecha,           -- 2
        cliente_id,      -- 3
        producto,        -- 4
        cantidad,        -- 5
        monto,           -- 6
        tienda_origen    -- 7
    )
    VALUES (%s, %s, %s, %s, %s, %s, %s)
    ON CONFLICT (transaction_id) DO NOTHING;
    """
    
    try:
        cursor.executemany(insert_query, data)
        conn.commit()
        print(f"¡Éxito! Se insertaron {len(data)} registros.")
    except Exception as e:
        print(f"Error al insertar: {e}")
        conn.rollback()
    finally:
        cursor.close()

if __name__ == "__main__":
    try:
        #Bloque principal de ejecucion
        conn = psycopg2.connect(**DB_CONFIG)
        cur = conn.cursor()

        create_table(cur)
        datos = generate_dirty_data(1000)
        insert_data(conn, datos)

        cur.close()
        conn.close()
    except Exception as main_e:
        print(f"Error de conexion o ejecucion: {main_e}")
        print("Tip: Asegurate que el contenedor docker este corriendo (docker compose up)")