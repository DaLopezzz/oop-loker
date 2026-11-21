from __future__ import annotations

from typing import TYPE_CHECKING, Optional

from dao.lowongan_dao import LowonganDAO

if TYPE_CHECKING:
    from models.lowongan import Lowongan


class LowonganDAOImpl(LowonganDAO):
    # ponytail: in-memory list storage; swap with MySQL implementation later
    def __init__(self, data_awal: Optional[list[Lowongan]] = None) -> None:
        self.__daftar_lowongan: list[Lowongan] = list(data_awal) if data_awal else []

    def find_by_id(self, id_lowongan: int) -> Optional[Lowongan]:
        for loker in self.__daftar_lowongan:
            if loker.id_lowongan == id_lowongan:
                return loker
        return None

    def find_all(self) -> list[Lowongan]:
        return list(self.__daftar_lowongan)

    def insert(self, lowongan: Lowongan) -> Lowongan:
        if lowongan.id_lowongan == 0:
            next_id = max((l.id_lowongan for l in self.__daftar_lowongan), default=0) + 1
            lowongan._tetapkan_id(next_id)
        self.__daftar_lowongan.append(lowongan)
        return lowongan
