from __future__ import annotations

import os
import subprocess
import sys

from dao.lamaran_dao_impl import LamaranDAOImpl
from dao.lowongan_dao_impl import LowonganDAOImpl
from dao.pengguna_dao_impl import PenggunaDAOImpl
from dao.perusahaan_dao_impl import PerusahaanDAOImpl
from models.admin_perusahaan import AdminPerusahaan
from models.admin_sistem import AdminSistem
from models.enums import StatusLamaran, StatusVerifikasi
from models.hrd import HRD
from models.pengguna import Pengguna
from models.user import User
from services.auth_service import AuthService
from services.lamaran_service import LamaranService
from services.lowongan_service import LowonganService
from services.verifikasi_service import VerifikasiService
from util.cli_theme import CLITheme
from util.session import Session
from util.validator import Validator


def _input_int(prompt: str) -> int | None:
    try:
        return int(CLITheme.input(prompt).strip())
    except ValueError:
        CLITheme.gagal("Input harus berupa angka.")
        return None


def _input_float(prompt: str, default: float | None = None) -> float | None:
    raw = CLITheme.input(prompt).strip()
    if not raw and default is not None:
        return default
    try:
        return float(raw)
    except ValueError:
        CLITheme.gagal("Input harus berupa angka.")
        return None


def _input_teks_loop(prompt: str, nama_field: str = "Input") -> str | None:
    while True:
        raw = CLITheme.input(prompt).strip()
        if raw == "0":
            return None
        try:
            return Validator.cek_teks(raw, nama_field)
        except ValueError as exc:
            CLITheme.gagal(f"{exc} Silakan coba lagi atau masukkan '0' untuk batal.")


def _input_email_loop(prompt: str = "Email (0 batal): ") -> str | None:
    while True:
        raw = CLITheme.input(prompt).strip()
        if raw == "0":
            return None
        try:
            return Validator.cek_email(raw)
        except ValueError as exc:
            CLITheme.gagal(f"{exc} Silakan coba lagi atau masukkan '0' untuk batal.")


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
        return CLITheme.input("Masukkan path lengkap file CV (.pdf/.doc/.docx): ").strip()


def _buka_file_lokal(file_path: str, label: str = "File") -> tuple[bool, str]:
    path = (file_path or "").strip()
    if not path:
        return False, f"{label} belum tersedia."

    abs_path = os.path.abspath(path)
    if not os.path.isfile(abs_path):
        return False, f"{label} tidak ditemukan di lokasi: {abs_path}"

    try:
        if os.name == "nt":
            os.startfile(abs_path)  # type: ignore[attr-defined]
        elif sys.platform == "darwin":
            subprocess.Popen(["open", abs_path])
        else:
            subprocess.Popen(["xdg-open", abs_path])
        return True, f"Membuka {label}: {abs_path}"
    except OSError as exc:
        return False, f"Gagal membuka {label}: {exc}"


def _buka_file_cv(cv_path: str) -> tuple[bool, str]:
    if not (cv_path or "").strip():
        return False, "Pelamar belum mengunggah file CV."
    return _buka_file_lokal(cv_path, "file CV")


def _menu_ubah_akun_pribadi(
    pengguna: Pengguna, auth_service: AuthService, pengguna_dao: PenggunaDAOImpl
) -> None:
    role = pengguna.get_role()
    CLITheme.clear()
    CLITheme.section("Ubah Profil & Password Akun", role, f"Akun: {pengguna.nama} ({pengguna.email})")
    CLITheme.menu_opsi("1", "Ubah Nama & Email", role)
    CLITheme.menu_opsi("2", "Ubah Password", role)
    CLITheme.menu_opsi("0", "Kembali", role)
    pilih = CLITheme.input("\nPilih aksi: ").strip()
    if pilih == "1":
        nama = CLITheme.input(f"Nama baru [{pengguna.nama}]: ").strip() or pengguna.nama
        email = CLITheme.input(f"Email baru [{pengguna.email}]: ").strip() or pengguna.email
        ok, pesan = auth_service.ubah_profil_akun(pengguna, nama, email)
        CLITheme.tampilkan_hasil(ok, pesan)
        CLITheme.jeda()
    elif pilih == "2":
        lama = CLITheme.input("Password lama: ").strip()
        baru = CLITheme.input("Password baru: ").strip()
        try:
            if pengguna.ubah_password(lama, baru):
                pengguna_dao.update(pengguna)
                CLITheme.sukses("Password berhasil diperbarui.")
            else:
                CLITheme.gagal("Password lama tidak cocok.")
        except ValueError as exc:
            CLITheme.gagal(f"Gagal: {exc}")
        CLITheme.jeda()


def _jalankan_dashboard_admin_sistem(
    admin: AdminSistem,
    verifikasi_service: VerifikasiService,
    lowongan_service: LowonganService,
    auth_service: AuthService,
    pengguna_dao: PenggunaDAOImpl,
) -> None:
    role = admin.get_role()
    while True:
        CLITheme.clear()
        admin.tampilkan_dashboard()
        pilihan = CLITheme.input("\nPilih menu: ").strip()

        if pilihan == "1":
            CLITheme.clear()
            CLITheme.section("Verifikasi Pengajuan Perusahaan", role)
            daftar = verifikasi_service.daftar_pengajuan()
            if not daftar:
                CLITheme.info("Belum ada pengajuan perusahaan.")
                CLITheme.jeda()
                continue
            for p in daftar:
                print(
                    f"  [{p.id_pengajuan}] {p.nama_perusahaan} | Pemohon: {p.pemohon.nama} "
                    f"({p.pemohon.email}) | {CLITheme.status_badge(p.status.value)}"
                )
            id_p = _input_int("\nMasukkan ID Pengajuan untuk diverifikasi (0 batal): ")
            if not id_p:
                if id_p is None:
                    CLITheme.jeda()
                continue
            keputusan = CLITheme.input("Setujui pengajuan? (y/n): ").strip().lower()
            if keputusan == "y":
                ok, pesan = verifikasi_service.proses_verifikasi(admin, id_p, True)
                CLITheme.tampilkan_hasil(ok, pesan)
                CLITheme.jeda()
            elif keputusan == "n":
                alasan = CLITheme.input("Alasan penolakan: ").strip()
                ok, pesan = verifikasi_service.proses_verifikasi(admin, id_p, False, alasan)
                CLITheme.tampilkan_hasil(ok, pesan)
                CLITheme.jeda()

        elif pilihan == "2":
            CLITheme.clear()
            CLITheme.section("Daftar Pengguna Sistem", role)
            for u in verifikasi_service.daftar_pengguna():
                status = "Aktif" if u.status_aktif else "Nonaktif"
                print(
                    f"  [{u.id_pengguna}] {u.nama} | {u.email} | {u.get_role()} | "
                    f"{CLITheme.status_badge(status)}"
                )
            id_u = _input_int("\nMasukkan ID Pengguna yang akan dikelola (0 batal): ")
            if not id_u:
                if id_u is None:
                    CLITheme.jeda()
                continue
            aksi = CLITheme.input("Aktifkan (a) / Nonaktifkan (n) / Hapus (d): ").strip().lower()
            if aksi in ("a", "n"):
                ok, pesan = verifikasi_service.ubah_status_pengguna(admin, id_u, aksi == "a")
                CLITheme.tampilkan_hasil(ok, pesan)
                CLITheme.jeda()
            elif aksi == "d":
                ok, pesan = verifikasi_service.hapus_pengguna(admin, id_u)
                CLITheme.tampilkan_hasil(ok, pesan)
                CLITheme.jeda()

        elif pilihan == "3":
            CLITheme.clear()
            CLITheme.section("Kelola Status Perusahaan", role)
            daftar_pt = verifikasi_service.daftar_perusahaan()
            if not daftar_pt:
                CLITheme.info("Belum ada perusahaan terdaftar.")
                CLITheme.jeda()
                continue
            for pt in daftar_pt:
                print(
                    f"  [{pt.id_perusahaan}] {pt.nama} | {pt.email} | "
                    f"{CLITheme.status_badge(pt.status_verifikasi.value)}"
                )
            id_pt = _input_int("\nMasukkan ID Perusahaan (0 batal): ")
            if not id_pt:
                if id_pt is None:
                    CLITheme.jeda()
                continue
            print("\nPilih Status Baru:")
            CLITheme.menu_opsi("1", "DIAJUKAN", role)
            CLITheme.menu_opsi("2", "DISETUJUI", role)
            CLITheme.menu_opsi("3", "DITOLAK", role)
            st = CLITheme.input("Pilih status (1/2/3): ").strip()
            mapping = {
                "1": StatusVerifikasi.DIAJUKAN,
                "2": StatusVerifikasi.DISETUJUI,
                "3": StatusVerifikasi.DITOLAK,
            }
            if st in mapping:
                ok, pesan = verifikasi_service.ubah_status_perusahaan(
                    admin, id_pt, mapping[st]
                )
                CLITheme.tampilkan_hasil(ok, pesan)
            else:
                CLITheme.gagal("Status tidak valid.")
            CLITheme.jeda()

        elif pilihan == "4":
            CLITheme.clear()
            CLITheme.section("Pantau Lowongan Global", role)
            daftar_loker = lowongan_service.daftar_lowongan_global(admin)
            if not daftar_loker:
                CLITheme.info("Belum ada lowongan pekerjaan.")
            else:
                for l in daftar_loker:
                    print(
                        f"  [{l.id_lowongan}] {l.posisi} - {l.perusahaan.nama} | {l.lokasi} | "
                        f"Rp{l.gaji_min:,.0f} - Rp{l.gaji_max:,.0f} | "
                        f"{CLITheme.status_badge(l.status.value)}"
                    )
            CLITheme.jeda()

        elif pilihan == "5":
            _menu_ubah_akun_pribadi(admin, auth_service, pengguna_dao)

        elif pilihan == "0":
            auth_service.logout()
            CLITheme.sukses("Logout berhasil.")
            CLITheme.jeda()
            break
        else:
            CLITheme.gagal("Pilihan tidak valid.")
            CLITheme.jeda()


def _jalankan_dashboard_admin_perusahaan(
    admin_pt: AdminPerusahaan,
    verifikasi_service: VerifikasiService,
    auth_service: AuthService,
    pengguna_dao: PenggunaDAOImpl,
) -> None:
    role = admin_pt.get_role()
    while True:
        CLITheme.clear()
        admin_pt.tampilkan_dashboard()
        pilihan = CLITheme.input("\nPilih menu: ").strip()
        pt = admin_pt.perusahaan

        if pilihan == "1":
            CLITheme.clear()
            CLITheme.kartu(
                "Profil Perusahaan",
                [
                    ("Nama", pt.nama),
                    ("Alamat", pt.alamat),
                    ("Email", pt.email),
                    ("Deskripsi", pt.deskripsi),
                    ("Status", CLITheme.status_badge(pt.status_verifikasi.value)),
                ],
                role=role,
            )
            if CLITheme.input("\nUbah profil perusahaan? (y/n): ").strip().lower() == "y":
                nama = CLITheme.input(f"Nama [{pt.nama}]: ").strip() or pt.nama
                alamat = CLITheme.input(f"Alamat [{pt.alamat}]: ").strip() or pt.alamat
                email = CLITheme.input(f"Email [{pt.email}]: ").strip() or pt.email
                deskripsi = CLITheme.input(f"Deskripsi [{pt.deskripsi}]: ").strip() or pt.deskripsi
                ok, pesan = verifikasi_service.kelola_profil_perusahaan(
                    admin_pt, nama, alamat, deskripsi, email
                )
                CLITheme.tampilkan_hasil(ok, pesan)
                CLITheme.jeda()

        elif pilihan == "2":
            CLITheme.clear()
            CLITheme.section("Buat Akun HRD", role, f"Perusahaan: {pt.nama}")
            nama = CLITheme.input("Nama HRD: ").strip()
            email = CLITheme.input("Email HRD: ").strip()
            password = CLITheme.input("Password awal: ").strip()
            jabatan = CLITheme.input("Jabatan: ").strip()
            ok, pesan, _ = verifikasi_service.buat_akun_hrd(
                admin_pt, nama, email, password, jabatan
            )
            CLITheme.tampilkan_hasil(ok, pesan)
            CLITheme.jeda()

        elif pilihan == "3":
            CLITheme.clear()
            CLITheme.section(f"Daftar Akun HRD — {pt.nama}", role)
            daftar_hrd = verifikasi_service.daftar_hrd_perusahaan(admin_pt)
            if not daftar_hrd:
                CLITheme.info("Belum ada akun HRD pada perusahaan ini.")
                CLITheme.jeda()
                continue
            for h in daftar_hrd:
                status = "Aktif" if h.status_aktif else "Nonaktif"
                print(
                    f"  [{h.id_pengguna}] {h.nama} | {h.email} | "
                    f"Jabatan: {h.jabatan} | {CLITheme.status_badge(status)}"
                )
            print("\nPilih Aksi:")
            CLITheme.menu_opsi("1", "Ubah Jabatan", role)
            CLITheme.menu_opsi("2", "Nonaktifkan HRD", role)
            CLITheme.menu_opsi("0", "Kembali", role)
            aksi = CLITheme.input("Pilih aksi: ").strip()
            if aksi == "1":
                id_hrd = _input_int("ID HRD: ")
                if id_hrd is not None:
                    jabatan = CLITheme.input("Jabatan baru: ").strip()
                    ok, pesan = verifikasi_service.ubah_jabatan_hrd(
                        admin_pt, id_hrd, jabatan
                    )
                    CLITheme.tampilkan_hasil(ok, pesan)
                CLITheme.jeda()
            elif aksi == "2":
                id_hrd = _input_int("ID HRD: ")
                if id_hrd is not None:
                    ok, pesan = verifikasi_service.nonaktifkan_hrd(admin_pt, id_hrd)
                    CLITheme.tampilkan_hasil(ok, pesan)
                CLITheme.jeda()

        elif pilihan == "4":
            _menu_ubah_akun_pribadi(admin_pt, auth_service, pengguna_dao)

        elif pilihan == "0":
            auth_service.logout()
            CLITheme.sukses("Logout berhasil.")
            CLITheme.jeda()
            break
        else:
            CLITheme.gagal("Pilihan tidak valid.")
            CLITheme.jeda()


def _jalankan_dashboard_user(
    user: User,
    auth_service: AuthService,
    lowongan_service: LowonganService,
    lamaran_service: LamaranService,
    verifikasi_service: VerifikasiService,
    pengguna_dao: PenggunaDAOImpl,
) -> None:
    role = user.get_role()
    while True:
        CLITheme.clear()
        user.tampilkan_dashboard()
        pilihan = CLITheme.input("\nPilih menu: ").strip()

        if pilihan == "1":
            CLITheme.clear()
            CLITheme.section("Cari & Filter Lowongan", role)
            kriteria = CLITheme.input("Kata kunci posisi/deskripsi (kosongkan = semua): ").strip()
            lokasi = CLITheme.input("Filter lokasi (kosongkan = semua): ").strip()
            gaji_str = CLITheme.input("Filter gaji minimal (kosongkan = semua): ").strip()
            gaji_min: float | None = None
            if gaji_str:
                try:
                    gaji_min = float(gaji_str)
                except ValueError:
                    CLITheme.gagal("Filter gaji harus berupa angka.")
                    CLITheme.jeda()
                    continue
            hasil = lowongan_service.cari_lowongan(kriteria, lokasi, gaji_min)
            if not hasil:
                CLITheme.info("Tidak ada lowongan terbuka yang sesuai kriteria.")
                CLITheme.jeda()
                continue
            CLITheme.section(f"Hasil Pencarian ({len(hasil)} lowongan)", role)
            for l in hasil:
                print(
                    f"  [{l.id_lowongan}] {l.posisi} - {l.perusahaan.nama} | {l.lokasi} | "
                    f"Rp{l.gaji_min:,.0f} - Rp{l.gaji_max:,.0f} | {CLITheme.status_badge(l.status.value)}"
                )
            if CLITheme.input("\nLamar salah satu lowongan? (y/n): ").strip().lower() == "y":
                id_loker = _input_int("Masukkan ID Lowongan: ")
                if id_loker is not None:
                    ok, pesan = lamaran_service.ajukan_lamaran(user, id_loker)
                    CLITheme.tampilkan_hasil(ok, pesan)
                CLITheme.jeda()

        elif pilihan == "2":
            CLITheme.clear()
            CLITheme.section("Kirim Lamaran Pekerjaan", role)
            id_loker = _input_int("Masukkan ID Lowongan: ")
            if id_loker is not None:
                ok, pesan = lamaran_service.ajukan_lamaran(user, id_loker)
                CLITheme.tampilkan_hasil(ok, pesan)
            CLITheme.jeda()

        elif pilihan == "3":
            CLITheme.clear()
            CLITheme.kartu(
                "Profil & CV Saya",
                [
                    ("Nama", user.nama),
                    ("Email", user.email),
                    ("Nomor Telepon", user.nomor_telepon or "-"),
                    ("Alamat", user.alamat or "-"),
                    ("CV Path", user.cv_path or "-"),
                ],
                role=role,
            )
            print("\nPilih Aksi:")
            CLITheme.menu_opsi("1", "Ubah Profil", role)
            CLITheme.menu_opsi("2", "Unggah CV (Buka Storage)", role)
            CLITheme.menu_opsi("3", "Ubah Password", role)
            CLITheme.menu_opsi("0", "Kembali", role)
            aksi = CLITheme.input("Pilih aksi: ").strip()
            if aksi == "1":
                nama = CLITheme.input(f"Nama [{user.nama}]: ").strip() or user.nama
                email = CLITheme.input(f"Email [{user.email}]: ").strip() or user.email
                telp = CLITheme.input(f"Nomor Telepon [{user.nomor_telepon}]: ").strip()
                alamat = CLITheme.input(f"Alamat [{user.alamat}]: ").strip()
                ok, pesan = auth_service.kelola_profil_user(
                    user, nama, email, telp, alamat, ""
                )
                CLITheme.tampilkan_hasil(ok, pesan)
                CLITheme.jeda()
            elif aksi == "2":
                CLITheme.info("Membuka penyimpanan lokal untuk memilih file CV...")
                path_sumber = _pilih_file_cv()
                if not path_sumber:
                    CLITheme.info("Unggah CV dibatalkan.")
                    CLITheme.jeda()
                    continue
                ok, pesan = auth_service.unggah_cv_user(user, path_sumber)
                CLITheme.tampilkan_hasil(ok, pesan)
                CLITheme.jeda()
            elif aksi == "3":
                lama = CLITheme.input("Password lama: ").strip()
                baru = CLITheme.input("Password baru: ").strip()
                try:
                    if user.ubah_password(lama, baru):
                        pengguna_dao.update(user)
                        CLITheme.sukses("Password berhasil diperbarui.")
                    else:
                        CLITheme.gagal("Password lama tidak cocok.")
                except ValueError as exc:
                    CLITheme.gagal(f"Gagal: {exc}")
                CLITheme.jeda()

        elif pilihan == "4":
            CLITheme.clear()
            CLITheme.section("Pantau Status Lamaran Saya", role)
            daftar = lamaran_service.daftar_lamaran_user(user.id_pengguna)
            if not daftar:
                CLITheme.info("Anda belum memiliki riwayat lamaran.")
                CLITheme.jeda()
                continue
            for lm in daftar:
                info_pdf = " | [Laporan PDF Tersedia]" if lm.report_path else ""
                print(
                    f"  [{lm.id_lamaran}] {lm.lowongan.posisi} - "
                    f"{lm.lowongan.perusahaan.nama} | {CLITheme.status_badge(lm.status.value)}{info_pdf}"
                )
            id_lm = _input_int(
                "\nMasukkan ID Lamaran untuk melihat detail & laporan (0 kembali): "
            )
            if not id_lm:
                if id_lm is None:
                    CLITheme.jeda()
                continue
            ok_det, pesan_det, lm_det = lamaran_service.detail_lamaran_user(user, id_lm)
            if not ok_det or lm_det is None:
                CLITheme.gagal(pesan_det)
                CLITheme.jeda()
                continue
            loker = lm_det.lowongan
            pt = loker.perusahaan
            CLITheme.clear()
            CLITheme.kartu(
                "Detail Lamaran Pekerjaan",
                [
                    ("ID Lamaran", str(lm_det.id_lamaran)),
                    ("Perusahaan", pt.nama),
                    ("Alamat", pt.alamat),
                    ("Posisi", loker.posisi),
                    ("Lokasi", loker.lokasi),
                    ("Rentang Gaji", f"Rp{loker.gaji_min:,.0f} - Rp{loker.gaji_max:,.0f}"),
                    ("HRD Penanggung", f"{loker.dibuat_oleh.nama} ({loker.dibuat_oleh.jabatan})"),
                    ("Tanggal Lamar", str(lm_det.tanggal_lamaran)),
                    ("Status", CLITheme.status_badge(lm_det.status.value)),
                    (
                        "Catatan / Alasan",
                        lm_det.catatan_hrd
                        or ("Lihat pada Laporan PDF" if lm_det.report_path else "-"),
                    ),
                    (
                        "Laporan PDF",
                        lm_det.report_path or "Belum tersedia (menunggu tinjauan HRD)",
                    ),
                ],
                role=role,
            )
            if lm_det.report_path:
                if (
                    CLITheme.input("\nBuka file PDF Surat Keputusan sekarang? (y/n): ")
                    .strip()
                    .lower()
                    == "y"
                ):
                    ok_pdf, pesan_pdf = _buka_file_lokal(
                        lm_det.report_path, "Laporan Keputusan PDF"
                    )
                    CLITheme.tampilkan_hasil(ok_pdf, pesan_pdf)
            CLITheme.jeda()

        elif pilihan == "5":
            CLITheme.clear()
            CLITheme.section("Ajukan Pendaftaran Perusahaan", role)
            nama_pt = CLITheme.input("Nama Perusahaan: ").strip()
            alamat_pt = CLITheme.input("Alamat Perusahaan: ").strip()
            email_pt = CLITheme.input("Email Perusahaan: ").strip()
            deskripsi_pt = CLITheme.input("Deskripsi Perusahaan: ").strip()
            ok, pesan = verifikasi_service.ajukan_perusahaan(
                user, nama_pt, alamat_pt, email_pt, deskripsi_pt
            )
            CLITheme.tampilkan_hasil(ok, pesan)
            CLITheme.jeda()

        elif pilihan == "0":
            auth_service.logout()
            CLITheme.sukses("Logout berhasil.")
            CLITheme.jeda()
            break
        else:
            CLITheme.gagal("Pilihan tidak valid.")
            CLITheme.jeda()


def _jalankan_dashboard_hrd(
    hrd: HRD,
    lowongan_service: LowonganService,
    lamaran_service: LamaranService,
    auth_service: AuthService,
    pengguna_dao: PenggunaDAOImpl,
) -> None:
    role = hrd.get_role()
    while True:
        CLITheme.clear()
        hrd.tampilkan_dashboard()
        pilihan = CLITheme.input("\nPilih menu: ").strip()

        if pilihan == "1":
            CLITheme.clear()
            CLITheme.section(
                "Buat Lowongan Baru",
                role,
                f"HRD: {hrd.nama} ({hrd.jabatan}) — {hrd.perusahaan.nama}",
            )
            posisi = CLITheme.input("Posisi pekerjaan: ").strip()
            deskripsi = CLITheme.input("Deskripsi pekerjaan: ").strip()
            persyaratan = CLITheme.input("Persyaratan: ").strip()
            lokasi = CLITheme.input("Lokasi: ").strip()
            gaji_min = _input_float("Gaji minimal (Rp): ")
            if gaji_min is None:
                CLITheme.jeda()
                continue
            gaji_max = _input_float("Gaji maksimal (Rp): ")
            if gaji_max is None:
                CLITheme.jeda()
                continue
            publikasi = (
                CLITheme.input("Langsung buka lowongan (TERBUKA)? (y/n) [y]: ").strip().lower()
            )
            langsung_buka = publikasi != "n"
            ok, pesan, _ = lowongan_service.buat_lowongan(
                hrd=hrd,
                posisi=posisi,
                deskripsi=deskripsi,
                persyaratan=persyaratan,
                lokasi=lokasi,
                gaji_min=gaji_min,
                gaji_max=gaji_max,
                langsung_buka=langsung_buka,
            )
            CLITheme.tampilkan_hasil(ok, pesan)
            CLITheme.jeda()

        elif pilihan == "2":
            CLITheme.clear()
            CLITheme.section(f"Daftar Lowongan {hrd.perusahaan.nama}", role)
            daftar_loker = lowongan_service.daftar_lowongan_perusahaan(hrd)
            if not daftar_loker:
                CLITheme.info("Belum ada lowongan pada perusahaan ini.")
                CLITheme.jeda()
                continue
            loker_map = {l.id_lowongan: l for l in daftar_loker}
            for l in daftar_loker:
                tutup_info = (
                    f" | Ditutup: {l.tanggal_tutup}" if l.tanggal_tutup else ""
                )
                print(
                    f"  [{l.id_lowongan}] {l.posisi} | {l.lokasi} | "
                    f"Rp{l.gaji_min:,.0f} - Rp{l.gaji_max:,.0f} | "
                    f"{CLITheme.status_badge(l.status.value)}{tutup_info}"
                )
            print("\nPilih Aksi:")
            CLITheme.menu_opsi("1", "Ubah Detail", role)
            CLITheme.menu_opsi("2", "Buka Lowongan", role)
            CLITheme.menu_opsi("3", "Tutup Lowongan", role)
            CLITheme.menu_opsi("0", "Kembali", role)
            aksi = CLITheme.input("Pilih aksi: ").strip()
            if aksi == "1":
                id_loker = _input_int("Masukkan ID Lowongan yang akan diubah: ")
                if id_loker is None:
                    CLITheme.jeda()
                    continue
                target = loker_map.get(id_loker)
                if target is None:
                    CLITheme.gagal("ID Lowongan tidak ditemukan pada perusahaan ini.")
                    CLITheme.jeda()
                    continue
                posisi = CLITheme.input(f"Posisi [{target.posisi}]: ").strip() or target.posisi
                deskripsi = (
                    CLITheme.input(f"Deskripsi [{target.deskripsi}]: ").strip()
                    or target.deskripsi
                )
                persyaratan = (
                    CLITheme.input(f"Persyaratan [{target.persyaratan}]: ").strip()
                    or target.persyaratan
                )
                lokasi = CLITheme.input(f"Lokasi [{target.lokasi}]: ").strip() or target.lokasi
                gaji_min = _input_float(
                    f"Gaji minimal [{target.gaji_min:.0f}]: ", default=target.gaji_min
                )
                if gaji_min is None:
                    CLITheme.jeda()
                    continue
                gaji_max = _input_float(
                    f"Gaji maksimal [{target.gaji_max:.0f}]: ", default=target.gaji_max
                )
                if gaji_max is None:
                    CLITheme.jeda()
                    continue
                ok, pesan = lowongan_service.ubah_lowongan(
                    hrd,
                    id_loker,
                    posisi,
                    deskripsi,
                    persyaratan,
                    lokasi,
                    gaji_min,
                    gaji_max,
                )
                CLITheme.tampilkan_hasil(ok, pesan)
                CLITheme.jeda()
            elif aksi == "2":
                id_loker = _input_int("Masukkan ID Lowongan yang akan dibuka: ")
                if id_loker is not None:
                    ok, pesan = lowongan_service.buka_lowongan(hrd, id_loker)
                    CLITheme.tampilkan_hasil(ok, pesan)
                CLITheme.jeda()
            elif aksi == "3":
                id_loker = _input_int("Masukkan ID Lowongan yang akan ditutup: ")
                if id_loker is not None:
                    ok, pesan = lowongan_service.tutup_lowongan(hrd, id_loker)
                    CLITheme.tampilkan_hasil(ok, pesan)
                CLITheme.jeda()

        elif pilihan == "3":
            CLITheme.clear()
            CLITheme.section(f"Daftar Lamaran Masuk ({hrd.perusahaan.nama})", role)
            daftar_lamaran = lamaran_service.daftar_lamaran_perusahaan(hrd)
            if not daftar_lamaran:
                CLITheme.info("Belum ada lamaran masuk untuk perusahaan ini.")
                CLITheme.jeda()
                continue
            for lm in daftar_lamaran:
                print(
                    f"  [{lm.id_lamaran}] {lm.lowongan.posisi} | Pelamar: {lm.pelamar.nama} "
                    f"({lm.pelamar.email}) | {CLITheme.status_badge(lm.status.value)}"
                )
            id_lm = _input_int("\nMasukkan ID Lamaran untuk ditinjau (0 batal): ")
            if not id_lm:
                if id_lm is None:
                    CLITheme.jeda()
                continue
            ok, pesan, detail = lamaran_service.review_lamaran(hrd, id_lm)
            if not ok or detail is None:
                CLITheme.gagal(pesan)
                CLITheme.jeda()
                continue

            CLITheme.clear()
            CLITheme.kartu(
                "Detail Lamaran & Berkas Pelamar",
                [
                    ("ID Lamaran", str(detail["id_lamaran"])),
                    ("Posisi", detail["posisi"]),
                    ("Nama Pelamar", detail["pelamar"]),
                    ("Email Pelamar", detail["email_pelamar"]),
                    ("Nomor Telepon", detail["nomor_telepon"] or "-"),
                    ("Alamat", detail["alamat"] or "-"),
                    ("Berkas CV", detail["cv_path"] or "-"),
                    ("Tanggal Lamar", str(detail["tanggal_lamaran"])),
                    ("Status", CLITheme.status_badge(detail["status"])),
                    ("Laporan PDF", detail.get("report_path") or "-"),
                ],
                role=role,
            )

            if detail["cv_path"]:
                if CLITheme.input("\nBuka file CV pelamar? (y/n): ").strip().lower() == "y":
                    ok_cv, pesan_cv = _buka_file_cv(detail["cv_path"])
                    CLITheme.tampilkan_hasil(ok_cv, pesan_cv)

            if detail["status"] != StatusLamaran.MENUNGGU_REVIEW.value:
                CLITheme.info(
                    "Status akhir lamaran sudah final dan dikunci (tidak dapat diubah kembali)."
                )
                if detail.get("report_path"):
                    if (
                        CLITheme.input("Buka file PDF Surat Keputusan? (y/n): ").strip().lower()
                        == "y"
                    ):
                        ok_pdf, pesan_pdf = _buka_file_lokal(
                            detail["report_path"], "Laporan Keputusan PDF"
                        )
                        CLITheme.tampilkan_hasil(ok_pdf, pesan_pdf)
                CLITheme.jeda()
                continue

            print("\nTetapkan Keputusan Akhir:")
            CLITheme.menu_opsi("1", "DITERIMA", role)
            CLITheme.menu_opsi("2", "DITOLAK", role)
            CLITheme.menu_opsi("0", "Kembali", role)
            keputusan = CLITheme.input("Pilih keputusan (1/2/0): ").strip()
            if keputusan == "1":
                catatan = CLITheme.input("Catatan evaluasi HRD: ").strip()
                ok_k, pesan_k = lamaran_service.proses_keputusan(
                    hrd, id_lm, StatusLamaran.DITERIMA, catatan
                )
                CLITheme.tampilkan_hasil(ok_k, pesan_k)
                CLITheme.jeda()
            elif keputusan == "2":
                catatan = CLITheme.input("Catatan / alasan penolakan HRD: ").strip()
                ok_k, pesan_k = lamaran_service.proses_keputusan(
                    hrd, id_lm, StatusLamaran.DITOLAK, catatan
                )
                CLITheme.tampilkan_hasil(ok_k, pesan_k)
                CLITheme.jeda()

        elif pilihan == "4":
            _menu_ubah_akun_pribadi(hrd, auth_service, pengguna_dao)

        elif pilihan == "0":
            auth_service.logout()
            CLITheme.sukses("Logout berhasil.")
            CLITheme.jeda()
            break
        else:
            CLITheme.gagal("Pilihan tidak valid.")
            CLITheme.jeda()


def main() -> None:
    pengguna_dao = PenggunaDAOImpl()
    perusahaan_dao = PerusahaanDAOImpl()
    lowongan_dao = LowonganDAOImpl()
    lamaran_dao = LamaranDAOImpl()
    session = Session()
    auth_service = AuthService(pengguna_dao, session)
    verifikasi_service = VerifikasiService(perusahaan_dao, pengguna_dao, lowongan_dao)
    lowongan_service = LowonganService(lowongan_dao)
    lamaran_service = LamaranService(lowongan_dao, lamaran_dao)

    while True:
        CLITheme.clear()
        CLITheme.banner(
            "GET A JOB — SISTEM LOWONGAN KERJA",
            [
                "Portal Rekrutmen & Pencarian Kerja Berbasis OOP",
                "Silakan Login atau Sign Up untuk melanjutkan",
            ],
            role="GUEST",
        )
        CLITheme.menu_opsi("1", "Login", "GUEST")
        CLITheme.menu_opsi("2", "Sign Up (Registrasi User)", "GUEST")
        CLITheme.menu_opsi("0", "Keluar", "GUEST")
        pilih = CLITheme.input("\nPilih menu: ").strip()

        if pilih == "0":
            CLITheme.info("Sampai jumpa!")
            break
        if pilih == "2":
            CLITheme.clear()
            CLITheme.section(
                "Registrasi Akun User",
                "GUEST",
                "Masukkan '0' untuk membatalkan registrasi",
            )
            nama = _input_teks_loop("Nama lengkap (0 batal): ", "Nama")
            if nama is None:
                CLITheme.info("Registrasi dibatalkan.")
                CLITheme.jeda()
                continue
            email = _input_email_loop("Email (0 batal): ")
            if email is None:
                CLITheme.info("Registrasi dibatalkan.")
                CLITheme.jeda()
                continue
            password = _input_teks_loop("Password (0 batal): ", "Password")
            if password is None:
                CLITheme.info("Registrasi dibatalkan.")
                CLITheme.jeda()
                continue
            konfirmasi = CLITheme.input("Konfirmasi Password (0 batal): ").strip()
            if konfirmasi == "0":
                CLITheme.info("Registrasi dibatalkan.")
                CLITheme.jeda()
                continue
            nomor_telepon = CLITheme.input("Nomor Telepon (opsional, 0 batal): ").strip()
            if nomor_telepon == "0":
                CLITheme.info("Registrasi dibatalkan.")
                CLITheme.jeda()
                continue
            alamat = CLITheme.input("Alamat (opsional, 0 batal): ").strip()
            if alamat == "0":
                CLITheme.info("Registrasi dibatalkan.")
                CLITheme.jeda()
                continue
            ok_reg, pesan, _ = auth_service.sign_up(
                nama=nama,
                email=email,
                password=password,
                konfirmasi_password=konfirmasi,
                nomor_telepon=nomor_telepon,
                alamat=alamat,
            )
            CLITheme.tampilkan_hasil(ok_reg, pesan)
            CLITheme.jeda()
            continue
        if pilih != "1":
            CLITheme.gagal("Pilihan tidak valid.")
            CLITheme.jeda()
            continue

        CLITheme.clear()
        CLITheme.section(
            "Login Pengguna",
            "GUEST",
            "Masukkan '0' untuk membatalkan login",
        )
        email = _input_email_loop("Email (0 batal): ")
        if email is None:
            CLITheme.info("Login dibatalkan.")
            CLITheme.jeda()
            continue
        password = _input_teks_loop("Password (0 batal): ", "Password")
        if password is None:
            CLITheme.info("Login dibatalkan.")
            CLITheme.jeda()
            continue
        ok, pesan, pengguna = auth_service.login(email, password)
        if not ok or pengguna is None:
            CLITheme.gagal(pesan)
            CLITheme.jeda()
            continue
        CLITheme.sukses(pesan)

        if isinstance(pengguna, AdminSistem):
            _jalankan_dashboard_admin_sistem(
                pengguna, verifikasi_service, lowongan_service, auth_service, pengguna_dao
            )
        elif isinstance(pengguna, AdminPerusahaan):
            _jalankan_dashboard_admin_perusahaan(
                pengguna, verifikasi_service, auth_service, pengguna_dao
            )
        elif isinstance(pengguna, HRD):
            _jalankan_dashboard_hrd(
                pengguna,
                lowongan_service,
                lamaran_service,
                auth_service,
                pengguna_dao,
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
            CLITheme.info("Menu interaktif untuk role ini belum diaktifkan pada tahap ini.")
            auth_service.logout()
            CLITheme.jeda()


if __name__ == "__main__":
    main()
