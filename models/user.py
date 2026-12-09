from __future__ import annotations

from typing import TYPE_CHECKING

from models.enums import StatusLowongan
from models.pengguna import Pengguna
from util.cli_theme import CLITheme
from util.validator import Validator

if TYPE_CHECKING:
    from models.lamaran import Lamaran
    from models.lowongan import Lowongan
    from models.pengajuan_perusahaan import PengajuanPerusahaan


# [RELASI: Generalization / Inheritance] Pengguna <|-- User
class User(Pengguna):
    def __init__(
        self,
        id_pengguna: int,
        nama: str,
        email: str,
        password_hash: str,
        nomor_telepon: str = "",
        alamat: str = "",
        cv_path: str = "",
        status_aktif: bool = True,
    ) -> None:
        super().__init__(id_pengguna, nama, email, password_hash, status_aktif)
        self.__nomor_telepon: str = nomor_telepon.strip()
        self.__alamat: str = alamat.strip()
        self.__cv_path: str = ""
        if cv_path.strip():
            self.cv_path = cv_path

    @property
    def nomor_telepon(self) -> str:
        return self.__nomor_telepon

    @nomor_telepon.setter
    def nomor_telepon(self, nilai: str) -> None:
        self.__nomor_telepon = Validator.cek_teks(nilai, "Nomor telepon")

    @property
    def alamat(self) -> str:
        return self.__alamat

    @alamat.setter
    def alamat(self, nilai: str) -> None:
        self.__alamat = Validator.cek_teks(nilai, "Alamat")

    @property
    def cv_path(self) -> str:
        return self.__cv_path

    @cv_path.setter
    def cv_path(self, nilai: str) -> None:
        path = Validator.cek_teks(nilai, "Path CV")
        if not path.lower().endswith((".pdf", ".doc", ".docx")):
            raise ValueError("Format CV harus berupa file .pdf, .doc, atau .docx.")
        self.__cv_path = path

    def unggah_cv(self, path: str) -> None:
        self.cv_path = path

    def cari_lowongan(self, kriteria: str) -> list[Lowongan]:
        return []

    def kirim_lamaran(self, lowongan: Lowongan) -> Lamaran:
        # [RELASI: Association] User "1" -- "0..*" Lamaran
        from models.lamaran import Lamaran

        if not self.__cv_path:
            raise ValueError("CV wajib diunggah sebelum mengirim lamaran.")
        if lowongan.status != StatusLowongan.TERBUKA:
            raise ValueError("Lamaran hanya dapat dikirim ke lowongan yang berstatus TERBUKA.")
        return Lamaran(id_lamaran=0, pelamar=self, lowongan=lowongan)

    def pantau_lamaran(self) -> list[Lamaran]:
        return []

    def ajukan_perusahaan(
        self, nama: str, alamat: str, email: str, deskripsi: str
    ) -> PengajuanPerusahaan:
        # [RELASI: Association] User "1" -- "0..*" PengajuanPerusahaan
        from models.pengajuan_perusahaan import PengajuanPerusahaan

        return PengajuanPerusahaan(
            id_pengajuan=0,
            pemohon=self,
            nama_perusahaan=nama,
            alamat_perusahaan=alamat,
            email_perusahaan=email,
            deskripsi_perusahaan=deskripsi,
        )

    def get_role(self) -> str:
        return "USER"

    def tampilkan_dashboard(self) -> None:
        cv_info = "Sudah diunggah" if self.__cv_path else "Belum diunggah"
        CLITheme.banner(
            "DASHBOARD USER (PENCARI KERJA)",
            [
                f"Akun   : {self.nama} ({self.email})",
                "Role   : USER (Pencari Kerja)",
                f"Status : CV {cv_info}",
            ],
            role=self.get_role(),
        )
        if not CLITheme._is_interactive():
            CLITheme.menu_opsi("1", "Cari & Filter Lowongan", self.get_role())
            CLITheme.menu_opsi("2", "Kirim Lamaran Pekerjaan", self.get_role())
            CLITheme.menu_opsi("3", "Kelola Profil & Unggah CV", self.get_role())
            CLITheme.menu_opsi("4", "Pantau Status Lamaran", self.get_role())
            CLITheme.menu_opsi("5", "Ajukan Pendaftaran Perusahaan", self.get_role())
            CLITheme.menu_opsi("0", "Logout", self.get_role())
