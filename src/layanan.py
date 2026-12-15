from rich.console import Console
from rich.markup import escape
from rich.panel import Panel
from rich.prompt import Confirm, Prompt
from rich.table import Table

from src.database import query_layanan as query
from src.database.query_layanan import DatabaseError
from src.logika import TIPE_LAYANAN

MAKS_CODE = 50
MAKS_NAMA = 100
MAKS_UNIT = 30

console = Console()


def input_teks(label, maks):
    while True:
        isi = Prompt.ask(label, default="", show_default=False, console=console).strip()

        if not isi:
            console.print("[bold red]! Tidak boleh kosong![/]")
            continue

        if len(isi) > maks:
            console.print(f"[bold red]! Maksimal {maks} karakter![/]")
            continue
        return isi


def input_angka(label, minimum=0, boleh_kosong=False):
    while True:
        isi = Prompt.ask(label, default="", show_default=False, console=console).strip()

        if not isi and boleh_kosong:
            return None

        if not isi.isdigit():
            console.print("[bold red]! Masukkan angka yang valid![/]")
            continue

        angka = int(isi)

        if angka < minimum:
            console.print(f"[bold red]! Masukkan angka minimal {minimum}![/]")
            continue

        return angka


def input_ubah_teks(label, lama, maks, huruf_besar=False):
    tampilan = escape(str(lama))
    while True:
        isi = Prompt.ask(
            f"{label} \\[{tampilan}] (Enter = tetap)",
            default="",
            show_default=False,
            console=console,
        ).strip()

        if not isi:
            return lama

        if len(isi) > maks:
            console.print(f"[bold red]! Maksimal {maks} karakter![/]")
            continue

        if huruf_besar:
            isi = isi.upper()
        return isi


def input_ubah_angka(label, lama, minimum=0, boleh_kosong=False):
    tampilan = escape(str(lama)) if lama is not None else "-"
    petunjuk = "Enter = tetap, - = kosongkan" if boleh_kosong else "Enter = tetap"

    while True:
        isi = Prompt.ask(
            f"{label} \\[{tampilan}] ({petunjuk})",
            default="",
            show_default=False,
            console=console,
        ).strip()

        if not isi:
            return lama

        if isi == "-" and boleh_kosong:
            return None

        if not isi.isdigit():
            console.print("[bold red]! Masukkan angka yang valid![/]")
            continue

        angka = int(isi)

        if angka < minimum:
            console.print(f"[bold red]! Masukkan angka minimal {minimum}![/]")
            continue

        return angka


def input_tipe(lama=None):
    while True:
        isi = Prompt.ask(
            f"Tipe ({'/'.join(TIPE_LAYANAN)}) \\[{lama or '-'}]",
            default="",
            show_default=False,
            console=console,
        ).strip().lower() or lama

        if isi in TIPE_LAYANAN:
            return isi

        console.print("[bold red]! Ketik regular atau express![/]")


def tampilkan_daftar():
    data = query.semua_services()

    if not data:
        console.print("[yellow]Belum ada layanan.[/]")
        console.print("[dim]Total layanan: 0[/]")
        return 0

    table = Table(
        title="Daftar Layanan",
        header_style="bold cyan",
        caption=f"Total layanan: {len(data)}",
    )
    table.add_column("ID", justify="right", style="cyan")
    table.add_column("Kode")
    table.add_column("Nama Layanan")
    table.add_column("Satuan")
    table.add_column("Harga", justify="right")
    table.add_column("Estimasi")
    table.add_column("Tipe")

    for id_, code, name, unit, harga, jam, tipe in data:
        harga_format = f"Rp {harga:,}".replace(",", ".")
        jam_format = f"{jam} jam" if jam is not None else "-"
        table.add_row(
            str(id_),
            escape(code),
            escape(name),
            escape(unit),
            harga_format,
            jam_format,
            escape(tipe),
        )

    console.print(table)
    return len(data)


def menu_layanan():
    console.print()
    console.rule("[bold cyan]MENU LAYANAN[/]")

    console.print(Panel.fit(
        "[1] Tambah Layanan\n"
        "[2] Lihat Layanan\n"
        "[3] Ubah Layanan\n"
        "[4] Hapus Layanan\n"
        "[0] Kembali ke Menu Utama",
        title="[bold]Pilih Menu[/]",
        border_style="cyan",
    ))

    pilihan = Prompt.ask(
        "Pilih menu",
        choices=["1", "2", "3", "4", "0"],
        console=console,
    )

    if pilihan == "1":
        console.print()
        console.rule("[bold cyan]TAMBAH LAYANAN[/]")

        code = input_teks("Kode layanan", MAKS_CODE).upper()
        name = input_teks("Nama layanan", MAKS_NAMA)
        unit = input_teks("Satuan layanan", MAKS_UNIT)
        price_per_unit = input_angka("Harga per satuan", minimum=0)
        estimated_hours = input_angka("Estimasi waktu (jam)", minimum=1, boleh_kosong=False)
        tipe = input_tipe()

        try:
            id_baru = query.tambah(code, name, unit, price_per_unit, estimated_hours, tipe)
            console.print(
                f"\n[bold green]Layanan berhasil disimpan![/]\n"
                f"ID Layanan: [cyan]{id_baru}[/]"
            )
        except DatabaseError as e:
            console.print(f"\n[bold red]! Gagal menyimpan layanan: {escape(str(e))}[/]")
            return

    elif pilihan == "2":
        console.print()
        console.rule("[bold cyan]DAFTAR LAYANAN[/]")

        try:
            tampilkan_daftar()
        except DatabaseError as e:
            console.print(f"\n[bold red]! Gagal menampilkan daftar layanan: {escape(str(e))}[/]")
            return

    elif pilihan == "3":
        console.print()
        console.rule("[bold cyan]UBAH LAYANAN[/]")

        try:
            if tampilkan_daftar() == 0:
                return

            teks = Prompt.ask(
                "Masukkan ID (kosong = batal)",
                default="",
                show_default=False,
                console=console,
            ).strip()

            if not teks:
                console.print("[yellow]Dibatalkan.[/]")
                return

            if not teks.isdigit():
                console.print("[bold red]! ID harus berupa angka.[/]")
                return

            id_layanan = int(teks)
            data = query.cari_layanan(id_layanan)

            if not data:
                console.print("[bold red]! ID Layanan tidak ditemukan.[/]")
                return

            _, code_lama, name_lama, unit_lama, harga_lama, jam_lama, tipe_lama = data

            console.print(f"\n[bold]Mengubah layanan ID {id_layanan}:[/]")

            code = input_ubah_teks("Kode layanan", code_lama, MAKS_CODE, huruf_besar=True)
            name = input_ubah_teks("Nama layanan", name_lama, MAKS_NAMA)
            unit = input_ubah_teks("Satuan", unit_lama, MAKS_UNIT)
            price_per_unit = input_ubah_angka("Harga per satuan", harga_lama, minimum=0)
            estimated_hours = input_ubah_angka(
                "Estimasi waktu (jam)",
                jam_lama,
                minimum=1,
                boleh_kosong=True,
            )
            tipe = input_tipe(tipe_lama)

            if (code, name, unit, price_per_unit, estimated_hours, tipe) == (
                code_lama,
                name_lama,
                unit_lama,
                harga_lama,
                jam_lama,
                tipe_lama,
            ):
                console.print("\n[yellow]Tidak ada perubahan.[/]")
                return

            query.ubah(id_layanan, code, name, unit, price_per_unit, estimated_hours, tipe)
            console.print("\n[bold green]Data layanan berhasil diperbarui.[/]")

        except DatabaseError as e:
            console.print(f"\n[bold red]! Gagal mengubah layanan: {escape(str(e))}[/]")

        return

    elif pilihan == "4":
        console.print()
        console.rule("[bold cyan]HAPUS LAYANAN[/]")

        try:
            if tampilkan_daftar() == 0:
                return

            teks = Prompt.ask(
                "ID layanan yang dihapus (kosong = batal)",
                default="",
                show_default=False,
                console=console,
            ).strip()

            if not teks:
                console.print("[yellow]Dibatalkan.[/]")
                return

            if not teks.isdigit():
                console.print("[bold red]! ID harus berupa angka.[/]")
                return

            id_layanan = int(teks)
            data = query.cari_layanan(id_layanan)

            if not data:
                console.print("[bold red]! ID layanan tidak ditemukan.[/]")
                return

            _, code, name, unit, harga, jam, tipe = data

            console.print(Panel.fit(
                f"Kode     : {escape(code)}\n"
                f"Nama     : {escape(name)}\n"
                f"Satuan   : {escape(unit)}\n"
                f"Harga    : {f'Rp {harga:,}'.replace(',', '.')}\n"
                f"Estimasi : {jam if jam is not None else '-'}\n"
                f"Tipe     : {escape(tipe)}",
                title="[bold]Detail Layanan[/]",
                border_style="red",
            ))

            if not Confirm.ask("Yakin hapus layanan ini?", console=console):
                console.print("[yellow]Dibatalkan.[/]")
                return

            query.hapus(id_layanan)
            console.print("\n[bold green]Layanan berhasil dihapus.[/]")

        except DatabaseError as e:
            console.print(f"\n[bold red]! Gagal menghapus layanan: {escape(str(e))}[/]")

        return

    elif pilihan == "0":
        return

    else:
        console.print("[bold red]Pilihan tidak valid![/]")
        return