from __future__ import annotations

from typing import Callable, Optional

from dao.lamaran_dao import LamaranDAO
from dao.lowongan_dao_impl import LowonganDAOImpl
from models.enums import StatusLamaran
from models.lamaran import Lamaran
from models.user import User
from util.database_connection import DatabaseConnection


# [RELASI: Realization / Implementation] LamaranDAO <|.. LamaranDAOImpl
# [RELASI: Dependency] LamaranDAOImpl ..> DatabaseConnection
class LamaranDAOImpl(LamaranDAO):
    """Implementasi DAO MySQL untuk tabel `lamaran`."""

    _SELECT_BASE = (
        "SELECT "
        "lm.id_lamaran, lm.tanggal_lamaran, lm.STATUS AS status, lm.report_path, "
        "u.id_pengguna AS u_id, u.nama AS u_nama, u.email AS u_email, "
        "u.password_hash AS u_hash, u.nomor_telepon AS u_telp, "
        "u.alamat AS u_alamat, u.cv_path AS u_cv, u.status_aktif AS u_aktif, "
        "l.id_lowongan, l.posisi, l.deskripsi, l.persyaratan, l.lokasi, "
        "l.gaji_min, l.gaji_max, l.STATUS AS l_status, l.tanggal_dibuat, l.tanggal_tutup, "
        "pt.id_perusahaan, pt.nama AS pt_nama, pt.alamat AS pt_alamat, "
        "pt.deskripsi AS pt_deskripsi, pt.email AS pt_email, "
        "pt.status_verifikasi AS pt_status_verifikasi, "
        "h.id_pengguna AS h_id, h.nama AS h_nama, h.email AS h_email, "
        "h.password_hash AS h_hash, h.jabatan AS h_jabatan, h.status_aktif AS h_aktif "
        "FROM lamaran lm "
        "JOIN pengguna u ON lm.id_pelamar = u.id_pengguna "
        "JOIN lowongan l ON lm.id_lowongan = l.id_lowongan "
        "JOIN perusahaan pt ON l.id_perusahaan = pt.id_perusahaan "
        "JOIN pengguna h ON l.dibuat_oleh = h.id_pengguna"
    )

    def __init__(
        self, connection_factory: Callable = DatabaseConnection.get_connection
    ) -> None:
        self.__get_connection = connection_factory

    @staticmethod
    def _map_row(row: dict) -> Lamaran:
        pelamar = User(
            id_pengguna=int(row["u_id"]),
            nama=row["u_nama"],
            email=row["u_email"],
            password_hash=row["u_hash"],
            nomor_telepon=row.get("u_telp") or "",
            alamat=row.get("u_alamat") or "",
            cv_path=row.get("u_cv") or "",
            status_aktif=bool(row["u_aktif"]),
        )
        lowongan_row = dict(row)
        lowongan_row["status"] = row["l_status"]
        lowongan = LowonganDAOImpl._map_row(lowongan_row)
        return Lamaran(
            id_lamaran=int(row["id_lamaran"]),
            pelamar=pelamar,
            lowongan=lowongan,
            tanggal_lamaran=row["tanggal_lamaran"],
            status=StatusLamaran(row["status"]),
            report_path=row.get("report_path") or "",
        )

    def find_by_id(self, id_lamaran: int) -> Optional[Lamaran]:
        conn = self.__get_connection()
        cursor = conn.cursor(dictionary=True)
        try:
            cursor.execute(
                f"{self._SELECT_BASE} WHERE lm.id_lamaran = %s LIMIT 1",
                (id_lamaran,),
            )
            row = cursor.fetchone()
            return self._map_row(row) if row is not None else None
        finally:
            cursor.close()
            conn.close()

    def find_all(self) -> list[Lamaran]:
        conn = self.__get_connection()
        cursor = conn.cursor(dictionary=True)
        try:
            cursor.execute(f"{self._SELECT_BASE} ORDER BY lm.id_lamaran DESC")
            return [self._map_row(row) for row in cursor.fetchall()]
        finally:
            cursor.close()
            conn.close()

    def find_by_user(self, id_user: int) -> list[Lamaran]:
        conn = self.__get_connection()
        cursor = conn.cursor(dictionary=True)
        try:
            cursor.execute(
                f"{self._SELECT_BASE} WHERE lm.id_pelamar = %s ORDER BY lm.id_lamaran DESC",
                (id_user,),
            )
            return [self._map_row(row) for row in cursor.fetchall()]
        finally:
            cursor.close()
            conn.close()

    def find_by_perusahaan(self, id_perusahaan: int) -> list[Lamaran]:
        conn = self.__get_connection()
        cursor = conn.cursor(dictionary=True)
        try:
            cursor.execute(
                f"{self._SELECT_BASE} WHERE l.id_perusahaan = %s ORDER BY lm.id_lamaran DESC",
                (id_perusahaan,),
            )
            return [self._map_row(row) for row in cursor.fetchall()]
        finally:
            cursor.close()
            conn.close()

    def cek_sudah_melamar(self, id_user: int, id_lowongan: int) -> bool:
        conn = self.__get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute(
                "SELECT COUNT(*) FROM lamaran WHERE id_pelamar = %s AND id_lowongan = %s",
                (id_user, id_lowongan),
            )
            count = cursor.fetchone()[0]
            return count > 0
        finally:
            cursor.close()
            conn.close()

    def insert(self, lamaran: Lamaran) -> Lamaran:
        conn = self.__get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute(
                "INSERT INTO lamaran (id_pelamar, id_lowongan, tanggal_lamaran, STATUS, report_path) "
                "VALUES (%s, %s, %s, %s, %s)",
                (
                    lamaran.pelamar.id_pengguna,
                    lamaran.lowongan.id_lowongan,
                    lamaran.tanggal_lamaran,
                    lamaran.status.value,
                    lamaran.report_path or None,
                ),
            )
            conn.commit()
            if cursor.lastrowid:
                lamaran._tetapkan_id(int(cursor.lastrowid))
            return lamaran
        except Exception:
            conn.rollback()
            raise
        finally:
            cursor.close()
            conn.close()

    def update_status(self, lamaran: Lamaran) -> bool:
        conn = self.__get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute(
                "UPDATE lamaran SET STATUS = %s, report_path = %s WHERE id_lamaran = %s",
                (
                    lamaran.status.value,
                    lamaran.report_path or None,
                    lamaran.id_lamaran,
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
