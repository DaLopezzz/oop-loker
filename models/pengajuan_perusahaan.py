from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING, Optional

from models.enums import StatusPengajuan, StatusVerifikasi
from util.validator import Validator

if TYPE_CHECKING:
    from models.admin_sistem import AdminSistem
    from models.perusahaan import Perusahaan
    from models.user import User


class PengajuanPerusahaan:
    def __init__(
        self,
        id_pengajuan: int,
        pemohon: User,
        nama_perusahaan: str,
        alamat_perusahaan: str,
        email_perusahaan: str,
        deskripsi_perusahaan: str,
        tanggal_pengajuan: Optional[datetime] = None,
        status: StatusPengajuan = StatusPengajuan.DIAJUKAN,
        alasan_penolakan: str = "",
        diverifikasi_oleh: Optional[AdminSistem] = None,
    ) -> None:
        self.__id_pengajuan: int = id_pengajuan
        # [RELASI: Association] User "1" -- "0..*" PengajuanPerusahaan
        self.__pemohon: User = pemohon
        self.__nama_perusahaan: str = Validator.cek_teks(nama_perusahaan, "Nama perusahaan")
        self.__alamat_perusahaan: str = Validator.cek_teks(alamat_perusahaan, "Alamat perusahaan")
        self.__email_perusahaan: str = Validator.cek_email(email_perusahaan)
        self.__deskripsi_perusahaan: str = Validator.cek_teks(
            deskripsi_perusahaan, "Deskripsi perusahaan"
        )
        self.__tanggal_pengajuan: datetime = tanggal_pengajuan or datetime.now()
        # [RELASI: Dependency] PengajuanPerusahaan ..> StatusPengajuan
        self.__status: StatusPengajuan = status
        self.__alasan_penolakan: str = alasan_penolakan
        # [RELASI: Association] AdminSistem "0..1" -- "0..*" PengajuanPerusahaan
        self.__diverifikasi_oleh: Optional[AdminSistem] = diverifikasi_oleh

    @property
    def id_pengajuan(self) -> int:
        return self.__id_pengajuan

    def _tetapkan_id(self, id_baru: int) -> None:
        if self.__id_pengajuan == 0:
            self.__id_pengajuan = id_baru

    @property
    def pemohon(self) -> User:
        return self.__pemohon

    @property
    def nama_perusahaan(self) -> str:
        return self.__nama_perusahaan

    @property
    def alamat_perusahaan(self) -> str:
        return self.__alamat_perusahaan

    @property
    def email_perusahaan(self) -> str:
        return self.__email_perusahaan

    @property
    def deskripsi_perusahaan(self) -> str:
        return self.__deskripsi_perusahaan

    @property
    def tanggal_pengajuan(self) -> datetime:
        return self.__tanggal_pengajuan

    @property
    def status(self) -> StatusPengajuan:
        return self.__status

    @property
    def alasan_penolakan(self) -> str:
        return self.__alasan_penolakan

    @property
    def diverifikasi_oleh(self) -> Optional[AdminSistem]:
        return self.__diverifikasi_oleh

    def setujui(self, admin: AdminSistem) -> Perusahaan:
        # [RELASI: Dependency / Creation] PengajuanPerusahaan "0..1" ..> "0..1" Perusahaan
        from models.perusahaan import Perusahaan

        if self.__status != StatusPengajuan.DIAJUKAN:
            raise ValueError("Pengajuan perusahaan ini sudah diverifikasi sebelumnya.")
        self.__status = StatusPengajuan.DISETUJUI
        self.__diverifikasi_oleh = admin
        self.__alasan_penolakan = ""
        return Perusahaan(
            id_perusahaan=0,
            nama=self.__nama_perusahaan,
            alamat=self.__alamat_perusahaan,
            deskripsi=self.__deskripsi_perusahaan,
            email=self.__email_perusahaan,
            status_verifikasi=StatusVerifikasi.DISETUJUI,
        )

    def tolak(self, admin: AdminSistem, alasan: str) -> None:
        if self.__status != StatusPengajuan.DIAJUKAN:
            raise ValueError("Pengajuan perusahaan ini sudah diverifikasi sebelumnya.")
        self.__alasan_penolakan = Validator.cek_teks(alasan, "Alasan penolakan")
        self.__status = StatusPengajuan.DITOLAK
        self.__diverifikasi_oleh = admin
