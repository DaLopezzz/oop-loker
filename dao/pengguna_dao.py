from __future__ import annotations

from abc import ABC, abstractmethod
from typing import TYPE_CHECKING, Optional

if TYPE_CHECKING:
    from models.pengguna import Pengguna


class PenggunaDAO(ABC):
    @abstractmethod
    def find_by_id(self, id_pengguna: int) -> Optional[Pengguna]:
        pass

    @abstractmethod
    def find_by_email(self, email: str) -> Optional[Pengguna]:
        pass

    @abstractmethod
    def find_all(self) -> list[Pengguna]:
        pass

    @abstractmethod
    def insert(self, pengguna: Pengguna) -> Pengguna:
        pass

    @abstractmethod
    def update(self, pengguna: Pengguna) -> bool:
        pass

    @abstractmethod
    def delete(self, id_pengguna: int) -> bool:
        pass
