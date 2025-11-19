import psycopg2
from psycopg2 import pool
import os

# Configuración de la base de datos
DB_CONFIG = {
    'host': '78.12.137.143',
    'database': 'bienestar_db',  # Cambia esto al nombre de tu base de datos
    'user': 'proyecto_iot',      # Cambia esto a tu usuario
    'password': 'testing123',          # Agrega tu contraseña aquí
    'port': 5432
}

# Pool de conexiones para mejor rendimiento
connection_pool = None

def init_db_pool():
    """Inicializa el pool de conexiones a la base de datos"""
    global connection_pool
    try:
        connection_pool = psycopg2.pool.SimpleConnectionPool(
            1, 10,  # mínimo 1, máximo 10 conexiones
            **DB_CONFIG
        )
        if connection_pool:
            print("[INFO] Pool de conexiones a PostgreSQL inicializado correctamente")
            return True
    except Exception as e:
        print(f"[ERROR] No se pudo conectar a PostgreSQL: {e}")
        return False

def get_connection():
    """Obtiene una conexión del pool"""
    if connection_pool:
        return connection_pool.getconn()
    return None

def release_connection(conn):
    """Devuelve una conexión al pool"""
    if connection_pool:
        connection_pool.putconn(conn)

def close_all_connections():
    """Cierra todas las conexiones del pool"""
    if connection_pool:
        connection_pool.closeall()
        print("[INFO] Todas las conexiones a PostgreSQL cerradas")

def insert_sensor_data(temperature, humidity=None):
    """
    Inserta un registro de temperatura y humedad en la base de datos

    Args:
        temperature (float): Temperatura en grados Celsius
        humidity (float, optional): Humedad relativa en porcentaje

    Returns:
        bool: True si la inserción fue exitosa, False en caso contrario
    """
    conn = None
    try:
        conn = get_connection()
        if conn is None:
            print("[ERROR] No se pudo obtener conexión a la base de datos")
            return False

        cursor = conn.cursor()

        # Configurar timezone a hora local (ajusta según tu zona horaria)
        # Para México Centro: America/Mexico_City
        cursor.execute("SET TIME ZONE 'America/Mexico_City'")

        # Inserta el dato en la tabla sensor_temp
        if humidity is not None:
            query = "INSERT INTO sensor_temp (temperature, humidity, recorded_at) VALUES (%s, %s, NOW())"
            cursor.execute(query, (temperature, humidity))
            print(f"[DB] Temperatura {temperature}°C y Humedad {humidity}% guardadas exitosamente")
        else:
            query = "INSERT INTO sensor_temp (temperature, recorded_at) VALUES (%s, NOW())"
            cursor.execute(query, (temperature,))
            print(f"[DB] Temperatura {temperature}°C guardada exitosamente")

        conn.commit()
        cursor.close()

        return True

    except Exception as e:
        print(f"[ERROR] Error al insertar datos en la DB: {e}")
        if conn:
            conn.rollback()
        return False
    finally:
        if conn:
            release_connection(conn)


# Mantener compatibilidad con código antiguo
def insert_temperature(temperature):
    """Alias para compatibilidad con código antiguo"""
    return insert_sensor_data(temperature, None)
