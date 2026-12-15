from rich.console import Console
from rich.panel import Panel
from rich.prompt import Prompt

console = Console()


def menu_utama():
    while True:
        console.print()
        console.rule("[bold cyan]SISTEM LAUNDRY[/]")

        console.print(Panel.fit(
            "[1] Pelanggan\n[2] Layanan\n[3] Pesanan\n[4] Laporan\n[0] Keluar",
            title="[bold]Pilih Menu[/]",
            border_style="cyan",
        ))

        pilihan = Prompt.ask(
            "Pilih menu",
            choices=["1", "2", "3", "4", "0"],
            console=console,
        )
        console.print()

        if pilihan == "1":
            from src.pelanggan import menu_pelanggan
            menu_pelanggan()

        elif pilihan == "2":
            from src.layanan import menu_layanan
            menu_layanan()

        elif pilihan == "3":
            from src.pesanan import menu_pesanan
            menu_pesanan()

        elif pilihan == "4":
            from src.laporan import menu_laporan
            menu_laporan()

        elif pilihan == "0":
            console.print("[bold red]Terima kasih![/]")
            break

        else:
            console.print("[bold red]Pilihan tidak valid![/]")
