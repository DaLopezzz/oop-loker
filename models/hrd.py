from __future__ import annotations

from typing import TYPE_CHECKING

from models.pengguna import Pengguna
from util.validator import Validator

if TYPE_CHECKING:
    from models.enums import StatusLamaran
    from models.lamaran import Lamaran
    from models.lowongan import Lowongan
    from models.perusahaan import Perusahaan


class HRD(Pengguna):
    def __init__(
        self,
        id_pengguna: int,
        nama: str,
        email: str,
        password_hash: str,
        perusahaan: Perusahaan,
        jabatan: str,
        status_aktif: bool = True,
    ) -> None:
        super().__init__(id_pengguna, nama, email, password_hash, status_aktif)
        self.__perusahaan: Perusahaan = perusahaan
        self.__jabatan: str = Validator.cek_teks(jabatan, "Jabatan")

    @property
    def perusahaan(self) -> Perusahaan:
        return self.__perusahaan

    @property
    def jabatan(self) -> str:
        return self.__jabatan

    @jabatan.setter
    def jabatan(self, nilai: str) -> None:
        self.__jabatan = Validator.cek_teks(nilai, "Jabatan")

    def _validasi_perusahaan(self, perusahaan_target: Perusahaan) -> None:
        if perusahaan_target.id_perusahaan != self.__perusahaan.id_perusahaan:
            raise ValueError("Akses ditolak: objek bukan milik perusahaan ini.")

    def buat_lowongan(
        self,
        posisi: str,
        deskripsi: str,
        persyaratan: str,
        lokasi: str,
        gaji_min: float,
        gaji_max: float,
    ) -> Lowongan:
        from models.lowongan import Lowongan

        lowongan = Lowongan(
            id_lowongan=0,
            perusahaan=self.__perusahaan,
            dibuat_oleh=self,
            posisi=posisi,
            deskripsi=deskripsi,
            persyaratan=persyaratan,
            lokasi=lokasi,
            gaji_min=gaji_min,
            gaji_max=gaji_max,
        )
        self.__perusahaan.tambah_lowongan(lowongan)
        return lowongan

    def ubah_lowongan(
        self,
        lowongan: Lowongan,
        posisi: str,
        deskripsi: str,
        persyaratan: str,
        lokasi: str,
        gaji_min: float,
        gaji_max: float,
    ) -> None:
        self._validasi_perusahaan(lowongan.perusahaan)
        lowongan.ubah_detail(posisi, deskripsi, persyaratan, lokasi, gaji_min, gaji_max)

    def buka_lowongan(self, lowongan: Lowongan) -> None:
        self._validasi_perusahaan(lowongan.perusahaan)
        lowongan.buka()

    def tutup_lowongan(self, lowongan: Lowongan) -> None:
        self._validasi_perusahaan(lowongan.perusahaan)
        lowongan.tutup()

    def review_lamaran(self, lamaran: Lamaran) -> dict:
        self._validasi_perusahaan(lamaran.lowongan.perusahaan)
        return {
            "id_lamaran": lamaran.id_lamaran,
            "pelamar": lamaran.pelamar.nama,
            "email_pelamar": lamaran.pelamar.email,
            "cv_path": lamaran.pelamar.cv_path,
            "posisi": lamaran.lowongan.posisi,
            "status": lamaran.status.value,
            "catatan_hrd": lamaran.catatan_hrd,
        }

    def putuskan_status(
        self, lamaran: Lamaran, status: StatusLamaran, catatan: str
    ) -> None:
        self._validasi_perusahaan(lamaran.lowongan.perusahaan)
        lamaran.ubah_status(status, catatan)

    def get_role(self) -> str:
        return "HRD"

    def tampilkan_dashboard(self) -> None:
        print(f"\n=== DASHBOARD HRD ({self.nama} - {self.__jabatan}) ===")
        print(f"Perusahaan: {self.__perusahaan.nama}")
        print("1. Kelola Lowongan")
        print("2. Review & Putuskan Lamaran")
        print("0. Logout")
