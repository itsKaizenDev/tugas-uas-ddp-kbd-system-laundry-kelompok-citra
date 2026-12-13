from src.database import query_pelanggan as query
from src.database.query_pelanggan import DatabaseError

MAKS_NAMA = 100
MAKS_ALAMAT = 255
MAKS_TELEPON = 20


def tampilkan_daftar():
    """Cetak semua pelanggan dari database. Mengembalikan jumlahnya."""
    data = query.semua_pelanggan()

    print("-" * 78)
    print(f"{'ID':<5}{'Nama':<26}{'Telepon':<17}Alamat")
    print("-" * 78)
    if not data:
        print("(belum ada pelanggan)")
    for id_, nama, telp, alamat in data:
        print(f"{id_:<5}{nama[:25]:<26}{(telp or '-'):<17}{alamat or '-'}")
    print("-" * 78)
    return len(data)


def telepon_valid(teks):
    return all(c.isdigit() or c in "+- " for c in teks)


def input_baru(label, maks, wajib=False, telepon=False):
    """Input data baru. Kosong -> None (jika tidak wajib)."""
    while True:
        isi = input(label).strip()
        if not isi:
            if wajib:
                print("  ! Tidak boleh kosong.")
                continue
            return None
        if len(isi) > maks:
            print(f"  ! Maksimal {maks} karakter.")
            continue
        if telepon and not telepon_valid(isi):
            print("  ! Hanya boleh angka, +, - dan spasi.")
            continue
        return isi


def input_ubah(label, lama, maks, boleh_kosongkan=True, telepon=False):
    """Input saat mengubah data. Enter = tetap, '-' = kosongkan."""
    petunjuk = "Enter = tetap, - = kosongkan" if boleh_kosongkan else "Enter = tetap"
    while True:
        isi = input(f"{label} [{lama if lama else '-'}] ({petunjuk}): ").strip()
        if isi == "":
            return lama
        if isi == "-" and boleh_kosongkan:
            return None
        if len(isi) > maks:
            print(f"  ! Maksimal {maks} karakter.")
            continue
        if telepon and not telepon_valid(isi):
            print("  ! Hanya boleh angka, +, - dan spasi.")
            continue
        return isi


def menu_pelanggan():
    print("\n"+"=" * 40)
    print("         SISTEM LAUNDRY    ")
    print()
    print("         Menu Pelanggan      ")
    print("\n"+"=" * 40)

    print("\n"+"-" * 40)
    print()
    print("1. tambah pelanggan")
    print("2. lihat pelanggan")
    print("3. ubah pelanggan")
    print("4. hapus pelanggan")
    print("5. kembali ke menu utama")
    print("\n"+"-" * 40)
    print()
    pilihan = input("Pilih menu: ").strip()

    if pilihan == "1": #tambah pelanggan
        print("\n"+"=" * 40)
        print()
        print("       TAMBAH PELANGGAN ")
        print("\n"+"=" * 40)
        nama = input_baru(f"{'Nama pelanggan':<26}: ", MAKS_NAMA, wajib=True)
        alamat = input_baru(f"{'Alamat (boleh kosong)':<26}: ", MAKS_ALAMAT)
        telepon = input_baru(f"{'No. telepon (boleh kosong)':<26}: ", MAKS_TELEPON, telepon=True)

        try:
            ada = query.cari_duplikat(nama, telepon)
            if ada:
                print(f"\n! Pelanggan dengan nama dan telepon sama sudah ada (ID {ada}).")
                if input("Tetap tambahkan? (y/n): ").strip().lower() not in ("y", "ya"):
                    print("Dibatalkan.")
                    return

            id_baru = query.tambah(nama, telepon, alamat)
            print(f"\nPelanggan berhasil disimpan ke database (ID {id_baru}).")
        except DatabaseError as e:
            print(f"\n! Gagal menyimpan pelanggan: {e}")

    elif pilihan == "2":
        print("\n"+"=" * 40)
        print()
        print("       DAFTAR PELANGGAN    ")
        print("\n"+"=" * 40)
        try:
            tampilkan_daftar()
        except DatabaseError as e:
            print(f"\n! Gagal membaca data pelanggan: {e}")

    elif pilihan == "3":
        print("\n"+"=" * 40)
        print()
        print("       UBAH PELANGGAN    ")    #ubah pelanggan
        print("\n"+"=" * 40)
     
        try:
            if tampilkan_daftar() == 0:
                return

            teks = input("ID pelanggan yang diubah (kosong = batal): ").strip()
            if not teks:
                print("Dibatalkan.")
                return
            if not teks.isdigit():
                print("! ID harus berupa angka.")
                return
            id_pelanggan = int(teks)

            data = query.cari_pelanggan(id_pelanggan)
            if not data:
                print("! ID pelanggan tidak ditemukan.")
                return

            _, nama_lama, telp_lama, alamat_lama = data
            print(f"\nMengubah pelanggan ID {id_pelanggan}:")
            nama = input_ubah("Nama   ", nama_lama, MAKS_NAMA, boleh_kosongkan=False)
            alamat = input_ubah("Alamat ", alamat_lama, MAKS_ALAMAT)
            telepon = input_ubah("Telepon", telp_lama, MAKS_TELEPON, telepon=True)

            if (nama, telepon, alamat) == (nama_lama, telp_lama, alamat_lama):
                print("\nTidak ada perubahan.")
                return

            query.ubah(id_pelanggan, nama, telepon, alamat)
            print("\nData pelanggan berhasil diperbarui di database.")
        except DatabaseError as e:
            print(f"\n! Gagal mengubah pelanggan: {e}")
    
    elif pilihan == "4": #hapus pelanggan
        print("\n"+"=" * 40)
        print()
        print("       HAPUS PELANGGAN    ")
        print("\n"+"=" * 40)
        try:
            if tampilkan_daftar() == 0:
                return

            teks = input("ID pelanggan yang dihapus (kosong = batal): ").strip()
            if not teks:
                print("Dibatalkan.")
                return
            if not teks.isdigit():
                print("! ID harus berupa angka.")
                return
            id_pelanggan = int(teks)

            data = query.cari_pelanggan(id_pelanggan)
            if not data:
                print("! ID pelanggan tidak ditemukan.")
                return

            _, nama, telepon, alamat = data

            # pelanggan yang punya transaksi tidak boleh dihapus
            jumlah_order = query.jumlah_transaksi(id_pelanggan)
            if jumlah_order > 0:
                print(f"\n! {nama} memiliki {jumlah_order} transaksi, jadi tidak bisa dihapus")
                print("  (riwayat transaksi harus tetap tersimpan).")
                return

            print(f"\nPelanggan: {nama} | Telepon: {telepon or '-'} | Alamat: {alamat or '-'}")
            if input("Yakin hapus pelanggan ini? (y/n): ").strip().lower() not in ("y", "ya"):
                print("Dibatalkan.")
                return

            query.hapus(id_pelanggan)
            print("\nPelanggan berhasil dihapus dari database.")
        except DatabaseError as e:
            print(f"\n! Gagal menghapus pelanggan: {e}")

    elif pilihan == "5":
        from src.menu import menu_utama
        menu_utama()

    else:
        print("Pilihan tidak valid!")
