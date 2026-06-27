import os
import re
import psycopg2
from psycopg2 import pool
from dotenv import load_dotenv
from pathlib import Path

env_path = Path('.') / 'env'
load_dotenv(dotenv_path=env_path)

def get_db_config():
    return {
        "user": os.getenv('DB_USER_BOT'),
        "password": os.getenv('DB_PASS_BOT'),
        "host": os.getenv('DB_HOST'),
        "port": os.getenv('DB_PORT'),
        "database": os.getenv('DB_NAME_TERRE')
    }

config = get_db_config()

try:
    config = get_db_config()
    db_pool = psycopg2.pool.SimpleConnectionPool(1,10,**config)
except Exception as e:
    print(f"X error en el Pool de DB: {e}")
    db_pool= None

def buscar_persona(criterio):
    query = """
            SELECT nombre, cedula, hospital 
            FROM persona 
            WHERE cedula::text = %s OR nombre ILIKE %s;
        """
    try:
        conn = db_pool.getconn()
        conn.set_session(readonly=True, autocommit=True)
        with conn.cursor() as cursor:
            busqueda_nombre = f"%{criterio}%"
            cursor.execute(query, (criterio, busqueda_nombre))
            return cursor.fetchall()
    except Exception as e:
        print(f" Error Sql: {e}")
    finally:
        if conn:
            db_pool.putconn(conn)