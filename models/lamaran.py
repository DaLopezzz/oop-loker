from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING, Optional

from models.enums import StatusLamaran

if TYPE_CHECKING:
    from models.lowongan import Lowongan
    from models.user import User


class Lamaran:
    def __init__(
        self,
        id_lamaran: int,
        pelamar: User,
        lowongan: Lowongan,
        tanggal_lamaran: Optional[datetime] = None,
        status: StatusLamaran = StatusLamaran.MENUNGGU_REVIEW,
        catatan_hrd: str = "",
        report_path: str = "",
    ) -> None:
        self.__id_lamaran: int = id_lamaran
        # [RELASI: Association] User "1" -- "0..*" Lamaran
        self.__pelamar: User = pelamar
        # [RELASI: Association] Lowongan "1" -- "0..*" Lamaran
        self.__lowongan: Lowongan = lowongan
        self.__tanggal_lamaran: datetime = tanggal_lamaran or datetime.now()
        # [RELASI: Dependency] Lamaran ..> StatusLamaran
        self.__status: StatusLamaran = status
        self.__catatan_hrd: str = catatan_hrd
        self.__report_path: str = report_path.strip()

    @property
    def id_lamaran(self) -> int:
        return self.__id_lamaran

    def _tetapkan_id(self, id_baru: int) -> None:
        if self.__id_lamaran == 0:
            self.__id_lamaran = id_baru

    @property
    def pelamar(self) -> User:
        return self.__pelamar

    @property
    def lowongan(self) -> Lowongan:
        return self.__lowongan

    @property
    def tanggal_lamaran(self) -> datetime:
        return self.__tanggal_lamaran

    @property
    def status(self) -> StatusLamaran:
        return self.__status

    @property
    def catatan_hrd(self) -> str:
        return self.__catatan_hrd

    @property
    def report_path(self) -> str:
        return self.__report_path

    @report_path.setter
    def report_path(self, nilai: str) -> None:
        path = nilai.strip()
        if path and not path.lower().endswith(".pdf"):
            raise ValueError("Format laporan keputusan harus berupa file .pdf.")
        self.__report_path = path

    def ubah_status(self, status: StatusLamaran, catatan: str) -> None:
        if self.__status != StatusLamaran.MENUNGGU_REVIEW:
            raise ValueError("Status akhir lamaran sudah dikunci dan tidak dapat diubah kembali.")
        if status not in (StatusLamaran.DITERIMA, StatusLamaran.DITOLAK):
            raise ValueError("Keputusan akhir lamaran harus DITERIMA atau DITOLAK.")
        self.__status = status
        self.__catatan_hrd = catatan.strip()

    def tambah_catatan(self, catatan: str) -> None:
        self.__catatan_hrd = catatan.strip()
