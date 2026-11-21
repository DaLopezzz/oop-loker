from __future__ import annotations

from typing import TYPE_CHECKING

from models.enums import StatusLowongan

if TYPE_CHECKING:
    from dao.lamaran_dao import LamaranDAO
    from dao.lowongan_dao import LowonganDAO
    from models.enums import StatusLamaran
    from models.hrd import HRD
    from models.user import User


class LamaranService:
    def __init__(self, lowongan_dao: LowonganDAO, lamaran_dao: LamaranDAO) -> None:
        self.__lowongan_dao: LowonganDAO = lowongan_dao
        self.__lamaran_dao: LamaranDAO = lamaran_dao

    def ajukan_lamaran(self, user: User, id_lowongan: int) -> tuple[bool, str]:
        if not user.cv_path:
            return False, "CV wajib diunggah sebelum mengajukan lamaran."

        lowongan = self.__lowongan_dao.find_by_id(id_lowongan)
        if lowongan is None or lowongan.status != StatusLowongan.TERBUKA:
            return False, "Lowongan tidak ditemukan atau sudah ditutup."

        if self.__lamaran_dao.cek_sudah_melamar(user.id_pengguna, id_lowongan):
            return False, "Anda sudah pernah melamar pada lowongan ini."

        try:
            lamaran = user.kirim_lamaran(lowongan)
            self.__lamaran_dao.insert(lamaran)
            return True, "Lamaran terkirim (Menunggu Review)."
        except ValueError as exc:
            return False, str(exc)

    def proses_keputusan(
        self, hrd: HRD, id_lamaran: int, status_baru: StatusLamaran, catatan: str
    ) -> tuple[bool, str]:
        lamaran = self.__lamaran_dao.find_by_id(id_lamaran)
        if lamaran is None:
            return False, "Lamaran tidak ditemukan."
        try:
            hrd.putuskan_status(lamaran, status_baru, catatan)
            self.__lamaran_dao.update_status(lamaran)
            return True, "Keputusan lamaran berhasil disimpan."
        except ValueError as exc:
            return False, str(exc)
