from datetime import datetime
import uuid

from rich.console import Console, Group
from rich.markup import escape
from rich.panel import Panel
from rich.prompt import Confirm, Prompt
from rich.table import Table

from src.database import query_pesanan as db_pesanan
from src.database import query_pelanggan as db_pelanggan
from src.database import query_layanan as db_layanan
from src.logika import (TIPE_LAYANAN, jumlah_ditagih, hitung_subtotal,
                        hitung_diskon, hitung_estimasi)

console = Console()


def rupiah(angka):
    return "Rp {:,}".format(int(angka)).replace(",", ".")


def input_angka(pesan, minimum=0):
    while True:
        isi = Prompt.ask(pesan, default="", show_default=False, console=console).strip()
        try:
            angka = int(isi)

            if angka < minimum:
                console.print(f"[bold red]! Minimal nilai adalah {minimum}![/]")
                continue

            return angka

        except ValueError:
            console.print("[bold red]! Masukkan angka yang valid![/]")


def input_angka_opsional(pesan, nilai_lama):
    while True:
        nilai = Prompt.ask(pesan, default="", show_default=False, console=console).strip()

        if nilai == "":
            return nilai_lama

        try:
            angka = int(nilai)

            if angka < 0:
                console.print("[bold red]! Nilai tidak boleh negatif![/]")
                continue

            return angka

        except ValueError:
            console.print("[bold red]! Masukkan angka yang valid![/]")


def pilih_customer():
    customers = db_pelanggan.semua_pelanggan()

    if not customers:
        console.print("\n[yellow]Data pelanggan belum tersedia![/]")
        return None

    console.print()
    console.rule("[bold cyan]DAFTAR PELANGGAN[/]")

    table = Table(title="Daftar Pelanggan", header_style="bold cyan")
    table.add_column("ID", justify="right", style="cyan")
    table.add_column("Nama")
    table.add_column("Telepon")

    for item in customers:
        table.add_row(
            str(item[0]),
            escape(str(item[1])),
            escape(str(item[2] or "-")),
        )

    console.print(table)

    customer_id = input_angka("Masukkan ID pelanggan", 1)
    customer = db_pelanggan.cari_pelanggan(customer_id)

    if not customer:
        console.print("[bold red]! Pelanggan tidak ditemukan![/]")
        return None

    return customer


def pilih_tipe():
    pilihan = Prompt.ask(
        "Jenis layanan (1 = Reguler, 2 = Express)",
        choices=["1", "2"],
        console=console,
    )
    return TIPE_LAYANAN[int(pilihan) - 1]


def pilih_layanan():
    tipe = pilih_tipe()

    # hanya layanan sesuai jenis yang dipilih
    services = [
        item for item in db_layanan.semua_services()
        if item[6].lower() == tipe
    ]

    if not services:
        console.print(f"\n[yellow]Belum ada layanan {tipe}![/]")
        return None

    console.print()
    console.rule(f"[bold cyan]DAFTAR LAYANAN {tipe.upper()}[/]")

    table = Table(title=f"Layanan {tipe.capitalize()}", header_style="bold cyan")
    table.add_column("ID", justify="right", style="cyan")
    table.add_column("Kode")
    table.add_column("Nama")
    table.add_column("Harga", justify="right")

    for item in services:
        table.add_row(
            str(item[0]),
            escape(str(item[1])),
            escape(str(item[2])),
            f"{rupiah(item[4])}/{escape(str(item[3]))}",
        )

    console.print(table)

    details = {}

    console.print("\n[bold]Pilih layanan yang akan dimasukkan.[/]")
    console.print("[dim]Masukkan 0 jika sudah selesai.[/]")

    while True:
        service_id = input_angka("ID layanan (0 untuk selesai)", 0)

        if service_id == 0:
            break

        service = next(
            (item for item in services if item[0] == service_id),
            None,
        )

        if not service:
            console.print("[bold red]! Layanan tidak ditemukan![/]")
            continue

        jumlah = input_angka(f"Jumlah {escape(str(service[3]))}", 1)

        # Menggabungkan layanan yang sama
        if service_id in details:
            jumlah += details[service_id]["quantity"]

        # Cucian kiloan minimal ditagih 2 kg (aturan ada di logika.py)
        quantity = jumlah_ditagih(jumlah, service[3])

        if quantity > jumlah:
            console.print(f"[yellow]Minimal {quantity} kg, ditagih {quantity} kg.[/]")

        details[service_id] = {
            "service_id": service_id,
            "name": service[2],
            "unit": service[3],
            "quantity": quantity,
            "price": service[4],
            "subtotal": quantity * service[4],
            "estimated_hours": service[5],
        }

        console.print(f"[green]{escape(str(service[2]))} berhasil ditambahkan.[/]")

    if not details:
        console.print("[bold red]! Pesanan harus memiliki minimal satu layanan![/]")
        return None

    return list(details.values())


def menu_pesanan():
    while True:
        console.print()
        console.rule("[bold cyan]MENU PESANAN[/]")

        console.print(Panel.fit(
            "[1] Tambah Pesanan\n"
            "[2] Lihat Pesanan\n"
            "[3] Ubah Pesanan\n"
            "[4] Hapus Pesanan\n"
            "[5] Tandai Selesai\n"
            "[0] Kembali ke Menu Utama",
            title="[bold]Pilih Menu[/]",
            border_style="cyan",
        ))

        pilihan = Prompt.ask(
            "Pilih menu",
            choices=["1", "2", "3", "4", "5", "0"],
            console=console,
        )

        if pilihan == "1":
            tambah_pesanan()

        elif pilihan == "2":
            lihat_pesanan()

        elif pilihan == "3":
            ubah_pesanan()

        elif pilihan == "4":
            hapus_pesanan()

        elif pilihan == "5":
            tandai_selesai()

        elif pilihan == "0":
            from src.menu import menu_utama
            menu_utama()

        else:
            console.print("[bold red]Pilihan tidak valid![/]")

        console.input("\n[dim]Tekan ENTER untuk melanjutkan...[/]")


def tambah_pesanan():
    console.print()
    console.rule("[bold cyan]TAMBAH PESANAN[/]")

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

        console.print()
        console.rule("[bold cyan]RINCIAN PESANAN[/]")

        table = Table(title="Rincian Layanan", header_style="bold cyan")
        table.add_column("Layanan")
        table.add_column("Jumlah", justify="right")
        table.add_column("Subtotal", justify="right")

        for item in details:
            table.add_row(
                escape(str(item["name"])),
                f"{item['quantity']} {escape(str(item['unit']))}",
                rupiah(item["subtotal"]),
            )

        console.print(table)
        console.print(f"[bold]Subtotal:[/] [cyan]{rupiah(subtotal)}[/]")

        # Diskon otomatis: berat di atas 10 kg dapat 15% (aturan ada di logika.py)
        discount = hitung_diskon(details)
        grand_total = subtotal - discount

        console.print(f"[bold]Diskon:[/] [cyan]{rupiah(discount)}[/]")
        console.print(f"[bold]Grand Total:[/] [cyan]{rupiah(grand_total)}[/]")

        # Input pembayaran
        paid_amount = input_angka("Jumlah pembayaran (Rp)", 0)

        change_amount = max(paid_amount - grand_total, 0)
        console.print(f"[bold]Kembalian:[/] [green]{rupiah(change_amount)}[/]")

        # Input catatan
        notes = Prompt.ask("Catatan", default="", show_default=False, console=console).strip()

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
            details=details,
        )

        console.print()
        console.print(Panel.fit(
            f"ID Pesanan       : [cyan]{order_id}[/]\n"
            f"Kode             : {escape(code)}\n"
            f"Customer         : {escape(str(customer[1]))}\n"
            f"Subtotal         : {rupiah(subtotal)}\n"
            f"Diskon           : {rupiah(discount)}\n"
            f"Grand Total      : [bold]{rupiah(grand_total)}[/]\n"
            f"Dibayar          : {rupiah(paid_amount)}\n"
            f"Kembalian        : {rupiah(change_amount)}\n"
            f"Estimasi Selesai : {estimated_done_at or '-'}\n"
            f"Catatan          : {escape(notes) if notes else '-'}",
            title="[bold green]PESANAN BERHASIL DITAMBAHKAN![/]",
            border_style="green",
        ))

    except Exception as e:
        console.print(f"\n[bold red]! Gagal menambahkan pesanan: {escape(str(e))}[/]")


def lihat_pesanan():
    console.print()
    console.rule("[bold cyan]DATA PESANAN[/]")

    try:
        orders = db_pesanan.semua_pesanan()

        if not orders:
            console.print("[yellow]Belum ada data pesanan![/]")
            return

        for order in orders:
            info_umum = (
                f"[bold]ID Pesanan :[/] {order[0]}\n"
                f"[bold]Kode       :[/] {escape(str(order[1]))}\n"
                f"[bold]Tanggal    :[/] {escape(str(order[2]))}\n"
                f"[bold]Customer   :[/] {escape(str(order[3]))}\n"
                f"[bold]Telepon    :[/] {escape(str(order[4] or '-'))}"
            )

            details = db_pesanan.detail_pesanan(order[0])

            if not details:
                bagian_detail = "[dim]Tidak ada detail layanan.[/]"
            else:
                detail_table = Table(title="Detail Layanan", header_style="bold cyan")
                detail_table.add_column("Layanan")
                detail_table.add_column("Jumlah", justify="right")
                detail_table.add_column("Subtotal", justify="right")

                for item in details:
                    detail_table.add_row(
                        escape(str(item[3])),
                        f"{item[5]} {escape(str(item[4]))}",
                        rupiah(item[7]),
                    )

                bagian_detail = detail_table

            pembayaran = (
                f"[bold cyan]Pembayaran[/]\n"
                f"Subtotal    : {rupiah(order[5])}\n"
                f"Diskon      : {rupiah(order[6])}\n"
                f"Grand Total : [bold]{rupiah(order[7])}[/]\n"
                f"Dibayar     : {rupiah(order[8])}\n"
                f"Kembalian   : {rupiah(order[9])}"
            )

            status = (
                f"[bold cyan]Status[/]\n"
                f"Estimasi Selesai : {escape(str(order[10] or '-'))}\n"
                f"Selesai Aktual   : {escape(str(order[11] or '-'))}\n"
                f"Catatan          : {escape(str(order[12] or '-'))}"
            )

            console.print(Panel(
                Group(info_umum, bagian_detail, pembayaran, status),
                title=f"[bold cyan]Pesanan #{order[0]} - {escape(str(order[1]))}[/]",
                border_style="cyan",
            ))

    except Exception as e:
        console.print(f"[bold red]! Gagal mengambil data pesanan: {escape(str(e))}[/]")


def ubah_pesanan():
    console.print()
    console.rule("[bold cyan]UBAH PESANAN[/]")

    try:
        order_id = input_angka("Masukkan ID pesanan", 1)
        order = db_pesanan.cari_pesanan(order_id)

        if not order:
            console.print("[bold red]! Pesanan tidak ditemukan![/]")
            return

        console.print(Panel.fit(
            f"Kode Pesanan : {escape(str(order[2]))}\n"
            f"Customer     : {escape(str(order[12]))}\n"
            f"Grand Total  : {rupiah(order[6])}",
            title="[bold]Data Pesanan[/]",
            border_style="cyan",
        ))

        # Mengganti customer
        customer_id = order[1]
        if Confirm.ask("Ganti customer?", console=console):
            customer = pilih_customer()
            if not customer:
                return
            customer_id = customer[0]

        # Menampilkan layanan lama
        old_details = db_pesanan.detail_pesanan(order_id)

        detail_table = Table(title="Detail Layanan Saat Ini", header_style="bold cyan")
        detail_table.add_column("Layanan")
        detail_table.add_column("Jumlah", justify="right")
        detail_table.add_column("Subtotal", justify="right")

        for item in old_details:
            detail_table.add_row(
                escape(str(item[3])),
                f"{item[5]} {escape(str(item[4]))}",
                rupiah(item[7]),
            )

        console.print(detail_table)

        # Pilihan mengganti layanan
        new_details = None
        if Confirm.ask("Ganti daftar layanan?", console=console):
            new_details = pilih_layanan()
            if not new_details:
                return

            subtotal = hitung_subtotal(new_details)
            estimated_done_at = hitung_estimasi(new_details)
        else:
            subtotal = order[4]
            estimated_done_at = order[9]

        # Diskon dihitung ulang otomatis hanya jika layanan diganti
        discount = order[5]
        if new_details:
            discount = hitung_diskon(new_details)

        grand_total = subtotal - discount

        console.print(f"\n[bold]Subtotal:[/] [cyan]{rupiah(subtotal)}[/]")
        console.print(f"[bold]Diskon:[/] [cyan]{rupiah(discount)}[/]")

        # Mengubah pembayaran
        paid_amount = input_angka_opsional(
            f"Pembayaran baru \\[{order[7]}]",
            order[7],
        )

        change_amount = max(paid_amount - grand_total, 0)

        # Mengubah catatan
        notes_input = Prompt.ask(
            "Catatan baru (Enter=pertahankan, -=kosongkan)",
            default="",
            show_default=False,
            console=console,
        ).strip()

        if notes_input == "":
            notes = order[11]
        elif notes_input == "-":
            notes = None
        else:
            notes = notes_input

        # Konfirmasi perubahan
        console.print()
        console.print(Panel.fit(
            f"Subtotal    : {rupiah(subtotal)}\n"
            f"Diskon      : {rupiah(discount)}\n"
            f"Grand Total : [bold]{rupiah(grand_total)}[/]\n"
            f"Dibayar     : {rupiah(paid_amount)}\n"
            f"Kembalian   : {rupiah(change_amount)}\n"
            f"Estimasi    : {estimated_done_at or '-'}",
            title="[bold]Konfirmasi Perubahan[/]",
            border_style="yellow",
        ))

        if not Confirm.ask("Simpan perubahan?", console=console):
            console.print("[yellow]Perubahan dibatalkan.[/]")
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
            details=new_details,
        )

        console.print("\n[bold green]Pesanan berhasil diperbarui![/]")

    except Exception as e:
        console.print(f"[bold red]! Gagal mengubah pesanan: {escape(str(e))}[/]")


def tandai_selesai():
    console.print()
    console.rule("[bold cyan]TANDAI SELESAI[/]")

    order_id = input_angka("Masukkan ID pesanan", 1)

    try:
        if db_pesanan.tandai_selesai(order_id):
            console.print("[bold green]Pesanan ditandai selesai.[/]")
        else:
            console.print("[yellow]Pesanan tidak ada atau sudah selesai.[/]")

    except db_pesanan.DatabaseError as e:
        console.print(f"[bold red]! Gagal menandai pesanan: {escape(str(e))}[/]")


def hapus_pesanan():
    console.print()
    console.rule("[bold cyan]HAPUS PESANAN[/]")

    try:
        order_id = input_angka("Masukkan ID pesanan", 1)
        order = db_pesanan.cari_pesanan(order_id)

        if not order:
            console.print("[bold red]! Pesanan tidak ditemukan![/]")
            return

        console.print(Panel.fit(
            f"Kode Pesanan : {escape(str(order[2]))}\n"
            f"Customer     : {escape(str(order[12]))}\n"
            f"Grand Total  : {rupiah(order[6])}",
            title="[bold]Detail Pesanan[/]",
            border_style="red",
        ))

        if not Confirm.ask("Yakin ingin menghapus pesanan?", console=console):
            console.print("[yellow]Penghapusan dibatalkan.[/]")
            return

        db_pesanan.hapus(order_id)
        console.print("\n[bold green]Pesanan berhasil dihapus![/]")

    except Exception as e:
        console.print(f"[bold red]! Gagal menghapus pesanan: {escape(str(e))}[/]")

