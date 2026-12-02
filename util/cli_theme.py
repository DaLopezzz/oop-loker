from __future__ import annotations

import os
import sys

# Aktifkan dukungan ANSI escape sequence pada terminal Windows
if os.name == "nt":
    os.system("")


class CLITheme:
    """Helper ringan untuk dekorasi, warna, clear layar, dan badge status di CLI."""

    RESET = "\033[0m"
    BOLD = "\033[1m"
    DIM = "\033[2m"

    RED = "\033[91m"
    GREEN = "\033[92m"
    YELLOW = "\033[93m"
    BLUE = "\033[94m"
    MAGENTA = "\033[95m"
    CYAN = "\033[96m"
    WHITE = "\033[97m"

    ROLE_COLORS = {
        "ADMIN_SISTEM": RED,
        "ADMIN_PERUSAHAAN": BLUE,
        "HRD": MAGENTA,
        "USER": GREEN,
        "GUEST": CYAN,
    }

    @classmethod
    def warna_role(cls, role: str) -> str:
        return cls.ROLE_COLORS.get(role, cls.CYAN)

    @staticmethod
    def _is_interactive() -> bool:
        return sys.stdin.isatty() and sys.stdout.isatty()

    @classmethod
    def clear(cls) -> None:
        """Bersihkan layar terminal agar riwayat menu lama tidak menumpuk."""
        if cls._is_interactive():
            os.system("cls" if os.name == "nt" else "clear")

    @classmethod
    def jeda(cls, pesan: str = "Tekan [Enter] untuk kembali...") -> None:
        """Tahan layar agar user sempat membaca output penting sebelum dibersihkan."""
        if cls._is_interactive():
            try:
                input(f"\n{cls.DIM}{pesan}{cls.RESET}")
            except EOFError:
                pass

    @classmethod
    def banner(cls, judul: str, info_baris: list[str], role: str = "GUEST") -> None:
        warna = cls.warna_role(role)
        lebar = max([len(judul)] + [len(b) for b in info_baris] + [54]) + 4
        garis = "═" * lebar
        print(f"\n{warna}{cls.BOLD}╔{garis}╗{cls.RESET}")
        print(f"{warna}{cls.BOLD}║  {judul.ljust(lebar - 2)}║{cls.RESET}")
        print(f"{warna}╠{garis}╣{cls.RESET}")
        for baris in info_baris:
            print(
                f"{warna}║{cls.RESET}  {cls.BOLD}{baris.ljust(lebar - 2)}{cls.RESET}{warna}║{cls.RESET}"
            )
        print(f"{warna}{cls.BOLD}╚{garis}╝{cls.RESET}")

    @classmethod
    def menu_opsi(cls, nomor: str, teks: str, role: str = "GUEST") -> None:
        warna = cls.warna_role(role)
        if nomor == "0":
            print(f"  {cls.RED}{cls.BOLD}[{nomor}]{cls.RESET} {cls.DIM}{teks}{cls.RESET}")
        else:
            print(f"  {warna}{cls.BOLD}[{nomor}]{cls.RESET} {teks}")

    @classmethod
    def section(cls, judul: str, role: str = "GUEST", subjudul: str = "") -> None:
        warna = cls.warna_role(role)
        print(f"\n{warna}{cls.BOLD}── {judul} {'─' * max(4, 50 - len(judul))}{cls.RESET}")
        if subjudul:
            print(f"{cls.DIM}   {subjudul}{cls.RESET}")

    @classmethod
    def kartu(cls, judul: str, baris: list[tuple[str, str]], role: str = "GUEST") -> None:
        """Tampilkan data detail dalam format kartu rapi."""
        warna = cls.warna_role(role)
        label_w = max((len(k) for k, _ in baris), default=12)
        cls.section(judul, role)
        for kunci, nilai in baris:
            print(f"  {warna}{cls.BOLD}{kunci.ljust(label_w)}{cls.RESET} : {nilai}")
        print(f"{warna}{'─' * 56}{cls.RESET}")

    @classmethod
    def sukses(cls, pesan: str) -> None:
        print(f"\n{cls.GREEN}{cls.BOLD}✔ {pesan}{cls.RESET}")

    @classmethod
    def gagal(cls, pesan: str) -> None:
        print(f"\n{cls.RED}{cls.BOLD}✘ {pesan}{cls.RESET}")

    @classmethod
    def info(cls, pesan: str) -> None:
        print(f"\n{cls.CYAN}{cls.BOLD}ℹ {pesan}{cls.RESET}")

    @classmethod
    def tampilkan_hasil(cls, ok: bool, pesan: str) -> None:
        if ok:
            cls.sukses(pesan)
        else:
            cls.gagal(pesan)

    @classmethod
    def status_badge(cls, status: str) -> str:
        upper = status.upper()
        if upper in ("TERBUKA", "DITERIMA", "DISETUJUI", "AKTIF"):
            return f"{cls.GREEN}{cls.BOLD}[{status}]{cls.RESET}"
        if upper in ("DITOLAK", "DITUTUP", "NONAKTIF"):
            return f"{cls.RED}{cls.BOLD}[{status}]{cls.RESET}"
        return f"{cls.YELLOW}{cls.BOLD}[{status}]{cls.RESET}"
