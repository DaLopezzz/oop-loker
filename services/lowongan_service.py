from __future__ import annotations

from typing import TYPE_CHECKING, Optional

import mysql.connector

from models.enums import StatusLowongan

if TYPE_CHECKING:
    from dao.lowongan_dao import LowonganDAO
    from models.admin_sistem import AdminSistem
    from models.lowongan import Lowongan


class LowonganService:
    def __init__(self, lowongan_dao: LowonganDAO) -> None:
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
            if not loker.sesuai_kriteria(kriteria):
                continue
            if lokasi_filter and lokasi_filter not in loker.lokasi.lower():
                continue
            if gaji_min is not None and loker.gaji_max < gaji_min:
                continue
            hasil.append(loker)
        return hasil
