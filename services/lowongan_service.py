from __future__ import annotations

from typing import TYPE_CHECKING, Optional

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
        semua = self.__lowongan_dao.find_all()
        if admin is not None:
            return admin.pantau_lowongan_global(semua)
        return semua

    def cari_lowongan(self, kriteria: str = "") -> list[Lowongan]:
        return [
            loker
            for loker in self.__lowongan_dao.find_all()
            if loker.status == StatusLowongan.TERBUKA
            and loker.sesuai_kriteria(kriteria)
        ]
