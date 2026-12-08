from __future__ import annotations

from typing import TYPE_CHECKING, Optional

import mysql.connector

from models.admin_perusahaan import AdminPerusahaan
from models.enums import StatusVerifikasi
from models.hrd import HRD

if TYPE_CHECKING:
    from dao.lowongan_dao import LowonganDAO
    from dao.pengguna_dao import PenggunaDAO
    from dao.perusahaan_dao import PerusahaanDAO
    from models.admin_sistem import AdminSistem
    from models.pengajuan_perusahaan import PengajuanPerusahaan
    from models.pengguna import Pengguna
    from models.perusahaan import Perusahaan
    from models.user import User


# [RELASI: Dependency] VerifikasiService ..> AdminPerusahaan, HRD
class VerifikasiService:
    def __init__(
        self,
        perusahaan_dao: PerusahaanDAO,
        pengguna_dao: PenggunaDAO,
        lowongan_dao: Optional[LowonganDAO] = None,
    ) -> None:
        # [RELASI: Association] VerifikasiService --> PerusahaanDAO
        self.__perusahaan_dao: PerusahaanDAO = perusahaan_dao
        # [RELASI: Association] VerifikasiService --> PenggunaDAO
        self.__pengguna_dao: PenggunaDAO = pengguna_dao
        # [RELASI: Association] VerifikasiService --> LowonganDAO
        self.__lowongan_dao: Optional[LowonganDAO] = lowongan_dao

    def ajukan_perusahaan(
        self,
        user: User,
        nama: str,
        alamat: str,
        email: str,
        deskripsi: str,
    ) -> tuple[bool, str]:
        try:
            if user.get_role() != "USER":
                return False, "Hanya akun dengan role USER yang dapat mengajukan perusahaan."
            if self.__perusahaan_dao.ada_pengajuan_pending(user.id_pengguna):
                return (
                    False,
                    "Anda masih memiliki pengajuan perusahaan berstatus DIAJUKAN yang menunggu verifikasi.",
                )
            pengajuan = user.ajukan_perusahaan(nama, alamat, email, deskripsi)
            saved = self.__perusahaan_dao.insert_pengajuan(pengajuan)
            return (
                True,
                f"Pengajuan perusahaan '{saved.nama_perusahaan}' (ID: {saved.id_pengajuan}) "
                "berhasil dikirim dan menunggu verifikasi Admin Sistem.",
            )
        except ValueError as exc:
            return False, str(exc)
        except mysql.connector.Error as exc:
            return False, f"Gagal menyimpan pengajuan ke database: {exc}"

    def daftar_pengajuan(self) -> list[PengajuanPerusahaan]:
        try:
            return self.__perusahaan_dao.find_all_pengajuan()
        except mysql.connector.Error:
            return []

    def proses_verifikasi(
        self,
        admin: AdminSistem,
        id_pengajuan: int,
        disetujui: bool,
        alasan: str = "",
    ) -> tuple[bool, str]:
        try:
            pengajuan = self.__perusahaan_dao.find_pengajuan_by_id(id_pengajuan)
            if pengajuan is None:
                return False, "Pengajuan perusahaan tidak ditemukan."

            if disetujui:
                pemohon_terkini = self.__pengguna_dao.find_by_id(
                    pengajuan.pemohon.id_pengguna
                )
                if pemohon_terkini is not None and pemohon_terkini.get_role() != "USER":
                    return (
                        False,
                        f"Pemohon '{pemohon_terkini.nama}' sudah memiliki role {pemohon_terkini.get_role()} dan tidak dapat dipromosikan lagi.",
                    )

            perusahaan_baru = admin.verifikasi_pengajuan(pengajuan, disetujui, alasan)

            if disetujui and perusahaan_baru is not None:
                saved_pt = self.__perusahaan_dao.simpan_perusahaan_dan_pengajuan(
                    perusahaan_baru, pengajuan
                )
                pemohon = pengajuan.pemohon
                admin_pt = AdminPerusahaan(
                    id_pengguna=pemohon.id_pengguna,
                    nama=pemohon.nama,
                    email=pemohon.email,
                    password_hash=pemohon._get_password_hash(),
                    perusahaan=saved_pt,
                    status_aktif=pemohon.status_aktif,
                )
                self.__pengguna_dao.update(admin_pt)
                return (
                    True,
                    f"Perusahaan '{saved_pt.nama}' disetujui & role '{pemohon.nama}' "
                    "diperbarui menjadi AdminPerusahaan.",
                )

            self.__perusahaan_dao.update_status_pengajuan(pengajuan)
            return True, "Pengajuan perusahaan ditolak."
        except ValueError as exc:
            return False, str(exc)
        except mysql.connector.IntegrityError:
            return False, "Email perusahaan sudah terdaftar."
        except mysql.connector.Error as exc:
            return False, f"Gagal memproses verifikasi di database: {exc}"

    def daftar_pengguna(self) -> list[Pengguna]:
        try:
            return self.__pengguna_dao.find_all()
        except mysql.connector.Error:
            return []

    def ubah_status_pengguna(
        self, admin: AdminSistem, id_pengguna: int, status_aktif: bool
    ) -> tuple[bool, str]:
        if admin.id_pengguna == id_pengguna and not status_aktif:
            return False, "Admin Sistem tidak dapat menonaktifkan akunnya sendiri."
        try:
            pengguna = self.__pengguna_dao.find_by_id(id_pengguna)
            if pengguna is None:
                return False, "Pengguna tidak ditemukan."
            admin.kelola_pengguna(pengguna, status_aktif)
            self.__pengguna_dao.update(pengguna)
            status_teks = "diaktifkan" if status_aktif else "dinonaktifkan"
            return True, f"Akun '{pengguna.nama}' berhasil {status_teks}."
        except mysql.connector.Error as exc:
            return False, f"Gagal memperbarui database: {exc}"

    def hapus_pengguna(
        self, admin: AdminSistem, id_pengguna: int
    ) -> tuple[bool, str]:
        try:
            pengguna = self.__pengguna_dao.find_by_id(id_pengguna)
            if pengguna is None:
                return False, "Pengguna tidak ditemukan."
            admin.hapus_akun(pengguna)
            self.__pengguna_dao.delete(id_pengguna)
            return True, f"Akun '{pengguna.nama}' berhasil dihapus."
        except ValueError as exc:
            return False, str(exc)
        except mysql.connector.Error as exc:
            return False, f"Gagal menghapus akun dari database: {exc}"

    def daftar_perusahaan(self) -> list[Perusahaan]:
        try:
            return self.__perusahaan_dao.find_all()
        except mysql.connector.Error:
            return []

    def ubah_status_perusahaan(
        self, admin: AdminSistem, id_perusahaan: int, status: StatusVerifikasi
    ) -> tuple[bool, str]:
        try:
            perusahaan = self.__perusahaan_dao.find_by_id(id_perusahaan)
            if perusahaan is None:
                return False, "Perusahaan tidak ditemukan."
            admin.kelola_perusahaan(perusahaan, status)
            self.__perusahaan_dao.update_perusahaan(perusahaan)
            if status != StatusVerifikasi.DISETUJUI and self.__lowongan_dao is not None:
                jumlah_ditutup = self.__lowongan_dao.tutup_semua_by_perusahaan(
                    id_perusahaan
                )
                if jumlah_ditutup > 0:
                    return (
                        True,
                        f"Status perusahaan '{perusahaan.nama}' diubah menjadi {status.value} "
                        f"dan {jumlah_ditutup} lowongan aktif otomatis DITUTUP.",
                    )
            return True, f"Status perusahaan '{perusahaan.nama}' diubah menjadi {status.value}."
        except mysql.connector.Error as exc:
            return False, f"Gagal memperbarui perusahaan di database: {exc}"

    def kelola_profil_perusahaan(
        self,
        admin_pt: AdminPerusahaan,
        nama: str,
        alamat: str,
        deskripsi: str,
        email: str,
    ) -> tuple[bool, str]:
        try:
            admin_pt.kelola_profil_perusahaan(nama, alamat, deskripsi, email)
            self.__perusahaan_dao.update_perusahaan(admin_pt.perusahaan)
            return True, "Profil perusahaan berhasil diperbarui."
        except ValueError as exc:
            return False, str(exc)
        except mysql.connector.IntegrityError:
            return False, "Email perusahaan sudah digunakan."
        except mysql.connector.Error as exc:
            return False, f"Gagal memperbarui perusahaan di database: {exc}"

    def buat_akun_hrd(
        self,
        admin_pt: AdminPerusahaan,
        nama: str,
        email: str,
        password: str,
        jabatan: str,
    ) -> tuple[bool, str, Optional[HRD]]:
        try:
            if self.__pengguna_dao.find_by_email(email) is not None:
                return False, "Email sudah terdaftar pada sistem.", None
            hrd = admin_pt.buat_akun_hrd(nama, email, password, jabatan)
            saved_hrd = self.__pengguna_dao.insert(hrd)
            return True, f"Akun HRD '{saved_hrd.nama}' berhasil dibuat.", saved_hrd  # type: ignore[return-value]
        except ValueError as exc:
            return False, str(exc), None
        except mysql.connector.IntegrityError:
            return False, "Email sudah terdaftar pada sistem.", None
        except mysql.connector.Error as exc:
            return False, f"Gagal menyimpan ke database: {exc}", None

    def daftar_hrd_perusahaan(self, admin_pt: AdminPerusahaan) -> list[HRD]:
        try:
            return [
                p
                for p in self.__pengguna_dao.find_all()
                if isinstance(p, HRD)
                and p.perusahaan.id_perusahaan == admin_pt.perusahaan.id_perusahaan
            ]
        except mysql.connector.Error:
            return []

    def _cari_hrd_perusahaan(
        self, admin_pt: AdminPerusahaan, id_hrd: int
    ) -> Optional[HRD]:
        pengguna = self.__pengguna_dao.find_by_id(id_hrd)
        if not isinstance(pengguna, HRD):
            return None
        if pengguna.perusahaan.id_perusahaan != admin_pt.perusahaan.id_perusahaan:
            return None
        return pengguna

    def ubah_jabatan_hrd(
        self, admin_pt: AdminPerusahaan, id_hrd: int, jabatan: str
    ) -> tuple[bool, str]:
        try:
            hrd = self._cari_hrd_perusahaan(admin_pt, id_hrd)
            if hrd is None:
                return False, "Akun HRD tidak ditemukan di perusahaan ini."
            admin_pt.ubah_akun_hrd(hrd, jabatan)
            self.__pengguna_dao.update(hrd)
            return True, f"Jabatan HRD '{hrd.nama}' berhasil diubah menjadi '{hrd.jabatan}'."
        except ValueError as exc:
            return False, str(exc)
        except mysql.connector.Error as exc:
            return False, f"Gagal memperbarui database: {exc}"

    def nonaktifkan_hrd(
        self, admin_pt: AdminPerusahaan, id_hrd: int
    ) -> tuple[bool, str]:
        try:
            hrd = self._cari_hrd_perusahaan(admin_pt, id_hrd)
            if hrd is None:
                return False, "Akun HRD tidak ditemukan di perusahaan ini."
            admin_pt.nonaktifkan_hrd(hrd)
            self.__pengguna_dao.update(hrd)
            return True, f"Akun HRD '{hrd.nama}' berhasil dinonaktifkan."
        except mysql.connector.Error as exc:
            return False, f"Gagal memperbarui database: {exc}"
