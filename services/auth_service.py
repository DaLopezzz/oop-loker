from __future__ import annotations

from typing import TYPE_CHECKING, Optional

import mysql.connector

from models.pengguna import Pengguna
from models.user import User
from util.validator import Validator

if TYPE_CHECKING:
    from dao.pengguna_dao import PenggunaDAO
    from util.session import Session


class AuthService:
    def __init__(self, pengguna_dao: PenggunaDAO, session: Session) -> None:
        self.__pengguna_dao: PenggunaDAO = pengguna_dao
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
