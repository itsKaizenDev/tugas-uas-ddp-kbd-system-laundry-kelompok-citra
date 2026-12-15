
import mysql.connector
from mysql.connector import Error as MySQLError

from src.database.koneksi import get_connection


class DatabaseError(Exception):
    pass


# ============================================================
# LAPORAN TRANSAKSI
# ============================================================
def semua_transaksi():
    conn = None
    cursor = None

    try:
        conn = get_connection()
        cursor = conn.cursor()

        sql = """
            SELECT
                DATE_FORMAT(o.`datetime`, '%d-%m-%Y') AS hari,
                TIME_FORMAT(o.`datetime`, '%H:%i') AS jam,
                c.name,
                o.grand_total
            FROM orders o
            JOIN customers c ON c.id = o.customer_id
            ORDER BY o.`datetime` DESC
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
# LAPORAN PESANAN
# ============================================================

def semua_pesanan():
    conn = None
    cursor = None

    try:
        conn = get_connection()
        cursor = conn.cursor()

        sql = """
            SELECT
                o.id,
                c.name,
                o.code,
                CASE
                    WHEN o.completed_at IS NULL
                    THEN 'Belum selesai'
                    ELSE 'Selesai'
                END AS status
            FROM orders o
            JOIN customers c
                ON c.id = o.customer_id
            ORDER BY o.id DESC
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
# PENDAPATAN PER LAYANAN (JOIN + AGREGASI + GROUP BY)
# ============================================================

def pendapatan_per_layanan():
    conn = None
    cursor = None

    try:
        conn = get_connection()
        cursor = conn.cursor()

        sql = """
            SELECT
                s.name,
                COUNT(DISTINCT od.order_id) AS jumlah_pesanan,
                SUM(od.quantity) AS total_jumlah,
                SUM(od.subtotal) AS pendapatan
            FROM order_details od
            JOIN services s ON s.id = od.service_id
            GROUP BY s.id, s.name
            ORDER BY pendapatan DESC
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
