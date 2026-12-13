
import mysql.connector
from mysql.connector import Error as MySQLError

from src.database import koneksi as db


class DatabaseError(Exception):
    pass


# ============================================================
# MENGAMBIL KONEKSI DATABASE YANG SUDAH ADA
# ============================================================
def buat_koneksi():
    nama_fungsi = [
        "koneksi",
        "buat_koneksi",
        "get_connection",
        "get_db_connection",
        "get_koneksi",
        "connect_db",
        "create_connection"
    ]

    for nama in nama_fungsi:
        fungsi = getattr(db, nama, None)

        if callable(fungsi):
            return fungsi()

    raise DatabaseError(
        "Fungsi koneksi tidak ditemukan di koneksi.py"
    )


# ============================================================
# TAMBAH LAYANAN (INSERT)
# ============================================================
def tambah(code, name, unit, price_per_unit, estimated_hours):
    conn = None
    cursor = None

    try:
        conn = buat_koneksi()
        cursor = conn.cursor()

        sql = """
            INSERT INTO `services`
            (`code`, `name`, `unit`, `price_per_unit`, `estimated_hours`)
            VALUES (%s, %s, %s, %s, %s)
        """

        values = (
            code,
            name,
            unit,
            price_per_unit,
            estimated_hours
        )

        cursor.execute(sql, values)
        conn.commit()

        return cursor.lastrowid

    except MySQLError as e:
        if conn and conn.is_connected():
            conn.rollback()

        raise DatabaseError(str(e))

    finally:
        if cursor:
            cursor.close()

        if conn and conn.is_connected():
            conn.close()

# ============================================================
# LIHAT SEMUA LAYANAN (SELECT)
# ============================================================
def semua_services():
    conn = None
    cursor = None

    try:
        conn = buat_koneksi()
        cursor = conn.cursor()

        sql = """
            SELECT id, code, name, unit, price_per_unit,
                   estimated_hours
            FROM services
            ORDER BY id ASC
        """

        cursor.execute(sql)

        return cursor.fetchall()

    except MySQLError as e:
        raise DatabaseError(str(e))

    finally:
        if cursor:
            cursor.close()

        if conn and conn.is_connected():
            conn.close()


# ============================================================
# CARI LAYANAN BERDASARKAN ID
# ============================================================
def cari_layanan(id_services):
    conn = None
    cursor = None

    try:
        conn = buat_koneksi()
        cursor = conn.cursor()

        sql = """
            SELECT id, code, name, unit, price_per_unit,
                   estimated_hours
            FROM services
            WHERE id = %s
        """

        cursor.execute(sql, (id_services,))

        return cursor.fetchone()

    except MySQLError as e:
        raise DatabaseError(str(e))

    finally:
        if cursor:
            cursor.close()

        if conn and conn.is_connected():
            conn.close()


# ============================================================
# UBAH LAYANAN (UPDATE)
# ============================================================
def ubah(id_services, code, name, unit,
         price_per_unit, estimated_hours):

    conn = None
    cursor = None

    try:
        conn = buat_koneksi()
        cursor = conn.cursor()

        sql = """
            UPDATE services
            SET code = %s,
                name = %s,
                unit = %s,
                price_per_unit = %s,
                estimated_hours = %s
            WHERE id = %s
        """

        values = (
            code,
            name,
            unit,
            price_per_unit,
            estimated_hours,
            id_services
        )

        cursor.execute(sql, values)
        conn.commit()

        return cursor.rowcount

    except MySQLError as e:
        if conn and conn.is_connected():
            conn.rollback()

        raise DatabaseError(str(e))

    finally:
        if cursor:
            cursor.close()

        if conn and conn.is_connected():
            conn.close()


# ============================================================
# HAPUS LAYANAN (DELETE)
# ============================================================
def hapus(id_services):
    conn = None
    cursor = None

    try:
        conn = buat_koneksi()
        cursor = conn.cursor()

        sql = """
            DELETE FROM services
            WHERE id = %s
        """

        cursor.execute(sql, (id_services,))
        conn.commit()

        return cursor.rowcount

    except MySQLError as e:
        if conn and conn.is_connected():
            conn.rollback()

        raise DatabaseError(str(e))

    finally:
        if cursor:
            cursor.close()

        if conn and conn.is_connected():
            conn.close()
