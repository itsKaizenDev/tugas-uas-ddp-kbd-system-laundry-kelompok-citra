
from datetime import datetime, timedelta
import uuid

from src.database import query_pesanan as db_pesanan
from src.database import query_pelanggan as db_pelanggan
from src.database import query_layanan as db_layanan

def rupiah(angka):
    return "Rp {:,}".format(int(angka)).replace(",", ".")


def input_angka(pesan, minimum=0):

    while True:
        try:
            angka = int(input(pesan))

            if angka < minimum:
                print(f"Minimal nilai adalah {minimum}!")
                continue

            return angka

        except ValueError:
            print("Masukkan angka yang valid!")


def input_angka_opsional(pesan, nilai_lama):

    while True:

        nilai = input(pesan).strip()

        if nilai == "":
            return nilai_lama

        try:
            angka = int(nilai)

            if angka < 0:
                print("Nilai tidak boleh negatif!")
                continue

            return angka

        except ValueError:
            print("Masukkan angka yang valid!")

def pilih_customer():

    customers = db_pelanggan.semua_pelanggan()

    if not customers:
        print("\nData pelanggan belum tersedia!")
        return None

    print("\n" + "=" * 40)
    print("          DAFTAR PELANGGAN ")
    print("\n" + "=" * 40)

    for item in customers:

        print(
            f"ID: {item[0]} | "
            f"Nama: {item[1]} | "
            f"Telepon: {item[2] or '-'}"
        )

    customer_id = input_angka(
        "\nMasukkan ID pelanggan: ", 1
    )

    customer = db_pelanggan.cari_pelanggan(
        customer_id
    )

    if not customer:
        print("Pelanggan tidak ditemukan!")
        return None

    return customer

def pilih_layanan():

    services = db_layanan.semua_services()

    if not services:
        print("\nData layanan belum tersedia!")
        return None

    print("\n" + "=" * 40)
    print("         DAFTAR LAYANAN   ")
    print("\n" + "=" * 40)

    for item in services:

        print(
            f"ID: {item[0]} | "
            f"Kode: {item[1]} | "
            f"Nama: {item[2]} | "
            f"Harga: {rupiah(item[4])}/{item[3]}"
        )

    details = {}

    print("\nPilih layanan yang akan dimasukkan.")
    print("Masukkan 0 jika sudah selesai.")

    while True:

        service_id = input_angka(
            "\nID layanan (0 untuk selesai): ", 0
        )

        if service_id == 0:
            break

        service = next(
            (
                item for item in services
                if item[0] == service_id
            ),
            None
        )

        if not service:
            print("Layanan tidak ditemukan!")
            continue

        quantity = input_angka(
            f"Jumlah {service[3]}: ", 1
        )

        subtotal = quantity * service[4]

        # Menggabungkan layanan yang sama
        if service_id in details:

            details[service_id]["quantity"] += quantity
            details[service_id]["subtotal"] += subtotal

        else:

            details[service_id] = {
                "service_id": service_id,
                "name": service[2],
                "unit": service[3],
                "quantity": quantity,
                "price": service[4],
                "subtotal": subtotal,
                "estimated_hours": service[5]
            }

        print(f"{service[2]} berhasil ditambahkan.")

    if not details:
        print("Pesanan harus memiliki minimal satu layanan!")
        return None

    return list(details.values())

def hitung_subtotal(details):

    return sum(
        item["subtotal"]
        for item in details
    )


def hitung_estimasi(details):

    jam = max(
        (
            item["estimated_hours"] or 0
            for item in details
        ),
        default=0
    )

    if jam > 0:
        return datetime.now() + timedelta(hours=jam)

    return None


def menu_pesanan():

    while True:

        print("\n" + "=" * 40)
        print()
        print("          SISTEM LAUNDRY         ")
        print("           MENU PESANAN          ")
        print("\n" + "=" * 40)
        print ("\n" + "-" * 40)
        print()
        print("1. Tambah Pesanan")
        print("2. Lihat Pesanan")
        print("3. Ubah Pesanan")
        print("4. Hapus Pesanan")
        print("5. Kembali ke Menu Utama")
        print ("\n"+ "-" * 40)
        print()

        pilihan = input("Pilih menu: ").strip()

        if pilihan == "1":
            tambah_pesanan()

        elif pilihan == "2":
            lihat_pesanan()

        elif pilihan == "3":
            ubah_pesanan()

        elif pilihan == "4":
            hapus_pesanan()

        elif pilihan == "5":
            from src.menu import menu_utama
            menu_utama()

        else:
            print("Pilihan tidak valid!")

        input("\nTekan ENTER untuk melanjutkan...")

def tambah_pesanan():

    print("\n" + "=" * 40)
    print()
    print("          TAMBAH PESANAN     ")
    print("\n" + "=" * 40)

    try:

        # Memilih pelanggan
        customer = pilih_customer()

        if not customer:
            return

        # Memilih layanan
        details = pilih_layanan()

        if not details:
            return

        # Menghitung subtotal
        subtotal = hitung_subtotal(details)

        print("\n" + "=" * 40)
        print()
        print("        RINCIAN PESANAN     ")
        print("\n" + "=" * 40)

        for item in details:

            print(
                f"{item['name']} | "
                f"{item['quantity']} {item['unit']} | "
                f"{rupiah(item['subtotal'])}"
            )

        print("-----------------------------------")
        print("Subtotal:", rupiah(subtotal))

        # Input diskon
        while True:

            discount = input_angka(
                "Diskon: Rp ", 0
            )

            if discount <= subtotal:
                break

            print("Diskon tidak boleh melebihi subtotal!")

        grand_total = subtotal - discount

        print("Grand Total:", rupiah(grand_total))

        # Input pembayaran
        paid_amount = input_angka(
            "Jumlah pembayaran: Rp ", 0
        )

        change_amount = max(
            paid_amount - grand_total, 0
        )

        print("Kembalian:", rupiah(change_amount))

        # Input catatan
        notes = input("Catatan: ").strip()

        # Membuat kode pesanan otomatis
        now = datetime.now()

        code = (
            "ORD-"
            + now.strftime("%Y%m%d%H%M%S")
            + "-"
            + uuid.uuid4().hex[:8].upper()
        )

        # Menghitung estimasi selesai
        estimated_done_at = hitung_estimasi(details)

        # Menyimpan pesanan ke database
        order_id = db_pesanan.tambah(
            customer_id=customer[0],
            code=code,
            tanggal=now,
            subtotal=subtotal,
            discount=discount,
            grand_total=grand_total,
            paid_amount=paid_amount,
            change_amount=change_amount,
            estimated_done_at=estimated_done_at,
            notes=notes or None,
            details=details
        )

        print("\n" + "=" * 40)
        print()
        print("         PESANAN BERHASIL DITAMBAHKAN!           ")
        print("\n" + "=" * 40)

        print("ID Pesanan      :", order_id)
        print("Kode            :", code)
        print("Customer        :", customer[1])
        print("Subtotal        :", rupiah(subtotal))
        print("Diskon          :", rupiah(discount))
        print("Grand Total     :", rupiah(grand_total))
        print("Dibayar         :", rupiah(paid_amount))
        print("Kembalian       :", rupiah(change_amount))
        print("Estimasi Selesai:", estimated_done_at or "-")
        print("Catatan         :", notes or "-")

    except Exception as e:
        print("\nGagal menambahkan pesanan:", e)

def lihat_pesanan():

    print("\n" + "=" * 40)
    print()
    print("         DATA PESANAN            ")
    print("\n" + "=" * 40)

    try:

        orders = db_pesanan.semua_pesanan()

        if not orders:
            print("Belum ada data pesanan!")
            return

        for order in orders:

            print("\n" + "=" * 40)
            print("ID Pesanan :", order[0])
            print("Kode       :", order[1])
            print("Tanggal    :", order[2])
            print("Customer   :", order[3])
            print("Telepon    :", order[4] or "-")

            print("\n" + "=" * 40)
            print()
            print("         DETAIL LAYANAN          ")
            print("\n" + "=" * 40)

            details = db_pesanan.detail_pesanan(
                order[0]
            )

            if not details:
                print("Tidak ada detail layanan.")

            for item in details:

                print(
                    f"{item[3]} | "
                    f"{item[5]} {item[4]} | "
                    f"{rupiah(item[7])}"
                )


            print("\n" + "=" * 40)
            print()
            print("         PEMBAYARAN           ")
            print("\n" + "=" * 40)

            print("Subtotal   :", rupiah(order[5]))
            print("Diskon     :", rupiah(order[6]))
            print("Grand Total:", rupiah(order[7]))
            print("Dibayar    :", rupiah(order[8]))
            print("Kembalian  :", rupiah(order[9]))

            print("\n" + "=" * 40)
            print()
            print("         STATUS          ")
            print("\n" + "=" * 40)

            print("Estimasi Selesai:", order[10] or "-")
            print("Selesai Aktual  :", order[11] or "-")
            print("Catatan         :", order[12] or "-")

        print("\n" + "=" * 40)

    except Exception as e:
        print("Gagal mengambil data pesanan:", e)

def ubah_pesanan():

    print("\n" + "=" * 40)
    print()
    print("         UBAH PESANAN         ")
    print("\n" + "=" * 40)
    try:

        order_id = input_angka(
            "Masukkan ID pesanan: ", 1
        )

        order = db_pesanan.cari_pesanan(order_id)

        if not order:
            print("Pesanan tidak ditemukan!")
            return

        print("\nKode Pesanan:", order[2])
        print("Customer    :", order[12])
        print("Grand Total :", rupiah(order[6]))

        # Mengganti customer
        ganti_customer = input(
            "\nGanti customer? (y/n): "
        ).lower().strip()

        customer_id = order[1]

        if ganti_customer == "y":

            customer = pilih_customer()

            if not customer:
                return

            customer_id = customer[0]

        # Menampilkan layanan lama
        print("\n" + "=" * 40)
        print()
        print("         DETAIL LAYANAN SAAT INI          ")
        print("\n" + "=" * 40)

        old_details = db_pesanan.detail_pesanan(order_id)

        for item in old_details:

            print(
                f"{item[3]} | "
                f"{item[5]} {item[4]} | "
                f"{rupiah(item[7])}"
            )

        # Pilihan mengganti layanan
        ganti_layanan = input(
            "\nGanti daftar layanan? (y/n): "
        ).lower().strip()

        new_details = None

        if ganti_layanan == "y":

            new_details = pilih_layanan()

            if not new_details:
                return

            subtotal = hitung_subtotal(new_details)

            estimated_done_at = hitung_estimasi(
                new_details
            )

        else:

            subtotal = order[4]
            estimated_done_at = order[9]

        # Mengubah diskon
        print("\nSubtotal:", rupiah(subtotal))

        discount = input_angka_opsional(
            f"Diskon baru [{order[5]}]: ",
            order[5]
        )

        if discount > subtotal:
            print("Diskon tidak boleh melebihi subtotal!")
            return

        grand_total = subtotal - discount

        # Mengubah pembayaran
        paid_amount = input_angka_opsional(
            f"Pembayaran baru [{order[7]}]: ",
            order[7]
        )

        change_amount = max(
            paid_amount - grand_total, 0
        )

        # Mengubah catatan
        notes_input = input(
            "\nCatatan baru "
            "(Enter=pertahankan, -=kosongkan): "
        ).strip()

        if notes_input == "":
            notes = order[11]

        elif notes_input == "-":
            notes = None

        else:
            notes = notes_input

        # Konfirmasi perubahan
        print("\n" + "=" * 40)
        print()
        print("         KONFIRMASI           ")
        print("\n" + "=" * 40)

        print("Subtotal   :", rupiah(subtotal))
        print("Diskon     :", rupiah(discount))
        print("Grand Total:", rupiah(grand_total))
        print("Dibayar    :", rupiah(paid_amount))
        print("Kembalian  :", rupiah(change_amount))
        print("Estimasi   :", estimated_done_at or "-")

        konfirmasi = input(
            "\nSimpan perubahan? (y/n): "
        ).lower().strip()

        if konfirmasi != "y":
            print("Perubahan dibatalkan.")
            return

        # Simpan perubahan ke database
        db_pesanan.ubah(
            order_id=order_id,
            customer_id=customer_id,
            subtotal=subtotal,
            discount=discount,
            grand_total=grand_total,
            paid_amount=paid_amount,
            change_amount=change_amount,
            estimated_done_at=estimated_done_at,
            notes=notes,
            details=new_details
        )

        print("\nPesanan berhasil diperbarui!")

    except Exception as e:
        print("Gagal mengubah pesanan:", e)

def hapus_pesanan():

    print("\n" + "=" * 40)
    print()
    print("         HAPUS PESANAN           ")
    print("\n" + "=" * 40)

    try:

        order_id = input_angka(
            "Masukkan ID pesanan: ", 1
        )

        order = db_pesanan.cari_pesanan(order_id)

        if not order:
            print("Pesanan tidak ditemukan!")
            return

        print("\nKode Pesanan:", order[2])
        print("Customer    :", order[12])
        print("Grand Total :", rupiah(order[6]))

        konfirmasi = input(
            "\nYakin ingin menghapus pesanan? (y/n): "
        ).lower().strip()

        if konfirmasi != "y":
            print("Penghapusan dibatalkan.")
            return

        db_pesanan.hapus(order_id)

        print("\nPesanan berhasil dihapus!")

    except Exception as e:
        print("Gagal menghapus pesanan:", e)


