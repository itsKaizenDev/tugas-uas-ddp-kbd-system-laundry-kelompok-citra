"""Titik masuk aplikasi TUI Laundry (MySQL)."""
from src.db import cek_koneksi
from src.menu import menu_utama


if __name__ == "__main__":
    cek_koneksi()  # pastikan MySQL bisa diakses
    menu_utama()
