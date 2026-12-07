from __future__ import annotations

from typing import Callable, Optional

from dao.pengguna_dao import PenggunaDAO
from models.admin_perusahaan import AdminPerusahaan
from models.admin_sistem import AdminSistem
from models.enums import StatusVerifikasi
from models.hrd import HRD
from models.pengguna import Pengguna
from models.perusahaan import Perusahaan
from models.user import User
from util.database_connection import DatabaseConnection


# [RELASI: Realization / Implementation] PenggunaDAO <|.. PenggunaDAOImpl
# [RELASI: Dependency] PenggunaDAOImpl ..> DatabaseConnection
class PenggunaDAOImpl(PenggunaDAO):
    """Implementasi DAO untuk tabel `pengguna` (Single Table Inheritance)."""

    _SELECT_BASE = (
        "SELECT "
        "p.id_pengguna, p.nama, p.email, p.password_hash, p.role, p.status_aktif, "
        "p.nomor_telepon, p.alamat, p.cv_path, p.id_perusahaan, p.jabatan, "
        "pt.nama AS pt_nama, pt.alamat AS pt_alamat, pt.deskripsi AS pt_deskripsi, "
        "pt.email AS pt_email, pt.status_verifikasi AS pt_status_verifikasi "
        "FROM pengguna p "
        "LEFT JOIN perusahaan pt ON p.id_perusahaan = pt.id_perusahaan"
    )

    def __init__(
        self, connection_factory: Callable = DatabaseConnection.get_connection
    ) -> None:
        self.__get_connection = connection_factory

    @staticmethod
    def _extract_sti_fields(pengguna: Pengguna) -> tuple:
        role = pengguna.get_role()
        status_aktif = 1 if pengguna.status_aktif else 0

        nomor_telepon: Optional[str] = None
        alamat: Optional[str] = None
        cv_path: Optional[str] = None
        id_perusahaan: Optional[int] = None
        jabatan: Optional[str] = None

        if isinstance(pengguna, User):
            nomor_telepon = pengguna.nomor_telepon or None
            alamat = pengguna.alamat or None
            cv_path = pengguna.cv_path or None
        elif isinstance(pengguna, AdminPerusahaan):
            id_perusahaan = pengguna.perusahaan.id_perusahaan
        elif isinstance(pengguna, HRD):
            id_perusahaan = pengguna.perusahaan.id_perusahaan
            jabatan = pengguna.jabatan

        return (
            pengguna.nama,
            pengguna.email,
            pengguna._get_password_hash(),
            role,
            status_aktif,
            nomor_telepon,
            alamat,
            cv_path,
            id_perusahaan,
            jabatan,
        )

    @staticmethod
    def _map_row_to_pengguna(row: dict) -> Pengguna:
        role = row["role"]
        id_pengguna = int(row["id_pengguna"])
        nama = row["nama"]
        email = row["email"]
        password_hash = row["password_hash"]
        status_aktif = bool(row["status_aktif"])

        if role == "USER":
            return User(
                id_pengguna=id_pengguna,
                nama=nama,
                email=email,
                password_hash=password_hash,
                nomor_telepon=row.get("nomor_telepon") or "",
                alamat=row.get("alamat") or "",
                cv_path=row.get("cv_path") or "",
                status_aktif=status_aktif,
            )

        if role == "ADMIN_SISTEM":
            return AdminSistem(
                id_pengguna=id_pengguna,
                nama=nama,
                email=email,
                password_hash=password_hash,
                status_aktif=status_aktif,
            )

        if role in ("ADMIN_PERUSAHAAN", "HRD"):
            id_perusahaan = row.get("id_perusahaan")
            if id_perusahaan is None or row.get("pt_nama") is None:
                raise ValueError(
                    f"Data perusahaan untuk pengguna ID {id_pengguna} ({role}) tidak ditemukan."
                )
            perusahaan = Perusahaan(
                id_perusahaan=int(id_perusahaan),
                nama=row["pt_nama"],
                alamat=row["pt_alamat"],
                deskripsi=row["pt_deskripsi"],
                email=row["pt_email"],
                status_verifikasi=StatusVerifikasi(row["pt_status_verifikasi"]),
            )
            if role == "ADMIN_PERUSAHAAN":
                return AdminPerusahaan(
                    id_pengguna=id_pengguna,
                    nama=nama,
                    email=email,
                    password_hash=password_hash,
                    perusahaan=perusahaan,
                    status_aktif=status_aktif,
                )
            return HRD(
                id_pengguna=id_pengguna,
                nama=nama,
                email=email,
                password_hash=password_hash,
                perusahaan=perusahaan,
                jabatan=row.get("jabatan") or "-",
                status_aktif=status_aktif,
            )

        raise ValueError(f"Role pengguna tidak dikenal: {role}")

    def find_by_id(self, id_pengguna: int) -> Optional[Pengguna]:
        conn = self.__get_connection()
        cursor = conn.cursor(dictionary=True)
        try:
            cursor.execute(
                f"{self._SELECT_BASE} WHERE p.id_pengguna = %s LIMIT 1",
                (id_pengguna,),
            )
            row = cursor.fetchone()
            return self._map_row_to_pengguna(row) if row is not None else None
        finally:
            cursor.close()
            conn.close()

    def find_by_email(self, email: str) -> Optional[Pengguna]:
        target = email.strip().lower()
        conn = self.__get_connection()
        cursor = conn.cursor(dictionary=True)
        try:
            cursor.execute(
                f"{self._SELECT_BASE} WHERE LOWER(p.email) = %s LIMIT 1",
                (target,),
            )
            row = cursor.fetchone()
            return self._map_row_to_pengguna(row) if row is not None else None
        finally:
            cursor.close()
            conn.close()

    def find_all(self) -> list[Pengguna]:
        conn = self.__get_connection()
        cursor = conn.cursor(dictionary=True)
        try:
            cursor.execute(f"{self._SELECT_BASE} ORDER BY p.id_pengguna ASC")
            rows = cursor.fetchall()
            return [self._map_row_to_pengguna(row) for row in rows]
        finally:
            cursor.close()
            conn.close()

    def insert(self, pengguna: Pengguna) -> Pengguna:
        query = (
            "INSERT INTO pengguna ("
            "nama, email, password_hash, role, status_aktif, "
            "nomor_telepon, alamat, cv_path, id_perusahaan, jabatan"
            ") VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)"
        )
        params = self._extract_sti_fields(pengguna)
        conn = self.__get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute(query, params)
            conn.commit()
            if cursor.lastrowid:
                pengguna._tetapkan_id(int(cursor.lastrowid))
            return pengguna
        except Exception:
            conn.rollback()
            raise
        finally:
            cursor.close()
            conn.close()

    def update(self, pengguna: Pengguna) -> bool:
        (
            nama,
            email,
            password_hash,
            role,
            status_aktif,
            nomor_telepon,
            alamat,
            cv_path,
            id_perusahaan,
            jabatan,
        ) = self._extract_sti_fields(pengguna)

        if isinstance(pengguna, User):
            query = (
                "UPDATE pengguna SET "
                "nama = %s, email = %s, password_hash = %s, role = %s, status_aktif = %s, "
                "nomor_telepon = %s, alamat = %s, cv_path = %s, id_perusahaan = %s, jabatan = %s "
                "WHERE id_pengguna = %s"
            )
            params = (
                nama,
                email,
                password_hash,
                role,
                status_aktif,
                nomor_telepon,
                alamat,
                cv_path,
                id_perusahaan,
                jabatan,
                pengguna.id_pengguna,
            )
        else:
            # Pertahankan nomor_telepon, alamat, cv_path agar promosi USER -> ADMIN_PERUSAHAAN
            # cukup memperbarui role & id_perusahaan pada id_pengguna yang sama.
            query = (
                "UPDATE pengguna SET "
                "nama = %s, email = %s, password_hash = %s, role = %s, status_aktif = %s, "
                "id_perusahaan = %s, jabatan = %s "
                "WHERE id_pengguna = %s"
            )
            params = (
                nama,
                email,
                password_hash,
                role,
                status_aktif,
                id_perusahaan,
                jabatan,
                pengguna.id_pengguna,
            )

        conn = self.__get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute(query, params)
            conn.commit()
            return cursor.rowcount > 0
        except Exception:
            conn.rollback()
            raise
        finally:
            cursor.close()
            conn.close()

    def delete(self, id_pengguna: int) -> bool:
        conn = self.__get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute(
                "DELETE FROM pengguna WHERE id_pengguna = %s",
                (id_pengguna,),
            )
            conn.commit()
            return cursor.rowcount > 0
        except Exception:
            conn.rollback()
            raise
        finally:
            cursor.close()
            conn.close()
