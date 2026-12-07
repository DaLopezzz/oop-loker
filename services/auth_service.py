from __future__ import annotations

import os
import re
import shutil
from typing import TYPE_CHECKING, Optional

import mysql.connector

from models.pengguna import Pengguna
from models.user import User
from util.validator import Validator

if TYPE_CHECKING:
    from dao.pengguna_dao import PenggunaDAO
    from util.session import Session


# [RELASI: Dependency] AuthService ..> Validator, User, Pengguna
class AuthService:
    def __init__(self, pengguna_dao: PenggunaDAO, session: Session) -> None:
        # [RELASI: Association] AuthService --> PenggunaDAO
        self.__pengguna_dao: PenggunaDAO = pengguna_dao
        # [RELASI: Association] AuthService --> Session
        self.__session: Session = session

    def sign_up(
        self,
        nama: str,
        email: str,
        password: str,
        konfirmasi_password: Optional[str] = None,
        nomor_telepon: str = "",
        alamat: str = "",
        cv_path: str = "",
    ) -> tuple[bool, str, Optional[User]]:
        try:
            email_valid = Validator.cek_email(email)
            if self.__pengguna_dao.find_by_email(email_valid) is not None:
                return False, "Email sudah terdaftar pada sistem.", None

            password_valid = Validator.cek_teks(password, "Password")
            if (
                konfirmasi_password is not None
                and password_valid != konfirmasi_password.strip()
            ):
                return False, "Konfirmasi password tidak cocok.", None

            user_baru = User(
                id_pengguna=0,
                nama=nama,
                email=email_valid,
                password_hash=Pengguna.hash_password(password_valid),
                nomor_telepon=nomor_telepon,
                alamat=alamat,
                cv_path=cv_path,
            )
            saved_user = self.__pengguna_dao.insert(user_baru)
            return (
                True,
                f"Registrasi berhasil! Akun '{saved_user.nama}' tersimpan di database dan siap digunakan untuk login.",
                saved_user,  # type: ignore[return-value]
            )
        except ValueError as exc:
            return False, str(exc), None
        except mysql.connector.IntegrityError:
            return False, "Email sudah terdaftar pada sistem.", None
        except mysql.connector.Error as exc:
            return False, f"Gagal terhubung ke database: {exc}", None

    def login(self, email: str, password: str) -> tuple[bool, str, Optional[Pengguna]]:
        try:
            pengguna = self.__pengguna_dao.find_by_email(email)
        except mysql.connector.Error as exc:
            return False, f"Gagal terhubung ke database: {exc}", None

        if pengguna is None:
            return False, "Email tidak terdaftar.", None
        if not pengguna.status_aktif:
            return False, "Akun sedang dinonaktifkan. Hubungi administrator.", None
        if not pengguna.verifikasi_password(password):
            return False, "Password salah.", None
        self.__session.login(pengguna)
        return True, f"Selamat datang, {pengguna.nama}!", pengguna

    def logout(self) -> None:
        self.__session.logout()

    def ubah_profil_akun(
        self, pengguna: Pengguna, nama: str, email: str
    ) -> tuple[bool, str]:
        try:
            pemilik_email = self.__pengguna_dao.find_by_email(email)
            if (
                pemilik_email is not None
                and pemilik_email.id_pengguna != pengguna.id_pengguna
            ):
                return False, "Email sudah digunakan oleh akun lain."
            pengguna.ubah_profil(nama, email)
            self.__pengguna_dao.update(pengguna)
            return True, "Profil akun berhasil diperbarui."
        except ValueError as exc:
            return False, str(exc)
        except mysql.connector.IntegrityError:
            return False, "Email sudah digunakan oleh akun lain."
        except mysql.connector.Error as exc:
            return False, f"Gagal memperbarui data di database: {exc}"

    def kelola_profil_user(
        self,
        user: User,
        nama: str,
        email: str,
        nomor_telepon: str,
        alamat: str,
        cv_path: str,
    ) -> tuple[bool, str]:
        try:
            pemilik_email = self.__pengguna_dao.find_by_email(email)
            if (
                pemilik_email is not None
                and pemilik_email.id_pengguna != user.id_pengguna
            ):
                return False, "Email sudah digunakan oleh akun lain."
            user.ubah_profil(nama, email)
            if nomor_telepon.strip():
                user.nomor_telepon = nomor_telepon
            if alamat.strip():
                user.alamat = alamat
            if cv_path.strip() and cv_path.strip() != user.cv_path:
                saved_cv_path = self.simpan_file_cv(user, cv_path)
                user.unggah_cv(saved_cv_path)
            self.__pengguna_dao.update(user)
            return True, "Profil dan CV berhasil diperbarui."
        except ValueError as exc:
            return False, str(exc)
        except OSError as exc:
            return False, f"Gagal menyimpan file CV: {exc}"
        except mysql.connector.IntegrityError:
            return False, "Email sudah digunakan oleh akun lain."
        except mysql.connector.Error as exc:
            return False, f"Gagal memperbarui data di database: {exc}"

    @staticmethod
    def simpan_file_cv(
        user: User, source_path: str, base_dir: str = "dokumen"
    ) -> str:
        sumber = source_path.strip()
        if not sumber or not os.path.isfile(sumber):
            raise ValueError("File CV tidak ditemukan di penyimpanan.")

        ext = os.path.splitext(sumber)[1].lower()
        if ext not in (".pdf", ".doc", ".docx"):
            raise ValueError("Format CV harus berupa file .pdf, .doc, atau .docx.")

        safe_email = re.sub(r'[\\/:*?"<>|]+', "_", user.email.strip())
        safe_nama = re.sub(r'[\\/:*?"<>|\s]+', "_", user.nama.strip()).strip("_") or "cv"

        target_dir = os.path.join(base_dir, safe_email)
        os.makedirs(target_dir, exist_ok=True)
        target_path = f"{base_dir}/{safe_email}/{safe_nama}{ext}"
        shutil.copy2(sumber, target_path)
        return target_path

    def unggah_cv_user(self, user: User, source_path: str) -> tuple[bool, str]:
        try:
            saved_cv_path = self.simpan_file_cv(user, source_path)
            user.unggah_cv(saved_cv_path)
            self.__pengguna_dao.update(user)
            return True, f"CV berhasil diunggah dan disimpan ke '{saved_cv_path}'."
        except ValueError as exc:
            return False, str(exc)
        except OSError as exc:
            return False, f"Gagal menyimpan file CV: {exc}"
        except mysql.connector.Error as exc:
            return False, f"Gagal memperbarui data di database: {exc}"
