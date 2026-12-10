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
5. [Pemetaan Relasi Class Diagram ke Kode](#-pemetaan-relasi-class-diagram-ke-kode)
6. [Alur Eksekusi Lintas Lapisan (Traceability Matrix)](#-alur-eksekusi-lintas-lapisan-traceability-matrix)
7. [Pola Desain & Strategi Persistensi](#-pola-desain--strategi-persistensi)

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

| Pilar OOP | Penjelasan Singkat | Lokasi Utama & Implementasi pada Project |
| :--- | :--- | :--- |
| **1. Abstraction** | Menyembunyikan detail teknis melalui kontrak kelas abstrak (`ABC` & `@abstractmethod`) agar kelas turunan wajib mengimplementasikan perilaku intinya. | • `Pengguna(ABC)` pada [`models/pengguna.py`](models/pengguna.py) dengan `@abstractmethod` `get_role()` dan `tampilkan_dashboard()`.<br>• 4 kontrak abstrak DAO pada [`dao/pengguna_dao.py`](dao/pengguna_dao.py) (`PenggunaDAO`), [`dao/perusahaan_dao.py`](dao/perusahaan_dao.py) (`PerusahaanDAO`), [`dao/lowongan_dao.py`](dao/lowongan_dao.py) (`LowonganDAO`), dan [`dao/lamaran_dao.py`](dao/lamaran_dao.py) (`LamaranDAO`). |
| **2. Inheritance** | Kelas anak mewarisi atribut dan method umum dari kelas induk untuk menghindari duplikasi kode. | • `User`, `AdminPerusahaan`, `HRD`, dan `AdminSistem` mewarisi `Pengguna` menggunakan `super().__init__(id_pengguna, nama, email, password_hash, status_aktif)`.<br>• Implementasi DAO (`PenggunaDAOImpl`, `PerusahaanDAOImpl`, `LowonganDAOImpl`, `LamaranDAOImpl`) mewarisi kontrak `*_dao.py`. |
| **3. Polymorphism** | Method dengan *signature* yang sama menghasilkan perilaku berbeda sesuai objek aktor yang menjalankannya. | • *Method overriding* `get_role()` dan `tampilkan_dashboard()` pada [`User`](models/user.py), [`AdminPerusahaan`](models/admin_perusahaan.py), [`HRD`](models/hrd.py), dan [`AdminSistem`](models/admin_sistem.py).<br>• Pemanggilan dinamis di [`main.py`](main.py) (dispatch dashboard & `pengguna.tampilkan_dashboard()`) serta [`util/cli_theme.py`](util/cli_theme.py) melalui `CLITheme.warna_role(pengguna.get_role())`. |
| **4. Encapsulation & Validasi** | Melindungi data internal objek dengan modifier *protected* (`_`) & *private* (`__`), serta mengawal integritas lewat `@property` dan `@setter`. | • **Protected (`_`):** `_id_pengguna`, `_nama`, `_email`, `_status_aktif`, `_tetapkan_id()`, `_get_password_hash()` (`Pengguna`), `_validasi_hrd_milik_perusahaan()` (`AdminPerusahaan`), `_validasi_perusahaan()` & `_validasi_perusahaan_disetujui()` (`HRD`).<br>• **Private (`__`):** `__password_hash`, `__cv_path`, `__nomor_telepon`, `__alamat`, `__gaji_min`, `__gaji_max`, `__status`, `__report_path`, `__catatan_hrd`, `__perusahaan`.<br>• **Validasi Setter:** `Validator.cek_email()` (`Pengguna`, `Perusahaan`, `PengajuanPerusahaan`), ekstensi CV `.pdf`/`.doc`/`.docx` (`User.cv_path`), `Validator.cek_rentang_gaji()` (`gaji_max >= gaji_min >= 0` di `Lowongan`), penguncian status final (`Lamaran.ubah_status()`), dan ekstensi `.pdf` (`Lamaran.report_path`). |

### 🔍 Detail Enkapsulasi, Property & Validasi per Entity

| Kelas (`models/`) | Atribut *Protected* / *Private* Utama | `@property`, `@setter` & Method Penjaga Invarian |
| :--- | :--- | :--- |
| **`Pengguna`** ([`models/pengguna.py`](models/pengguna.py)) | `_id_pengguna`, `_nama`, `_email`, `_status_aktif`, `__password_hash` | `@nama.setter` (`Validator.cek_teks`), `@email.setter` (`Validator.cek_email`), `ubah_password()` (min. 6 karakter + SHA-256 via `hash_password()`), `_tetapkan_id()` |
| **`User`** ([`models/user.py`](models/user.py)) | `__nomor_telepon`, `__alamat`, `__cv_path` | `@cv_path.setter` (wajib berakhiran `.pdf`, `.doc`, atau `.docx`), `unggah_cv()` |
| **`AdminPerusahaan`** ([`models/admin_perusahaan.py`](models/admin_perusahaan.py)) | `__perusahaan` | `_validasi_hrd_milik_perusahaan()` (menolak mutasi HRD milik perusahaan lain) |
| **`HRD`** ([`models/hrd.py`](models/hrd.py)) | `__perusahaan`, `__jabatan` | `@jabatan.setter` (`Validator.cek_teks`), `_validasi_perusahaan()`, `_validasi_perusahaan_disetujui()` (hanya boleh buka lowongan jika perusahaan `DISETUJUI`) |
| **`Perusahaan`** ([`models/perusahaan.py`](models/perusahaan.py)) | `__id_perusahaan`, `__nama`, `__alamat`, `__deskripsi`, `__email`, `__status_verifikasi`, `__daftar_hrd`, `__daftar_lowongan` | `@email.setter` (`Validator.cek_email`), `@status_verifikasi.setter`, `tambah_hrd()`, `tambah_lowongan()`, `_tetapkan_id()` |
| **`Lowongan`** ([`models/lowongan.py`](models/lowongan.py)) | `__id_lowongan`, `__perusahaan`, `__dibuat_oleh`, `__gaji_min`, `__gaji_max`, `__status` | `@gaji_min.setter` & `@gaji_max.setter` (`Validator.cek_rentang_gaji`), `buka()`, `tutup()`, `sesuai_kriteria()` |
| **`Lamaran`** ([`models/lamaran.py`](models/lamaran.py)) | `__id_lamaran`, `__pelamar`, `__lowongan`, `__status`, `__catatan_hrd`, `__report_path` | `ubah_status()` (mengunci status jika bukan `MENUNGGU_REVIEW`), `@report_path.setter` (wajib `.pdf`), `tambah_catatan()` |
| **`PengajuanPerusahaan`** ([`models/pengajuan_perusahaan.py`](models/pengajuan_perusahaan.py)) | `__id_pengajuan`, `__pemohon`, `__email_perusahaan`, `__status`, `__alasan_penolakan`, `__diverifikasi_oleh` | `setujui()` (menolak verifikasi ganda & mengembalikan objek `Perusahaan`), `tolak()` (`Validator.cek_teks` pada alasan penolakan) |

---

## 🔗 Pemetaan Relasi Class Diagram ke Kode

| Jenis Relasi UML | Entitas Terhubung | Multiplicity | Implementasi Aktual di Kode |
| :--- | :--- | :--- | :--- |
| **Generalization (`<|--`)** | `Pengguna` $\leftarrow$ `User`, `AdminPerusahaan`, `HRD`, `AdminSistem` | Warisan | Subclass mewarisi [`Pengguna(ABC)`](models/pengguna.py) dan memanggil `super().__init__(...)`; `*DAOImpl` mengimplementasikan kontrak `*DAO(ABC)`. |
| **Association** | `Perusahaan` — `AdminPerusahaan` | `1` — `1` | `AdminPerusahaan` menyimpan `__perusahaan`; dijaga oleh `ada_pengajuan_pending()` di [`PerusahaanDAOImpl`](dao/perusahaan_dao_impl.py) serta validasi role `USER` dan promosi di `VerifikasiService.proses_verifikasi()`. |
| **Aggregation (`o--`)** | `Perusahaan` `o--` `HRD` | `1` — `0..*` | `Perusahaan` menampung `__daftar_hrd` melalui `tambah_hrd()`, sementara `AdminPerusahaan.buat_akun_hrd()` menginstansiasi `HRD` yang terhubung ke `__perusahaan`. |
| **Composition (`*--`)** | `Perusahaan` `*--` `Lowongan` | `1` — `0..*` | `Perusahaan` menampung `__daftar_lowongan` melalui `tambah_lowongan()`, dan saat status perusahaan dicabut dari `DISETUJUI`, `VerifikasiService.ubah_status_perusahaan()` otomatis menutup lowongan aktif via `LowonganDAOImpl.tutup_semua_by_perusahaan()`. |
| **Association** | `User` — `Lamaran` & `Lowongan` — `Lamaran` | `1` — `0..*` | `User.kirim_lamaran(lowongan)` di [`models/user.py`](models/user.py) membentuk `Lamaran` baru yang mereferensikan `__pelamar` (`User`) dan `__lowongan` (`Lowongan`). |
| **Dependency (`..>`)** | `PengajuanPerusahaan` `..>` `Perusahaan`, serta Entitas `..>` `Enum` | Dinamis | `PengajuanPerusahaan.setujui()` di [`models/pengajuan_perusahaan.py`](models/pengajuan_perusahaan.py) menginstansiasi dan mengembalikan `Perusahaan` baru; seluruh entitas memakai `StatusVerifikasi`, `StatusLowongan`, `StatusLamaran`, dan `StatusPengajuan` dari [`models/enums.py`](models/enums.py). |

---

## 🔄 Alur Eksekusi Lintas Lapisan (Traceability Matrix)

| Skenario Utama | CLI (`main.py`) | Service (`services/`) | Model (`models/`) | DAO & Utility / DB (`dao/`, `util/`) |
| :--- | :--- | :--- | :--- | :--- |
| **1. Login & Dashboard Polimorfik** | `_jalankan_menu_awal()` $\rightarrow$ dispatch role & `pengguna.tampilkan_dashboard()` | `AuthService.login()` (cek `status_aktif` & password) + `Session.login()` | `Pengguna.verifikasi_password()`, override `get_role()` & `tampilkan_dashboard()` | `PenggunaDAOImpl.find_by_email()` (`SELECT ... FROM pengguna`), `CLITheme.warna_role()` |
| **2. Pengajuan Lamaran User** | `_jalankan_dashboard_user()` (Menu 1/2) | `LamaranService.ajukan_lamaran()` (cek CV, status lowongan & PT, duplikasi) | `User.kirim_lamaran()` $\rightarrow$ instansiasi `Lamaran` (`MENUNGGU_REVIEW`) | `LowonganDAOImpl.find_by_id()`, `LamaranDAOImpl.cek_sudah_melamar()`, `LamaranDAOImpl.insert()` (`INSERT INTO lamaran`) |
| **3. Keputusan HRD & Surat Keputusan PDF** | `_jalankan_dashboard_hrd()` (Menu 3) | `LamaranService.proses_keputusan()` | `HRD.putuskan_status()` $\rightarrow$ `Lamaran.ubah_status()` & `tambah_catatan()` | `ReportGenerator.buat_laporan_keputusan()` (simpan `.pdf` + QR), `LamaranDAOImpl.update_status()` (`UPDATE lamaran SET STATUS, report_path`) |
| **4. Verifikasi Pengajuan & Promosi Role** | `_jalankan_dashboard_admin_sistem()` (Menu 1) | `VerifikasiService.proses_verifikasi()` (validasi pemohon masih `USER`) | `AdminSistem.verifikasi_pengajuan()` $\rightarrow$ `PengajuanPerusahaan.setujui()` $\rightarrow$ `AdminPerusahaan` baru | `PerusahaanDAOImpl.simpan_perusahaan_dan_pengajuan()` (transaksi DB), `PenggunaDAOImpl.update(admin_pt)` (`UPDATE role = 'ADMIN_PERUSAHAAN'`) |
| **5. Pencabutan Status PT & Tutup Lowongan** | `_jalankan_dashboard_admin_sistem()` (Menu 3) | `VerifikasiService.ubah_status_perusahaan()` | `AdminSistem.kelola_perusahaan()` mengubah `Perusahaan.status_verifikasi` | `PerusahaanDAOImpl.update_perusahaan()`, lalu jika status $\neq$ `DISETUJUI`: `LowonganDAOImpl.tutup_semua_by_perusahaan()` (`TERBUKA` $\rightarrow$ `DITUTUP`) |

---

## 🏛️ Pola Desain & Strategi Persistensi

* **Layered Architecture:** Memisahkan tanggung jawab secara tegas antara presentasi CLI ([`main.py`](main.py) & [`util/cli_theme.py`](util/cli_theme.py)), aturan domain & invarian objek ([`models/`](models/)), orkestrasi use case & transaksi ([`services/`](services/)), serta akses query MySQL ([`dao/`](dao/)).
* **DAO Pattern (*Interface* + *Implementation*):** Setiap entitas utama memiliki kontrak abstrak `ABC` (`PenggunaDAO`, `PerusahaanDAO`, `LowonganDAO`, `LamaranDAO`) yang diimplementasikan oleh kelas `*_dao_impl.py`, sehingga lapisan `services/` tidak bergantung langsung pada sintaks SQL.
* **Single Table Inheritance (STI) pada `PenggunaDAOImpl`:** Keempat subclass aktor (`User`, `AdminPerusahaan`, `HRD`, `AdminSistem`) dipetakan ke **satu tabel MySQL `pengguna`** menggunakan kolom diskriminator `role` (`_extract_sti_fields()` & `_map_row_to_pengguna()` di [`dao/pengguna_dao_impl.py`](dao/pengguna_dao_impl.py)). Strategi ini memungkinkan promosi role `USER` $\rightarrow$ `AdminPerusahaan` cukup lewat `UPDATE` tanpa mengubah `id_pengguna` atau memutus relasi lamaran lama.
* **Persistensi Selektif `catatan_hrd` (*In-Memory* ke PDF):** Kolom `catatan_hrd` pada kelas `Lamaran` sengaja disimpan di memori saja untuk dicetak langsung ke dokumen PDF oleh `ReportGenerator.buat_laporan_keputusan()`, sementara `LamaranDAOImpl.update_status()` hanya memperbarui kolom `STATUS` dan `report_path` di tabel `lamaran` sesuai skema [`assets/Query.sql`](assets/Query.sql).

---
