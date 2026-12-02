# 💼 GET A JOB — Sistem Mencari Lowongan Kerja

[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![MySQL](https://img.shields.io/badge/Database-MySQL-4479A1?logo=mysql&logoColor=white)](https://www.mysql.com/)
[![Architecture](https://img.shields.io/badge/Architecture-Layered%20%2B%20DAO-0F766E)](#arsitektur-program)

**GET A JOB** adalah aplikasi portal pencarian lowongan kerja dan rekrutmen berbasis **Object-Oriented Programming (OOP)** untuk Tugas Akhir mata kuliah **Pemrograman Berbasis Objek (PBO)** oleh **Kelompok 5**. Sistem ini menghubungkan pencari kerja (*User*), admin perusahaan (`AdminPerusahaan`), HRD (`HRD`), dan admin sistem (`AdminSistem`) dalam satu alur kerja CLI yang terstruktur, tervalidasi, dan menghasilkan laporan keputusan resmi berformat PDF.

### 👥 Anggota Kelompok 5

| NPM | Nama |
| :--- | :--- |
| `2513030126` | Ilham Wahyu Utama |
| `2513030127` | Aqliza Junior Hikam Ramadhan |

---

## 🚀 Cara Menjalankan Project

### 1. Prasyarat & Library yang Perlu Diinstal
- **Python 3.10** atau lebih baru
- **MySQL Server** (sudah aktif berjalan di lokal)
- **Library Eksternal** (wajib diinstal via `pip`):
  - `mysql-connector-python` — driver koneksi Python ke database MySQL
  - `reportlab` — generator dokumen PDF Surat Keputusan Hasil Seleksi Lamaran Kerja beserta QR Code pada [`util/report_generator.py`](util/report_generator.py)
- **Library Bawaan Python (*Standard Library*)** (sudah tersedia otomatis, tidak perlu instalasi):
  - `abc`, `builtins`, `colorsys`, `datetime`, `enum`, `hashlib`, `os`, `re`, `shutil`, `subprocess`, `sys`, `threading`, `time`, `typing`, `xml.sax.saxutils`, serta `tkinter` *(opsional untuk file dialog unggah CV, dengan fallback input path manual di terminal)*

Instalasi library eksternal:
```bash
pip install mysql-connector-python reportlab
```

### 2. Konfigurasi Database
1. Buat database `get_a_job_db` di MySQL, lalu impor skema tabel dari [`assets/Query.sql`](assets/Query.sql) (mencakup tabel `perusahaan`, `pengguna`, `pengajuan_perusahaan`, `lowongan`, dan `lamaran`):

```bash
mysql -u root -p -e "CREATE DATABASE IF NOT EXISTS get_a_job_db;"
mysql -u root -p get_a_job_db < assets/Query.sql
```

2. Sesuaikan konfigurasi koneksi pada [`util/database_connection.py`](util/database_connection.py) jika berbeda dengan pengaturan MySQL lokal Anda:

```python
HOST = "localhost"
PORT = 3306
USER = "root"
PASSWORD = ""
DATABASE = "get_a_job_db"
```

### 3. Jalankan Program
Masuk ke direktori root proyek lalu jalankan [`main.py`](main.py):

```bash
python3 main.py
```
*(Pada Windows, Anda dapat menggunakan `python main.py`.)*

---

## 📑 Table of Contents

1. [Cara Menjalankan Project](#-cara-menjalankan-project)
2. [Arsitektur Program](#-arsitektur-program)
3. [Use Case Diagram](#-use-case-diagram)
4. [Class Diagram](#-class-diagram)
5. [Sequence Diagram](#-sequence-diagram)
6. [Activity Diagram](#-activity-diagram)
7. [Implementasi 4 Pilar OOP](#-implementasi-4-pilar-oop)

---

## 🏗️ Arsitektur Program

Proyek ini menerapkan pola arsitektur berlapis (*Layered Architecture*) dan pola *Data Access Object* (DAO) untuk memisahkan antarmuka CLI, entitas domain OOP, orkestrasi logika bisnis, akses database MySQL, serta modul utilitas:

```tree
oop-loker/
│
├── assets/                          # Dokumentasi diagram UML, sumber PlantUML, & skema SQL
│   ├── Query.sql                    # Skema DDL MySQL (5 tabel: perusahaan, pengguna, pengajuan_perusahaan, lowongan, lamaran)
│   ├── useCase.webp
│   ├── useCase.md
│   ├── classDiagram.webp
│   ├── classDiagram.md
│   ├── SequenceDiagram.md
│   ├── SequenceDiagramScenario1.webp
│   ├── SequenceDiagramScenario2.webp
│   ├── SequenceDiagramScenario3.webp
│   ├── ActivityDiagram.md
│   ├── ActivityDiagram1.webp
│   ├── ActivityDiagram2.webp
│   └── ActivityDiagram3.webp
│
├── models/                          # Representasi data / entity class (OOP Domain)
│   ├── __init__.py
│   ├── enums.py                     # Enum status sistem (StatusVerifikasi, StatusLowongan, StatusLamaran, StatusPengajuan)
│   ├── pengguna.py                  # Abstract Base Class Pengguna (Abstraksi & Enkapsulasi dasar)
│   ├── user.py                      # Subclass Pencari Kerja (CV, lamaran, pengajuan perusahaan)
│   ├── admin_perusahaan.py          # Subclass Admin Perusahaan (kelola profil PT & akun HRD)
│   ├── hrd.py                       # Subclass HRD (kelola lowongan & seleksi lamaran)
│   ├── admin_sistem.py              # Subclass Admin Sistem (verifikasi PT, kelola akun, pantau global)
│   ├── perusahaan.py                # Class Perusahaan
│   ├── lowongan.py                  # Class Lowongan Pekerjaan
│   ├── lamaran.py                   # Class Lamaran (menyimpan status, catatan in-memory, & report_path)
│   └── pengajuan_perusahaan.py      # Class Pengajuan Pendaftaran Perusahaan
│
├── services/                        # Lapisan logika bisnis & orkestrasi aturan sistem
│   ├── __init__.py
│   ├── auth_service.py              # Sign Up, Login/Logout, ubah profil/CV, & manajemen sesi
│   ├── lowongan_service.py          # CRUD lowongan, filter (keyword, lokasi, gaji minimal), & pantau global
│   ├── lamaran_service.py           # Pengajuan lamaran, review HRD, keputusan akhir, & trigger PDF
│   └── verifikasi_service.py        # Pengajuan/verifikasi PT (promosi User -> AdminPerusahaan) & manajemen akun
│
├── dao/                             # Lapisan akses data MySQL (Interface & Implementasi)
│   ├── __init__.py
│   ├── pengguna_dao.py              # Abstract class (kontrak CRUD Pengguna)
│   ├── pengguna_dao_impl.py         # Implementasi query MySQL STI untuk Pengguna
│   ├── perusahaan_dao.py            # Abstract class (kontrak CRUD Perusahaan & Pengajuan)
│   ├── perusahaan_dao_impl.py       # Implementasi DAO untuk Perusahaan & PengajuanPerusahaan
│   ├── lowongan_dao.py              # Abstract class (kontrak CRUD Lowongan)
│   ├── lowongan_dao_impl.py         # Implementasi DAO untuk Lowongan
│   ├── lamaran_dao.py               # Abstract class (kontrak CRUD Lamaran)
│   └── lamaran_dao_impl.py          # Implementasi DAO untuk Lamaran (STATUS & report_path)
│
├── util/                            # Modul pendukung teknis
│   ├── __init__.py
│   ├── cli_theme.py                 # Helper tema CLI (ANSI color, ASCII logo RGB, banner, kartu, & input)
│   ├── database_connection.py       # Helper koneksi database MySQL (`get_a_job_db`)
│   ├── report_generator.py          # Generator PDF Surat Keputusan Hasil Seleksi & QR Code (ReportLab)
│   ├── session.py                   # Menyimpan state sesi pengguna yang sedang aktif
│   └── validator.py                 # Validasi input teks, format email, & rentang gaji
│
├── dokumen/                         # Direktori penyimpanan berkas CV terunggah (otomatis dibuat saat unggah CV)
│   └── <user.email>/
│       └── <nama>.<pdf|doc|docx>    # Berkas CV user hasil salin dari storage lokal
│
├── report/                          # Direktori output Surat Keputusan PDF dari ReportGenerator
│   ├── .gitkeep                     # Penjaga struktur folder report/ pada repositori Git
│   └── <user.email>/
│       └── laporan_lamaran_<id>_<nama>_<status>.pdf
│
└── main.py                          # Entry point program: navigasi menu CLI dinamis per role
```

---

## 🧩 Use Case Diagram

**Use Case Diagram** memodelkan interaksi antara **4 Aktor** (`User`, `AdminPerusahaan`, `HRD`, dan `AdminSistem`) dengan batas sistem **GET A JOB**, termasuk pencarian lowongan (`keyword`, `lokasi`, `gaji_min`), pengajuan lamaran, pembuatan laporan PDF otomatis oleh `ReportGenerator`, serta verifikasi pengajuan perusahaan.

![USE CASE DIAGRAM](https://raw.githubusercontent.com/DaLopezzz/oop-loker/refs/heads/main/assets/useCase.webp)

> 📄 Untuk melihat detail spesifikasi aktor, relasi `<<include>>`/`<<extend>>`, dan kode sumber PlantUML, silakan buka [Dokumentasi Use Case Diagram](assets/useCase.md).

---

## 🏛️ Class Diagram

**Class Diagram** memodelkan struktur kelas domain (`models/`), enkapsulasi atribut (`report_path`, `cv_path`, rentang gaji, status terkunci), *enum* status sistem, relasi serta *multiplicity* antar-entitas (termasuk relasi `Perusahaan "1" o-- "0..*" HRD`), dan struktur lapisan `services/`, `dao/`, serta `util/`.

![CLASS DIAGRAM](https://raw.githubusercontent.com/DaLopezzz/oop-loker/refs/heads/main/assets/classDiagram.webp)

> 📄 Untuk melihat rincian atribut, visibilitas, method, aturan validasi enkapsulasi, serta kode sumber PlantUML, silakan buka [Dokumentasi Class Diagram](assets/classDiagram.md).

---

## 🔄 Sequence Diagram

**Sequence Diagram** menggambarkan urutan interaksi dinamis antar-objek pada **3 skenario utama**:
1. Pengajuan Lamaran Pekerjaan oleh `User` (`LamaranService.ajukan_lamaran`).
2. Seleksi, Keputusan Status Lamaran, dan Pembuatan PDF oleh `HRD` (`LamaranService.proses_keputusan` + `ReportGenerator.buat_laporan_keputusan` + `LamaranDAOImpl.update_status`).
3. Verifikasi Pengajuan Perusahaan oleh `AdminSistem` (`VerifikasiService.proses_verifikasi` + promosi `User` $\rightarrow$ `AdminPerusahaan` melalui `PenggunaDAOImpl.update(admin_pt)`).

![Sequence Diagram Scenario 1](https://raw.githubusercontent.com/DaLopezzz/oop-loker/refs/heads/main/assets/SequenceDiagramScenario1.webp)

![Sequence Diagram Scenario 2](https://raw.githubusercontent.com/DaLopezzz/oop-loker/refs/heads/main/assets/SequenceDiagramScenario2.webp)

![Sequence Diagram Scenario 3](https://raw.githubusercontent.com/DaLopezzz/oop-loker/refs/heads/main/assets/SequenceDiagramScenario3.webp)

> 📄 Dokumentasi lengkap dan kode sumber PlantUML silakan buka [Dokumentasi Sequence Diagram](assets/SequenceDiagram.md).

---

## ⚡ Activity Diagram

**Activity Diagram** memodelkan alur kerja (*workflow*) proses bisnis sistem lengkap dengan *swimlane* antar aktor, *decision node*, pembuatan laporan PDF, promosi role `User` $\rightarrow$ `AdminPerusahaan`, serta validasi data aktual.

![ActivityDiagram1](https://raw.githubusercontent.com/DaLopezzz/oop-loker/refs/heads/main/assets/ActivityDiagram1.webp)

![ActivityDiagram2](https://raw.githubusercontent.com/DaLopezzz/oop-loker/refs/heads/main/assets/ActivityDiagram2.webp)

![ActivityDiagram3](https://raw.githubusercontent.com/DaLopezzz/oop-loker/refs/heads/main/assets/ActivityDiagram3.webp)

> 📄 Dokumentasi lengkap dan kode sumber PlantUML silakan buka [Dokumentasi Activity Diagram](assets/ActivityDiagram.md).

---

## 🧠 Implementasi 4 Pilar OOP

| Pilar OOP | Penjelasan Singkat | Implementasi pada Project |
| :--- | :--- | :--- |
| **1. Abstraction** | Menyembunyikan detail teknis melalui kontrak kelas abstrak (`ABC` & `@abstractmethod`) agar kelas turunan wajib mengimplementasikan perilaku intinya. | • `Pengguna(ABC)` pada [`models/pengguna.py`](models/pengguna.py) dengan `@abstractmethod` `get_role()` dan `tampilkan_dashboard()`.<br>• Kontrak DAO abstrak (`PenggunaDAO`, `PerusahaanDAO`, `LowonganDAO`, `LamaranDAO`) pada [`dao/`](dao/). |
| **2. Inheritance** | Kelas anak mewarisi atribut dan method umum dari kelas induk untuk menghindari duplikasi kode. | • `User`, `AdminPerusahaan`, `HRD`, dan `AdminSistem` mewarisi `Pengguna` menggunakan `super().__init__(...)`.<br>• Seluruh kelas `*_dao_impl.py` mewarisi kontrak `*_dao.py`. |
| **3. Polymorphism** | Method dengan *signature* yang sama menghasilkan perilaku berbeda sesuai objek aktor yang menjalankannya. | • *Method overriding* `get_role()` dan `tampilkan_dashboard()` pada [`User`](models/user.py), [`AdminPerusahaan`](models/admin_perusahaan.py), [`HRD`](models/hrd.py), dan [`AdminSistem`](models/admin_sistem.py) saat dipanggil dari [`main.py`](main.py). |
| **4. Encapsulation** | Melindungi data internal objek dari akses langsung agar integritas dan aturan validasi bisnis tetap terjaga. | • Atribut *protected* (`_id_pengguna`, `_nama`, `_email`, `_status_aktif`) pada `Pengguna` dan atribut *private* (`__password_hash`, `__gaji_min`, `__gaji_max`, `__status`, `__cv_path`, `__report_path`).<br>• Validasi `@property`/`@setter`: format email di `Pengguna`, ekstensi CV (`.pdf`/`.doc`/`.docx`) di `User`, rentang gaji (`gaji_max >= gaji_min` dan `>= 0`) di `Lowongan`, validasi ekstensi `.pdf` untuk `report_path`, serta penguncian status akhir `Lamaran` melalui `ubah_status()`. |

---
