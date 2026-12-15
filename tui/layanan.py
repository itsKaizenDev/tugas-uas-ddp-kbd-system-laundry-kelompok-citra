from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.prompt import Confirm, IntPrompt, Prompt

console = Console()
console.rule("[bold cyan]HALAMAN CUSTOMER[/]")


console.print(Panel.fit(
    "[1] Lihat data\n[2] Tambah data\n[3] Edit data\n[4] Hapus data\n[0] Keluar",
    title="[bold]Pilih Menu[/]",
    border_style="cyan",
))

menu = Prompt.ask("Pilih menu", choices=["1", "2", "3", "4", "0"])


if(menu == "1"):
    table = Table(title="Daftar Customer", header_style="bold cyan")
    table.add_column("No.")
    table.add_column("Nama")
    table.add_column("Nomor Telepon")
    table.add_column("Alamat", justify="right")
    table.add_row("1", "Elijah", "08123456789", "Jl. Raya Udayana")
    table.add_row("2", "2301010002", "I Kadek Dwi", "Jl. Raya Denpasar")
    console.print(table)

elif(menu == "2"):
    nama = Prompt.ask("Nama")
    nomor_telepon = IntPrompt.ask("Nomor Telepon")
    alamat = Prompt.ask("Alamat")
    yakin = Confirm.ask("Yakin Ingin Simpan data?")

elif(menu == "3"):
    table = Table(title="Daftar Customer", header_style="bold cyan")
    table.add_column("No.")
    table.add_column("Nama")
    table.add_column("Nomor Telepon")
    table.add_column("Alamat", justify="right")
    table.add_row("1", "Elijah", "08123456789", "Jl. Raya Udayana")
    table.add_row("2", "2301010002", "I Kadek Dwi", "Jl. Raya Denpasar")
    console.print(table)

    menu = Prompt.ask("Pilih data yang ingin diedit", choices=["1", "2"])
    nama = Prompt.ask("Nama", default=table.rows[int(menu)-1].cells[1].render())
    nomor_telepon = IntPrompt.ask("Nomor Telepon", default=table.rows[int(menu)-1].cells[2].render())
    alamat = Prompt.ask("Alamat", default=table.rows[int(menu)-1].cells[3].render())
    yakin = Confirm.ask("Yakin Ingin Simpan data?")


elif(menu == "4"):
    table = Table(title="Daftar Customer", header_style="bold cyan")
    table.add_column("No.")
    table.add_column("Nama")
    table.add_column("Nomor Telepon")
    table.add_column("Alamat", justify="right")
    table.add_row("1", "Elijah", "08123456789", "Jl. Raya Udayana")
    table.add_row("2", "2301010002", "I Kadek Dwi", "Jl. Raya Denpasar")
    console.print(table)

    menu = Prompt.ask("Pilih data yang ingin dihapus", choices=["1", "2"])
    yakin = Confirm.ask("Yakin Ingin Menghapus data?")

elif(menu == "0"):
    console.print("[bold red]Selamat Tinggal![/]")

else:
    console.print("[bold red]Pilihan tidak valid![/]")  