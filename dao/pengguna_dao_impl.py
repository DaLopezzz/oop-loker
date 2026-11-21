from __future__ import annotations

from typing import TYPE_CHECKING, Optional

from dao.pengguna_dao import PenggunaDAO

if TYPE_CHECKING:
    from models.pengguna import Pengguna


class PenggunaDAOImpl(PenggunaDAO):
    # ponytail: in-memory list storage; swap with MySQL implementation later
    def __init__(self, data_awal: Optional[list[Pengguna]] = None) -> None:
        self.__daftar_pengguna: list[Pengguna] = list(data_awal) if data_awal else []

    def find_by_id(self, id_pengguna: int) -> Optional[Pengguna]:
        for pengguna in self.__daftar_pengguna:
            if pengguna.id_pengguna == id_pengguna:
                return pengguna
        return None

    def find_by_email(self, email: str) -> Optional[Pengguna]:
        target = email.strip().lower()
        for pengguna in self.__daftar_pengguna:
            if pengguna.email.lower() == target:
                return pengguna
        return None

    def find_all(self) -> list[Pengguna]:
        return list(self.__daftar_pengguna)

    def insert(self, pengguna: Pengguna) -> Pengguna:
        if pengguna.id_pengguna == 0:
            next_id = max((p.id_pengguna for p in self.__daftar_pengguna), default=0) + 1
            pengguna._tetapkan_id(next_id)
        self.__daftar_pengguna.append(pengguna)
        return pengguna

    def update(self, pengguna: Pengguna) -> bool:
        for idx, item in enumerate(self.__daftar_pengguna):
            if item.id_pengguna == pengguna.id_pengguna:
                self.__daftar_pengguna[idx] = pengguna
                return True
        return False
