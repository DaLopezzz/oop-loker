from __future__ import annotations

from typing import TYPE_CHECKING, Optional

if TYPE_CHECKING:
    from dao.pengguna_dao import PenggunaDAO
    from models.pengguna import Pengguna
    from util.session import Session


class AuthService:
    def __init__(self, pengguna_dao: PenggunaDAO, session: Session) -> None:
        self.__pengguna_dao: PenggunaDAO = pengguna_dao
        self.__session: Session = session

    def login(self, email: str, password: str) -> tuple[bool, str, Optional[Pengguna]]:
        pengguna = self.__pengguna_dao.find_by_email(email)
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
