from __future__ import annotations

from typing import TYPE_CHECKING, Optional

import mysql.connector

from models.enums import StatusLowongan, StatusVerifikasi
from util.report_generator import ReportGenerator

if TYPE_CHECKING:
    from dao.lamaran_dao import LamaranDAO
    from dao.lowongan_dao import LowonganDAO
    from models.enums import StatusLamaran
    from models.hrd import HRD
    from models.lamaran import Lamaran
    from models.user import User


# [RELASI: Dependency] LamaranService ..> ReportGenerator
class LamaranService:
    def __init__(self, lowongan_dao: LowonganDAO, lamaran_dao: LamaranDAO) -> None:
        # [RELASI: Association] LamaranService --> LowonganDAO
        self.__lowongan_dao: LowonganDAO = lowongan_dao
        # [RELASI: Association] LamaranService --> LamaranDAO
        self.__lamaran_dao: LamaranDAO = lamaran_dao

    def ajukan_lamaran(self, user: User, id_lowongan: int) -> tuple[bool, str]:
        if not user.cv_path:
            return False, "CV wajib diunggah sebelum mengajukan lamaran."

        try:
            lowongan = self.__lowongan_dao.find_by_id(id_lowongan)
            if lowongan is None or lowongan.status != StatusLowongan.TERBUKA:
                return False, "Lowongan tidak ditemukan atau sudah ditutup."
            if lowongan.perusahaan.status_verifikasi != StatusVerifikasi.DISETUJUI:
                return False, "Perusahaan penyedia lowongan sedang tidak aktif atau belum disetujui."

            if self.__lamaran_dao.cek_sudah_melamar(user.id_pengguna, id_lowongan):
                return False, "Anda sudah pernah melamar pada lowongan ini."

            lamaran = user.kirim_lamaran(lowongan)
            self.__lamaran_dao.insert(lamaran)
            return True, "Lamaran terkirim (Menunggu Review)."
        except ValueError as exc:
            return False, str(exc)
        except mysql.connector.IntegrityError:
            return False, "Anda sudah pernah melamar pada lowongan ini."
        except mysql.connector.Error as exc:
            return False, f"Gagal menyimpan lamaran ke database: {exc}"

    def daftar_lamaran_user(self, id_user: int) -> list[Lamaran]:
        try:
            return self.__lamaran_dao.find_by_user(id_user)
        except mysql.connector.Error:
            return []

    def detail_lamaran_user(
        self, user: User, id_lamaran: int
    ) -> tuple[bool, str, Optional[Lamaran]]:
        try:
            lamaran = self.__lamaran_dao.find_by_id(id_lamaran)
            if lamaran is None:
                return False, "Lamaran tidak ditemukan.", None
            if lamaran.pelamar.id_pengguna != user.id_pengguna:
                return False, "Akses ditolak: lamaran ini bukan milik Anda.", None
            return True, "Detail lamaran berhasil dimuat.", lamaran
        except mysql.connector.Error as exc:
            return False, f"Gagal membaca data lamaran dari database: {exc}", None

    def daftar_lamaran_perusahaan(self, hrd: HRD) -> list[Lamaran]:
        try:
            return self.__lamaran_dao.find_by_perusahaan(hrd.perusahaan.id_perusahaan)
        except mysql.connector.Error:
            return []

    def review_lamaran(
        self, hrd: HRD, id_lamaran: int
    ) -> tuple[bool, str, Optional[dict]]:
        try:
            lamaran = self.__lamaran_dao.find_by_id(id_lamaran)
            if lamaran is None:
                return False, "Lamaran tidak ditemukan.", None
            detail = hrd.review_lamaran(lamaran)
            return True, "Detail lamaran berhasil dimuat.", detail
        except ValueError as exc:
            return False, str(exc), None
        except mysql.connector.Error as exc:
            return False, f"Gagal membaca data lamaran dari database: {exc}", None

    def proses_keputusan(
        self,
        hrd: HRD,
        id_lamaran: int,
        status_baru: StatusLamaran,
        catatan: str,
        report_dir: str = "report",
    ) -> tuple[bool, str]:
        try:
            lamaran = self.__lamaran_dao.find_by_id(id_lamaran)
            if lamaran is None:
                return False, "Lamaran tidak ditemukan."
            hrd.putuskan_status(lamaran, status_baru, catatan)
            report_path = ReportGenerator.buat_laporan_keputusan(
                lamaran, hrd, base_dir=report_dir
            )
            lamaran.report_path = report_path
            self.__lamaran_dao.update_status(lamaran)
            return (
                True,
                f"Keputusan lamaran berhasil disimpan & laporan PDF dibuat: {report_path}",
            )
        except ValueError as exc:
            return False, str(exc)
        except OSError as exc:
            return False, f"Gagal membuat file laporan PDF: {exc}"
        except mysql.connector.Error as exc:
            return False, f"Gagal memperbarui status lamaran di database: {exc}"
