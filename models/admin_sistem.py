from __future__ import annotations

from typing import TYPE_CHECKING, Optional

from models.pengguna import Pengguna
from util.cli_theme import CLITheme

if TYPE_CHECKING:
    from models.enums import StatusVerifikasi
    from models.lowongan import Lowongan
    from models.pengajuan_perusahaan import PengajuanPerusahaan
    from models.perusahaan import Perusahaan


# [RELASI: Generalization / Inheritance] Pengguna <|-- AdminSistem
class AdminSistem(Pengguna):
    def __init__(
        self,
        id_pengguna: int,
        nama: str,
        email: str,
        password_hash: str,
        status_aktif: bool = True,
    ) -> None:
        super().__init__(id_pengguna, nama, email, password_hash, status_aktif)

    def verifikasi_pengajuan(
        self, pengajuan: PengajuanPerusahaan, disetujui: bool, alasan: str
    ) -> Optional[Perusahaan]:
        # [RELASI: Association] AdminSistem "0..1" -- "0..*" PengajuanPerusahaan
        if disetujui:
            return pengajuan.setujui(self)
        pengajuan.tolak(self, alasan)
        return None

    def kelola_pengguna(self, pengguna: Pengguna, status_aktif: bool) -> None:
        if status_aktif:
            pengguna.aktifkan_akun()
        else:
            pengguna.nonaktifkan_akun()

    def hapus_akun(self, pengguna: Pengguna) -> None:
        if pengguna.id_pengguna == self.id_pengguna:
            raise ValueError("Admin Sistem tidak dapat menghapus akunnya sendiri.")
        pengguna.nonaktifkan_akun()

    def kelola_perusahaan(
        self, perusahaan: Perusahaan, status: StatusVerifikasi
    ) -> None:
        perusahaan.status_verifikasi = status

    def pantau_lowongan_global(
        self, daftar_lowongan: Optional[list[Lowongan]] = None
    ) -> list[Lowongan]:
        return list(daftar_lowongan) if daftar_lowongan is not None else []

    def get_role(self) -> str:
        return "ADMIN_SISTEM"

    def tampilkan_dashboard(self) -> None:
        CLITheme.banner(
            "DASHBOARD ADMIN SISTEM",
            [
                f"Akun : {self.nama} ({self.email})",
                "Role : ADMIN_SISTEM (Pengawas & Verifikator Global)",
            ],
            role=self.get_role(),
        )
        if not CLITheme._is_interactive():
            CLITheme.menu_opsi("1", "Verifikasi Pengajuan Perusahaan", self.get_role())
            CLITheme.menu_opsi("2", "Kelola Akun Pengguna", self.get_role())
            CLITheme.menu_opsi("3", "Kelola Status Perusahaan", self.get_role())
            CLITheme.menu_opsi("4", "Pantau Lowongan Global", self.get_role())
            CLITheme.menu_opsi("5", "Ubah Profil & Password Akun", self.get_role())
            CLITheme.menu_opsi("0", "Logout", self.get_role())
