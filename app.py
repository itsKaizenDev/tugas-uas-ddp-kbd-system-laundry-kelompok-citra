import mysql.connector
from src.database.koneksi import get_connection


def cek_koneksi():
    try:
        get_connection().close()
        return True
    except mysql.connector.Error as err:
        print(f"Error koneksi database: {err}")
        return False