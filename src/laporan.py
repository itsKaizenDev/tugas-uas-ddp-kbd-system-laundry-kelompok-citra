
from src.database import query_laporan as query
from src.database.query_laporan import DatabaseError

def format_rupiah(angka):
    return "Rp " + f"{angka:,}".replace(",", ".")

def menu_laporan():

    print("\n" + "=" * 40)
    print()
    print("          SISTEM LAUNDRY")
    print("           MENU LAPORAN")
    print()
    print("=" * 40)
    print()
    print("-" * 40)
    print()
    print("1. Laporan Transaksi")
    print("2. Laporan Pesanan")
    print("3. Kembali ke Menu Utama")
    print()
    print("-" * 40)

    pilihan = input("Pilih menu: ").strip()

    if pilihan == "1":
        laporan_transaksi()

    elif pilihan == "2":
        laporan_pesanan()

    elif pilihan == "3":
        from src.menu import menu_utama
        menu_utama()

    else:
        print("Pilihan tidak valid!")

def laporan_transaksi():

    print("\n" + "=" * 75)
    print("                         LAPORAN TRANSAKSI")
    print("=" * 75)

    try:
        data = query.semua_transaksi()

        if not data:
            print("Belum ada transaksi.")
            return

        print("\n" + "-" * 75)

        print(
            f"{'Hari':<18}"
            f"{'Jam':<15}"
            f"{'Nama Pelanggan':<25}"
            f"{'Total Harga':<17}"
        )

        print("-" * 75)

        for hari, jam, nama, total in data:

            print(
                f"{hari:<18}"
                f"{jam:<15}"
                f"{nama:<25}"
                f"{format_rupiah(total):<17}"
            )

        print("=" * 75)
        print(f"Total transaksi: {len(data)}")

    except DatabaseError as e:
        print(f"\nGagal menampilkan laporan transaksi: {e}")

    input("\nTekan Enter untuk kembali...")

def laporan_pesanan():

    print("\n" + "=" * 85)
    print("                           LAPORAN PESANAN")
    print("=" * 85)

    try:
        data = query.semua_pesanan()

        if not data:
            print("Belum ada pesanan.")
        else:
            print(
                f"{'ID':<8}"
                f"{'Nama Pelanggan':<25}"
                f"{'Kode Pesanan':<30} "
                f"{'Status':<20} "
            )

            print("-" * 85)

            for id_, nama, code, status in data:
                print(
                    f"{id_:<8}"
                    f"{nama[:24]:<25}"
                    f"{code:<30}"
                    f"{status:<20}"
                )

            print("=" * 85)
            print(f"Total pesanan: {len(data)}")

    except DatabaseError as e:
        print(f"\nGagal menampilkan laporan pesanan: {e}")

    input("\nTekan Enter untuk kembali...")

