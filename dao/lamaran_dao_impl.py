from __future__ import annotations

from typing import TYPE_CHECKING, Optional

from dao.lamaran_dao import LamaranDAO

if TYPE_CHECKING:
    from models.lamaran import Lamaran


class LamaranDAOImpl(LamaranDAO):
    # ponytail: in-memory list storage; swap with MySQL implementation later
    def __init__(self, data_awal: Optional[list[Lamaran]] = None) -> None:
        self.__daftar_lamaran: list[Lamaran] = list(data_awal) if data_awal else []

    def find_by_id(self, id_lamaran: int) -> Optional[Lamaran]:
        for lamaran in self.__daftar_lamaran:
            if lamaran.id_lamaran == id_lamaran:
                return lamaran
        return None

    def find_all(self) -> list[Lamaran]:
        return list(self.__daftar_lamaran)

    def cek_sudah_melamar(self, id_user: int, id_lowongan: int) -> bool:
        return any(
            l.pelamar.id_pengguna == id_user and l.lowongan.id_lowongan == id_lowongan
            for l in self.__daftar_lamaran
        )

    def insert(self, lamaran: Lamaran) -> Lamaran:
        if lamaran.id_lamaran == 0:
            next_id = max((l.id_lamaran for l in self.__daftar_lamaran), default=0) + 1
            lamaran._tetapkan_id(next_id)
        self.__daftar_lamaran.append(lamaran)
        return lamaran

    def update_status(self, lamaran: Lamaran) -> bool:
        for idx, item in enumerate(self.__daftar_lamaran):
            if item.id_lamaran == lamaran.id_lamaran:
                self.__daftar_lamaran[idx] = lamaran
                return True
        return False
