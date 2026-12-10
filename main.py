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
    pilih = CLITheme.pilih_menu(
        "Pilih aksi",
        [
            ("1", "Ubah Nama & Email"),
            ("2", "Ubah Password"),
            ("0", "Kembali"),
        ],
        role=role,
    )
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
        pilihan = CLITheme.pilih_menu(
            "Pilih menu",
            [
                ("1", "Verifikasi Pengajuan Perusahaan"),
                ("2", "Kelola Akun Pengguna"),
                ("3", "Kelola Status Perusahaan"),
                ("4", "Pantau Lowongan Global"),
                ("5", "Ubah Profil & Password Akun"),
                ("0", "Logout"),
            ],
            role=role,
            tampilkan_opsi_fallback=False,
        )

        if pilihan == "1":
            CLITheme.clear()
            daftar = verifikasi_service.daftar_pengajuan()
            if not daftar:
                CLITheme.section("Verifikasi Pengajuan Perusahaan", role)
                CLITheme.info("Belum ada pengajuan perusahaan.")
                CLITheme.jeda()
                continue
            CLITheme.tabel_pengajuan(
                daftar, judul=f"Daftar Pengajuan Perusahaan ({len(daftar)} masuk)"
            )
            id_p = _input_int("\nMasukkan ID Pengajuan untuk diverifikasi (0 batal): ")
            if not id_p:
                if id_p is None:
                    CLITheme.jeda()
                continue
            disetujui = CLITheme.konfirmasi_panah(
                "Setujui pengajuan perusahaan ini?",
                role=role,
                label_ya="Setujui",
                label_tidak="Tolak",
            )
            if disetujui:
                ok, pesan = verifikasi_service.proses_verifikasi(admin, id_p, True)
                CLITheme.tampilkan_hasil(ok, pesan)
                CLITheme.jeda()
            else:
                alasan = CLITheme.input("Alasan penolakan: ").strip()
                ok, pesan = verifikasi_service.proses_verifikasi(admin, id_p, False, alasan)
                CLITheme.tampilkan_hasil(ok, pesan)
                CLITheme.jeda()

        elif pilihan == "2":
            CLITheme.clear()
            daftar_u = verifikasi_service.daftar_pengguna()
            if not daftar_u:
                CLITheme.section("Daftar Pengguna Sistem", role)
                CLITheme.info("Belum ada pengguna terdaftar.")
                CLITheme.jeda()
                continue
            CLITheme.tabel_pengguna(
                daftar_u, judul=f"Daftar Pengguna Sistem ({len(daftar_u)} akun)"
            )
            id_u = _input_int("\nMasukkan ID Pengguna yang akan dikelola (0 batal): ")
            if not id_u:
                if id_u is None:
                    CLITheme.jeda()
                continue
            aksi = CLITheme.pilih_menu(
                "Pilih aksi pengelolaan akun",
                [
                    ("a", "Aktifkan Akun"),
                    ("n", "Nonaktifkan Akun"),
                    ("0", "Batal"),
                ],
                role=role,
            )
            if aksi in ("a", "n"):
                ok, pesan = verifikasi_service.ubah_status_pengguna(admin, id_u, aksi == "a")
                CLITheme.tampilkan_hasil(ok, pesan)
                CLITheme.jeda()

        elif pilihan == "3":
            CLITheme.clear()
            daftar_pt = verifikasi_service.daftar_perusahaan()
            if not daftar_pt:
                CLITheme.section("Kelola Status Perusahaan", role)
                CLITheme.info("Belum ada perusahaan terdaftar.")
                CLITheme.jeda()
                continue
            CLITheme.tabel_perusahaan(
                daftar_pt, judul=f"Daftar Perusahaan ({len(daftar_pt)} terdaftar)"
            )
            id_pt = _input_int("\nMasukkan ID Perusahaan (0 batal): ")
            if not id_pt:
                if id_pt is None:
                    CLITheme.jeda()
                continue
            st = CLITheme.pilih_menu(
                "Pilih status baru",
                [
                    ("1", "DIAJUKAN"),
                    ("2", "DISETUJUI"),
                    ("3", "DITOLAK"),
                    ("0", "Batal"),
                ],
                role=role,
            )
            mapping = {
                "1": StatusVerifikasi.DIAJUKAN,
                "2": StatusVerifikasi.DISETUJUI,
                "3": StatusVerifikasi.DITOLAK,
            }
            if st == "0":
                continue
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
            daftar_loker = lowongan_service.daftar_lowongan_global(admin)
            if not daftar_loker:
                CLITheme.section("Pantau Lowongan Global", role)
                CLITheme.info("Belum ada lowongan pekerjaan.")
            else:
                CLITheme.tabel_lowongan(
                    daftar_loker,
                    judul=f"Pantau Lowongan Global ({len(daftar_loker)} lowongan)",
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
        pilihan = CLITheme.pilih_menu(
            "Pilih menu",
            [
                ("1", "Lihat & Kelola Profil Perusahaan"),
                ("2", "Buat Akun HRD"),
                ("3", "Kelola Akun HRD (Daftar / Ubah Jabatan / Nonaktifkan)"),
                ("4", "Ubah Profil & Password Akun"),
                ("0", "Logout"),
            ],
            role=role,
            tampilkan_opsi_fallback=False,
        )
        pt = admin_pt.perusahaan

        if pilihan == "1":
            CLITheme.clear()
            CLITheme.panel_detail(
                "Profil Perusahaan",
                [
                    ("Nama", pt.nama),
                    ("Alamat", pt.alamat),
                    ("Email", pt.email),
                    ("Deskripsi", pt.deskripsi),
                    ("Status", CLITheme._rich_status(pt.status_verifikasi.value)),
                ],
                border_style="blue",
            )
            if CLITheme.konfirmasi_panah("Ubah profil perusahaan?", role=role, default=False):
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
            daftar_hrd = verifikasi_service.daftar_hrd_perusahaan(admin_pt)
            if not daftar_hrd:
                CLITheme.section(f"Daftar Akun HRD — {pt.nama}", role)
                CLITheme.info("Belum ada akun HRD pada perusahaan ini.")
                CLITheme.jeda()
                continue
            CLITheme.tabel_hrd(
                daftar_hrd, judul=f"Daftar Akun HRD — {pt.nama} ({len(daftar_hrd)} akun)"
            )
            aksi = CLITheme.pilih_menu(
                "Pilih aksi",
                [
                    ("1", "Ubah Jabatan"),
                    ("2", "Nonaktifkan HRD"),
                    ("0", "Kembali"),
                ],
                role=role,
            )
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


def _proses_kirim_lamaran_user(
    user: User,
    auth_service: AuthService,
    lamaran_service: LamaranService,
) -> None:
    """Memproses pengajuan lamaran User; menawarkan unggah CV langsung bila belum tersedia."""
    role = user.get_role()
    id_loker = _input_int("Masukkan ID Lowongan: ")
    if id_loker is None:
        return

    if not user.cv_path:
        CLITheme.info("Akun Anda belum memiliki berkas CV yang diunggah.")
        if not CLITheme.konfirmasi_panah(
            "Ingin upload CV sekarang?", role=role, default=True
        ):
            CLITheme.info(
                "Pengajuan lamaran dibatalkan. Silakan unggah CV melalui menu Profil & CV."
            )
            return
        path_sumber = _pilih_file_cv()
        if not path_sumber:
            CLITheme.info("Unggah CV dibatalkan.")
            return
        ok_cv, pesan_cv = auth_service.unggah_cv_user(user, path_sumber)
        CLITheme.tampilkan_hasil(ok_cv, pesan_cv)
        if not ok_cv:
            return

    ok, pesan = lamaran_service.ajukan_lamaran(user, id_loker)
    CLITheme.tampilkan_hasil(ok, pesan)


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
        pilihan = CLITheme.pilih_menu(
            "Pilih menu",
            [
                ("1", "Cari & Filter Lowongan"),
                ("2", "Kirim Lamaran Pekerjaan"),
                ("3", "Kelola Profil & Unggah CV"),
                ("4", "Pantau Status Lamaran"),
                ("5", "Ajukan Pendaftaran Perusahaan"),
                ("0", "Logout"),
            ],
            role=role,
            tampilkan_opsi_fallback=False,
        )

        if pilihan == "1":
            CLITheme.clear()
            CLITheme.section("Cari & Filter Lowongan", role)
            lowongan_terbuka = lowongan_service.cari_lowongan()

            grup_posisi: dict[str, dict[str, object]] = {}
            lokasi_hitung: dict[str, int] = {}
            for loker in lowongan_terbuka:
                posisi_rapi = loker.posisi.strip()
                kunci_pos = posisi_rapi.lower()
                if posisi_rapi:
                    info = grup_posisi.get(kunci_pos)
                    teks_cari = " ".join(
                        [
                            posisi_rapi,
                            loker.perusahaan.nama,
                            loker.lokasi,
                            loker.deskripsi,
                            loker.persyaratan,
                        ]
                    )
                    if info is None:
                        grup_posisi[kunci_pos] = {
                            "label": posisi_rapi,
                            "perusahaan": [loker.perusahaan.nama],
                            "lokasi": [loker.lokasi],
                            "cari": [teks_cari],
                        }
                    else:
                        info["perusahaan"].append(loker.perusahaan.nama)  # type: ignore[union-attr]
                        info["lokasi"].append(loker.lokasi)  # type: ignore[union-attr]
                        info["cari"].append(teks_cari)  # type: ignore[union-attr]

                lok_rapi = loker.lokasi.strip()
                if lok_rapi:
                    lokasi_hitung[lok_rapi] = lokasi_hitung.get(lok_rapi, 0) + 1

            saran_posisi: list[tuple[str, str, str]] = []
            for info in grup_posisi.values():
                daftar_pt: list[str] = info["perusahaan"]  # type: ignore[assignment]
                daftar_lok: list[str] = info["lokasi"]  # type: ignore[assignment]
                meta = (
                    f"{daftar_pt[0]} • {daftar_lok[0]}"
                    if len(daftar_pt) == 1
                    else f"{len(daftar_pt)} lowongan terbuka"
                )
                saran_posisi.append(
                    (
                        str(info["label"]),
                        meta,
                        " ".join(info["cari"]),  # type: ignore[arg-type]
                    )
                )

            saran_lokasi: list[tuple[str, str, str]] = [
                (lok, f"{jml} lowongan terbuka", lok)
                for lok, jml in lokasi_hitung.items()
            ]

            kriteria = CLITheme.input_dengan_saran(
                "Kata kunci posisi/deskripsi",
                saran_posisi,
                role=role,
                placeholder="kosongkan = semua",
            )
            lokasi = CLITheme.input_dengan_saran(
                "Filter lokasi",
                saran_lokasi,
                role=role,
                placeholder="kosongkan = semua",
            )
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
            CLITheme.tabel_lowongan(
                hasil, judul=f"Hasil Pencarian Lowongan ({len(hasil)} ditemukan)"
            )
            if CLITheme.konfirmasi_panah("Lamar salah satu lowongan?", role=role, default=False):
                _proses_kirim_lamaran_user(user, auth_service, lamaran_service)
                CLITheme.jeda()

        elif pilihan == "2":
            CLITheme.clear()
            CLITheme.section("Kirim Lamaran Pekerjaan", role)
            _proses_kirim_lamaran_user(user, auth_service, lamaran_service)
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
            aksi = CLITheme.pilih_menu(
                "Pilih aksi",
                [
                    ("1", "Ubah Profil"),
                    ("2", "Unggah CV (Buka Storage)"),
                    ("3", "Ubah Password"),
                    ("0", "Kembali"),
                ],
                role=role,
            )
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
            daftar = lamaran_service.daftar_lamaran_user(user.id_pengguna)
            if not daftar:
                CLITheme.section("Pantau Status Lamaran Saya", role)
                CLITheme.info("Anda belum memiliki riwayat lamaran.")
                CLITheme.jeda()
                continue
            CLITheme.tabel_lamaran_user(daftar)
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
            CLITheme.panel_detail(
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
                    ("Status", CLITheme._rich_status(lm_det.status.value)),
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
                border_style="green",
            )
            if lm_det.report_path:
                if CLITheme.konfirmasi_panah(
                    "Buka file PDF Surat Keputusan sekarang?", role=role, default=True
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
        pilihan = CLITheme.pilih_menu(
            "Pilih menu",
            [
                ("1", "Buat Lowongan Baru"),
                ("2", "Kelola Lowongan Perusahaan (Lihat / Ubah / Buka / Tutup)"),
                ("3", "Review & Putuskan Lamaran Masuk"),
                ("4", "Ubah Profil & Password Akun"),
                ("0", "Logout"),
            ],
            role=role,
            tampilkan_opsi_fallback=False,
        )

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
            langsung_buka = CLITheme.konfirmasi_panah(
                "Langsung buka lowongan (TERBUKA)?", role=role, default=True
            )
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
            daftar_loker = lowongan_service.daftar_lowongan_perusahaan(hrd)
            if not daftar_loker:
                CLITheme.section(f"Daftar Lowongan {hrd.perusahaan.nama}", role)
                CLITheme.info("Belum ada lowongan pada perusahaan ini.")
                CLITheme.jeda()
                continue
            loker_map = {l.id_lowongan: l for l in daftar_loker}
            CLITheme.tabel_lowongan(
                daftar_loker,
                judul=f"Daftar Lowongan {hrd.perusahaan.nama} ({len(daftar_loker)} lowongan)",
                tampilkan_perusahaan=False,
            )
            aksi = CLITheme.pilih_menu(
                "Pilih aksi",
                [
                    ("1", "Ubah Detail"),
                    ("2", "Buka Lowongan"),
                    ("3", "Tutup Lowongan"),
                    ("0", "Kembali"),
                ],
                role=role,
            )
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
            daftar_lamaran = lamaran_service.daftar_lamaran_perusahaan(hrd)
            if not daftar_lamaran:
                CLITheme.section(f"Daftar Lamaran Masuk ({hrd.perusahaan.nama})", role)
                CLITheme.info("Belum ada lamaran masuk untuk perusahaan ini.")
                CLITheme.jeda()
                continue
            CLITheme.tabel_lamaran_hrd(
                daftar_lamaran,
                judul=f"Daftar Lamaran Masuk — {hrd.perusahaan.nama} ({len(daftar_lamaran)} masuk)",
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
            CLITheme.panel_detail(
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
                    ("Status", CLITheme._rich_status(detail["status"])),
                    ("Laporan PDF", detail.get("report_path") or "-"),
                ],
                border_style="magenta",
            )

            if detail["cv_path"]:
                if CLITheme.konfirmasi_panah("Buka file CV pelamar?", role=role, default=False):
                    ok_cv, pesan_cv = _buka_file_cv(detail["cv_path"])
                    CLITheme.tampilkan_hasil(ok_cv, pesan_cv)

            if detail["status"] != StatusLamaran.MENUNGGU_REVIEW.value:
                CLITheme.info(
                    "Status akhir lamaran sudah final dan dikunci (tidak dapat diubah kembali)."
                )
                if detail.get("report_path"):
                    if CLITheme.konfirmasi_panah(
                        "Buka file PDF Surat Keputusan?", role=role, default=True
                    ):
                        ok_pdf, pesan_pdf = _buka_file_lokal(
                            detail["report_path"], "Laporan Keputusan PDF"
                        )
                        CLITheme.tampilkan_hasil(ok_pdf, pesan_pdf)
                CLITheme.jeda()
                continue

            keputusan = CLITheme.pilih_menu(
                "Tetapkan Keputusan Akhir",
                [
                    ("1", "DITERIMA"),
                    ("2", "DITOLAK"),
                    ("0", "Kembali"),
                ],
                role=role,
            )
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
        pilih = CLITheme.pilih_menu(
            "Pilih menu",
            [
                ("1", "Login"),
                ("2", "Sign Up (Registrasi User)"),
                ("0", "Keluar"),
            ],
            role="GUEST",
        )

        if pilih == "0":
            CLITheme.clear("Menutup aplikasi")
            CLITheme.panel_detail(
                "Sampai Jumpa!",
                [
                    ("Aplikasi", "GET A JOB — Portal Rekrutmen & Pencarian Kerja"),
                    ("Status", "Terima kasih telah menggunakan layanan kami."),
                ],
                border_style="cyan",
                role="GUEST",
            )
            CLITheme.info("Sampai jumpa!")
            break
        if pilih == "2":
            CLITheme.clear()
            CLITheme.section(
                "Registrasi Akun User",
                "GUEST",
                "Masukkan '0' untuk membatalkan registrasi",
            )
            CLITheme.panel_detail(
                "Form Registrasi Akun",
                [
                    ("Data Wajib", "Nama lengkap, Email, Password, Konfirmasi Password"),
                    ("Opsional", "Nomor Telepon, Alamat (ketik '0' untuk batal)"),
                ],
                border_style="cyan",
                role="GUEST",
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
        CLITheme.panel_detail(
            "Form Login Pengguna",
            [
                ("Akses", "Masukkan Email dan Password akun Anda"),
                ("Batal", "Ketik '0' kapan saja untuk kembali ke menu utama"),
            ],
            border_style="cyan",
            role="GUEST",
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
