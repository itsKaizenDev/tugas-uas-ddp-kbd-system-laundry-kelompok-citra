from src.database import query_layanan as query
from src.database.query_layanan import DatabaseError

MAKS_CODE = 50
MAKS_NAMA = 100
MAKS_UNIT = 30

def input_teks(label, maks):
    while True:
        isi = input(label).strip()

        if not isi:
            print ("Tidak boleh kosong!")
            continue

        if len(isi) > maks:
            print(f"maksimal {maks} karakter!")
            continue
        return isi

    
def input_angka(label, minimum=0, boleh_kosong=False):
        while True:
            isi = input(label).strip()

            if not isi and boleh_kosong:
                return None

            if not isi.isdigit():
                print("Masukan angka yang valid!")
                continue

            angka = int(isi)

            if angka < minimum:
                print(f"Masukan angka minimal {minimum}!")
                continue

            return angka

def input_ubah_teks(label, lama, maks, huruf_besar=False):
        while True:
            isi = input(f"{label} [{lama}]: (Enter = tetap): ").strip()

            if not isi:
                return lama

            if len(isi) > maks:
                print(f"maksimal {maks} karakter!")
                continue

            if huruf_besar:
                isi = isi.upper()
            return isi


def input_ubah_angka(label, lama, minimum=0, boleh_kosong=False):
        tampilan = lama if lama is not None else "-"

        while True:
            if boleh_kosong:
                petunjuk = "Enter = tetap, - = kosongkan"
            else:
                petunjuk = "Enter = tetap"

            isi = input(f"{label} [{tampilan}]: ({petunjuk}): ").strip()

            if not isi:
                return lama

            if isi == "-" and boleh_kosong:
                return None

            if not isi.isdigit():
                print("Masukan angka yang valid!")
                continue

            angka = int(isi)

            if angka < minimum:
                print(f"Masukan angka minimal {minimum}!")
                continue

            return angka

def tampilkan_daftar():
    data = query.semua_services()

    print("\n" + "=" * 95)
    print("                         DAFTAR LAYANAN")
    print("=" * 95)

    print(
        f"{'ID':<5}"
        f"{'Kode':<12}"
        f"{'Nama Layanan':<25}"
        f"{'Satuan':<12}"
        f"{'Harga':<20}"
        f"{'Estimasi':<15}"
    )

    print("-" * 95)

    if not data:
        print("Belum ada layanan.")
    else:
        for id_, code, name, unit, harga, jam in data:

            harga_format = f"Rp {harga:,}".replace(",", ".")
            jam_format = f"{jam} jam" if jam is not None else "-"

            print(
                f"{id_:<5}"
                f"{code:<12}"
                f"{name[:24]:<25}"
                f"{unit:<12}"
                f"{harga_format:<20}"
                f"{jam_format:<15}"
            )

    print("=" * 95)
    print(f"Total layanan: {len(data)}")

    return len(data)


def menu_layanan():
    print("\n" + "=" * 40)
    print()
    print("         SISTEM LAUNDRY ")
    print("         Menu Layanan ")
    print()
    print("=" * 40)
    print()
    print("-" * 40)
    print()
    print("1. tambah layanan")
    print("2. lihat layanan")
    print("3. ubah layanan")
    print("4. hapus layanan")
    print("5. kembali ke menu utama")
    print()
    print("-" * 40)

    
    pilihan = input("Pilih menu: ")

    if pilihan == "1":
        print("\n" + "=" * 40)
        print("        SISTEM LAUNDRY ")
        print("        Tambah Layanan ")
        print("=" * 40)
        print()

        code = input_teks (
            f"{'kode layanan':<25}: ", MAKS_CODE
        ).upper()

        name = input_teks (
            f"{'nama layanan':<25}: ", MAKS_NAMA
        )

        unit = input_teks (
            f"{'satuan layanan':<25}: ", MAKS_UNIT)

        price_per_unit = input_angka (
            f"{'harga per satuan':<25}: ", minimum=0
        )

        estimated_hours = input_angka (
            f"{'estimasi waktu (jam)':<25}: ", minimum=1, boleh_kosong=False
        )

        try:
            id_baru = query.tambah(code, name, unit, price_per_unit, estimated_hours)

            print(f"\nLayanan berhasil di simpan !"
                  f"\n ID Layanan: {id_baru}")

        except DatabaseError as e:
            print(f"\nGagal menyimpan layanan: {e}")

            return


    elif pilihan == "2":
        print("\n" + "=" * 40)
        print("        SISTEM LAUNDRY ")
        print("        Daftar Layanan ")
        print("=" * 40)
        print()

        try:
            tampilkan_daftar()

        except DatabaseError as e:
            print(f"\nGagal menampilkan daftar layanan: {e}")

            return

    elif pilihan == "3":
        print("\n" + "=" * 40)
        print()
        print("        SISTEM LAUNDRY")
        print("          UBAH LAYANAN")
        print("=" * 40)
        print()

        try:
            if tampilkan_daftar() == 0:
                return

            teks = input("Masukkan ID: ").strip()

            if not teks:
                print("Dibatalkan.")
                return

            if not teks.isdigit():
                print("ID harus berupa angka.")
                return

            id_layanan = int(teks)

            data = query.cari_layanan(id_layanan)

            if not data:
                print("ID Layanan tidak ditemukan.")
                return

            _, code_lama, name_lama, unit_lama, harga_lama, jam_lama = data

            print(f"\nMengubah layanan ID {id_layanan}:")

            code = input_ubah_teks(
                "Kode layanan", code_lama, MAKS_CODE,
                huruf_besar=True
            )

            name = input_ubah_teks(
                "Nama layanan", name_lama, MAKS_NAMA
            )

            unit = input_ubah_teks(
                "Satuan", unit_lama, MAKS_UNIT
            )

            price_per_unit = input_ubah_angka(
                "Harga per satuan", harga_lama,
                minimum=0
            )

            estimated_hours = input_ubah_angka(
                "Estimasi waktu (jam)",
                jam_lama,
                minimum=1,
                boleh_kosong=True
            )

            if (
                code, name, unit, price_per_unit, estimated_hours
            ) == (
                code_lama, name_lama, unit_lama,
                harga_lama, jam_lama
            ):
                print("\nTidak ada perubahan.")
                return

            query.ubah(
                id_layanan,
                code,
                name,
                unit,
                price_per_unit,
                estimated_hours
            )

            print("\nData layanan berhasil diperbarui.")

        except DatabaseError as e:
            print(f"\nGagal mengubah layanan: {e}")

        return


    elif pilihan == "4":
        print("\n" +    "=" * 40)
        print("         SISTEM LAUNDRY ")
        print("         Hapus Layanan ")
        print("=" * 40)
        print()

        try:
            if tampilkan_daftar() == 0:
                return

            teks = input(
                "\nID layanan yang dihapus (kosong = batal): "
            ).strip()

            if not teks:
                print("Dibatalkan.")
                return

            if not teks.isdigit():
                print("! ID harus berupa angka.")
                return

            id_layanan = int(teks)

            data = query.cari_layanan(id_layanan)

            if not data:
                print("! ID layanan tidak ditemukan.")
                return

            _, code, name, unit, harga, jam = data

            print("\nDetail layanan:")
            print(f"Kode       : {code}")
            print(f"Nama       : {name}")
            print(f"Satuan     : {unit}")
            print(f"Harga      : Rp {harga:,}".replace(",", "."))
            print(f"Estimasi   : {jam if jam is not None else '-'}")

            konfirmasi = input(
                "\nYakin hapus layanan ini? (y/n): "
            ).strip().lower()

            if konfirmasi not in ("y", "ya"):
                print("Dibatalkan.")
                return

            query.hapus(id_layanan)

            print("\nLayanan berhasil dihapus.")

        except DatabaseError as e:
            print(f"\n! Gagal menghapus layanan: {e}")

        return


    elif pilihan == "5":
        return

    else:
        print("Pilihan tidak valid!")
        return