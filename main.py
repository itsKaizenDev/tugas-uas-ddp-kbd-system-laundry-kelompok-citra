from app import cek_koneksi
from src.menu import menu_utama


if __name__ == "__main__":

    if cek_koneksi():
        menu_utama()
    else:
        print("Aplikasi tidak dapat dijalankan karena database gagal terhubung.")
