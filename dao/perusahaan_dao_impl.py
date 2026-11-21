from __future__ import annotations

from typing import TYPE_CHECKING, Optional

from dao.perusahaan_dao import PerusahaanDAO

if TYPE_CHECKING:
    from models.pengajuan_perusahaan import PengajuanPerusahaan
    from models.perusahaan import Perusahaan


class PerusahaanDAOImpl(PerusahaanDAO):
    # ponytail: in-memory list storage; swap with MySQL implementation later
    def __init__(
        self,
        data_perusahaan: Optional[list[Perusahaan]] = None,
        data_pengajuan: Optional[list[PengajuanPerusahaan]] = None,
    ) -> None:
        self.__daftar_perusahaan: list[Perusahaan] = (
            list(data_perusahaan) if data_perusahaan else []
        )
        self.__daftar_pengajuan: list[PengajuanPerusahaan] = (
            list(data_pengajuan) if data_pengajuan else []
        )

    def find_by_id(self, id_perusahaan: int) -> Optional[Perusahaan]:
        for pt in self.__daftar_perusahaan:
            if pt.id_perusahaan == id_perusahaan:
                return pt
        return None

    def find_all(self) -> list[Perusahaan]:
        return list(self.__daftar_perusahaan)

    def insert_perusahaan(self, perusahaan: Perusahaan) -> Perusahaan:
        if perusahaan.id_perusahaan == 0:
            next_id = max((p.id_perusahaan for p in self.__daftar_perusahaan), default=0) + 1
            perusahaan._tetapkan_id(next_id)
        self.__daftar_perusahaan.append(perusahaan)
        return perusahaan

    def update_perusahaan(self, perusahaan: Perusahaan) -> bool:
        for idx, pt in enumerate(self.__daftar_perusahaan):
            if pt.id_perusahaan == perusahaan.id_perusahaan:
                self.__daftar_perusahaan[idx] = perusahaan
                return True
        return False

    def find_pengajuan_by_id(self, id_pengajuan: int) -> Optional[PengajuanPerusahaan]:
        for p in self.__daftar_pengajuan:
            if p.id_pengajuan == id_pengajuan:
                return p
        return None

    def find_all_pengajuan(self) -> list[PengajuanPerusahaan]:
        return list(self.__daftar_pengajuan)

    def insert_pengajuan(self, pengajuan: PengajuanPerusahaan) -> PengajuanPerusahaan:
        if pengajuan.id_pengajuan == 0:
            next_id = max((p.id_pengajuan for p in self.__daftar_pengajuan), default=0) + 1
            pengajuan._tetapkan_id(next_id)
        self.__daftar_pengajuan.append(pengajuan)
        return pengajuan

    def simpan_perusahaan_dan_pengajuan(
        self, perusahaan: Perusahaan, pengajuan: PengajuanPerusahaan
    ) -> Perusahaan:
        saved = self.insert_perusahaan(perusahaan)
        self.update_status_pengajuan(pengajuan)
        return saved

    def update_status_pengajuan(self, pengajuan: PengajuanPerusahaan) -> bool:
        for idx, item in enumerate(self.__daftar_pengajuan):
            if item.id_pengajuan == pengajuan.id_pengajuan:
                self.__daftar_pengajuan[idx] = pengajuan
                return True
        return False
