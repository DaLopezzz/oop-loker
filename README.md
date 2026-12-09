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
  - `rich` — rendering tabel & panel CLI interaktif untuk daftar lowongan dan pantau status lamaran pada [`util/cli_theme.py`](util/cli_theme.py)
  - `questionary` — navigasi menu interaktif berbasis arrow key (`↑`/`↓`) dengan pointer kustom pada [`util/cli_theme.py`](util/cli_theme.py)
- **Library Bawaan Python (*Standard Library*)** (sudah tersedia otomatis, tidak perlu instalasi):
  - `abc`, `builtins`, `colorsys`, `datetime`, `enum`, `hashlib`, `os`, `re`, `shutil`, `subprocess`, `sys`, `threading`, `time`, `typing`, `xml.sax.saxutils`, serta `tkinter` *(opsional untuk file dialog unggah CV, dengan fallback input path manual di terminal)*

Instalasi library eksternal:
```bash
pip install mysql-connector-python reportlab rich questionary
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
3. [System Diagrams](#-system-diagrams)
4. [Implementasi 4 Pilar OOP](#-implementasi-4-pilar-oop)

---

## 🏗️ Arsitektur Program

Proyek ini menerapkan pola arsitektur berlapis (*Layered Architecture*) dan pola *Data Access Object* (DAO) untuk memisahkan antarmuka CLI, entitas domain OOP, orkestrasi logika bisnis, akses database MySQL, serta modul utilitas:

```tree
oop-loker/
│
├── assets/                          # Dokumentasi diagram UML, file editable draw.io, gambar WEBP, & skema SQL
│   ├── Query.sql                    # Skema DDL MySQL (5 tabel: perusahaan, pengguna, pengajuan_perusahaan, lowongan, lamaran)
│   ├── diagrams/                    # Diagram final hasil generate draw.io (editable .drawio & .webp)
│   │   ├── usecase.drawio
│   │   ├── usecase.webp
│   │   ├── class.drawio
│   │   ├── class.webp
│   │   ├── sequence.drawio
│   │   ├── sequence.webp
│   │   ├── activity.drawio
│   │   └── activity.webp
│   ├── useCase.md
│   ├── classDiagram.md
│   ├── SequenceDiagram.md
│   └── ActivityDiagram.md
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

## 🖼️ System Diagrams

Seluruh diagram arsitektur di bawah ini disinkronkan **100% terhadap implementasi aktual** (`main.py`, `models/`, `services/`, `dao/`, dan `util/`) serta tersedia dalam format gambar **WEBP** dan file **editable `.drawio`** di [assets/diagrams/](assets/diagrams/).

### 🧩 Use Case Diagram

Memodelkan interaksi **4 Aktor** (`User`, `AdminPerusahaan`, `HRD`, dan `AdminSistem`) dalam sistem **GET A JOB**, termasuk pencarian lowongan (`keyword`, `lokasi`, `gaji_min`), pengajuan lamaran, pengajuan perusahaan (maks. 1 pengajuan berstatus `DIAJUKAN`), penutupan lowongan aktif otomatis saat status perusahaan dicabut, pembuatan laporan PDF otomatis oleh `ReportGenerator`, serta verifikasi pengajuan perusahaan.

![Use Case Diagram](assets/diagrams/usecase.webp)

> 📄 Sumber editable: [usecase.drawio](assets/diagrams/usecase.drawio) | Spesifikasi & PlantUML: [Dokumentasi Use Case Diagram](assets/useCase.md)

### 🏛️ Class Diagram

Memodelkan struktur kelas domain (`models/`), enkapsulasi atribut (`report_path`, `cv_path`, rentang gaji, status terkunci), *enum* status sistem, relasi serta *multiplicity* antar-entitas (termasuk `Perusahaan "1" o-- "0..*" HRD`), catatan bahwa `catatan_hrd` bersifat *in-memory* ke PDF tanpa persistensi DB, serta lapisan `services/` (termasuk `VerifikasiService --> LowonganDAO`), `dao/`, dan `util/`.

![Class Diagram](assets/diagrams/class.webp)

> 📄 Sumber editable: [class.drawio](assets/diagrams/class.drawio) | Spesifikasi & PlantUML: [Dokumentasi Class Diagram](assets/classDiagram.md)

### 🔄 Sequence Diagram

Menggambarkan urutan interaksi dinamis antar-objek pada **3 skenario utama**:
1. Pengajuan Lamaran Pekerjaan oleh `User` (`LamaranService.ajukan_lamaran`).
2. Seleksi, Keputusan Status Lamaran, dan Pembuatan PDF oleh `HRD` (`LamaranService.proses_keputusan` + `ReportGenerator.buat_laporan_keputusan` + `LamaranDAOImpl.update_status` yang hanya mempersist `STATUS` & `report_path`).
3. Verifikasi Pengajuan Perusahaan oleh `AdminSistem` (`VerifikasiService.proses_verifikasi` dengan validasi role terkini `USER` + promosi `User` $\rightarrow$ `AdminPerusahaan` melalui `PenggunaDAOImpl.update(admin_pt)`).

![Sequence Diagram](assets/diagrams/sequence.webp)

> 📄 Sumber editable: [sequence.drawio](assets/diagrams/sequence.drawio) | Spesifikasi & PlantUML: [Dokumentasi Sequence Diagram](assets/SequenceDiagram.md)

### ⚡ Activity Diagram

Memodelkan alur kerja (*workflow*) proses bisnis sistem lengkap dengan *swimlane* antar aktor, *decision node* (termasuk guard role `USER` & pengecekan `ada_pengajuan_pending()` serta penutupan lowongan aktif saat status perusahaan dicabut), pembuatan laporan PDF `ReportGenerator`, promosi role `User` $\rightarrow$ `AdminPerusahaan` via `PenggunaDAOImpl.update(admin_pt)`, serta pengelolaan akun HRD dan publikasi lowongan.

![Activity Diagram](assets/diagrams/activity.webp)

> 📄 Sumber editable: [activity.drawio](assets/diagrams/activity.drawio) | Spesifikasi & PlantUML: [Dokumentasi Activity Diagram](assets/ActivityDiagram.md)

---

## 🧠 Implementasi 4 Pilar OOP

| Pilar OOP | Penjelasan Singkat | Implementasi pada Project |
| :--- | :--- | :--- |
| **1. Abstraction** | Menyembunyikan detail teknis melalui kontrak kelas abstrak (`ABC` & `@abstractmethod`) agar kelas turunan wajib mengimplementasikan perilaku intinya. | • `Pengguna(ABC)` pada [`models/pengguna.py`](models/pengguna.py) dengan `@abstractmethod` `get_role()` dan `tampilkan_dashboard()`.<br>• Kontrak DAO abstrak (`PenggunaDAO`, `PerusahaanDAO`, `LowonganDAO`, `LamaranDAO`) pada [`dao/`](dao/). |
| **2. Inheritance** | Kelas anak mewarisi atribut dan method umum dari kelas induk untuk menghindari duplikasi kode. | • `User`, `AdminPerusahaan`, `HRD`, dan `AdminSistem` mewarisi `Pengguna` menggunakan `super().__init__(...)`.<br>• Seluruh kelas `*_dao_impl.py` mewarisi kontrak `*_dao.py`. |
| **3. Polymorphism** | Method dengan *signature* yang sama menghasilkan perilaku berbeda sesuai objek aktor yang menjalankannya. | • *Method overriding* `get_role()` dan `tampilkan_dashboard()` pada [`User`](models/user.py), [`AdminPerusahaan`](models/admin_perusahaan.py), [`HRD`](models/hrd.py), dan [`AdminSistem`](models/admin_sistem.py) saat dipanggil dari [`main.py`](main.py). |
| **4. Encapsulation** | Melindungi data internal objek dari akses langsung agar integritas dan aturan validasi bisnis tetap terjaga. | • Atribut *protected* (`_id_pengguna`, `_nama`, `_email`, `_status_aktif`) pada `Pengguna` dan atribut *private* (`__password_hash`, `__gaji_min`, `__gaji_max`, `__status`, `__cv_path`, `__report_path`).<br>• Validasi `@property`/`@setter`: format email di `Pengguna`, ekstensi CV (`.pdf`/`.doc`/`.docx`) di `User`, rentang gaji (`gaji_max >= gaji_min` dan `>= 0`) di `Lowongan`, validasi ekstensi `.pdf` untuk `report_path`, serta penguncian status akhir `Lamaran` melalui `ubah_status()`. |

---
