from __future__ import annotations

from typing import TYPE_CHECKING

from models.enums import StatusLowongan
from models.pengguna import Pengguna
from util.validator import Validator

if TYPE_CHECKING:
    from models.lamaran import Lamaran
    from models.lowongan import Lowongan
    from models.pengajuan_perusahaan import PengajuanPerusahaan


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
        print(f"\n=== DASHBOARD USER ({self.nama}) ===")
        print("1. Cari & Filter Lowongan")
        print("2. Kirim Lamaran Pekerjaan")
        print("3. Kelola Profil & Unggah CV")
        print("4. Pantau Status Lamaran")
        print("5. Ajukan Pendaftaran Perusahaan")
        print("0. Logout")
