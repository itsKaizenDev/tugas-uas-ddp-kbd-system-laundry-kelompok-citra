from rich.console import Console
from rich.markup import escape
from rich.panel import Panel
from rich.prompt import Prompt
from rich.table import Table

from src.database import query_laporan as query
from src.database.query_laporan import DatabaseError

console = Console()


def format_rupiah(angka):
    return "Rp " + f"{angka:,}".replace(",", ".")


def menu_laporan():
    console.print()
    console.rule("[bold cyan]MENU LAPORAN[/]")

    console.print(Panel.fit(
        "[1] Laporan Transaksi\n"
        "[2] Laporan Pesanan\n"
        "[3] Pendapatan per Layanan\n"
        "[0] Kembali ke Menu Utama",
        title="[bold]Pilih Menu[/]",
        border_style="cyan",
    ))

    pilihan = Prompt.ask(
        "Pilih menu",
        choices=["1", "2", "3", "0"],
        console=console,
    )

    if pilihan == "1":
        laporan_transaksi()

    elif pilihan == "2":
        laporan_pesanan()

    elif pilihan == "3":
        laporan_pendapatan()

    elif pilihan == "0":
        from src.menu import menu_utama
        menu_utama()

    else:
        console.print("[bold red]Pilihan tidak valid![/]")


def laporan_transaksi():
    console.print()
    console.rule("[bold cyan]LAPORAN TRANSAKSI[/]")

    try:
        data = query.semua_transaksi()

        if not data:
            console.print("[yellow]Belum ada transaksi.[/]")
            return

        table = Table(
            title="Laporan Transaksi",
            header_style="bold cyan",
            caption=f"Total transaksi: {len(data)}",
        )
        table.add_column("Hari")
        table.add_column("Jam")
        table.add_column("Nama Pelanggan")
        table.add_column("Total Harga", justify="right")

        for hari, jam, nama, total in data:
            table.add_row(
                escape(str(hari)),
                escape(str(jam)),
                escape(str(nama)),
                format_rupiah(total),
            )

        console.print(table)

    except DatabaseError as e:
        console.print(f"\n[bold red]! Gagal menampilkan laporan transaksi: {escape(str(e))}[/]")

    console.input("\n[dim]Tekan Enter untuk kembali...[/]")


def laporan_pesanan():
    console.print()
    console.rule("[bold cyan]LAPORAN PESANAN[/]")

    try:
        data = query.semua_pesanan()

        if not data:
            console.print("[yellow]Belum ada pesanan.[/]")
        else:
            table = Table(
                title="Laporan Pesanan",
                header_style="bold cyan",
                caption=f"Total pesanan: {len(data)}",
            )
            table.add_column("ID", justify="right", style="cyan")
            table.add_column("Nama Pelanggan")
            table.add_column("Kode Pesanan")
            table.add_column("Status")

            for id_, nama, code, status in data:
                table.add_row(
                    str(id_),
                    escape(str(nama)),
                    escape(str(code)),
                    escape(str(status)),
                )

            console.print(table)

    except DatabaseError as e:
        console.print(f"\n[bold red]! Gagal menampilkan laporan pesanan: {escape(str(e))}[/]")

    console.input("\n[dim]Tekan Enter untuk kembali...[/]")


def laporan_pendapatan():
    console.print()
    console.rule("[bold cyan]PENDAPATAN PER LAYANAN[/]")

    try:
        data = query.pendapatan_per_layanan()

        if not data:
            console.print("[yellow]Belum ada pendapatan.[/]")
        else:
            table = Table(
                title="Pendapatan per Layanan",
                header_style="bold cyan",
                caption="Pendapatan dihitung sebelum diskon.",
            )
            table.add_column("Nama Layanan")
            table.add_column("Pesanan", justify="right")
            table.add_column("Jumlah", justify="right")
            table.add_column("Pendapatan", justify="right")

            for nama, pesanan, jumlah, total in data:
                table.add_row(
                    escape(str(nama)),
                    str(pesanan),
                    str(jumlah),
                    format_rupiah(total),
                )

            console.print(table)

    except DatabaseError as e:
        console.print(f"\n[bold red]! Gagal menampilkan pendapatan: {escape(str(e))}[/]")

    console.input("\n[dim]Tekan Enter untuk kembali...[/]")
