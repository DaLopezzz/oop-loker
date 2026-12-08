from __future__ import annotations

from abc import ABC, abstractmethod
from typing import TYPE_CHECKING, Optional

if TYPE_CHECKING:
    from models.pengajuan_perusahaan import PengajuanPerusahaan
    from models.perusahaan import Perusahaan


class PerusahaanDAO(ABC):
    @abstractmethod
    def find_by_id(self, id_perusahaan: int) -> Optional[Perusahaan]:
        pass

    @abstractmethod
    def find_all(self) -> list[Perusahaan]:
        pass

    @abstractmethod
    def insert_perusahaan(self, perusahaan: Perusahaan) -> Perusahaan:
        pass

    @abstractmethod
    def update_perusahaan(self, perusahaan: Perusahaan) -> bool:
        pass

    @abstractmethod
    def find_pengajuan_by_id(self, id_pengajuan: int) -> Optional[PengajuanPerusahaan]:
        pass

    @abstractmethod
    def find_all_pengajuan(self) -> list[PengajuanPerusahaan]:
        pass

    @abstractmethod
    def ada_pengajuan_pending(self, id_pemohon: int) -> bool:
        pass

    @abstractmethod
    def insert_pengajuan(self, pengajuan: PengajuanPerusahaan) -> PengajuanPerusahaan:
        pass

    @abstractmethod
    def simpan_perusahaan_dan_pengajuan(
        self, perusahaan: Perusahaan, pengajuan: PengajuanPerusahaan
    ) -> Perusahaan:
        pass

    @abstractmethod
    def update_status_pengajuan(self, pengajuan: PengajuanPerusahaan) -> bool:
        pass
