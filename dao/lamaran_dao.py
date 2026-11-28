from __future__ import annotations

from abc import ABC, abstractmethod
from typing import TYPE_CHECKING, Optional

if TYPE_CHECKING:
    from models.lamaran import Lamaran


class LamaranDAO(ABC):
    @abstractmethod
    def find_by_id(self, id_lamaran: int) -> Optional[Lamaran]:
        pass

    @abstractmethod
    def find_all(self) -> list[Lamaran]:
        pass

    @abstractmethod
    def find_by_user(self, id_user: int) -> list[Lamaran]:
        pass

    @abstractmethod
    def find_by_perusahaan(self, id_perusahaan: int) -> list[Lamaran]:
        pass

    @abstractmethod
    def cek_sudah_melamar(self, id_user: int, id_lowongan: int) -> bool:
        pass

    @abstractmethod
    def insert(self, lamaran: Lamaran) -> Lamaran:
        pass

    @abstractmethod
    def update_status(self, lamaran: Lamaran) -> bool:
        pass
