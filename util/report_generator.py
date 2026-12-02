from __future__ import annotations

import os
import re
from datetime import datetime
from typing import TYPE_CHECKING
from xml.sax.saxutils import escape

from reportlab.graphics.barcode import qr
from reportlab.graphics.shapes import Drawing
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import (
    HRFlowable,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

from models.enums import StatusLamaran

if TYPE_CHECKING:
    from models.hrd import HRD
    from models.lamaran import Lamaran


class ReportGenerator:
    """Generator otomatis Surat Keputusan Hasil Seleksi Lamaran Kerja (PDF)."""

    QR_TARGET_URL = (
        "https://upload.wikimedia.org/wikipedia/commons/4/4e/"
        "Macaca_nigra_self-portrait_large.jpg"
        "?utm_source=id.wikipedia.org&utm_campaign=index&utm_content=original"
    )

    _BULAN_ID = (
        "",
        "Januari",
        "Februari",
        "Maret",
        "April",
        "Mei",
        "Juni",
        "Juli",
        "Agustus",
        "September",
        "Oktober",
        "November",
        "Desember",
    )
    _BULAN_ROMAWI = (
        "",
        "I",
        "II",
        "III",
        "IV",
        "V",
        "VI",
        "VII",
        "VIII",
        "IX",
        "X",
        "XI",
        "XII",
    )

    @classmethod
    def _format_tanggal_id(cls, dt: datetime) -> str:
        return f"{dt.day} {cls._BULAN_ID[dt.month]} {dt.year}"

    @classmethod
    def _format_tanggal_lamaran(cls, nilai: datetime | str) -> str:
        if isinstance(nilai, datetime):
            return cls._format_tanggal_id(nilai)
        return str(nilai)

    @classmethod
    def _buat_nomor_surat(cls, id_lamaran: int, dt: datetime) -> str:
        romawi = cls._BULAN_ROMAWI[dt.month]
        return f"{id_lamaran:03d}/HRD-REC/{romawi}/{dt.year}"

    @staticmethod
    def _escape_html(teks: str) -> str:
        return escape(teks).replace("\n", "<br/>")

    @staticmethod
    def _draw_footer(canvas, doc) -> None:
        canvas.saveState()
        canvas.setFont("Helvetica", 8.5)
        canvas.setFillColor(colors.HexColor("#64748b"))
        canvas.drawString(20 * mm, 10 * mm, "Laporan Otomatis Rekrutmen HRD • GET A JOB")
        canvas.drawRightString(A4[0] - 20 * mm, 10 * mm, f"Page {doc.page}")
        canvas.restoreState()

    @classmethod
    def buat_laporan_keputusan(
        cls,
        lamaran: Lamaran,
        hrd: HRD,
        base_dir: str = "report",
    ) -> str:
        """Membuat PDF keputusan lamaran di folder `report/{user.email}/` dan mengembalikan path relatifnya."""
        safe_email = re.sub(r'[\\/:*?"<>|]+', "_", lamaran.pelamar.email.strip())
        target_dir = os.path.join(base_dir, safe_email)
        os.makedirs(target_dir, exist_ok=True)

        sekarang = datetime.now()
        safe_nama = (
            re.sub(r'[\\/:*?"<>|\s]+', "_", lamaran.pelamar.nama.strip()).strip("_")
            or "pelamar"
        )
        status_slug = lamaran.status.value.lower()
        nama_file = f"laporan_lamaran_{lamaran.id_lamaran}_{safe_nama}_{status_slug}.pdf"
        target_path = f"{base_dir}/{safe_email}/{nama_file}"

        perusahaan = lamaran.lowongan.perusahaan
        is_approved = lamaran.status == StatusLamaran.DITERIMA
        nomor_surat = cls._buat_nomor_surat(lamaran.id_lamaran, sekarang)
        tanggal_terbit = cls._format_tanggal_id(sekarang)
        tanggal_lamar = cls._format_tanggal_lamaran(lamaran.tanggal_lamaran)

        alasan_teks = lamaran.catatan_hrd.strip()
        if not alasan_teks:
            if is_approved:
                alasan_teks = (
                    "Kandidat dinilai memenuhi kualifikasi dan persyaratan yang dibutuhkan "
                    "untuk posisi yang dilamar."
                )
            else:
                alasan_teks = (
                    "Berdasarkan hasil evaluasi administrasi dan seleksi, kandidat belum "
                    "memenuhi kriteria yang dibutuhkan untuk posisi saat ini."
                )

        cls.render_pdf(
            nama_file=target_path,
            nomor_surat=nomor_surat,
            tanggal=tanggal_terbit,
            nama_perusahaan=perusahaan.nama,
            alamat_perusahaan=perusahaan.alamat,
            email_hrd=hrd.email,
            nama_pelamar=lamaran.pelamar.nama,
            email_pelamar=lamaran.pelamar.email,
            posisi=lamaran.lowongan.posisi,
            lokasi=lamaran.lowongan.lokasi,
            tanggal_lamaran=tanggal_lamar,
            nama_hrd=hrd.nama,
            jabatan_hrd=hrd.jabatan,
            is_approved=is_approved,
            alasan=alasan_teks,
        )
        return target_path

    @classmethod
    def render_pdf(
        cls,
        nama_file: str,
        nomor_surat: str,
        tanggal: str,
        nama_perusahaan: str,
        alamat_perusahaan: str,
        email_hrd: str,
        nama_pelamar: str,
        email_pelamar: str,
        posisi: str,
        lokasi: str,
        tanggal_lamaran: str,
        nama_hrd: str,
        jabatan_hrd: str,
        is_approved: bool,
        alasan: str,
    ) -> None:
        doc = SimpleDocTemplate(
            nama_file,
            pagesize=A4,
            leftMargin=20 * mm,
            rightMargin=20 * mm,
            topMargin=18 * mm,
            bottomMargin=18 * mm,
            title="Surat Keputusan Hasil Seleksi Lamaran Kerja",
            author=nama_hrd,
        )

        styles = getSampleStyleSheet()

        style_company = ParagraphStyle(
            "Company",
            parent=styles["Normal"],
            fontName="Helvetica-Bold",
            fontSize=16,
            leading=20,
            textColor=colors.HexColor("#0f172a"),
        )
        style_sub = ParagraphStyle(
            "Sub",
            parent=styles["Normal"],
            fontName="Helvetica",
            fontSize=9,
            leading=13,
            textColor=colors.HexColor("#475569"),
        )
        style_title = ParagraphStyle(
            "TitleDoc",
            parent=styles["Normal"],
            fontName="Helvetica-Bold",
            fontSize=13,
            leading=18,
            alignment=TA_CENTER,
            textColor=colors.HexColor("#0f172a"),
        )
        style_ref = ParagraphStyle(
            "RefDoc",
            parent=styles["Normal"],
            fontName="Helvetica",
            fontSize=9.5,
            leading=13,
            alignment=TA_CENTER,
            textColor=colors.HexColor("#475569"),
        )
        style_body = ParagraphStyle(
            "BodyDoc",
            parent=styles["Normal"],
            fontName="Times-Roman",
            fontSize=11,
            leading=16,
            textColor=colors.HexColor("#1e293b"),
        )
        style_tbl_header = ParagraphStyle(
            "TblHeader",
            parent=styles["Normal"],
            fontName="Helvetica-Bold",
            fontSize=9.5,
            leading=13,
            textColor=colors.white,
        )
        style_tbl_label = ParagraphStyle(
            "TblLabel",
            parent=styles["Normal"],
            fontName="Helvetica-Bold",
            fontSize=9.5,
            leading=14,
            textColor=colors.HexColor("#334155"),
        )
        style_tbl_val = ParagraphStyle(
            "TblVal",
            parent=styles["Normal"],
            fontName="Times-Roman",
            fontSize=10.5,
            leading=14,
            textColor=colors.HexColor("#0f172a"),
        )

        if is_approved:
            status_text = "DITERIMA (APPROVED)"
            border_col = colors.HexColor("#166534")
            bg_col = colors.HexColor("#f0fdf4")
            text_col = colors.HexColor("#166534")
        else:
            status_text = "TIDAK DITERIMA (NOT APPROVED)"
            border_col = colors.HexColor("#991b1b")
            bg_col = colors.HexColor("#fef2f2")
            text_col = colors.HexColor("#991b1b")

        style_status_lbl = ParagraphStyle(
            "StatusLbl",
            parent=styles["Normal"],
            fontName="Helvetica-Bold",
            fontSize=9,
            leading=12,
            alignment=TA_CENTER,
            textColor=text_col,
        )
        style_status_val = ParagraphStyle(
            "StatusVal",
            parent=styles["Normal"],
            fontName="Helvetica-Bold",
            fontSize=15,
            leading=20,
            alignment=TA_CENTER,
            textColor=text_col,
        )
        style_reason_title = ParagraphStyle(
            "ReasonTitle",
            parent=styles["Normal"],
            fontName="Helvetica-Bold",
            fontSize=9.5,
            leading=13,
            textColor=colors.HexColor("#0f172a"),
        )

        e_perusahaan = cls._escape_html(nama_perusahaan)
        e_alamat = cls._escape_html(alamat_perusahaan)
        e_email_hrd = cls._escape_html(email_hrd)
        e_pelamar = cls._escape_html(nama_pelamar)
        e_email_pelamar = cls._escape_html(email_pelamar)
        e_posisi = cls._escape_html(posisi)
        e_lokasi = cls._escape_html(lokasi)
        e_tgl_lamar = cls._escape_html(tanggal_lamaran)
        e_hrd = cls._escape_html(nama_hrd)
        e_jabatan = cls._escape_html(jabatan_hrd)
        e_nomor = cls._escape_html(nomor_surat)
        e_tanggal = cls._escape_html(tanggal)
        e_alasan = cls._escape_html(alasan)

        story = []

        # 1. Kop Surat Perusahaan
        story.append(Paragraph(e_perusahaan.upper(), style_company))
        story.append(
            Paragraph(
                f"Divisi Sumber Daya Manusia (Human Resources Department) "
                f"&bull; {e_alamat} &bull; {e_email_hrd}",
                style_sub,
            )
        )
        story.append(Spacer(1, 6))
        story.append(
            HRFlowable(width="100%", thickness=2, color=colors.HexColor("#0f172a"))
        )
        story.append(Spacer(1, 14))

        # 2. Judul & Nomor Surat
        story.append(
            Paragraph(
                "<u>SURAT KEPUTUSAN HASIL SELEKSI LAMARAN KERJA</u>", style_title
            )
        )
        story.append(
            Paragraph(
                f"Nomor: {e_nomor} &bull; Tanggal: {e_tanggal}", style_ref
            )
        )
        story.append(Spacer(1, 14))

        # 3. Tujuan & Pembuka
        story.append(
            Paragraph(
                f"Kepada Yth.<br/><b>{e_pelamar}</b><br/>Di Tempat", style_body
            )
        )
        story.append(Spacer(1, 8))
        story.append(
            Paragraph(
                f"Dengan hormat,<br/>Berdasarkan hasil evaluasi administrasi, penilaian kompetensi "
                f"teknis, serta tahapan seleksi yang telah dilaksanakan oleh tim rekrutmen "
                f"<b>{e_perusahaan}</b>, bersama surat ini kami sampaikan rincian keputusan resmi "
                f"atas lamaran pekerjaan Anda:",
                style_body,
            )
        )
        story.append(Spacer(1, 12))

        # 4. Tabel Ringkasan Data Pelamar & Rekrutmen
        data_tabel = [
            [
                Paragraph("RINGKASAN DATA PELAMAR &amp; REKRUTMEN", style_tbl_header),
                "",
                "",
            ],
            [
                Paragraph("Nama Perusahaan Asal", style_tbl_label),
                ":",
                Paragraph(e_perusahaan, style_tbl_val),
            ],
            [
                Paragraph("Nama Pengirim Lamaran", style_tbl_label),
                ":",
                Paragraph(f"{e_pelamar} ({e_email_pelamar})", style_tbl_val),
            ],
            [
                Paragraph("Posisi yang Dilamar", style_tbl_label),
                ":",
                Paragraph(f"{e_posisi} ({e_lokasi})", style_tbl_val),
            ],
            [
                Paragraph("Tanggal Lamaran", style_tbl_label),
                ":",
                Paragraph(e_tgl_lamar, style_tbl_val),
            ],
            [
                Paragraph("HRD Penanggung Jawab", style_tbl_label),
                ":",
                Paragraph(f"{e_hrd} — {e_jabatan}", style_tbl_val),
            ],
        ]
        tbl = Table(data_tabel, colWidths=[58 * mm, 6 * mm, 106 * mm])
        tbl.setStyle(
            TableStyle(
                [
                    ("SPAN", (0, 0), (-1, 0)),
                    ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#0f172a")),
                    ("TOPPADDING", (0, 0), (-1, -1), 6),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
                    ("LEFTPADDING", (0, 0), (-1, -1), 8),
                    ("LINEBELOW", (0, 1), (-1, -1), 0.5, colors.HexColor("#cbd5e1")),
                    ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ]
            )
        )
        story.append(tbl)
        story.append(Spacer(1, 14))

        # 5. Kotak Status Keputusan (Approved / Not Approved)
        status_box = Table(
            [
                [Paragraph("STATUS KEPUTUSAN LAMARAN", style_status_lbl)],
                [Paragraph(status_text, style_status_val)],
            ],
            colWidths=[170 * mm],
        )
        status_box.setStyle(
            TableStyle(
                [
                    ("BOX", (0, 0), (-1, -1), 1.5, border_col),
                    ("BACKGROUND", (0, 0), (-1, -1), bg_col),
                    ("TOPPADDING", (0, 0), (-1, 0), 8),
                    ("BOTTOMPADDING", (0, 0), (-1, 0), 2),
                    ("TOPPADDING", (0, 1), (-1, 1), 2),
                    ("BOTTOMPADDING", (0, 1), (-1, 1), 10),
                ]
            )
        )
        story.append(status_box)
        story.append(Spacer(1, 12))

        # 6. Kotak Alasan / Catatan Evaluasi HRD
        reason_box = Table(
            [
                [
                    Paragraph(
                        "ALASAN / CATATAN EVALUASI KEPUTUSAN:", style_reason_title
                    )
                ],
                [Paragraph(e_alasan, style_body)],
            ],
            colWidths=[170 * mm],
        )
        reason_box.setStyle(
            TableStyle(
                [
                    ("LINEBEFORE", (0, 0), (0, -1), 3.5, colors.HexColor("#0f172a")),
                    ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#f8fafc")),
                    ("LEFTPADDING", (0, 0), (-1, -1), 12),
                    ("RIGHTPADDING", (0, 0), (-1, -1), 10),
                    ("TOPPADDING", (0, 0), (-1, 0), 8),
                    ("BOTTOMPADDING", (0, 1), (-1, 1), 8),
                ]
            )
        )
        story.append(reason_box)
        story.append(Spacer(1, 14))

        # 7. Penutup & Tanda Tangan HRD
        story.append(
            Paragraph(
                "Demikian surat keputusan ini disampaikan secara resmi sebagai laporan hasil "
                "seleksi rekrutmen. Atas perhatian dan partisipasi Anda dalam proses seleksi di "
                "perusahaan kami, kami ucapkan terima kasih.",
                style_body,
            )
        )
        story.append(Spacer(1, 16))

        qr_size = 26 * mm
        qr_widget = qr.QrCodeWidget(cls.QR_TARGET_URL)
        bounds = qr_widget.getBounds()
        qr_w = bounds[2] - bounds[0]
        qr_h = bounds[3] - bounds[1]
        qr_drawing = Drawing(
            qr_size,
            qr_size,
            transform=[qr_size / qr_w, 0, 0, qr_size / qr_h, 0, 0],
        )
        qr_drawing.add(qr_widget)

        qr_block = Table(
            [
                [qr_drawing],
                [
                    Paragraph(
                        "<font size='8' color='#475569'>Pindai QR untuk verifikasi</font>",
                        style_sub,
                    )
                ],
            ],
            colWidths=[42 * mm],
        )
        qr_block.setStyle(
            TableStyle(
                [
                    ("LEFTPADDING", (0, 0), (-1, -1), 0),
                    ("RIGHTPADDING", (0, 0), (-1, -1), 0),
                    ("TOPPADDING", (0, 0), (-1, -1), 0),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 2),
                ]
            )
        )

        sig_table = Table(
            [
                [
                    qr_block,
                    Paragraph(
                        f"Hormat kami,<br/><b>{e_perusahaan}</b><br/><br/><br/><br/>"
                        f"<u><b>{e_hrd}</b></u><br/>"
                        f"<font size='9' color='#475569'>{e_jabatan} — HRD Penanggung Jawab Rekrutmen</font>",
                        style_body,
                    ),
                ]
            ],
            colWidths=[92 * mm, 78 * mm],
        )
        sig_table.setStyle(
            TableStyle(
                [
                    ("VALIGN", (0, 0), (-1, -1), "BOTTOM"),
                    ("LEFTPADDING", (0, 0), (-1, -1), 0),
                    ("RIGHTPADDING", (0, 0), (-1, -1), 0),
                ]
            )
        )
        story.append(sig_table)

        doc.build(
            story,
            onFirstPage=cls._draw_footer,
            onLaterPages=cls._draw_footer,
        )
