
import mysql.connector

from src.database.koneksi import get_connection

DatabaseError = mysql.connector.Error


# ============================================================
# DAFTAR SQL
# ============================================================

# Mengambil semua pesanan beserta nama pelanggan
SQL_SEMUA = """
    SELECT
        o.id,
        o.code,
        o.`datetime`,
        c.name,
        c.phone_number,
        o.subtotal_amount,
        o.discount,
        o.grand_total,
        o.paid_amount,
        o.change_amount,
        o.estimated_done_at,
        o.completed_at,
        o.notes
    FROM orders o
    INNER JOIN customers c
        ON o.customer_id = c.id
    ORDER BY o.id DESC
"""


# Mengambil satu pesanan berdasarkan ID
SQL_BY_ID = """
    SELECT
        o.id,
        o.customer_id,
        o.code,
        o.`datetime`,
        o.subtotal_amount,
        o.discount,
        o.grand_total,
        o.paid_amount,
        o.change_amount,
        o.estimated_done_at,
        o.completed_at,
        o.notes,
        c.name,
        c.phone_number
    FROM orders o
    INNER JOIN customers c
        ON o.customer_id = c.id
    WHERE o.id = %s
"""


# Mengambil detail layanan pesanan
SQL_DETAIL = """
    SELECT
        od.id,
        od.service_id,
        s.code,
        s.name,
        s.unit,
        od.quantity,
        s.price_per_unit,
        od.subtotal
    FROM order_details od
    INNER JOIN services s
        ON od.service_id = s.id
    WHERE od.order_id = %s
    ORDER BY od.id ASC
"""


# Menambahkan pesanan
SQL_TAMBAH = """
    INSERT INTO orders (
        customer_id,
        code,
        `datetime`,
        subtotal_amount,
        discount,
        grand_total,
        paid_amount,
        change_amount,
        estimated_done_at,
        notes
    )
    VALUES (
        %s, %s, %s, %s, %s,
        %s, %s, %s, %s, %s
    )
"""


# Menambahkan detail pesanan
SQL_TAMBAH_DETAIL = """
    INSERT INTO order_details (
        order_id,
        service_id,
        quantity,
        subtotal
    )
    VALUES (%s, %s, %s, %s)
"""


# Mengubah pesanan
SQL_UBAH = """
    UPDATE orders
    SET
        customer_id = %s,
        subtotal_amount = %s,
        discount = %s,
        grand_total = %s,
        paid_amount = %s,
        change_amount = %s,
        estimated_done_at = %s,
        notes = %s
    WHERE id = %s
"""


# Menandai pesanan selesai
SQL_SELESAI = """
    UPDATE orders SET completed_at = NOW()
    WHERE id = %s AND completed_at IS NULL
"""


# Menghapus detail pesanan
SQL_HAPUS_DETAIL = """
    DELETE FROM order_details
    WHERE order_id = %s
"""


# Menghapus pesanan
SQL_HAPUS = """
    DELETE FROM orders
    WHERE id = %s
"""


# ============================================================
# FUNGSI DASAR SELECT
# ============================================================

def _baca(sql, params=()):

    conn = None
    cur = None

    try:
        conn = get_connection()
        cur = conn.cursor(buffered=True)

        cur.execute(sql, params)

        return cur.fetchall()

    finally:
        if cur:
            cur.close()

        if conn and conn.is_connected():
            conn.close()


# ============================================================
# 1. TAMBAH PESANAN
# ============================================================

def tambah(
    customer_id,
    code,
    tanggal,
    subtotal,
    discount,
    grand_total,
    paid_amount,
    change_amount,
    estimated_done_at,
    notes,
    details
):

    conn = None
    cur = None

    try:
        conn = get_connection()
        cur = conn.cursor()

        # Simpan data utama pesanan
        cur.execute(SQL_TAMBAH, (
            customer_id,
            code,
            tanggal,
            subtotal,
            discount,
            grand_total,
            paid_amount,
            change_amount,
            estimated_done_at,
            notes
        ))

        # Ambil ID pesanan yang baru dibuat
        order_id = cur.lastrowid

        # Simpan seluruh detail layanan
        for item in details:

            cur.execute(SQL_TAMBAH_DETAIL, (
                order_id,
                item["service_id"],
                item["quantity"],
                item["subtotal"]
            ))

        # Simpan semua perubahan sekaligus
        conn.commit()

        return order_id

    except Exception as e:

        if conn and conn.is_connected():
            conn.rollback()

        raise DatabaseError(str(e))

    finally:
        if cur:
            cur.close()

        if conn and conn.is_connected():
            conn.close()


# ============================================================
# 2. LIHAT SEMUA PESANAN
# ============================================================

def semua_pesanan():

    return _baca(SQL_SEMUA)


# ============================================================
# 3. CARI PESANAN BERDASARKAN ID
# ============================================================

def cari_pesanan(order_id):

    hasil = _baca(SQL_BY_ID, (order_id,))

    return hasil[0] if hasil else None


# ============================================================
# 4. LIHAT DETAIL PESANAN
# ============================================================

def detail_pesanan(order_id):

    return _baca(SQL_DETAIL, (order_id,))


# ============================================================
# 5. UBAH PESANAN
# ============================================================

def ubah(
    order_id,
    customer_id,
    subtotal,
    discount,
    grand_total,
    paid_amount,
    change_amount,
    estimated_done_at,
    notes,
    details=None
):

    conn = None
    cur = None

    try:
        conn = get_connection()
        cur = conn.cursor()

        # Update data utama pesanan
        cur.execute(SQL_UBAH, (
            customer_id,
            subtotal,
            discount,
            grand_total,
            paid_amount,
            change_amount,
            estimated_done_at,
            notes,
            order_id
        ))

        # Jika layanan diganti
        if details is not None:

            # Hapus detail lama
            cur.execute(SQL_HAPUS_DETAIL, (order_id,))

            # Simpan detail baru
            for item in details:

                cur.execute(SQL_TAMBAH_DETAIL, (
                    order_id,
                    item["service_id"],
                    item["quantity"],
                    item["subtotal"]
                ))

        conn.commit()

        return cur.rowcount

    except Exception as e:

        if conn and conn.is_connected():
            conn.rollback()

        raise DatabaseError(str(e))

    finally:
        if cur:
            cur.close()

        if conn and conn.is_connected():
            conn.close()


# ============================================================
# 6. HAPUS PESANAN
# ============================================================

def hapus(order_id):

    conn = None
    cur = None

    try:
        conn = get_connection()
        cur = conn.cursor()

        # Hapus detail terlebih dahulu
        cur.execute(SQL_HAPUS_DETAIL, (order_id,))

        # Hapus data utama pesanan
        cur.execute(SQL_HAPUS, (order_id,))

        jumlah = cur.rowcount

        conn.commit()

        return jumlah

    except Exception as e:

        if conn and conn.is_connected():
            conn.rollback()

        raise DatabaseError(str(e))

    finally:
        if cur:
            cur.close()

        if conn and conn.is_connected():
            conn.close()


def tandai_selesai(order_id):
    """Kembalikan 1 jika berhasil, 0 jika tidak ada / sudah selesai."""
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute(SQL_SELESAI, (order_id,))
        conn.commit()
        return cur.rowcount
    finally:
        conn.close()
