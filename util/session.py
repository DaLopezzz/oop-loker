from __future__ import annotations

from typing import TYPE_CHECKING, Optional

if TYPE_CHECKING:
    from models.pengguna import Pengguna


class Session:
    def __init__(self) -> None:
        self.__pengguna_aktif: Optional[Pengguna] = None

    @property
    def pengguna_aktif(self) -> Optional[Pengguna]:
        return self.__pengguna_aktif

    def login(self, pengguna: Pengguna) -> None:
        self.__pengguna_aktif = pengguna

    def logout(self) -> None:
        self.__pengguna_aktif = None

    def is_authenticated(self) -> bool:
        return self.__pengguna_aktif is not None
