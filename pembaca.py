from datetime import datetime
from storage import (
    BATAS_MENIT,
    DENDA_PER_MENIT,
    FORMAT_WAKTU,
    simpan_katalog,
    simpan_peminjaman,
)


def tampilkan_katalog(katalog):
    print("\n" + "=" * 68)
    print(
        f"{'KODE':<8} | {'JUDUL BUKU':<28} | {'PENULIS':<18} | {'STOK':<4}"
    )
    print("=" * 68)
    for buku in katalog:
        print(
            f"{buku['kode']:<8} | {buku['judul']:<28} | {buku['penulis']:<18} | {buku['stok']:<4}"
        )
    print("=" * 68)


def pinjam_buku(katalog, daftar_pinjam, akun_aktif):
    tampilkan_katalog(katalog)
    kode_cari = input("Masukkan Kode Buku yang ingin dipinjam: ").strip().upper()

    for buku in katalog:
        if buku["kode"] == kode_cari:
            if buku["stok"] > 0:
                nama = akun_aktif.get("nama") or input("Masukkan Nama Peminjam: ").strip()
                if not nama:
                    print("[ERROR] Nama peminjam tidak boleh kosong.")
                    return

                buku["stok"] -= 1
                id_trx = f"TRX{len(daftar_pinjam) + 1:03d}"
                tanggal_pinjam = datetime.now().strftime(FORMAT_WAKTU)

                transaksi_baru = {
                    "id_trx": id_trx,
                    "kode_buku": buku["kode"],
                    "judul_buku": buku["judul"],
                    "username": akun_aktif.get("username"),
                    "peminjam": nama,
                    "tanggal_pinjam": tanggal_pinjam,
                    "tanggal_kembali": None,
                    "status": "Dipinjam",
                    "denda": 0,
                }

                daftar_pinjam.append(transaksi_baru)
                simpan_katalog(katalog)
                simpan_peminjaman(daftar_pinjam)

                print(
                    f"[BERHASIL] ID {id_trx}: Buku '{buku['judul']}' dipinjam oleh {nama} ({tanggal_pinjam})."
                )
                return
            else:
                print("[GAGAL] Maaf, stok buku ini sedang habis.")
                return

    print("[ERROR] Kode buku tidak ditemukan.")


def kembalikan_buku(katalog, daftar_pinjam, akun_aktif):
    pinjaman_aktif = [
        t
        for t in daftar_pinjam
        if t.get("status") == "Dipinjam"
        and (
            t.get("username") == akun_aktif.get("username")
            or (t.get("username") is None and t.get("peminjam") == akun_aktif.get("nama"))
        )
    ]

    if not pinjaman_aktif:
        print("\n[INFO] Tidak ada buku yang sedang Anda pinjam saat ini.")
        return

    print("\n--- DAFTAR PEMINJAMAN AKTIF ANDA ---")
    for t in pinjaman_aktif:
        id_trx = t.get("id_trx", "-")
        peminjam = t.get("peminjam", "-")
        judul_buku = t.get("judul_buku", "-")
        kode_buku = t.get("kode_buku", "-")
        tgl_pinjam_str = t.get("tanggal_pinjam")

        if not tgl_pinjam_str:
            print(f"[PERINGATAN] Data {id_trx} tidak memiliki 'tanggal_pinjam' yang valid, dilewati.")
            continue

        print(
            f"ID: {id_trx} | Peminjam: {peminjam} | Buku: {judul_buku} ({kode_buku}) | Tgl Pinjam: {tgl_pinjam_str}"
        )

    id_input = input("Masukkan ID Transaksi yang dikembalikan: ").strip().upper()

    for t in pinjaman_aktif:
        if t.get("id_trx") == id_input and t.get("status") == "Dipinjam":
            tgl_pinjam_str = t.get("tanggal_pinjam")
            if not tgl_pinjam_str:
                print("[ERROR] Data transaksi tidak punya tanggal pinjam.")
                return

            tgl_pinjam = datetime.strptime(tgl_pinjam_str, FORMAT_WAKTU)
            tgl_kembali_dt = datetime.now()
            selisih_menit = int((tgl_kembali_dt - tgl_pinjam).total_seconds() // 60)

            menit_telat = max(0, selisih_menit - BATAS_MENIT)
            denda = menit_telat * DENDA_PER_MENIT

            t["status"] = "Dikembalikan"
            t["tanggal_kembali"] = tgl_kembali_dt.strftime(FORMAT_WAKTU)
            t["denda"] = denda

            for buku in katalog:
                if buku.get("kode") == t.get("kode_buku"):
                    buku["stok"] = buku.get("stok", 0) + 1
                    break

            simpan_katalog(katalog)
            simpan_peminjaman(daftar_pinjam)

            print(
                f"\n[BERHASIL] Buku '{t.get('judul_buku', '-')}' telah dikembalikan oleh {t.get('peminjam', '-')}."
            )
            print(f"Lama pinjam : {selisih_menit} menit (Batas: {BATAS_MENIT} menit)")
            if menit_telat > 0:
                print(
                    f"Terlambat   : {menit_telat} menit -> Denda: Rp{denda:,}".replace(
                        ",", "."
                    )
                )
            else:
                print("Status Denda: Tepat waktu (Rp0)")
            return

    print("[ERROR] ID Transaksi tidak ditemukan pada daftar pinjaman aktif Anda.")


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