"""CRUD tabel customers (pelanggan)."""
from mysql.connector import Error, errorcode

from src.db import execute, fetch_all, fetch_one
from src.ui import (galat, info, input_int, input_text, konfirmasi, run_menu,
                    sukses, tampilkan_tabel, valid_phone)

HEADERS = ["ID", "Nama", "No. HP", "Alamat"]


def tampilkan(judul, rows):
    tampilkan_tabel(judul, HEADERS,
                    [(r["id"], r["name"], r["phone_number"], r["address"])
                     for r in rows])


def get_pelanggan(pelanggan_id):
    return fetch_one(
        "SELECT id, name, phone_number, address FROM customers WHERE id = %s",
        (pelanggan_id,),
    )


def input_phone(default=None, exclude_id=0):
    """Input no. HP: valid dan belum dipakai pelanggan lain."""
    while True:
        phone = input_text("No. HP (opsional, '-' untuk mengosongkan)",
                           required=False, default=default)
        if phone is None or phone == default:
            return phone
        if not valid_phone(phone):
            galat("No. HP harus 8-15 digit angka (boleh diawali +).")
            continue
        pemilik = fetch_one(
            "SELECT name FROM customers WHERE phone_number = %s AND id <> %s",
            (phone, exclude_id),
        )
        if pemilik:
            galat(f"No. HP sudah terdaftar atas nama {pemilik['name']}.")
            continue
        return phone


# ---------- READ ----------
def lihat_semua():
    rows = fetch_all("SELECT id, name, phone_number, address "
                     "FROM customers ORDER BY id")
    tampilkan(f"Daftar Pelanggan ({len(rows)})", rows)


def cari():
    kata = input_text("Kata kunci (nama / no. HP)", max_len=100)
    pola = f"%{kata}%"
    rows = fetch_all(
        "SELECT id, name, phone_number, address FROM customers "
        "WHERE name LIKE %s OR phone_number LIKE %s ORDER BY id",
        (pola, pola),
    )
    tampilkan(f"Hasil pencarian '{kata}' ({len(rows)})", rows)


# ---------- CREATE ----------
def tambah():
    print("\n=== Tambah Pelanggan ===")
    nama = input_text("Nama", max_len=100)
    phone = input_phone()
    alamat = input_text("Alamat (opsional)", required=False, max_len=255)
    new_id, _ = execute(
        "INSERT INTO customers (name, phone_number, address) VALUES (%s, %s, %s)",
        (nama, phone, alamat),
    )
    sukses(f"Pelanggan ditambahkan dengan ID {new_id}.")


# ---------- UPDATE ----------
def ubah():
    print("\n=== Ubah Pelanggan ===")
    pelanggan_id = input_int("ID pelanggan", min_value=1)
    data = get_pelanggan(pelanggan_id)
    if data is None:
        galat("Pelanggan tidak ditemukan.")
        return
    info("Tekan Enter untuk mempertahankan nilai lama.")
    nama = input_text("Nama", max_len=100, default=data["name"])
    phone = input_phone(default=data["phone_number"], exclude_id=pelanggan_id)
    alamat = input_text("Alamat", required=False, max_len=255,
                        default=data["address"])
    execute(
        "UPDATE customers SET name = %s, phone_number = %s, address = %s "
        "WHERE id = %s",
        (nama, phone, alamat, pelanggan_id),
    )
    sukses("Data pelanggan diperbarui.")


# ---------- DELETE ----------
def hapus():
    print("\n=== Hapus Pelanggan ===")
    pelanggan_id = input_int("ID pelanggan", min_value=1)
    data = get_pelanggan(pelanggan_id)
    if data is None:
        galat("Pelanggan tidak ditemukan.")
        return
    if not konfirmasi(f"Hapus pelanggan '{data['name']}'?"):
        info("Dibatalkan.")
        return
    try:
        execute("DELETE FROM customers WHERE id = %s", (pelanggan_id,))
        sukses("Pelanggan dihapus.")
    except Error as e:
        if e.errno == errorcode.ER_ROW_IS_REFERENCED_2:
            galat("Tidak bisa dihapus: pelanggan masih punya transaksi.")
        else:
            raise


MENU = {
    "1": ("Lihat semua pelanggan", lihat_semua),
    "2": ("Cari pelanggan", cari),
    "3": ("Tambah pelanggan", tambah),
    "4": ("Ubah pelanggan", ubah),
    "5": ("Hapus pelanggan", hapus),
}


def menu_pelanggan():
    run_menu("KELOLA PELANGGAN", MENU)