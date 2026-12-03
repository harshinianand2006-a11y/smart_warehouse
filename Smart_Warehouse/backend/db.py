import os
import mysql.connector
from mysql.connector import Error
from dotenv import load_dotenv

load_dotenv(os.path.join(os.path.dirname(__file__), '.env'))
load_dotenv(os.path.join(os.path.dirname(__file__), '..', '..', 'backend', '.env'))


def get_connection():
    try:
        return mysql.connector.connect(
            host=os.getenv('DB_HOST', 'localhost'),
            port=int(os.getenv('DB_PORT', '3306')),
            user=os.getenv('DB_USER', 'root'),
            password=os.getenv('DB_PASSWORD', ''),
            database=os.getenv('DB_NAME', 'smart_warehouse'),
            autocommit=False,
        )
    except Error as exc:
        raise RuntimeError('Database connection failed') from exc


def fetchall(query, params=None):
    cn = get_connection()
    try:
        cur = cn.cursor(dictionary=True)
        cur.execute(query, params or ())
        return cur.fetchall()
    finally:
        try:
            cur.close()
        except Exception:
            pass
        cn.close()


def fetchone(query, params=None):
    cn = get_connection()
    try:
        cur = cn.cursor(dictionary=True)
        cur.execute(query, params or ())
        return cur.fetchone()
    finally:
        try:
            cur.close()
        except Exception:
            pass
        cn.close()


def execute_transaction(statements):
    cn = get_connection()
    cur = cn.cursor(dictionary=True)
    try:
        for query, params in statements:
            cur.execute(query, params)
        cn.commit()
        return True
    except Exception:
        cn.rollback()
        raise
    finally:
        cur.close()
        cn.close()
