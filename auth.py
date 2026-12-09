import hashlib


def hash_password(password):
    return hashlib.sha256(password.encode("utf-8")).hexdigest()


def daftar_akun(daftar_akun_list):
    from storage import simpan_akun

    print("\n--- DAFTAR AKUN PEMBACA / PEMINJAM ---")
    username = input("Buat Username: ").strip().lower()
    if not username:
        print("[ERROR] Username tidak boleh kosong.")
        return

    for akun in daftar_akun_list:
        if akun.get("username", "").lower() == username:
            print(f"[ERROR] Username '{username}' sudah terdaftar.")
            return

    nama = input("Masukkan Nama Lengkap: ").strip()
    if not nama:
        print("[ERROR] Nama lengkap tidak boleh kosong.")
        return

    password = input("Buat Password: ").strip()
    if not password:
        print("[ERROR] Password tidak boleh kosong.")
        return

    akun_baru = {
        "username": username,
        "password": hash_password(password),
        "nama": nama,
        "role": "pembaca",
    }
    daftar_akun_list.append(akun_baru)
    simpan_akun(daftar_akun_list)
    print(f"[BERHASIL] Akun pembaca '{username}' ({nama}) berhasil dibuat. Silakan login.")


def login_page(daftar_akun_list):
    print("\n--- LOGIN PERPUSTAKAAN MINI ---")
    username = input("Username: ").strip().lower()
    password = input("Password: ").strip()
    pw_hash = hash_password(password)

    for akun in daftar_akun_list:
        if akun.get("username", "").lower() == username and akun.get("password") == pw_hash:
            print(f"[BERHASIL] Selamat datang, {akun.get('nama')} ({akun.get('role').upper()}).")
            return akun

    print("[ERROR] Username atau password salah.")
    return None 