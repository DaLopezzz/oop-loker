from __future__ import annotations

import builtins
import colorsys
from contextlib import contextmanager
import math
import os
import re
import sys
import threading
import time
from io import StringIO
from typing import TYPE_CHECKING

import questionary
from prompt_toolkit.application import Application
from prompt_toolkit.auto_suggest import AutoSuggest, Suggestion
from prompt_toolkit.completion import Completer, Completion
from prompt_toolkit.formatted_text import FormattedText
from prompt_toolkit.key_binding import KeyBindings
from prompt_toolkit.layout import Layout
from prompt_toolkit.layout.containers import Window
from prompt_toolkit.layout.controls import FormattedTextControl
from prompt_toolkit.shortcuts import CompleteStyle, prompt as pt_prompt
from prompt_toolkit.styles import Style as PTStyle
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


class _SaranCompleter(Completer):
    """Completer dengan prioritas awalan, lalu kecocokan tengah & metadata lowongan."""

    def __init__(self, daftar_saran: list[tuple[str, str, str]]) -> None:
        self._daftar_saran = daftar_saran

    def get_completions(self, document, complete_event):
        sebelum_kursor = document.text_before_cursor
        kata = sebelum_kursor.strip().lower()
        start_pos = -len(sebelum_kursor)

        if not kata:
            if not complete_event.completion_requested:
                return
            for nilai, ket, _ in self._daftar_saran[:10]:
                yield Completion(
                    nilai,
                    start_position=start_pos,
                    display=nilai,
                    display_meta=ket,
                )
            return

        awalan: list[tuple[str, str]] = []
        tengah: list[tuple[str, str]] = []
        konteks: list[tuple[str, str]] = []

        for nilai, ket, teks_cari in self._daftar_saran:
            nilai_low = nilai.lower()
            if nilai_low.startswith(kata):
                awalan.append((nilai, ket))
            elif kata in nilai_low:
                tengah.append((nilai, ket))
            elif kata in teks_cari.lower():
                konteks.append((nilai, ket))

        for nilai, ket in awalan + tengah + konteks:
            yield Completion(
                nilai,
                start_position=start_pos,
                display=nilai,
                display_meta=ket,
            )


class _SaranAutoSuggest(AutoSuggest):
    """Menampilkan teks bayangan (ghost text) untuk saran awalan yang cocok."""

    def __init__(self, daftar_saran: list[tuple[str, str, str]]) -> None:
        self._daftar_saran = daftar_saran

    def get_suggestion(self, buffer, document):
        teks = document.text
        if not teks or not document.is_cursor_at_the_end:
            return None
        teks_low = teks.lower()
        for nilai, _, _ in self._daftar_saran:
            if nilai.lower().startswith(teks_low) and len(nilai) > len(teks):
                return Suggestion(nilai[len(teks):])
        return None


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
        "  ████╗ ██████╗████████╗   █████╗      ██╗ █████╗ █████╗ ",
        " ██╔══╝ ██╔═══╝╚══██╔══╝  ██╔══██╗     ██║██╔══██╗██╔═██╗",
        " ██║███╗████╗     ██║     ███████║     ██║██║  ██║█████╔╝",
        " ██║ ██║██╔═╝     ██║     ██╔══██║ ██  ██║██║  ██║██╔═██╗",
        " ╚████╔╝██████╗   ██║     ██║  ██║ ╚████╔╝╚█████╔╝█████╔╝",
        "  ╚═══╝ ╚═════╝   ╚═╝     ╚═╝  ╚═╝  ╚═══╝  ╚════╝ ╚════╝ ",
    )
    BORDER_COLOR_A = (89, 181, 247)   # #59B5F7
    BORDER_COLOR_B = (255, 19, 240)   # #FF13F0
    MENU_POINTER = "⚡"
    ROLE_HEX = {
        "ADMIN_SISTEM": "#EF4444",
        "ADMIN_PERUSAHAAN": "#3B82F6",
        "HRD": "#A855F7",
        "USER": "#22C55E",
        "GUEST": "#59B5F7",
    }
    _BORDER_CHARS = frozenset("─│┌┐└┘├┤┬┴┼╭╮╰╯")
    _ANSI_RE = re.compile(r"\x1b\[[0-9;]*m")
    _rgb_phase = 0.0
    _anim_box: dict | None = None
    _anim_lock = threading.Lock()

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
            chars: list[str] = [cls.BOLD]
            panjang = max(len(baris), 1)
            for x, ch in enumerate(baris):
                if ch == " ":
                    chars.append(ch)
                else:
                    hue = (phase + (x / panjang) * 0.75 + y * 0.06) % 1.0
                    r_f, g_f, b_f = colorsys.hsv_to_rgb(hue, 0.9, 1.0)
                    r, g, b = int(r_f * 255), int(g_f * 255), int(b_f * 255)
                    chars.append(f"\033[38;2;{r};{g};{b}m{ch}")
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

    @staticmethod
    def _pastikan_vt100() -> None:
        """Pastikan output Windows console mengaktifkan Virtual Terminal Sequences."""
        if os.name != "nt":
            return
        try:
            import ctypes
            from ctypes import wintypes

            k32 = ctypes.windll.kernel32
            h = k32.GetStdHandle(-11)
            mode = wintypes.DWORD(0)
            if k32.GetConsoleMode(h, ctypes.byref(mode)):
                k32.SetConsoleMode(h, wintypes.DWORD(mode.value | 0x0004))
        except Exception:
            pass

    @staticmethod
    def _logo_terlihat_di_atas() -> bool:
        """Pastikan baris teratas viewport masih berada di baris awal buffer layar."""
        if os.name != "nt":
            return True
        try:
            import ctypes
            from ctypes import wintypes

            class _CSBI(ctypes.Structure):
                _fields_ = [
                    ("dwSize", wintypes._COORD),
                    ("dwCursorPosition", wintypes._COORD),
                    ("wAttributes", wintypes.WORD),
                    ("srWindow", wintypes.SMALL_RECT),
                    ("dwMaximumWindowSize", wintypes._COORD),
                ]

            h = ctypes.windll.kernel32.GetStdHandle(-11)
            csbi = _CSBI()
            if ctypes.windll.kernel32.GetConsoleScreenBufferInfo(h, ctypes.byref(csbi)):
                return csbi.srWindow.Top == 0
        except Exception:
            pass
        return True

    @classmethod
    def _rainbow_worker(
        cls,
        stop_event: threading.Event,
        interval: float = 0.06,
        animate_box: bool = True,
    ) -> None:
        while not stop_event.wait(interval):
            try:
                cls._rgb_phase = (cls._rgb_phase + 0.03) % 1.0
                buf: list[str] = ["\0337"]
                di_atas = cls._logo_terlihat_di_atas()
                if di_atas:
                    logo_frame = cls._render_rgb_logo(cls._rgb_phase)
                    buf.append(f"\033[1;1H{logo_frame}")
                box_state = cls._anim_box if animate_box else None
                if box_state is not None:
                    raw_lines = box_state["lines"]
                    total_up = len(raw_lines) + box_state["lines_below"]
                    colored_lines = cls._warnai_garis_tabel(raw_lines, cls._rgb_phase)
                    buf.append(f"\0338\033[{total_up}A\r")
                    buf.append("\n".join(colored_lines))
                if not di_atas and box_state is None:
                    continue
                buf.append("\0338")
                payload = "".join(buf)
                with cls._anim_lock:
                    cls._pastikan_vt100()
                    sys.stdout.write(payload)
                    sys.stdout.flush()
            except (OSError, ValueError):
                break

    @classmethod
    @contextmanager
    def _jalankan_animasi(cls, animate_box: bool = True):
        """Menjalankan animasi rainbow header (dan border tabel bila aktif) selama interaksi."""
        if not cls._is_interactive():
            yield
            return
        cls._pastikan_vt100()
        stop_event = threading.Event()
        worker = threading.Thread(
            target=cls._rainbow_worker,
            args=(stop_event, 0.06, animate_box),
            daemon=True,
        )
        worker.start()
        try:
            yield
        finally:
            stop_event.set()
            worker.join(timeout=0.2)

    @classmethod
    def input(cls, prompt: str = "") -> str:
        """Membaca input user sambil menjalankan animasi rainbow & border tabel terus-menerus."""
        if not cls._is_interactive():
            return builtins.input(prompt)

        cls._catat_baris(prompt.count("\n"))
        with cls._jalankan_animasi(animate_box=True):
            hasil = builtins.input(prompt)
        cls._catat_baris(1)
        return hasil

    @classmethod
    def input_dengan_saran(
        cls,
        pesan: str,
        daftar_saran: list[tuple[str, str, str]],
        role: str = "GUEST",
        placeholder: str = "kosongkan = semua",
    ) -> str:
        """Membaca input teks dengan dropdown saran otomatis saat mengetik."""
        if not cls._is_interactive():
            return cls.input(f"{pesan} ({placeholder}): ").strip()

        accent = cls.ROLE_HEX.get(role, "#59B5F7")
        style = PTStyle.from_dict(
            {
                "prompt": f"fg:{accent} bold",
                "placeholder": "fg:#64748B italic",
                "completion-menu": "bg:#1E1B4B fg:#E2E8F0",
                "completion-menu.completion.current": "bg:#5B21B6 fg:#FFFFFF bold",
                "completion-menu.meta.completion": "bg:#1E1B4B fg:#94A3B8",
                "completion-menu.meta.completion.current": "bg:#5B21B6 fg:#FF13F0",
                "scrollbar.background": "bg:#1E1B4B",
                "scrollbar.button": "bg:#59B5F7",
                "bottom-toolbar": "bg:#0F172A fg:#94A3B8",
            }
        )
        with cls._jalankan_animasi(animate_box=False):
            hasil = pt_prompt(
                FormattedText(
                    [("fg:#FF13F0 bold", "◆ "), (f"fg:{accent} bold", f"{pesan}: ")]
                ),
                completer=_SaranCompleter(daftar_saran),
                auto_suggest=_SaranAutoSuggest(daftar_saran),
                complete_while_typing=True,
                complete_style=CompleteStyle.COLUMN,
                reserve_space_for_menu=6 if daftar_saran else 0,
                placeholder=FormattedText([("class:placeholder", f"({placeholder})")]),
                bottom_toolbar=(
                    FormattedText(
                        [
                            (
                                "fg:#94A3B8 italic",
                                " ✦ Ketik untuk saran otomatis • ↓/Tab pilih • → lengkapi • Enter lanjut",
                            )
                        ]
                    )
                    if daftar_saran
                    else None
                ),
                style=style,
            )
        cls._catat_baris(1)
        return hasil.strip()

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
        biru = "\033[38;2;89;181;247m"
        pink = "\033[38;2;255;19;240m"
        judul_styled = f"{pink}{cls.BOLD}✦{cls.RESET} {biru}{cls.BOLD}{judul}{cls.RESET} {pink}{cls.BOLD}✦{cls.RESET}"
        pad_judul = max(0, lebar - 2 - (len(judul) + 4))
        print(f"{warna}{cls.BOLD}║  {judul_styled}{' ' * pad_judul}{warna}{cls.BOLD}║{cls.RESET}")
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
    def pilih_menu(
        cls,
        pesan: str,
        opsi: list[tuple[str, str]],
        role: str = "GUEST",
        pointer: str | None = None,
        tampilkan_opsi_fallback: bool = True,
    ) -> str:
        """Tampilkan menu interaktif berbasis arrow key (Questionary) dengan pointer kustom."""
        if not cls._is_interactive():
            if tampilkan_opsi_fallback:
                for kode, label in opsi:
                    cls.menu_opsi(kode, label, role)
            return cls.input(f"\n{pesan}: ").strip()

        accent = cls.ROLE_HEX.get(role, "#59B5F7")
        style = PTStyle.from_dict(
            {
                "qmark": f"fg:#FF13F0 bold",
                "question": f"fg:{accent} bold",
                "pointer": "fg:#FF13F0 bold",
                "highlighted": f"fg:{accent} bold",
                "selected": "fg:#59B5F7 bold",
                "instruction": "fg:#94A3B8 italic",
                "answer": f"fg:{accent} bold",
            }
        )
        choices = [
            questionary.Choice(title=label, value=kode) for kode, label in opsi
        ]
        with cls._jalankan_animasi(animate_box=False):
            hasil = questionary.select(
                pesan,
                choices=choices,
                pointer=pointer or cls.MENU_POINTER,
                qmark="◆",
                instruction="(Gunakan ↑/↓ lalu Enter)",
                style=style,
            ).ask()
        if hasil is None:
            return "0"
        return str(hasil)

    @classmethod
    def konfirmasi_panah(
        cls,
        pesan: str,
        role: str = "GUEST",
        default: bool = True,
        label_ya: str = "Ya",
        label_tidak: str = "Tidak",
    ) -> bool:
        """Konfirmasi horizontal kiri/kanan (←/→) dengan pointer ⚡."""
        if not cls._is_interactive():
            jawab = cls.input(f"\n{pesan} (y/n): ").strip().lower()
            return jawab == "y"

        accent = cls.ROLE_HEX.get(role, "#59B5F7")
        dipilih = [default]
        kb = KeyBindings()

        @kb.add("left")
        @kb.add("a")
        @kb.add("y")
        def _pilih_ya(event) -> None:
            dipilih[0] = True

        @kb.add("right")
        @kb.add("d")
        @kb.add("n")
        def _pilih_tidak(event) -> None:
            dipilih[0] = False

        @kb.add("tab")
        def _toggle(event) -> None:
            dipilih[0] = not dipilih[0]

        @kb.add("enter")
        def _submit(event) -> None:
            event.app.exit(result=dipilih[0])

        @kb.add("c-c")
        @kb.add("escape")
        def _batal(event) -> None:
            event.app.exit(result=False)

        def _render_teks() -> FormattedText:
            ptr = cls.MENU_POINTER
            ya_part = (
                ("fg:#FF13F0 bold", f" {ptr} [ {label_ya} ] ")
                if dipilih[0]
                else ("fg:#94A3B8", f"   {label_ya}   ")
            )
            tidak_part = (
                ("fg:#FF13F0 bold", f" {ptr} [ {label_tidak} ] ")
                if not dipilih[0]
                else ("fg:#94A3B8", f"   {label_tidak}   ")
            )
            return FormattedText(
                [
                    ("fg:#FF13F0 bold", "◆ "),
                    (f"fg:{accent} bold", f"{pesan}  "),
                    ya_part,
                    ("fg:#475569", " │ "),
                    tidak_part,
                    ("fg:#94A3B8 italic", "  (←/→ lalu Enter)"),
                ]
            )

        app = Application(
            layout=Layout(Window(FormattedTextControl(_render_teks), height=1)),
            key_bindings=kb,
            full_screen=False,
        )
        print()
        with cls._jalankan_animasi(animate_box=False):
            hasil = bool(app.run())
        cls._catat_baris(2)
        return hasil

    @classmethod
    def section(cls, judul: str, role: str = "GUEST", subjudul: str = "") -> None:
        biru = "\033[38;2;89;181;247m"
        pink = "\033[38;2;255;19;240m"
        print(f"\n{pink}{cls.BOLD}✦{cls.RESET} {biru}{cls.BOLD}{judul}{cls.RESET} {pink}{cls.BOLD}✦{cls.RESET}")
        print(f"{biru}{'─' * max(24, len(judul) + 6)}{cls.RESET}")
        if subjudul:
            print(f"{cls.DIM}  {subjudul}{cls.RESET}")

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
    def _tampilkan_tabel(
        cls,
        judul: str,
        kolom: list[dict],
        baris_data: list[tuple[str, ...]],
    ) -> None:
        """Helper bersama untuk merender tabel Rich dengan header bold & border animasi #59B5F7 <-> #FF13F0."""
        table = Table(
            title=f"[bold #FF13F0]✦[/] [bold #59B5F7]{judul}[/] [bold #FF13F0]✦[/]",
            box=box.ROUNDED,
            header_style="bold bright_white on #5B21B6",
            show_lines=True,
            expand=False,
        )
        for col in kolom:
            table.add_column(**col)
        for row in baris_data:
            table.add_row(*row)
        raw_lines = cls._render_rich_lines(table)
        colored_lines = cls._warnai_garis_tabel(raw_lines, cls._rgb_phase)
        print()
        print("\n".join(colored_lines))
        cls._anim_box = {"lines": raw_lines, "lines_below": 0}

    @classmethod
    def tabel_lowongan(
        cls,
        daftar_lowongan: list[Lowongan],
        judul: str = "Daftar Lowongan Tersedia",
        tampilkan_perusahaan: bool = True,
    ) -> None:
        """Tampilkan daftar lowongan pekerjaan dalam tabel Rich dengan garis animasi #59B5F7 <-> #FF13F0."""
        kolom = [
            {"header": "ID", "justify": "center", "style": "bold cyan", "no_wrap": True},
            {"header": "POSISI", "style": "bold white"},
        ]
        if tampilkan_perusahaan:
            kolom.append({"header": "PERUSAHAAN", "style": "white"})
        kolom.extend(
            [
                {"header": "LOKASI", "style": "cyan"},
                {"header": "RENTANG GAJI", "justify": "right", "style": "bright_green", "no_wrap": True},
                {"header": "STATUS", "justify": "center", "no_wrap": True},
            ]
        )
        baris: list[tuple[str, ...]] = []
        for l in daftar_lowongan:
            gaji = f"Rp{l.gaji_min:,.0f} - Rp{l.gaji_max:,.0f}"
            if tampilkan_perusahaan:
                baris.append((str(l.id_lowongan), l.posisi, l.perusahaan.nama, l.lokasi, gaji, cls._rich_status(l.status.value)))
            else:
                baris.append((str(l.id_lowongan), l.posisi, l.lokasi, gaji, cls._rich_status(l.status.value)))
        cls._tampilkan_tabel(judul, kolom, baris)

    @classmethod
    def tabel_lamaran_user(
        cls, daftar_lamaran: list[Lamaran], judul: str = "Riwayat & Status Lamaran Saya"
    ) -> None:
        """Tampilkan daftar lamaran user dalam tabel Rich dengan garis animasi #59B5F7 <-> #FF13F0."""
        kolom = [
            {"header": "ID", "justify": "center", "style": "bold cyan", "no_wrap": True},
            {"header": "POSISI", "style": "bold white"},
            {"header": "PERUSAHAAN", "style": "white"},
            {"header": "TANGGAL LAMAR", "style": "dim white", "no_wrap": True},
            {"header": "STATUS", "justify": "center", "no_wrap": True},
            {"header": "LAPORAN PDF", "justify": "center", "no_wrap": True},
        ]
        baris: list[tuple[str, ...]] = []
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
            baris.append((str(lm.id_lamaran), lm.lowongan.posisi, lm.lowongan.perusahaan.nama, tgl, cls._rich_status(lm.status.value), pdf_badge))
        cls._tampilkan_tabel(judul, kolom, baris)

    @classmethod
    def tabel_lamaran_hrd(
        cls, daftar_lamaran: list[Lamaran], judul: str = "Daftar Lamaran Masuk"
    ) -> None:
        """Tampilkan daftar lamaran masuk untuk HRD dalam tabel Rich."""
        kolom = [
            {"header": "ID", "justify": "center", "style": "bold cyan", "no_wrap": True},
            {"header": "POSISI", "style": "bold white"},
            {"header": "PELAMAR", "style": "white"},
            {"header": "EMAIL PELAMAR", "style": "cyan"},
            {"header": "TANGGAL", "style": "dim white", "no_wrap": True},
            {"header": "STATUS", "justify": "center", "no_wrap": True},
        ]
        baris: list[tuple[str, ...]] = []
        for lm in daftar_lamaran:
            tgl = (
                lm.tanggal_lamaran.strftime("%Y-%m-%d %H:%M")
                if hasattr(lm.tanggal_lamaran, "strftime")
                else str(lm.tanggal_lamaran)[:16]
            )
            baris.append((str(lm.id_lamaran), lm.lowongan.posisi, lm.pelamar.nama, lm.pelamar.email, tgl, cls._rich_status(lm.status.value)))
        cls._tampilkan_tabel(judul, kolom, baris)

    @classmethod
    def tabel_hrd(cls, daftar_hrd: list, judul: str = "Daftar Akun HRD") -> None:
        """Tampilkan daftar akun HRD perusahaan untuk AdminPerusahaan."""
        kolom = [
            {"header": "ID", "justify": "center", "style": "bold cyan", "no_wrap": True},
            {"header": "NAMA HRD", "style": "bold white"},
            {"header": "EMAIL", "style": "cyan"},
            {"header": "JABATAN", "style": "white"},
            {"header": "STATUS", "justify": "center", "no_wrap": True},
        ]
        baris = [
            (str(h.id_pengguna), h.nama, h.email, h.jabatan, cls._rich_status("Aktif" if h.status_aktif else "Nonaktif"))
            for h in daftar_hrd
        ]
        cls._tampilkan_tabel(judul, kolom, baris)

    @classmethod
    def tabel_pengguna(cls, daftar_pengguna: list, judul: str = "Daftar Pengguna Sistem") -> None:
        """Tampilkan daftar pengguna sistem untuk AdminSistem."""
        kolom = [
            {"header": "ID", "justify": "center", "style": "bold cyan", "no_wrap": True},
            {"header": "NAMA", "style": "bold white"},
            {"header": "EMAIL", "style": "cyan"},
            {"header": "ROLE", "justify": "center", "style": "bold magenta", "no_wrap": True},
            {"header": "STATUS", "justify": "center", "no_wrap": True},
        ]
        baris = [
            (str(u.id_pengguna), u.nama, u.email, u.get_role(), cls._rich_status("Aktif" if u.status_aktif else "Nonaktif"))
            for u in daftar_pengguna
        ]
        cls._tampilkan_tabel(judul, kolom, baris)

    @classmethod
    def tabel_perusahaan(cls, daftar_pt: list, judul: str = "Daftar Perusahaan") -> None:
        """Tampilkan daftar perusahaan untuk AdminSistem."""
        kolom = [
            {"header": "ID", "justify": "center", "style": "bold cyan", "no_wrap": True},
            {"header": "NAMA PERUSAHAAN", "style": "bold white"},
            {"header": "EMAIL", "style": "cyan"},
            {"header": "ALAMAT", "style": "white"},
            {"header": "STATUS", "justify": "center", "no_wrap": True},
        ]
        baris = [
            (str(pt.id_perusahaan), pt.nama, pt.email, pt.alamat, cls._rich_status(pt.status_verifikasi.value))
            for pt in daftar_pt
        ]
        cls._tampilkan_tabel(judul, kolom, baris)

    @classmethod
    def tabel_pengajuan(cls, daftar_pengajuan: list, judul: str = "Daftar Pengajuan Perusahaan") -> None:
        """Tampilkan daftar pengajuan perusahaan untuk AdminSistem."""
        kolom = [
            {"header": "ID", "justify": "center", "style": "bold cyan", "no_wrap": True},
            {"header": "PERUSAHAAN DIAJUKAN", "style": "bold white"},
            {"header": "PEMOHON", "style": "white"},
            {"header": "EMAIL PEMOHON", "style": "cyan"},
            {"header": "STATUS", "justify": "center", "no_wrap": True},
        ]
        baris = [
            (str(p.id_pengajuan), p.nama_perusahaan, p.pemohon.nama, p.pemohon.email, cls._rich_status(p.status.value))
            for p in daftar_pengajuan
        ]
        cls._tampilkan_tabel(judul, kolom, baris)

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
            title=f"[bold #FF13F0]✦[/] [bold #59B5F7]{judul}[/] [bold #FF13F0]✦[/]",
            box=box.ROUNDED,
            expand=False,
            padding=(1, 2),
        )
        raw_lines = cls._render_rich_lines(panel)
        colored_lines = cls._warnai_garis_tabel(raw_lines, cls._rgb_phase)
        print()
        print("\n".join(colored_lines))
        cls._anim_box = {"lines": raw_lines, "lines_below": 0}
