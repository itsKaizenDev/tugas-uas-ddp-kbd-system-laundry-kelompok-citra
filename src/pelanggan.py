from rich.console import Console
from rich.markup import escape
from rich.panel import Panel
from rich.prompt import Confirm, Prompt
from rich.table import Table

from src.database import query_pelanggan as query
from src.database.query_pelanggan import DatabaseError

MAKS_NAMA = 100
MAKS_ALAMAT = 255
MAKS_TELEPON = 20

console = Console()


def tampilkan_daftar():
    """Cetak semua pelanggan dari database. Mengembalikan jumlahnya."""
    data = query.semua_pelanggan()

    if not data:
        console.print("[yellow](belum ada pelanggan)[/]")
        return 0

    table = Table(title="Daftar Pelanggan", header_style="bold cyan")
    table.add_column("ID", justify="right", style="cyan")
    table.add_column("Nama")
    table.add_column("Telepon")
    table.add_column("Alamat")

    for id_, nama, telp, alamat in data:
        table.add_row(
            str(id_),
            escape(nama),
            escape(telp or "-"),
            escape(alamat or "-"),
        )

    console.print(table)
    return len(data)


def telepon_valid(teks):
    return all(c.isdigit() or c in "+- " for c in teks)


def input_baru(label, maks, wajib=False, telepon=False):
    """Input data baru. Kosong -> None (jika tidak wajib)."""
    while True:
        isi = Prompt.ask(label, default="", show_default=False, console=console).strip()
        if not isi:
            if wajib:
                console.print("[bold red]! Tidak boleh kosong.[/]")
                continue
            return None
        if len(isi) > maks:
            console.print(f"[bold red]! Maksimal {maks} karakter.[/]")
            continue
        if telepon and not telepon_valid(isi):
            console.print("[bold red]! Hanya boleh angka, +, - dan spasi.[/]")
            continue
        return isi


def input_ubah(label, lama, maks, boleh_kosongkan=True, telepon=False):
    """Input saat mengubah data. Enter = tetap, '-' = kosongkan."""
    petunjuk = "Enter = tetap, - = kosongkan" if boleh_kosongkan else "Enter = tetap"
    tampilan = escape(str(lama)) if lama else "-"
    while True:
        isi = Prompt.ask(
            f"{label} \\[{tampilan}] ({petunjuk})",
            default="",
            show_default=False,
            console=console,
        ).strip()
        if isi == "":
            return lama
        if isi == "-" and boleh_kosongkan:
            return None
        if len(isi) > maks:
            console.print(f"[bold red]! Maksimal {maks} karakter.[/]")
            continue
        if telepon and not telepon_valid(isi):
            console.print("[bold red]! Hanya boleh angka, +, - dan spasi.[/]")
            continue
        return isi


def menu_pelanggan():
    console.print()
    console.rule("[bold cyan]MENU PELANGGAN[/]")

    console.print(Panel.fit(
        "[1] Tambah Pelanggan\n"
        "[2] Lihat Pelanggan\n"
        "[3] Ubah Pelanggan\n"
        "[4] Hapus Pelanggan\n"
        "[0] Kembali ke Menu Utama",
        title="[bold]Pilih Menu[/]",
        border_style="cyan",
    ))

    pilihan = Prompt.ask(
        "Pilih menu",
        choices=["1", "2", "3", "4", "0"],
        console=console,
    )

    if pilihan == "1":  # tambah pelanggan
        console.print()
        console.rule("[bold cyan]TAMBAH PELANGGAN[/]")
        nama = input_baru("Nama pelanggan", MAKS_NAMA, wajib=True)
        alamat = input_baru("Alamat (boleh kosong)", MAKS_ALAMAT)
        telepon = input_baru("No. telepon (boleh kosong)", MAKS_TELEPON, telepon=True)

        try:
            ada = query.cari_duplikat(nama, telepon)
            if ada:
                console.print(
                    f"\n[bold yellow]! Pelanggan dengan nama dan telepon sama sudah ada (ID {ada}).[/]"
                )
                if not Confirm.ask("Tetap tambahkan?", console=console):
                    console.print("[yellow]Dibatalkan.[/]")
                    return

            id_baru = query.tambah(nama, telepon, alamat)
            console.print(f"\n[bold green]Pelanggan berhasil disimpan ke database (ID {id_baru}).[/]")
        except DatabaseError as e:
            console.print(f"\n[bold red]! Gagal menyimpan pelanggan: {escape(str(e))}[/]")

    elif pilihan == "2":
        console.print()
        console.rule("[bold cyan]DAFTAR PELANGGAN[/]")
        try:
            tampilkan_daftar()
        except DatabaseError as e:
            console.print(f"\n[bold red]! Gagal membaca data pelanggan: {escape(str(e))}[/]")

    elif pilihan == "3":
        console.print()
        console.rule("[bold cyan]UBAH PELANGGAN[/]")  # ubah pelanggan

        try:
            if tampilkan_daftar() == 0:
                return

            teks = Prompt.ask(
                "ID pelanggan yang diubah (kosong = batal)",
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
            id_pelanggan = int(teks)

            data = query.cari_pelanggan(id_pelanggan)
            if not data:
                console.print("[bold red]! ID pelanggan tidak ditemukan.[/]")
                return

            _, nama_lama, telp_lama, alamat_lama = data
            console.print(f"\n[bold]Mengubah pelanggan ID {id_pelanggan}:[/]")
            nama = input_ubah("Nama", nama_lama, MAKS_NAMA, boleh_kosongkan=False)
            alamat = input_ubah("Alamat", alamat_lama, MAKS_ALAMAT)
            telepon = input_ubah("Telepon", telp_lama, MAKS_TELEPON, telepon=True)

            if (nama, telepon, alamat) == (nama_lama, telp_lama, alamat_lama):
                console.print("\n[yellow]Tidak ada perubahan.[/]")
                return

            query.ubah(id_pelanggan, nama, telepon, alamat)
            console.print("\n[bold green]Data pelanggan berhasil diperbarui di database.[/]")
        except DatabaseError as e:
            console.print(f"\n[bold red]! Gagal mengubah pelanggan: {escape(str(e))}[/]")

    elif pilihan == "4":  # hapus pelanggan
        console.print()
        console.rule("[bold cyan]HAPUS PELANGGAN[/]")
        try:
            if tampilkan_daftar() == 0:
                return

            teks = Prompt.ask(
                "ID pelanggan yang dihapus (kosong = batal)",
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
            id_pelanggan = int(teks)

            data = query.cari_pelanggan(id_pelanggan)
            if not data:
                console.print("[bold red]! ID pelanggan tidak ditemukan.[/]")
                return

            _, nama, telepon, alamat = data

            # pelanggan yang punya transaksi tidak boleh dihapus
            jumlah_order = query.jumlah_transaksi(id_pelanggan)
            if jumlah_order > 0:
                console.print(
                    f"\n[bold red]! {escape(nama)} memiliki {jumlah_order} transaksi, jadi tidak bisa dihapus[/]\n"
                    "[dim](riwayat transaksi harus tetap tersimpan).[/]"
                )
                return

            console.print(Panel.fit(
                f"Nama    : {escape(nama)}\n"
                f"Telepon : {escape(telepon or '-')}\n"
                f"Alamat  : {escape(alamat or '-')}",
                title="[bold]Detail Pelanggan[/]",
                border_style="red",
            ))
            if not Confirm.ask("Yakin hapus pelanggan ini?", console=console):
                console.print("[yellow]Dibatalkan.[/]")
                return

            query.hapus(id_pelanggan)
            console.print("\n[bold green]Pelanggan berhasil dihapus dari database.[/]")
        except DatabaseError as e:
            console.print(f"\n[bold red]! Gagal menghapus pelanggan: {escape(str(e))}[/]")

    elif pilihan == "0":
        from src.menu import menu_utama
        menu_utama()

    else:
        console.print("[bold red]Pilihan tidak valid![/]")
