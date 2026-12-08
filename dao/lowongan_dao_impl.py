from __future__ import annotations

from datetime import datetime
from typing import Callable, Optional

from dao.lowongan_dao import LowonganDAO
from models.enums import StatusLowongan, StatusVerifikasi
from models.hrd import HRD
from models.lowongan import Lowongan
from models.perusahaan import Perusahaan
from util.database_connection import DatabaseConnection


# [RELASI: Realization / Implementation] LowonganDAO <|.. LowonganDAOImpl
# [RELASI: Dependency] LowonganDAOImpl ..> DatabaseConnection
class LowonganDAOImpl(LowonganDAO):
    """Implementasi DAO MySQL untuk tabel `lowongan`."""

    _SELECT_BASE = (
        "SELECT "
        "l.id_lowongan, l.posisi, l.deskripsi, l.persyaratan, l.lokasi, "
        "l.gaji_min, l.gaji_max, l.STATUS AS status, l.tanggal_dibuat, l.tanggal_tutup, "
        "pt.id_perusahaan, pt.nama AS pt_nama, pt.alamat AS pt_alamat, "
        "pt.deskripsi AS pt_deskripsi, pt.email AS pt_email, "
        "pt.status_verifikasi AS pt_status_verifikasi, "
        "h.id_pengguna AS h_id, h.nama AS h_nama, h.email AS h_email, "
        "h.password_hash AS h_hash, h.jabatan AS h_jabatan, h.status_aktif AS h_aktif "
        "FROM lowongan l "
        "JOIN perusahaan pt ON l.id_perusahaan = pt.id_perusahaan "
        "JOIN pengguna h ON l.dibuat_oleh = h.id_pengguna"
    )

    def __init__(
        self, connection_factory: Callable = DatabaseConnection.get_connection
    ) -> None:
        self.__get_connection = connection_factory

    @staticmethod
    def _map_row(row: dict) -> Lowongan:
        perusahaan = Perusahaan(
            id_perusahaan=int(row["id_perusahaan"]),
            nama=row["pt_nama"],
            alamat=row["pt_alamat"],
            deskripsi=row["pt_deskripsi"],
            email=row["pt_email"],
            status_verifikasi=StatusVerifikasi(row["pt_status_verifikasi"]),
        )
        hrd = HRD(
            id_pengguna=int(row["h_id"]),
            nama=row["h_nama"],
            email=row["h_email"],
            password_hash=row["h_hash"],
            perusahaan=perusahaan,
            jabatan=row.get("h_jabatan") or "-",
            status_aktif=bool(row["h_aktif"]),
        )
        return Lowongan(
            id_lowongan=int(row["id_lowongan"]),
            perusahaan=perusahaan,
            dibuat_oleh=hrd,
            posisi=row["posisi"],
            deskripsi=row["deskripsi"],
            persyaratan=row["persyaratan"],
            lokasi=row["lokasi"],
            gaji_min=float(row["gaji_min"]),
            gaji_max=float(row["gaji_max"]),
            status=StatusLowongan(row["status"]),
            tanggal_dibuat=row["tanggal_dibuat"],
            tanggal_tutup=row["tanggal_tutup"],
        )

    def find_by_id(self, id_lowongan: int) -> Optional[Lowongan]:
        conn = self.__get_connection()
        cursor = conn.cursor(dictionary=True)
        try:
            cursor.execute(
                f"{self._SELECT_BASE} WHERE l.id_lowongan = %s LIMIT 1",
                (id_lowongan,),
            )
            row = cursor.fetchone()
            return self._map_row(row) if row is not None else None
        finally:
            cursor.close()
            conn.close()

    def find_all(self) -> list[Lowongan]:
        conn = self.__get_connection()
        cursor = conn.cursor(dictionary=True)
        try:
            cursor.execute(f"{self._SELECT_BASE} ORDER BY l.id_lowongan DESC")
            return [self._map_row(row) for row in cursor.fetchall()]
        finally:
            cursor.close()
            conn.close()

    def find_by_perusahaan(self, id_perusahaan: int) -> list[Lowongan]:
        conn = self.__get_connection()
        cursor = conn.cursor(dictionary=True)
        try:
            cursor.execute(
                f"{self._SELECT_BASE} WHERE l.id_perusahaan = %s ORDER BY l.id_lowongan DESC",
                (id_perusahaan,),
            )
            return [self._map_row(row) for row in cursor.fetchall()]
        finally:
            cursor.close()
            conn.close()

    def insert(self, lowongan: Lowongan) -> Lowongan:
        conn = self.__get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute(
                "INSERT INTO lowongan "
                "(id_perusahaan, dibuat_oleh, posisi, deskripsi, persyaratan, lokasi, "
                "gaji_min, gaji_max, STATUS, tanggal_dibuat, tanggal_tutup) "
                "VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)",
                (
                    lowongan.perusahaan.id_perusahaan,
                    lowongan.dibuat_oleh.id_pengguna,
                    lowongan.posisi,
                    lowongan.deskripsi,
                    lowongan.persyaratan,
                    lowongan.lokasi,
                    lowongan.gaji_min,
                    lowongan.gaji_max,
                    lowongan.status.value,
                    lowongan.tanggal_dibuat,
                    lowongan.tanggal_tutup,
                ),
            )
            conn.commit()
            if cursor.lastrowid:
                lowongan._tetapkan_id(int(cursor.lastrowid))
            return lowongan
        except Exception:
            conn.rollback()
            raise
        finally:
            cursor.close()
            conn.close()

    def update(self, lowongan: Lowongan) -> bool:
        conn = self.__get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute(
                "UPDATE lowongan SET "
                "posisi = %s, deskripsi = %s, persyaratan = %s, lokasi = %s, "
                "gaji_min = %s, gaji_max = %s, STATUS = %s, tanggal_tutup = %s "
                "WHERE id_lowongan = %s",
                (
                    lowongan.posisi,
                    lowongan.deskripsi,
                    lowongan.persyaratan,
                    lowongan.lokasi,
                    lowongan.gaji_min,
                    lowongan.gaji_max,
                    lowongan.status.value,
                    lowongan.tanggal_tutup,
                    lowongan.id_lowongan,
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

    def tutup_semua_by_perusahaan(self, id_perusahaan: int) -> int:
        conn = self.__get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute(
                "UPDATE lowongan SET STATUS = %s, tanggal_tutup = %s "
                "WHERE id_perusahaan = %s AND STATUS = %s",
                (
                    StatusLowongan.DITUTUP.value,
                    datetime.now(),
                    id_perusahaan,
                    StatusLowongan.TERBUKA.value,
                ),
            )
            conn.commit()
            return int(cursor.rowcount)
        except Exception:
            conn.rollback()
            raise
        finally:
            cursor.close()
            conn.close()
