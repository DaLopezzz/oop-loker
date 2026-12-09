from __future__ import annotations

import builtins
import colorsys
import math
import os
import re
import sys
import threading
import time
from io import StringIO
from typing import TYPE_CHECKING

from rich import box
from rich.console import Console
from rich.panel import Panel
from rich.table import Table

if TYPE_CHECKING:
    from models.lamaran import Lamaran
    from models.lowongan import Lowongan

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
    BORDER_COLOR_A = (89, 181, 247)   # #59B5F7
    BORDER_COLOR_B = (255, 19, 240)   # #FF13F0
    _BORDER_CHARS = frozenset("─│┌┐└┘├┤┬┴┼╭╮╰╯")
    _ANSI_RE = re.compile(r"\x1b\[[0-9;]*m")
    _rgb_phase = 0.0
    _anim_box: dict | None = None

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
    def _interpolasi_border(cls, x: int, y: int, lebar: int, phase: float) -> tuple[int, int, int]:
        pos = (phase + (x / max(lebar, 1)) * 0.65 + y * 0.07) % 1.0
        t = 0.5 * (1.0 - math.cos(2.0 * math.pi * pos))
        r = int(cls.BORDER_COLOR_A[0] + (cls.BORDER_COLOR_B[0] - cls.BORDER_COLOR_A[0]) * t)
        g = int(cls.BORDER_COLOR_A[1] + (cls.BORDER_COLOR_B[1] - cls.BORDER_COLOR_A[1]) * t)
        b = int(cls.BORDER_COLOR_A[2] + (cls.BORDER_COLOR_B[2] - cls.BORDER_COLOR_A[2]) * t)
        return r, g, b

    @classmethod
    def _warnai_garis_tabel(cls, raw_lines: list[str], phase: float) -> list[str]:
        hasil: list[str] = []
        for y, line in enumerate(raw_lines):
            # Hitung panjang visual kasar untuk skala gelombang horizontal
            plain_len = len(cls._ANSI_RE.sub("", line))
            out: list[str] = []
            idx = 0
            vis_x = 0
            last_style = ""
            n = len(line)
            while idx < n:
                if line[idx] == "\x1b":
                    m = cls._ANSI_RE.match(line, idx)
                    if m:
                        code = m.group(0)
                        last_style = "" if code in ("\x1b[0m", "\x1b[m") else code
                        out.append(code)
                        idx = m.end()
                        continue
                ch = line[idx]
                if ch in cls._BORDER_CHARS:
                    r, g, b = cls._interpolasi_border(vis_x, y, plain_len, phase)
                    out.append(f"\033[38;2;{r};{g};{b}m{ch}\033[0m")
                    if last_style:
                        out.append(last_style)
                else:
                    out.append(ch)
                vis_x += 1
                idx += 1
            hasil.append("".join(out) + cls.RESET)
        return hasil

    @classmethod
    def _render_rich_lines(cls, renderable) -> list[str]:
        buf = StringIO()
        console = Console(
            file=buf,
            force_terminal=True,
            color_system="truecolor",
            legacy_windows=False,
            width=120,
        )
        console.print(renderable)
        return buf.getvalue().rstrip("\n").splitlines()

    @classmethod
    def _catat_baris(cls, jumlah: int) -> None:
        if cls._anim_box is not None:
            cls._anim_box["lines_below"] += jumlah

    @classmethod
    def _rainbow_worker(cls, stop_event: threading.Event, interval: float = 0.08) -> None:
        while not stop_event.wait(interval):
            cls._rgb_phase = (cls._rgb_phase + 0.04) % 1.0
            logo_frame = cls._render_rgb_logo(cls._rgb_phase)
            # Simpan posisi kursor (\0337), update logo di (1,1), lalu kembali ke kursor
            buf = [f"\0337\033[1;1H{logo_frame}"]
            box_state = cls._anim_box
            if box_state is not None:
                raw_lines = box_state["lines"]
                total_up = len(raw_lines) + box_state["lines_below"]
                colored_lines = cls._warnai_garis_tabel(raw_lines, cls._rgb_phase)
                # Lompat ke posisi kursor input (\0338), naik ke awal tabel, gambar ulang garis
                buf.append(f"\0338\033[{total_up}A\r")
                buf.append("\n".join(colored_lines))
            buf.append("\0338")
            sys.stdout.write("".join(buf))
            sys.stdout.flush()

    @classmethod
    def input(cls, prompt: str = "") -> str:
        """Membaca input user sambil menjalankan animasi rainbow & border tabel terus-menerus."""
        if not cls._is_interactive():
            return builtins.input(prompt)

        cls._catat_baris(prompt.count("\n"))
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
            cls._catat_baris(1)

    @staticmethod
    def _hapus_layar_penuh() -> None:
        """Bersihkan layar aktif beserta scrollback buffer agar riwayat lama tidak menumpuk."""
        if os.name == "nt":
            os.system("cls")
        else:
            os.system("clear")
        # \033[3J menghapus scrollback buffer, \033[2J layar aktif, \033[H kursor ke (1,1)
        sys.stdout.write("\033[3J\033[2J\033[H")
        sys.stdout.flush()

    @classmethod
    def transisi(cls, label: str = "Berpindah menu") -> None:
        """Animasi transisi singkat in-place dengan sweep bar RGB sebelum layar baru tampil."""
        if not cls._is_interactive():
            return

        lebar = 34
        frames = 7
        cls._hapus_layar_penuh()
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
                # Redraw di baris yang sama (\033[H + \033[K) agar tidak menumpuk di scrollback
                sys.stdout.write(
                    f"\033[H\033[K\n  {cls.CYAN}{cls.BOLD}▸ {label}...{cls.RESET}\033[K\n  [{bar}]\033[K"
                )
                sys.stdout.flush()
                cls._rgb_phase = (cls._rgb_phase + 0.08) % 1.0
                time.sleep(0.025)
        finally:
            sys.stdout.write("\033[?25h")
            sys.stdout.flush()

    @classmethod
    def clear(cls, label_transisi: str = "Berpindah menu") -> None:
        """Jalankan animasi transisi, bersihkan layar penuh, lalu tampilkan ASCII logo RGB."""
        cls._anim_box = None
        if cls._is_interactive():
            cls.transisi(label_transisi)
            cls._hapus_layar_penuh()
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
        cls._catat_baris(2 + pesan.count("\n"))

    @classmethod
    def gagal(cls, pesan: str) -> None:
        print(f"\n{cls.RED}{cls.BOLD}✘ {pesan}{cls.RESET}")
        cls._catat_baris(2 + pesan.count("\n"))

    @classmethod
    def info(cls, pesan: str) -> None:
        print(f"\n{cls.CYAN}{cls.BOLD}ℹ {pesan}{cls.RESET}")
        cls._catat_baris(2 + pesan.count("\n"))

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

    @staticmethod
    def _rich_status(status: str) -> str:
        upper = status.upper()
        if upper in ("TERBUKA", "DITERIMA", "DISETUJUI", "AKTIF"):
            return f"[bold green]{status}[/]"
        if upper in ("DITOLAK", "DITUTUP", "NONAKTIF"):
            return f"[bold red]{status}[/]"
        return f"[bold yellow]{status}[/]"

    @classmethod
    def tabel_lowongan(
        cls, daftar_lowongan: list[Lowongan], judul: str = "Daftar Lowongan Tersedia"
    ) -> None:
        """Tampilkan daftar lowongan pekerjaan dalam tabel Rich dengan garis animasi #59B5F7 <-> #FF13F0."""
        table = Table(
            title=f"[bold #FF13F0]✦[/] [bold #59B5F7]{judul}[/] [bold #FF13F0]✦[/]",
            box=box.ROUNDED,
            header_style="bold bright_white on #5B21B6",
            show_lines=True,
            expand=False,
        )
        table.add_column("ID", justify="center", style="bold cyan", no_wrap=True)
        table.add_column("POSISI", style="bold white")
        table.add_column("PERUSAHAAN", style="white")
        table.add_column("LOKASI", style="cyan")
        table.add_column("RENTANG GAJI", justify="right", style="bright_green", no_wrap=True)
        table.add_column("STATUS", justify="center", no_wrap=True)

        for l in daftar_lowongan:
            gaji = f"Rp{l.gaji_min:,.0f} - Rp{l.gaji_max:,.0f}"
            table.add_row(
                str(l.id_lowongan),
                l.posisi,
                l.perusahaan.nama,
                l.lokasi,
                gaji,
                cls._rich_status(l.status.value),
            )
        raw_lines = cls._render_rich_lines(table)
        colored_lines = cls._warnai_garis_tabel(raw_lines, cls._rgb_phase)
        print()
        print("\n".join(colored_lines))
        cls._anim_box = {"lines": raw_lines, "lines_below": 0}

    @classmethod
    def tabel_lamaran_user(
        cls, daftar_lamaran: list[Lamaran], judul: str = "Riwayat & Status Lamaran Saya"
    ) -> None:
        """Tampilkan daftar lamaran user dalam tabel Rich dengan garis animasi #59B5F7 <-> #FF13F0."""
        table = Table(
            title=f"[bold #FF13F0]✦[/] [bold #59B5F7]{judul}[/] [bold #FF13F0]✦[/]",
            box=box.ROUNDED,
            header_style="bold bright_white on #5B21B6",
            show_lines=True,
            expand=False,
        )
        table.add_column("ID", justify="center", style="bold cyan", no_wrap=True)
        table.add_column("POSISI", style="bold white")
        table.add_column("PERUSAHAAN", style="white")
        table.add_column("TANGGAL LAMAR", style="dim white", no_wrap=True)
        table.add_column("STATUS", justify="center", no_wrap=True)
        table.add_column("LAPORAN PDF", justify="center", no_wrap=True)

        for lm in daftar_lamaran:
            pdf_badge = (
                "[bold green]✔ Tersedia[/]"
                if lm.report_path
                else "[dim yellow]Menunggu HRD[/]"
            )
            tgl = (
                lm.tanggal_lamaran.strftime("%Y-%m-%d %H:%M")
                if hasattr(lm.tanggal_lamaran, "strftime")
                else str(lm.tanggal_lamaran)[:16]
            )
            table.add_row(
                str(lm.id_lamaran),
                lm.lowongan.posisi,
                lm.lowongan.perusahaan.nama,
                tgl,
                cls._rich_status(lm.status.value),
                pdf_badge,
            )
        raw_lines = cls._render_rich_lines(table)
        colored_lines = cls._warnai_garis_tabel(raw_lines, cls._rgb_phase)
        print()
        print("\n".join(colored_lines))
        cls._anim_box = {"lines": raw_lines, "lines_below": 0}

    @classmethod
    def panel_detail(
        cls,
        judul: str,
        baris: list[tuple[str, str]],
        border_style: str = "green",
    ) -> None:
        """Tampilkan detail data di dalam Rich Panel dengan garis animasi #59B5F7 <-> #FF13F0."""
        grid = Table.grid(padding=(0, 2))
        grid.add_column(style=f"bold {border_style}", no_wrap=True)
        grid.add_column(style="white")
        for k, v in baris:
            grid.add_row(f"{k}:", v)
        panel = Panel(
            grid,
            title=f"[bold #59B5F7]{judul}[/]",
            box=box.ROUNDED,
            expand=False,
            padding=(1, 2),
        )
        raw_lines = cls._render_rich_lines(panel)
        colored_lines = cls._warnai_garis_tabel(raw_lines, cls._rgb_phase)
        print()
        print("\n".join(colored_lines))
        cls._anim_box = {"lines": raw_lines, "lines_below": 0}
