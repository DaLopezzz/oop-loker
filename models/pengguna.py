from __future__ import annotations

import hashlib
from abc import ABC, abstractmethod

from util.validator import Validator


class Pengguna(ABC):
    def __init__(
        self,
        id_pengguna: int,
        nama: str,
        email: str,
        password_hash: str,
        status_aktif: bool = True,
    ) -> None:
        self._id_pengguna: int = id_pengguna
        self._nama: str = Validator.cek_teks(nama, "Nama")
        self._email: str = Validator.cek_email(email)
        self.__password_hash: str = Validator.cek_teks(password_hash, "Password")
        self._status_aktif: bool = bool(status_aktif)

    @staticmethod
    def hash_password(password: str) -> str:
        password = Validator.cek_teks(password, "Password")
        return hashlib.sha256(password.encode("utf-8")).hexdigest()

    def _get_password_hash(self) -> str:
        return self.__password_hash

    @property
    def id_pengguna(self) -> int:
        return self._id_pengguna

    def _tetapkan_id(self, id_baru: int) -> None:
        if self._id_pengguna == 0:
            self._id_pengguna = id_baru

    @property
    def nama(self) -> str:
        return self._nama

    @nama.setter
    def nama(self, nilai: str) -> None:
        self._nama = Validator.cek_teks(nilai, "Nama")

    @property
    def email(self) -> str:
        return self._email

    @email.setter
    def email(self, nilai: str) -> None:
        self._email = Validator.cek_email(nilai)

    @property
    def status_aktif(self) -> bool:
        return self._status_aktif

    def ubah_profil(self, nama: str, email: str) -> None:
        self.nama = nama
        self.email = email

    def ubah_password(self, password_lama: str, password_baru: str) -> bool:
        if not self.verifikasi_password(password_lama):
            return False
        self.__password_hash = Pengguna.hash_password(password_baru)
        return True

    def verifikasi_password(self, password: str) -> bool:
        if not isinstance(password, str) or not password:
            return False
        return self.__password_hash == hashlib.sha256(password.encode("utf-8")).hexdigest()

    def aktifkan_akun(self) -> None:
        self._status_aktif = True

    def nonaktifkan_akun(self) -> None:
        self._status_aktif = False

    @abstractmethod
    def get_role(self) -> str:
        pass

    @abstractmethod
    def tampilkan_dashboard(self) -> None:
        pass
