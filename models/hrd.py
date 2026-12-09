from __future__ import annotations

from typing import TYPE_CHECKING

from models.enums import StatusLowongan, StatusVerifikasi
from models.pengguna import Pengguna
from util.cli_theme import CLITheme
from util.validator import Validator

if TYPE_CHECKING:
    from models.enums import StatusLamaran
    from models.lamaran import Lamaran
    from models.lowongan import Lowongan
    from models.perusahaan import Perusahaan


# [RELASI: Generalization / Inheritance] Pengguna <|-- HRD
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
        # [RELASI: Aggregation] Perusahaan "1" o-- "0..*" HRD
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

    def _validasi_perusahaan_disetujui(self) -> None:
        if self.__perusahaan.status_verifikasi != StatusVerifikasi.DISETUJUI:
            raise ValueError(
                "Perusahaan belum berstatus DISETUJUI sehingga tidak dapat memublikasikan lowongan."
            )

    def buat_lowongan(
        self,
        posisi: str,
        deskripsi: str,
        persyaratan: str,
        lokasi: str,
        gaji_min: float,
        gaji_max: float,
        langsung_buka: bool = False,
    ) -> Lowongan:
        # [RELASI: Association] HRD "1" -- "0..*" Lowongan
        from models.lowongan import Lowongan

        if langsung_buka:
            self._validasi_perusahaan_disetujui()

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
        if langsung_buka:
            lowongan.buka()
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
        self._validasi_perusahaan_disetujui()
        if lowongan.status == StatusLowongan.TERBUKA:
            raise ValueError("Lowongan sudah berstatus TERBUKA.")
        lowongan.buka()

    def tutup_lowongan(self, lowongan: Lowongan) -> None:
        self._validasi_perusahaan(lowongan.perusahaan)
        if lowongan.status == StatusLowongan.DITUTUP:
            raise ValueError("Lowongan sudah berstatus DITUTUP.")
        lowongan.tutup()

    def review_lamaran(self, lamaran: Lamaran) -> dict:
        self._validasi_perusahaan(lamaran.lowongan.perusahaan)
        return {
            "id_lamaran": lamaran.id_lamaran,
            "pelamar": lamaran.pelamar.nama,
            "email_pelamar": lamaran.pelamar.email,
            "nomor_telepon": lamaran.pelamar.nomor_telepon,
            "alamat": lamaran.pelamar.alamat,
            "cv_path": lamaran.pelamar.cv_path,
            "posisi": lamaran.lowongan.posisi,
            "tanggal_lamaran": lamaran.tanggal_lamaran,
            "status": lamaran.status.value,
            "catatan_hrd": lamaran.catatan_hrd,
            "report_path": lamaran.report_path,
        }

    def putuskan_status(
        self, lamaran: Lamaran, status: StatusLamaran, catatan: str
    ) -> None:
        self._validasi_perusahaan(lamaran.lowongan.perusahaan)
        lamaran.ubah_status(status, catatan)

    def get_role(self) -> str:
        return "HRD"

    def tampilkan_dashboard(self) -> None:
        CLITheme.banner(
            "DASHBOARD HRD",
            [
                f"Akun       : {self.nama} ({self.email})",
                f"Role       : HRD — {self.__jabatan}",
                f"Perusahaan : {self.__perusahaan.nama} [{self.__perusahaan.status_verifikasi.value}]",
            ],
            role=self.get_role(),
        )
        if not CLITheme._is_interactive():
            CLITheme.menu_opsi("1", "Buat Lowongan Baru", self.get_role())
            CLITheme.menu_opsi("2", "Kelola Lowongan Perusahaan (Lihat / Ubah / Buka / Tutup)", self.get_role())
            CLITheme.menu_opsi("3", "Review & Putuskan Lamaran Masuk", self.get_role())
            CLITheme.menu_opsi("4", "Ubah Profil & Password Akun", self.get_role())
            CLITheme.menu_opsi("0", "Logout", self.get_role())
