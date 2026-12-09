


def menu_pembaca(katalog, daftar_pinjam, akun_aktif):
    while True:
        print(f"\n=== MENU PEMBACA / PEMINJAM - {akun_aktif.get('nama')} ===")
        print("1. Lihat Katalog Buku")
        print("2. Pinjam Buku")
        print("3. Kembalikan Buku")
        print("4. Logout")

        pilihan = input("Pilih menu (1-4): ").strip()

        if pilihan == "1":
            tampilkan_katalog(katalog)
        elif pilihan == "2":
            pinjam_buku(katalog, daftar_pinjam, akun_aktif)
        elif pilihan == "3":
            kembalikan_buku(katalog, daftar_pinjam, akun_aktif)
        elif pilihan == "4":
            print("[INFO] Anda telah logout dari halaman Pembaca.")
            break
        else:
            print("Pilihan tidak valid, silakan coba lagi.")