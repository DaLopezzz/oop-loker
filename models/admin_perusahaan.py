from __future__ import annotations

from typing import TYPE_CHECKING

from models.pengguna import Pengguna
from util.cli_theme import CLITheme

if TYPE_CHECKING:
    from models.hrd import HRD
    from models.perusahaan import Perusahaan


# [RELASI: Generalization / Inheritance] Pengguna <|-- AdminPerusahaan
class AdminPerusahaan(Pengguna):
    def __init__(
        self,
        id_pengguna: int,
        nama: str,
        email: str,
        password_hash: str,
        perusahaan: Perusahaan,
        status_aktif: bool = True,
    ) -> None:
        super().__init__(id_pengguna, nama, email, password_hash, status_aktif)
        # [RELASI: Association] Perusahaan "1" -- "1" AdminPerusahaan
        self.__perusahaan: Perusahaan = perusahaan

    @property
    def perusahaan(self) -> Perusahaan:
        return self.__perusahaan

    def _validasi_hrd_milik_perusahaan(self, hrd: HRD) -> None:
        if hrd.perusahaan.id_perusahaan != self.__perusahaan.id_perusahaan:
            raise ValueError("HRD bukan bagian dari perusahaan ini.")

    def kelola_profil_perusahaan(
        self, nama: str, alamat: str, deskripsi: str, email: str
    ) -> None:
        self.__perusahaan.ubah_profil(nama, alamat, deskripsi, email)

    def buat_akun_hrd(
        self, nama: str, email: str, password: str, jabatan: str
    ) -> HRD:
        # [RELASI: Dependency / Creation] AdminPerusahaan ..> HRD
        from models.hrd import HRD

        hrd = HRD(
            id_pengguna=0,
            nama=nama,
            email=email,
            password_hash=Pengguna.hash_password(password),
            perusahaan=self.__perusahaan,
            jabatan=jabatan,
        )
        self.__perusahaan.tambah_hrd(hrd)
        return hrd

    def ubah_akun_hrd(self, hrd: HRD, jabatan: str) -> None:
        self._validasi_hrd_milik_perusahaan(hrd)
        hrd.jabatan = jabatan

    def nonaktifkan_hrd(self, hrd: HRD) -> None:
        self._validasi_hrd_milik_perusahaan(hrd)
        hrd.nonaktifkan_akun()

    def get_role(self) -> str:
        return "ADMIN_PERUSAHAAN"

    def tampilkan_dashboard(self) -> None:
        CLITheme.banner(
            "DASHBOARD ADMIN PERUSAHAAN",
            [
                f"Akun       : {self.nama} ({self.email})",
                "Role       : ADMIN_PERUSAHAAN",
                f"Perusahaan : {self.__perusahaan.nama} [{self.__perusahaan.status_verifikasi.value}]",
            ],
            role=self.get_role(),
        )
        if not CLITheme._is_interactive():
            CLITheme.menu_opsi("1", "Lihat & Kelola Profil Perusahaan", self.get_role())
            CLITheme.menu_opsi("2", "Buat Akun HRD", self.get_role())
            CLITheme.menu_opsi("3", "Kelola Akun HRD (Daftar / Ubah Jabatan / Nonaktifkan)", self.get_role())
            CLITheme.menu_opsi("4", "Ubah Profil & Password Akun", self.get_role())
            CLITheme.menu_opsi("0", "Logout", self.get_role())
