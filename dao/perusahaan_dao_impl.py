from __future__ import annotations

from typing import TYPE_CHECKING, Callable, Optional

from dao.perusahaan_dao import PerusahaanDAO
from models.admin_sistem import AdminSistem
from models.enums import StatusPengajuan, StatusVerifikasi
from models.pengajuan_perusahaan import PengajuanPerusahaan
from models.perusahaan import Perusahaan
from models.user import User
from util.database_connection import DatabaseConnection

if TYPE_CHECKING:
    pass


# [RELASI: Realization / Implementation] PerusahaanDAO <|.. PerusahaanDAOImpl
# [RELASI: Dependency] PerusahaanDAOImpl ..> DatabaseConnection
class PerusahaanDAOImpl(PerusahaanDAO):
    """Implementasi DAO MySQL untuk tabel `perusahaan` dan `pengajuan_perusahaan`."""

    _SELECT_PENGAJUAN = (
        "SELECT "
        "pg.id_pengajuan, pg.nama_perusahaan, pg.alamat_perusahaan, "
        "pg.email_perusahaan, pg.deskripsi_perusahaan, pg.tanggal_pengajuan, "
        "pg.STATUS AS status, pg.alasan_penolakan, "
        "u.id_pengguna AS u_id, u.nama AS u_nama, u.email AS u_email, "
        "u.password_hash AS u_hash, u.status_aktif AS u_aktif, "
        "u.nomor_telepon AS u_telp, u.alamat AS u_alamat, u.cv_path AS u_cv, "
        "a.id_pengguna AS a_id, a.nama AS a_nama, a.email AS a_email, "
        "a.password_hash AS a_hash, a.status_aktif AS a_aktif "
        "FROM pengajuan_perusahaan pg "
        "JOIN pengguna u ON pg.id_pemohon = u.id_pengguna "
        "LEFT JOIN pengguna a ON pg.diverifikasi_oleh = a.id_pengguna"
    )

    def __init__(
        self, connection_factory: Callable = DatabaseConnection.get_connection
    ) -> None:
        self.__get_connection = connection_factory

    @staticmethod
    def _map_perusahaan(row: dict) -> Perusahaan:
        return Perusahaan(
            id_perusahaan=int(row["id_perusahaan"]),
            nama=row["nama"],
            alamat=row["alamat"],
            deskripsi=row["deskripsi"],
            email=row["email"],
            status_verifikasi=StatusVerifikasi(row["status_verifikasi"]),
        )

    @staticmethod
    def _map_pengajuan(row: dict) -> PengajuanPerusahaan:
        pemohon = User(
            id_pengguna=int(row["u_id"]),
            nama=row["u_nama"],
            email=row["u_email"],
            password_hash=row["u_hash"],
            nomor_telepon=row.get("u_telp") or "",
            alamat=row.get("u_alamat") or "",
            cv_path=row.get("u_cv") or "",
            status_aktif=bool(row["u_aktif"]),
        )
        admin: Optional[AdminSistem] = None
        if row.get("a_id") is not None:
            admin = AdminSistem(
                id_pengguna=int(row["a_id"]),
                nama=row["a_nama"],
                email=row["a_email"],
                password_hash=row["a_hash"],
                status_aktif=bool(row["a_aktif"]),
            )
        return PengajuanPerusahaan(
            id_pengajuan=int(row["id_pengajuan"]),
            pemohon=pemohon,
            nama_perusahaan=row["nama_perusahaan"],
            alamat_perusahaan=row["alamat_perusahaan"],
            email_perusahaan=row["email_perusahaan"],
            deskripsi_perusahaan=row["deskripsi_perusahaan"],
            tanggal_pengajuan=row["tanggal_pengajuan"],
            status=StatusPengajuan(row["status"]),
            alasan_penolakan=row.get("alasan_penolakan") or "",
            diverifikasi_oleh=admin,
        )

    def find_by_id(self, id_perusahaan: int) -> Optional[Perusahaan]:
        conn = self.__get_connection()
        cursor = conn.cursor(dictionary=True)
        try:
            cursor.execute(
                "SELECT id_perusahaan, nama, alamat, deskripsi, email, status_verifikasi "
                "FROM perusahaan WHERE id_perusahaan = %s LIMIT 1",
                (id_perusahaan,),
            )
            row = cursor.fetchone()
            return self._map_perusahaan(row) if row is not None else None
        finally:
            cursor.close()
            conn.close()

    def find_all(self) -> list[Perusahaan]:
        conn = self.__get_connection()
        cursor = conn.cursor(dictionary=True)
        try:
            cursor.execute(
                "SELECT id_perusahaan, nama, alamat, deskripsi, email, status_verifikasi "
                "FROM perusahaan ORDER BY id_perusahaan ASC"
            )
            return [self._map_perusahaan(row) for row in cursor.fetchall()]
        finally:
            cursor.close()
            conn.close()

    def insert_perusahaan(self, perusahaan: Perusahaan) -> Perusahaan:
        conn = self.__get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute(
                "INSERT INTO perusahaan (nama, alamat, deskripsi, email, status_verifikasi) "
                "VALUES (%s, %s, %s, %s, %s)",
                (
                    perusahaan.nama,
                    perusahaan.alamat,
                    perusahaan.deskripsi,
                    perusahaan.email,
                    perusahaan.status_verifikasi.value,
                ),
            )
            conn.commit()
            if cursor.lastrowid:
                perusahaan._tetapkan_id(int(cursor.lastrowid))
            return perusahaan
        except Exception:
            conn.rollback()
            raise
        finally:
            cursor.close()
            conn.close()

    def update_perusahaan(self, perusahaan: Perusahaan) -> bool:
        conn = self.__get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute(
                "UPDATE perusahaan SET nama = %s, alamat = %s, deskripsi = %s, "
                "email = %s, status_verifikasi = %s WHERE id_perusahaan = %s",
                (
                    perusahaan.nama,
                    perusahaan.alamat,
                    perusahaan.deskripsi,
                    perusahaan.email,
                    perusahaan.status_verifikasi.value,
                    perusahaan.id_perusahaan,
                ),
            )
            conn.commit()
            return cursor.rowcount > 0
        except Exception:
            conn.rollback()
            raise
        finally:
            cursor.close()
            conn.close()

    def find_pengajuan_by_id(self, id_pengajuan: int) -> Optional[PengajuanPerusahaan]:
        conn = self.__get_connection()
        cursor = conn.cursor(dictionary=True)
        try:
            cursor.execute(
                f"{self._SELECT_PENGAJUAN} WHERE pg.id_pengajuan = %s LIMIT 1",
                (id_pengajuan,),
            )
            row = cursor.fetchone()
            return self._map_pengajuan(row) if row is not None else None
        finally:
            cursor.close()
            conn.close()

    def find_all_pengajuan(self) -> list[PengajuanPerusahaan]:
        conn = self.__get_connection()
        cursor = conn.cursor(dictionary=True)
        try:
            cursor.execute(
                f"{self._SELECT_PENGAJUAN} ORDER BY pg.id_pengajuan DESC"
            )
            return [self._map_pengajuan(row) for row in cursor.fetchall()]
        finally:
            cursor.close()
            conn.close()

    def ada_pengajuan_pending(self, id_pemohon: int) -> bool:
        conn = self.__get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute(
                "SELECT COUNT(*) FROM pengajuan_perusahaan "
                "WHERE id_pemohon = %s AND STATUS = 'DIAJUKAN'",
                (id_pemohon,),
            )
            row = cursor.fetchone()
            return bool(row and row[0] > 0)
        finally:
            cursor.close()
            conn.close()

    def insert_pengajuan(self, pengajuan: PengajuanPerusahaan) -> PengajuanPerusahaan:
        conn = self.__get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute(
                "INSERT INTO pengajuan_perusahaan "
                "(id_pemohon, nama_perusahaan, alamat_perusahaan, email_perusahaan, "
                "deskripsi_perusahaan, tanggal_pengajuan, STATUS) "
                "VALUES (%s, %s, %s, %s, %s, %s, %s)",
                (
                    pengajuan.pemohon.id_pengguna,
                    pengajuan.nama_perusahaan,
                    pengajuan.alamat_perusahaan,
                    pengajuan.email_perusahaan,
                    pengajuan.deskripsi_perusahaan,
                    pengajuan.tanggal_pengajuan,
                    pengajuan.status.value,
                ),
            )
            conn.commit()
            if cursor.lastrowid:
                pengajuan._tetapkan_id(int(cursor.lastrowid))
            return pengajuan
        except Exception:
            conn.rollback()
            raise
        finally:
            cursor.close()
            conn.close()

    def simpan_perusahaan_dan_pengajuan(
        self, perusahaan: Perusahaan, pengajuan: PengajuanPerusahaan
    ) -> Perusahaan:
        conn = self.__get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute(
                "INSERT INTO perusahaan (nama, alamat, deskripsi, email, status_verifikasi) "
                "VALUES (%s, %s, %s, %s, %s)",
                (
                    perusahaan.nama,
                    perusahaan.alamat,
                    perusahaan.deskripsi,
                    perusahaan.email,
                    perusahaan.status_verifikasi.value,
                ),
            )
            if cursor.lastrowid:
                perusahaan._tetapkan_id(int(cursor.lastrowid))

            id_admin = (
                pengajuan.diverifikasi_oleh.id_pengguna
                if pengajuan.diverifikasi_oleh is not None
                else None
            )
            cursor.execute(
                "UPDATE pengajuan_perusahaan SET STATUS = %s, alasan_penolakan = %s, "
                "diverifikasi_oleh = %s WHERE id_pengajuan = %s",
                (
                    pengajuan.status.value,
                    pengajuan.alasan_penolakan or None,
                    id_admin,
                    pengajuan.id_pengajuan,
                ),
            )
            conn.commit()
            return perusahaan
        except Exception:
            conn.rollback()
            raise
        finally:
            cursor.close()
            conn.close()

    def update_status_pengajuan(self, pengajuan: PengajuanPerusahaan) -> bool:
        conn = self.__get_connection()
        cursor = conn.cursor()
        try:
            id_admin = (
                pengajuan.diverifikasi_oleh.id_pengguna
                if pengajuan.diverifikasi_oleh is not None
                else None
            )
            cursor.execute(
                "UPDATE pengajuan_perusahaan SET STATUS = %s, alasan_penolakan = %s, "
                "diverifikasi_oleh = %s WHERE id_pengajuan = %s",
                (
                    pengajuan.status.value,
                    pengajuan.alasan_penolakan or None,
                    id_admin,
                    pengajuan.id_pengajuan,
                ),
            )
            conn.commit()
            return cursor.rowcount > 0
        except Exception:
            conn.rollback()
            raise
        finally:
            cursor.close()
            conn.close()
