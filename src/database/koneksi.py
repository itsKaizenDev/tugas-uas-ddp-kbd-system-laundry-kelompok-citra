import mysql.connector

DB_CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": "",                                      # isi jika MySQL pakai password
    "database": "sistem_manajemen_laundry_uas_ddp_kbd",
}


def get_connection():
    return mysql.connector.connect(**DB_CONFIG)