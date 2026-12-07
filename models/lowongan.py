from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING, Optional

from models.enums import StatusLowongan
from util.validator import Validator

if TYPE_CHECKING:
    from models.hrd import HRD
    from models.perusahaan import Perusahaan


class Lowongan:
    def __init__(
        self,
        id_lowongan: int,
        perusahaan: Perusahaan,
        dibuat_oleh: HRD,
        posisi: str,
        deskripsi: str,
        persyaratan: str,
        lokasi: str,
        gaji_min: float,
        gaji_max: float,
        status: StatusLowongan = StatusLowongan.DRAFT,
        tanggal_dibuat: Optional[datetime] = None,
        tanggal_tutup: Optional[datetime] = None,
    ) -> None:
        gaji_min_val, gaji_max_val = Validator.cek_rentang_gaji(gaji_min, gaji_max)
        self.__id_lowongan: int = id_lowongan
        # [RELASI: Composition] Perusahaan "1" *-- "0..*" Lowongan
        self.__perusahaan: Perusahaan = perusahaan
        # [RELASI: Association] HRD "1" -- "0..*" Lowongan
        self.__dibuat_oleh: HRD = dibuat_oleh
        self.__posisi: str = Validator.cek_teks(posisi, "Posisi")
        self.__deskripsi: str = Validator.cek_teks(deskripsi, "Deskripsi")
        self.__persyaratan: str = Validator.cek_teks(persyaratan, "Persyaratan")
        self.__lokasi: str = Validator.cek_teks(lokasi, "Lokasi")
        self.__gaji_min: float = gaji_min_val
        self.__gaji_max: float = gaji_max_val
        # [RELASI: Dependency] Lowongan ..> StatusLowongan
        self.__status: StatusLowongan = status
        self.__tanggal_dibuat: datetime = tanggal_dibuat or datetime.now()
        self.__tanggal_tutup: Optional[datetime] = tanggal_tutup

    @property
    def id_lowongan(self) -> int:
        return self.__id_lowongan

    def _tetapkan_id(self, id_baru: int) -> None:
        if self.__id_lowongan == 0:
            self.__id_lowongan = id_baru

    @property
    def perusahaan(self) -> Perusahaan:
        return self.__perusahaan

    @property
    def dibuat_oleh(self) -> HRD:
        return self.__dibuat_oleh

    @property
    def posisi(self) -> str:
        return self.__posisi

    @posisi.setter
    def posisi(self, nilai: str) -> None:
        self.__posisi = Validator.cek_teks(nilai, "Posisi")

    @property
    def deskripsi(self) -> str:
        return self.__deskripsi

    @deskripsi.setter
    def deskripsi(self, nilai: str) -> None:
        self.__deskripsi = Validator.cek_teks(nilai, "Deskripsi")

    @property
    def persyaratan(self) -> str:
        return self.__persyaratan

    @persyaratan.setter
    def persyaratan(self, nilai: str) -> None:
        self.__persyaratan = Validator.cek_teks(nilai, "Persyaratan")

    @property
    def lokasi(self) -> str:
        return self.__lokasi

    @lokasi.setter
    def lokasi(self, nilai: str) -> None:
        self.__lokasi = Validator.cek_teks(nilai, "Lokasi")

    @property
    def gaji_min(self) -> float:
        return self.__gaji_min

    @gaji_min.setter
    def gaji_min(self, nilai: float) -> None:
        gaji_min_val, _ = Validator.cek_rentang_gaji(nilai, self.__gaji_max)
        self.__gaji_min = gaji_min_val

    @property
    def gaji_max(self) -> float:
        return self.__gaji_max

    @gaji_max.setter
    def gaji_max(self, nilai: float) -> None:
        _, gaji_max_val = Validator.cek_rentang_gaji(self.__gaji_min, nilai)
        self.__gaji_max = gaji_max_val

    @property
    def status(self) -> StatusLowongan:
        return self.__status

    @property
    def tanggal_dibuat(self) -> datetime:
        return self.__tanggal_dibuat

    @property
    def tanggal_tutup(self) -> Optional[datetime]:
        return self.__tanggal_tutup

    def ubah_detail(
        self,
        posisi: str,
        deskripsi: str,
        persyaratan: str,
        lokasi: str,
        gaji_min: float,
        gaji_max: float,
    ) -> None:
        gaji_min_val, gaji_max_val = Validator.cek_rentang_gaji(gaji_min, gaji_max)
        self.posisi = posisi
        self.deskripsi = deskripsi
        self.persyaratan = persyaratan
        self.lokasi = lokasi
        self.__gaji_min = gaji_min_val
        self.__gaji_max = gaji_max_val

    def buka(self) -> None:
        self.__status = StatusLowongan.TERBUKA
        self.__tanggal_tutup = None

    def tutup(self) -> None:
        self.__status = StatusLowongan.DITUTUP
        self.__tanggal_tutup = datetime.now()

    def sesuai_kriteria(self, kriteria: str) -> bool:
        kata = kriteria.strip().lower()
        if not kata:
            return True
        target = " ".join(
            [self.__posisi, self.__deskripsi, self.__persyaratan, self.__lokasi]
        ).lower()
        return kata in target
