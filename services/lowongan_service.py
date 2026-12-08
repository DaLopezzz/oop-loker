from __future__ import annotations

from typing import TYPE_CHECKING, Optional

import mysql.connector

from models.enums import StatusLowongan, StatusVerifikasi

if TYPE_CHECKING:
    from dao.lowongan_dao import LowonganDAO
    from models.admin_sistem import AdminSistem
    from models.hrd import HRD
    from models.lowongan import Lowongan


class LowonganService:
    def __init__(self, lowongan_dao: LowonganDAO) -> None:
        # [RELASI: Association] LowonganService --> LowonganDAO
        self.__lowongan_dao: LowonganDAO = lowongan_dao

    def daftar_lowongan_global(
        self, admin: Optional[AdminSistem] = None
    ) -> list[Lowongan]:
        try:
            semua = self.__lowongan_dao.find_all()
        except mysql.connector.Error:
            return []
        if admin is not None:
            return admin.pantau_lowongan_global(semua)
        return semua

    def daftar_lowongan_perusahaan(self, hrd: HRD) -> list[Lowongan]:
        try:
            return self.__lowongan_dao.find_by_perusahaan(hrd.perusahaan.id_perusahaan)
        except mysql.connector.Error:
            return []

    def cari_lowongan(
        self,
        kriteria: str = "",
        lokasi: str = "",
        gaji_min: Optional[float] = None,
    ) -> list[Lowongan]:
        try:
            semua = self.__lowongan_dao.find_all()
        except mysql.connector.Error:
            return []

        lokasi_filter = lokasi.strip().lower()
        hasil: list[Lowongan] = []
        for loker in semua:
            if loker.status != StatusLowongan.TERBUKA:
                continue
            if loker.perusahaan.status_verifikasi != StatusVerifikasi.DISETUJUI:
                continue
            if not loker.sesuai_kriteria(kriteria):
                continue
            if lokasi_filter and lokasi_filter not in loker.lokasi.lower():
                continue
            if gaji_min is not None and loker.gaji_max < gaji_min:
                continue
            hasil.append(loker)
        return hasil

    def buat_lowongan(
        self,
        hrd: HRD,
        posisi: str,
        deskripsi: str,
        persyaratan: str,
        lokasi: str,
        gaji_min: float,
        gaji_max: float,
        langsung_buka: bool = True,
    ) -> tuple[bool, str, Optional[Lowongan]]:
        try:
            lowongan = hrd.buat_lowongan(
                posisi=posisi,
                deskripsi=deskripsi,
                persyaratan=persyaratan,
                lokasi=lokasi,
                gaji_min=gaji_min,
                gaji_max=gaji_max,
                langsung_buka=langsung_buka,
            )
            saved = self.__lowongan_dao.insert(lowongan)
            return (
                True,
                f"Lowongan '{saved.posisi}' berhasil disimpan (ID: {saved.id_lowongan}, Status: {saved.status.value}).",
                saved,
            )
        except ValueError as exc:
            return False, str(exc), None
        except mysql.connector.Error as exc:
            return False, f"Gagal menyimpan lowongan ke database: {exc}", None

    def ubah_lowongan(
        self,
        hrd: HRD,
        id_lowongan: int,
        posisi: str,
        deskripsi: str,
        persyaratan: str,
        lokasi: str,
        gaji_min: float,
        gaji_max: float,
    ) -> tuple[bool, str]:
        try:
            lowongan = self.__lowongan_dao.find_by_id(id_lowongan)
            if lowongan is None:
                return False, "Lowongan tidak ditemukan."
            hrd.ubah_lowongan(
                lowongan, posisi, deskripsi, persyaratan, lokasi, gaji_min, gaji_max
            )
            self.__lowongan_dao.update(lowongan)
            return True, f"Detail lowongan '{lowongan.posisi}' berhasil diperbarui."
        except ValueError as exc:
            return False, str(exc)
        except mysql.connector.Error as exc:
            return False, f"Gagal memperbarui lowongan di database: {exc}"

    def buka_lowongan(self, hrd: HRD, id_lowongan: int) -> tuple[bool, str]:
        try:
            lowongan = self.__lowongan_dao.find_by_id(id_lowongan)
            if lowongan is None:
                return False, "Lowongan tidak ditemukan."
            hrd.buka_lowongan(lowongan)
            self.__lowongan_dao.update(lowongan)
            return True, f"Lowongan '{lowongan.posisi}' sekarang berstatus TERBUKA."
        except ValueError as exc:
            return False, str(exc)
        except mysql.connector.Error as exc:
            return False, f"Gagal memperbarui status lowongan di database: {exc}"

    def tutup_lowongan(self, hrd: HRD, id_lowongan: int) -> tuple[bool, str]:
        try:
            lowongan = self.__lowongan_dao.find_by_id(id_lowongan)
            if lowongan is None:
                return False, "Lowongan tidak ditemukan."
            hrd.tutup_lowongan(lowongan)
            self.__lowongan_dao.update(lowongan)
            return True, f"Lowongan '{lowongan.posisi}' berhasil DITUTUP."
        except ValueError as exc:
            return False, str(exc)
        except mysql.connector.Error as exc:
            return False, f"Gagal memperbarui status lowongan di database: {exc}"
