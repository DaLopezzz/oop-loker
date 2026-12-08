from __future__ import annotations

from abc import ABC, abstractmethod
from typing import TYPE_CHECKING, Optional

if TYPE_CHECKING:
    from models.lowongan import Lowongan


class LowonganDAO(ABC):
    @abstractmethod
    def find_by_id(self, id_lowongan: int) -> Optional[Lowongan]:
        pass

    @abstractmethod
    def find_all(self) -> list[Lowongan]:
        pass

    @abstractmethod
    def find_by_perusahaan(self, id_perusahaan: int) -> list[Lowongan]:
        pass

    @abstractmethod
    def insert(self, lowongan: Lowongan) -> Lowongan:
        pass

    @abstractmethod
    def update(self, lowongan: Lowongan) -> bool:
        pass

    @abstractmethod
    def tutup_semua_by_perusahaan(self, id_perusahaan: int) -> int:
        pass
