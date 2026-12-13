
def menu_utama():

    while True:
        print("\n" + "=" * 40)
        print()
        print("         SISTEM LAUNDRY          ")
        print("\n" + "=" * 40)
        print("\n" + "-" * 40)
        print()
        print("1. Pelanggan")
        print("2. Layanan")
        print("3. Pesanan")
        print("4. Laporan")
        print("0. Keluar")
        print("\n" + "-" * 40)

        pilihan = input("Pilih menu: ")
        print()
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
            print("Terima kasih!")
            break

        else:
            print("Pilihan tidak valid!")
