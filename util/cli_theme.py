from __future__ import annotations

import builtins
import colorsys
import os
import sys
import threading
import time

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

    ASCII_LOGO = (
        r"   ____ _____ _____      _          _  ___  ____  ",
        r"  / ___| ____|_   _|    / \        | |/ _ \| __ ) ",
        r" | |  _|  _|   | |     / _ \   _   | | | | |  _ \ ",
        r" | |_| | |___  | |    / ___ \ | |__| | |_| | |_) |",
        r"  \____|_____| |_|   /_/   \_\ \____/ \___/|____/ ",
    )
    _rgb_phase = 0.0

    @classmethod
    def warna_role(cls, role: str) -> str:
        return cls.ROLE_COLORS.get(role, cls.CYAN)

    @staticmethod
    def _is_interactive() -> bool:
        return sys.stdin.isatty() and sys.stdout.isatty()

    @classmethod
    def _render_rgb_logo(cls, phase: float) -> str:
        baris_out: list[str] = []
        for y, baris in enumerate(cls.ASCII_LOGO):
            chars: list[str] = []
            panjang = max(len(baris), 1)
            for x, ch in enumerate(baris):
                if ch == " ":
                    chars.append(ch)
                else:
                    hue = (phase + (x / panjang) * 0.75 + y * 0.06) % 1.0
                    r_f, g_f, b_f = colorsys.hsv_to_rgb(hue, 0.9, 1.0)
                    r, g, b = int(r_f * 255), int(g_f * 255), int(b_f * 255)
                    chars.append(f"\033[38;2;{r};{g};{b}m{cls.BOLD}{ch}")
            baris_out.append("".join(chars) + cls.RESET)
        return "\n".join(baris_out)

    @classmethod
    def ascii_header(cls) -> None:
        """Menampilkan ASCII art 'GET A JOB' berwarna RGB."""
        print(cls._render_rgb_logo(cls._rgb_phase))
        cls._rgb_phase = (cls._rgb_phase + 0.05) % 1.0

    @classmethod
    def _rainbow_worker(cls, stop_event: threading.Event, interval: float = 0.08) -> None:
        while not stop_event.wait(interval):
            cls._rgb_phase = (cls._rgb_phase + 0.04) % 1.0
            frame = cls._render_rgb_logo(cls._rgb_phase)
            # Simpan posisi kursor (\0337), lompat ke baris 1 kolom 1 (\033[1;1H), gambar ulang logo, lalu kembalikan kursor (\0338)
            sys.stdout.write(f"\0337\033[1;1H{frame}\0338")
            sys.stdout.flush()

    @classmethod
    def input(cls, prompt: str = "") -> str:
        """Membaca input user sambil menjalankan animasi rainbow cycle terus-menerus."""
        if not cls._is_interactive():
            return builtins.input(prompt)

        stop_event = threading.Event()
        worker = threading.Thread(
            target=cls._rainbow_worker, args=(stop_event,), daemon=True
        )
        worker.start()
        try:
            return builtins.input(prompt)
        finally:
            stop_event.set()
            worker.join(timeout=0.2)

    @classmethod
    def transisi(cls, label: str = "Berpindah menu") -> None:
        """Animasi transisi singkat dengan sweep bar RGB sebelum layar baru tampil."""
        if not cls._is_interactive():
            return

        lebar = 34
        frames = 7
        sys.stdout.write("\033[?25l")
        try:
            for step in range(1, frames + 1):
                terisi = int((step / frames) * lebar)
                bar_chars: list[str] = []
                for i in range(lebar):
                    hue = (cls._rgb_phase + (i / lebar) * 0.8) % 1.0
                    r_f, g_f, b_f = colorsys.hsv_to_rgb(hue, 0.9, 1.0)
                    r, g, b = int(r_f * 255), int(g_f * 255), int(b_f * 255)
                    if i < terisi:
                        bar_chars.append(f"\033[38;2;{r};{g};{b}m━")
                    else:
                        bar_chars.append(f"{cls.DIM}─")
                bar = "".join(bar_chars) + cls.RESET
                sys.stdout.write(
                    f"\033[2J\033[H\n  {cls.CYAN}{cls.BOLD}▸ {label}...{cls.RESET}\n  [{bar}]"
                )
                sys.stdout.flush()
                cls._rgb_phase = (cls._rgb_phase + 0.08) % 1.0
                time.sleep(0.025)
        finally:
            sys.stdout.write("\033[?25h")
            sys.stdout.flush()

    @classmethod
    def clear(cls, label_transisi: str = "Berpindah menu") -> None:
        """Jalankan animasi transisi, bersihkan layar, lalu tampilkan ASCII logo RGB."""
        if cls._is_interactive():
            cls.transisi(label_transisi)
            sys.stdout.write("\033[2J\033[H")
            sys.stdout.flush()
        cls.ascii_header()

    @classmethod
    def jeda(cls, pesan: str = "Tekan [Enter] untuk kembali...") -> None:
        """Tahan layar agar user sempat membaca output penting sebelum dibersihkan."""
        if cls._is_interactive():
            try:
                cls.input(f"\n{cls.DIM}{pesan}{cls.RESET}")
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
