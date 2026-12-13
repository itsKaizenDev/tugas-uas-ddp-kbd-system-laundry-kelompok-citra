
import mysql.connector

from src.database.koneksi import get_connection

DatabaseError = mysql.connector.Error

# ============================================================
# DAFTAR SQL
# ============================================================
SQL_SEMUA = (
    "SELECT id, name, phone_number, address FROM customers ORDER BY id"
)
SQL_BY_ID = (
    "SELECT id, name, phone_number, address FROM customers WHERE id = %s"
)
SQL_DUPLIKAT = (
    "SELECT id FROM customers "
    "WHERE name = %s AND COALESCE(phone_number, '') = %s"
)
SQL_JUMLAH_TRANSAKSI = (
    "SELECT COUNT(*) FROM orders WHERE customer_id = %s"
)
SQL_TAMBAH = (
    "INSERT INTO customers (name, phone_number, address) VALUES (%s, %s, %s)"
)
SQL_UBAH = (
    "UPDATE customers SET name = %s, phone_number = %s, address = %s WHERE id = %s"
)
SQL_HAPUS = (
    "DELETE FROM customers WHERE id = %s"
)


# ============================================================
# FUNGSI DASAR (buka koneksi -> jalankan -> tutup)
# ============================================================
def _baca(sql, params=()):
    """Menjalankan SELECT dan mengembalikan semua barisnya."""
    conn = get_connection()
    try:
        cur = conn.cursor(buffered=True)
        cur.execute(sql, params)
        return cur.fetchall()
    finally:
        conn.close()


def _tulis(sql, params=()):
    """Menjalankan INSERT/UPDATE/DELETE. Mengembalikan (lastrowid, rowcount)."""
    conn = get_connection()
    try:
        cur = conn.cursor(buffered=True)
        cur.execute(sql, params)
        conn.commit()
        return cur.lastrowid, cur.rowcount
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


# ============================================================
# FUNGSI YANG DIPANGGIL DARI LUAR
# ============================================================
def semua_pelanggan():
    """List semua pelanggan: [(id, name, phone_number, address), ...]."""
    return _baca(SQL_SEMUA)


def cari_pelanggan(id_pelanggan):
    """Satu pelanggan berdasarkan ID, atau None jika tidak ada."""
    hasil = _baca(SQL_BY_ID, (id_pelanggan,))
    return hasil[0] if hasil else None


def cari_duplikat(nama, telepon):
    """ID pelanggan dengan nama + telepon yang sama, atau None."""
    hasil = _baca(SQL_DUPLIKAT, (nama, telepon or ""))
    return hasil[0][0] if hasil else None


def jumlah_transaksi(id_pelanggan):
    """Banyaknya transaksi (orders) milik pelanggan."""
    return _baca(SQL_JUMLAH_TRANSAKSI, (id_pelanggan,))[0][0]


def tambah(nama, telepon, alamat):
    """INSERT pelanggan baru. Mengembalikan ID barunya."""
    id_baru, _ = _tulis(SQL_TAMBAH, (nama, telepon, alamat))
    return id_baru


def ubah(id_pelanggan, nama, telepon, alamat):
    """UPDATE data pelanggan."""
    _tulis(SQL_UBAH, (nama, telepon, alamat, id_pelanggan))


def hapus(id_pelanggan):
    """DELETE pelanggan."""
    _tulis(SQL_HAPUS, (id_pelanggan,))
 