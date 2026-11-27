from __future__ import annotations

from dao.lamaran_dao_impl import LamaranDAOImpl
from dao.lowongan_dao_impl import LowonganDAOImpl
from dao.pengguna_dao_impl import PenggunaDAOImpl
from dao.perusahaan_dao_impl import PerusahaanDAOImpl
from models.admin_perusahaan import AdminPerusahaan
from models.admin_sistem import AdminSistem
from models.enums import StatusVerifikasi
from models.pengguna import Pengguna
from models.user import User
from services.auth_service import AuthService
from services.lamaran_service import LamaranService
from services.lowongan_service import LowonganService
from services.verifikasi_service import VerifikasiService
from util.session import Session


def _input_int(prompt: str) -> int | None:
    try:
        return int(input(prompt).strip())
    except ValueError:
        print("Input harus berupa angka.")
        return None


def _pilih_file_cv() -> str:
    try:
        import tkinter as tk
        from tkinter import filedialog

        root = tk.Tk()
        root.withdraw()
        root.attributes("-topmost", True)
        path = filedialog.askopenfilename(
            title="Pilih Berkas CV (.pdf/.doc/.docx)",
            filetypes=[
                ("Dokumen CV", "*.pdf *.doc *.docx"),
                ("Semua File", "*.*"),
            ],
        )
        root.destroy()
        return path or ""
    except Exception:
        return input("Masukkan path lengkap file CV (.pdf/.doc/.docx): ").strip()


def _menu_ubah_akun_pribadi(
    pengguna: Pengguna, auth_service: AuthService, pengguna_dao: PenggunaDAOImpl
) -> None:
    print("\n--- Ubah Profil & Password Akun ---")
    print("1. Ubah Nama & Email")
    print("2. Ubah Password")
    pilih = input("Pilih (1/2): ").strip()
    if pilih == "1":
        nama = input(f"Nama baru [{pengguna.nama}]: ").strip() or pengguna.nama
        email = input(f"Email baru [{pengguna.email}]: ").strip() or pengguna.email
        _, pesan = auth_service.ubah_profil_akun(pengguna, nama, email)
        print(pesan)
    elif pilih == "2":
        lama = input("Password lama: ").strip()
        baru = input("Password baru: ").strip()
        try:
            if pengguna.ubah_password(lama, baru):
                pengguna_dao.update(pengguna)
                print("Password berhasil diperbarui.")
            else:
                print("Password lama tidak cocok.")
        except ValueError as exc:
            print(f"Gagal: {exc}")


def _jalankan_dashboard_admin_sistem(
    admin: AdminSistem,
    verifikasi_service: VerifikasiService,
    lowongan_service: LowonganService,
    auth_service: AuthService,
    pengguna_dao: PenggunaDAOImpl,
) -> None:
    while True:
        admin.tampilkan_dashboard()
        pilihan = input("Pilih menu: ").strip()

        if pilihan == "1":
            daftar = verifikasi_service.daftar_pengajuan()
            if not daftar:
                print("Belum ada pengajuan perusahaan.")
                continue
            print("\n--- Daftar Pengajuan Perusahaan ---")
            for p in daftar:
                print(
                    f"[{p.id_pengajuan}] {p.nama_perusahaan} | Pemohon: {p.pemohon.nama} "
                    f"({p.pemohon.email}) | Status: {p.status.value}"
                )
            id_p = _input_int("Masukkan ID Pengajuan untuk diverifikasi (0 batal): ")
            if not id_p:
                continue
            keputusan = input("Setujui pengajuan? (y/n): ").strip().lower()
            if keputusan == "y":
                _, pesan = verifikasi_service.proses_verifikasi(admin, id_p, True)
                print(pesan)
            elif keputusan == "n":
                alasan = input("Alasan penolakan: ").strip()
                _, pesan = verifikasi_service.proses_verifikasi(admin, id_p, False, alasan)
                print(pesan)

        elif pilihan == "2":
            print("\n--- Daftar Pengguna Sistem ---")
            for u in verifikasi_service.daftar_pengguna():
                status = "Aktif" if u.status_aktif else "Nonaktif"
                print(f"[{u.id_pengguna}] {u.nama} | {u.email} | {u.get_role()} | {status}")
            id_u = _input_int("Masukkan ID Pengguna yang akan dikelola (0 batal): ")
            if not id_u:
                continue
            aksi = input("Aktifkan (a) / Nonaktifkan (n) / Hapus (d): ").strip().lower()
            if aksi in ("a", "n"):
                _, pesan = verifikasi_service.ubah_status_pengguna(admin, id_u, aksi == "a")
                print(pesan)
            elif aksi == "d":
                _, pesan = verifikasi_service.hapus_pengguna(admin, id_u)
                print(pesan)

        elif pilihan == "3":
            daftar_pt = verifikasi_service.daftar_perusahaan()
            if not daftar_pt:
                print("Belum ada perusahaan terdaftar.")
                continue
            print("\n--- Daftar Perusahaan ---")
            for pt in daftar_pt:
                print(
                    f"[{pt.id_perusahaan}] {pt.nama} | {pt.email} | "
                    f"Status: {pt.status_verifikasi.value}"
                )
            id_pt = _input_int("Masukkan ID Perusahaan (0 batal): ")
            if not id_pt:
                continue
            print("Status: 1. DIAJUKAN | 2. DISETUJUI | 3. DITOLAK")
            st = input("Pilih status (1/2/3): ").strip()
            mapping = {
                "1": StatusVerifikasi.DIAJUKAN,
                "2": StatusVerifikasi.DISETUJUI,
                "3": StatusVerifikasi.DITOLAK,
            }
            if st in mapping:
                _, pesan = verifikasi_service.ubah_status_perusahaan(
                    admin, id_pt, mapping[st]
                )
                print(pesan)

        elif pilihan == "4":
            print("\n--- Pantau Lowongan Global ---")
            daftar_loker = lowongan_service.daftar_lowongan_global(admin)
            if not daftar_loker:
                print("Belum ada lowongan pekerjaan.")
                continue
            for l in daftar_loker:
                print(
                    f"[{l.id_lowongan}] {l.posisi} - {l.perusahaan.nama} | {l.lokasi} | "
                    f"Rp{l.gaji_min:,.0f} - Rp{l.gaji_max:,.0f} | Status: {l.status.value}"
                )

        elif pilihan == "5":
            _menu_ubah_akun_pribadi(admin, auth_service, pengguna_dao)

        elif pilihan == "0":
            auth_service.logout()
            print("Logout berhasil.")
            break
        else:
            print("Pilihan tidak valid.")


def _jalankan_dashboard_admin_perusahaan(
    admin_pt: AdminPerusahaan,
    verifikasi_service: VerifikasiService,
    auth_service: AuthService,
    pengguna_dao: PenggunaDAOImpl,
) -> None:
    while True:
        admin_pt.tampilkan_dashboard()
        pilihan = input("Pilih menu: ").strip()
        pt = admin_pt.perusahaan

        if pilihan == "1":
            print("\n--- Profil Perusahaan ---")
            print(f"Nama      : {pt.nama}")
            print(f"Alamat    : {pt.alamat}")
            print(f"Email     : {pt.email}")
            print(f"Deskripsi : {pt.deskripsi}")
            print(f"Status    : {pt.status_verifikasi.value}")
            if input("Ubah profil perusahaan? (y/n): ").strip().lower() == "y":
                nama = input(f"Nama [{pt.nama}]: ").strip() or pt.nama
                alamat = input(f"Alamat [{pt.alamat}]: ").strip() or pt.alamat
                email = input(f"Email [{pt.email}]: ").strip() or pt.email
                deskripsi = input(f"Deskripsi [{pt.deskripsi}]: ").strip() or pt.deskripsi
                _, pesan = verifikasi_service.kelola_profil_perusahaan(
                    admin_pt, nama, alamat, deskripsi, email
                )
                print(pesan)

        elif pilihan == "2":
            print("\n--- Buat Akun HRD ---")
            nama = input("Nama HRD: ").strip()
            email = input("Email HRD: ").strip()
            password = input("Password awal: ").strip()
            jabatan = input("Jabatan: ").strip()
            _, pesan, _ = verifikasi_service.buat_akun_hrd(
                admin_pt, nama, email, password, jabatan
            )
            print(pesan)

        elif pilihan == "3":
            daftar_hrd = verifikasi_service.daftar_hrd_perusahaan(admin_pt)
            if not daftar_hrd:
                print("Belum ada akun HRD pada perusahaan ini.")
                continue
            print("\n--- Daftar Akun HRD ---")
            for h in daftar_hrd:
                status = "Aktif" if h.status_aktif else "Nonaktif"
                print(
                    f"[{h.id_pengguna}] {h.nama} | {h.email} | "
                    f"Jabatan: {h.jabatan} | {status}"
                )
            print("Aksi: 1. Ubah Jabatan | 2. Nonaktifkan HRD | 0. Kembali")
            aksi = input("Pilih aksi: ").strip()
            if aksi == "1":
                id_hrd = _input_int("ID HRD: ")
                if id_hrd is not None:
                    jabatan = input("Jabatan baru: ").strip()
                    _, pesan = verifikasi_service.ubah_jabatan_hrd(
                        admin_pt, id_hrd, jabatan
                    )
                    print(pesan)
            elif aksi == "2":
                id_hrd = _input_int("ID HRD: ")
                if id_hrd is not None:
                    _, pesan = verifikasi_service.nonaktifkan_hrd(admin_pt, id_hrd)
                    print(pesan)

        elif pilihan == "4":
            _menu_ubah_akun_pribadi(admin_pt, auth_service, pengguna_dao)

        elif pilihan == "0":
            auth_service.logout()
            print("Logout berhasil.")
            break
        else:
            print("Pilihan tidak valid.")


def _jalankan_dashboard_user(
    user: User,
    auth_service: AuthService,
    lowongan_service: LowonganService,
    lamaran_service: LamaranService,
    verifikasi_service: VerifikasiService,
    pengguna_dao: PenggunaDAOImpl,
) -> None:
    while True:
        user.tampilkan_dashboard()
        pilihan = input("Pilih menu: ").strip()

        if pilihan == "1":
            print("\n--- Cari & Filter Lowongan ---")
            kriteria = input("Kata kunci posisi/deskripsi (kosongkan = semua): ").strip()
            lokasi = input("Filter lokasi (kosongkan = semua): ").strip()
            gaji_str = input("Filter gaji minimal (kosongkan = semua): ").strip()
            gaji_min: float | None = None
            if gaji_str:
                try:
                    gaji_min = float(gaji_str)
                except ValueError:
                    print("Filter gaji harus berupa angka.")
                    continue
            hasil = lowongan_service.cari_lowongan(kriteria, lokasi, gaji_min)
            if not hasil:
                print("Tidak ada lowongan terbuka yang sesuai kriteria.")
                continue
            for l in hasil:
                print(
                    f"[{l.id_lowongan}] {l.posisi} - {l.perusahaan.nama} | {l.lokasi} | "
                    f"Rp{l.gaji_min:,.0f} - Rp{l.gaji_max:,.0f}"
                )
            if input("Lamar salah satu lowongan? (y/n): ").strip().lower() == "y":
                id_loker = _input_int("Masukkan ID Lowongan: ")
                if id_loker is not None:
                    _, pesan = lamaran_service.ajukan_lamaran(user, id_loker)
                    print(pesan)

        elif pilihan == "2":
            print("\n--- Kirim Lamaran Pekerjaan ---")
            id_loker = _input_int("Masukkan ID Lowongan: ")
            if id_loker is not None:
                _, pesan = lamaran_service.ajukan_lamaran(user, id_loker)
                print(pesan)

        elif pilihan == "3":
            print("\n--- Profil & CV Saya ---")
            print(f"Nama          : {user.nama}")
            print(f"Email         : {user.email}")
            print(f"Nomor Telepon : {user.nomor_telepon or '-'}")
            print(f"Alamat        : {user.alamat or '-'}")
            print(f"CV Path       : {user.cv_path or '-'}")
            print("Aksi: 1. Ubah Profil | 2. Unggah CV (Buka Storage) | 3. Ubah Password | 0. Kembali")
            aksi = input("Pilih aksi: ").strip()
            if aksi == "1":
                nama = input(f"Nama [{user.nama}]: ").strip() or user.nama
                email = input(f"Email [{user.email}]: ").strip() or user.email
                telp = input(f"Nomor Telepon [{user.nomor_telepon}]: ").strip()
                alamat = input(f"Alamat [{user.alamat}]: ").strip()
                _, pesan = auth_service.kelola_profil_user(
                    user, nama, email, telp, alamat, ""
                )
                print(pesan)
            elif aksi == "2":
                print("Membuka penyimpanan lokal untuk memilih file CV...")
                path_sumber = _pilih_file_cv()
                if not path_sumber:
                    print("Unggah CV dibatalkan.")
                    continue
                _, pesan = auth_service.unggah_cv_user(user, path_sumber)
                print(pesan)
            elif aksi == "3":
                lama = input("Password lama: ").strip()
                baru = input("Password baru: ").strip()
                try:
                    if user.ubah_password(lama, baru):
                        pengguna_dao.update(user)
                        print("Password berhasil diperbarui.")
                    else:
                        print("Password lama tidak cocok.")
                except ValueError as exc:
                    print(f"Gagal: {exc}")

        elif pilihan == "4":
            print("\n--- Pantau Status Lamaran Saya ---")
            daftar = lamaran_service.daftar_lamaran_user(user.id_pengguna)
            if not daftar:
                print("Anda belum memiliki riwayat lamaran.")
                continue
            for lm in daftar:
                catatan = lm.catatan_hrd or "-"
                print(
                    f"[{lm.id_lamaran}] {lm.lowongan.posisi} - "
                    f"{lm.lowongan.perusahaan.nama} | Status: {lm.status.value} | "
                    f"Catatan HRD: {catatan}"
                )

        elif pilihan == "5":
            print("\n--- Ajukan Pendaftaran Perusahaan ---")
            nama_pt = input("Nama Perusahaan: ").strip()
            alamat_pt = input("Alamat Perusahaan: ").strip()
            email_pt = input("Email Perusahaan: ").strip()
            deskripsi_pt = input("Deskripsi Perusahaan: ").strip()
            _, pesan = verifikasi_service.ajukan_perusahaan(
                user, nama_pt, alamat_pt, email_pt, deskripsi_pt
            )
            print(pesan)

        elif pilihan == "0":
            auth_service.logout()
            print("Logout berhasil.")
            break
        else:
            print("Pilihan tidak valid.")


def main() -> None:
    pengguna_dao = PenggunaDAOImpl()
    perusahaan_dao = PerusahaanDAOImpl()
    lowongan_dao = LowonganDAOImpl()
    lamaran_dao = LamaranDAOImpl()
    session = Session()
    auth_service = AuthService(pengguna_dao, session)
    verifikasi_service = VerifikasiService(perusahaan_dao, pengguna_dao)
    lowongan_service = LowonganService(lowongan_dao)
    lamaran_service = LamaranService(lowongan_dao, lamaran_dao)

    while True:
        print("\n=== GET A JOB - SISTEM LOWONGAN KERJA ===")
        print("1. Login")
        print("2. Sign Up (Registrasi User)")
        print("0. Keluar")
        pilih = input("Pilih menu: ").strip()

        if pilih == "0":
            print("Sampai jumpa!")
            break
        if pilih == "2":
            print("\n--- Registrasi Akun User ---")
            nama = input("Nama lengkap: ").strip()
            email = input("Email: ").strip()
            password = input("Password: ").strip()
            konfirmasi = input("Konfirmasi Password: ").strip()
            nomor_telepon = input("Nomor Telepon (opsional): ").strip()
            alamat = input("Alamat (opsional): ").strip()
            _, pesan, _ = auth_service.sign_up(
                nama=nama,
                email=email,
                password=password,
                konfirmasi_password=konfirmasi,
                nomor_telepon=nomor_telepon,
                alamat=alamat,
            )
            print(pesan)
            continue
        if pilih != "1":
            print("Pilihan tidak valid.")
            continue

        email = input("Email: ").strip()
        password = input("Password: ").strip()
        ok, pesan, pengguna = auth_service.login(email, password)
        print(pesan)
        if not ok or pengguna is None:
            continue

        if isinstance(pengguna, AdminSistem):
            _jalankan_dashboard_admin_sistem(
                pengguna, verifikasi_service, lowongan_service, auth_service, pengguna_dao
            )
        elif isinstance(pengguna, AdminPerusahaan):
            _jalankan_dashboard_admin_perusahaan(
                pengguna, verifikasi_service, auth_service, pengguna_dao
            )
        elif isinstance(pengguna, User):
            _jalankan_dashboard_user(
                pengguna,
                auth_service,
                lowongan_service,
                lamaran_service,
                verifikasi_service,
                pengguna_dao,
            )
        else:
            pengguna.tampilkan_dashboard()
            print("Menu interaktif untuk role ini belum diaktifkan pada tahap ini.")
            auth_service.logout()


if __name__ == "__main__":
    main()
