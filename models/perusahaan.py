from __future__ import annotations

from typing import TYPE_CHECKING

from models.enums import StatusVerifikasi
from util.validator import Validator

if TYPE_CHECKING:
    from models.hrd import HRD
    from models.lowongan import Lowongan


class Perusahaan:
    def __init__(
        self,
        id_perusahaan: int,
        nama: str,
        alamat: str,
        deskripsi: str,
        email: str,
        status_verifikasi: StatusVerifikasi = StatusVerifikasi.DIAJUKAN,
    ) -> None:
        self.__id_perusahaan: int = id_perusahaan
        self.__nama: str = Validator.cek_teks(nama, "Nama perusahaan")
        self.__alamat: str = Validator.cek_teks(alamat, "Alamat perusahaan")
        self.__deskripsi: str = Validator.cek_teks(deskripsi, "Deskripsi perusahaan")
        self.__email: str = Validator.cek_email(email)
        # [RELASI: Dependency] Perusahaan ..> StatusVerifikasi
        self.__status_verifikasi: StatusVerifikasi = status_verifikasi
        # [RELASI: Aggregation] Perusahaan "1" o-- "0..*" HRD
        self.__daftar_hrd: list[HRD] = []
        # [RELASI: Composition] Perusahaan "1" *-- "0..*" Lowongan
        self.__daftar_lowongan: list[Lowongan] = []

    @property
    def id_perusahaan(self) -> int:
        return self.__id_perusahaan

    def _tetapkan_id(self, id_baru: int) -> None:
        if self.__id_perusahaan == 0:
            self.__id_perusahaan = id_baru

    @property
    def nama(self) -> str:
        return self.__nama

    @nama.setter
    def nama(self, nilai: str) -> None:
        self.__nama = Validator.cek_teks(nilai, "Nama perusahaan")

    @property
    def alamat(self) -> str:
        return self.__alamat

    @alamat.setter
    def alamat(self, nilai: str) -> None:
        self.__alamat = Validator.cek_teks(nilai, "Alamat perusahaan")

    @property
    def deskripsi(self) -> str:
        return self.__deskripsi

    @deskripsi.setter
    def deskripsi(self, nilai: str) -> None:
        self.__deskripsi = Validator.cek_teks(nilai, "Deskripsi perusahaan")

    @property
    def email(self) -> str:
        return self.__email

    @email.setter
    def email(self, nilai: str) -> None:
        self.__email = Validator.cek_email(nilai)

    @property
    def status_verifikasi(self) -> StatusVerifikasi:
        return self.__status_verifikasi

    @status_verifikasi.setter
    def status_verifikasi(self, nilai: StatusVerifikasi) -> None:
        if not isinstance(nilai, StatusVerifikasi):
            raise ValueError("Status verifikasi harus berupa StatusVerifikasi.")
        self.__status_verifikasi = nilai

    @property
    def daftar_hrd(self) -> list[HRD]:
        return list(self.__daftar_hrd)

    @property
    def daftar_lowongan(self) -> list[Lowongan]:
        return list(self.__daftar_lowongan)

    def ubah_profil(
        self, nama: str, alamat: str, deskripsi: str, email: str
    ) -> None:
        self.nama = nama
        self.alamat = alamat
        self.deskripsi = deskripsi
        self.email = email

    def tambah_hrd(self, hrd: HRD) -> None:
        if hrd not in self.__daftar_hrd:
            self.__daftar_hrd.append(hrd)

    def tambah_lowongan(self, lowongan: Lowongan) -> None:
        if lowongan not in self.__daftar_lowongan:
            self.__daftar_lowongan.append(lowongan)
