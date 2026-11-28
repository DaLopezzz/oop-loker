# 💼 GET A JOB — Sistem Mencari Lowongan Kerja

[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![MySQL](https://img.shields.io/badge/Database-MySQL-4479A1?logo=mysql&logoColor=white)](https://www.mysql.com/)
[![Architecture](https://img.shields.io/badge/Architecture-Layered%20%2B%20DAO-0F766E)](#arsitektur-program)

**GET A JOB** adalah aplikasi portal pencarian lowongan kerja dan rekrutmen berbasis **Object-Oriented Programming (OOP)** untuk Tugas Akhir mata kuliah **Pemrograman Berbasis Objek (PBO)** oleh **Kelompok 5**. Sistem ini menghubungkan pencari kerja (*User*), admin perusahaan, HRD, dan admin sistem dalam satu alur kerja yang terstruktur, aman, dan tervalidasi.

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
- **Library Bawaan Python (*Standard Library*)** (sudah tersedia otomatis, tidak perlu instalasi):
  - `abc`, `datetime`, `enum`, `hashlib`, `os`, `re`, `shutil`, `tkinter` (file dialog unggah CV), `typing`

Instalasi library eksternal:
```bash
pip install mysql-connector-python
```

### 2. Konfigurasi Database
1. Pastikan database `get_a_job_db` beserta tabel-tabelnya (`perusahaan`, `pengguna`, `pengajuan_perusahaan`, `lowongan`, `lamaran`) sudah dibuat di MySQL.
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
2. [Latar Belakang](#-latar-belakang)
3. [Arsitektur Program](#-arsitektur-program)
4. [Use Case Diagram](#-use-case-diagram)
5. [Class Diagram](#-class-diagram)
6. [Sequence Diagram](#-sequence-diagram)
7. [Activity Diagram](#-activity-diagram)
8. [Implementasi 4 Pilar OOP](#-implementasi-4-pilar-oop)

---

## 🎯 Latar Belakang

Proses pencarian kerja dan rekrutmen sering kali terhambat karena informasi lowongan, berkas pelamar, serta proses seleksi masih tersebar dan sulit dipantau secara terstruktur. **GET A JOB** dibangun sebagai sistem portal lowongan kerja berbasis *Object-Oriented Programming* (OOP) yang memisahkan hak akses dan alur kerja secara jelas untuk empat aktor utama (**User / Pencari Kerja**, **Admin Perusahaan**, **HRD**, dan **Admin Sistem**) agar proses publikasi lowongan, pendaftaran perusahaan, hingga seleksi pelamar berjalan rapi, tervalidasi, dan mudah dikembangkan.

---

## 🏗️ Arsitektur Program

Proyek ini menerapkan pola arsitektur berlapis (*Layered Architecture*) dan pola *Data Access Object* (DAO) untuk memisahkan entitas domain, logika bisnis, kontrak serta implementasi akses database MySQL, dan antarmuka program:

```tree
oop-loker/
│
├── assets/                          # Dokumentasi diagram UML dan sumber PlantUML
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
│   ├── enums.py                     # Enum status sistem (3 status lamaran final)
│   ├── pengguna.py                  # Abstract Base Class Pengguna (Abstraksi)
│   ├── user.py                      # Subclass Pencari Kerja (Inheritance)
│   ├── admin_perusahaan.py          # Subclass Admin Perusahaan
│   ├── hrd.py                       # Subclass HRD
│   ├── admin_sistem.py              # Subclass Admin Sistem
│   ├── perusahaan.py                # Class Perusahaan
│   ├── lowongan.py                  # Class Lowongan Pekerjaan
│   ├── lamaran.py                   # Class Lamaran (Association Class)
│   └── pengajuan_perusahaan.py      # Class Pendaftaran Perusahaan
│
├── services/                        # Lapisan logika bisnis & orkestrasi aturan sistem
│   ├── __init__.py
│   ├── auth_service.py              # Autentikasi Sign Up, Login, & manajemen sesi
│   ├── lowongan_service.py          # Pengelolaan lowongan & filter pencarian
│   ├── lamaran_service.py           # Pengajuan lamaran & keputusan seleksi 3 tahap
│   └── verifikasi_service.py        # Pengajuan & verifikasi pendaftaran perusahaan
│
├── dao/                             # Lapisan akses data MySQL (Interface & Implementasi)
│   ├── __init__.py
│   ├── pengguna_dao.py              # Abstract class (kontrak CRUD Pengguna)
│   ├── pengguna_dao_impl.py         # Implementasi query MySQL untuk Pengguna
│   ├── perusahaan_dao.py            # Abstract class (kontrak CRUD Perusahaan & Pengajuan)
│   ├── perusahaan_dao_impl.py       # Implementasi DAO untuk Perusahaan
│   ├── lowongan_dao.py              # Abstract class (kontrak CRUD Lowongan)
│   ├── lowongan_dao_impl.py         # Implementasi DAO untuk Lowongan
│   ├── lamaran_dao.py               # Abstract class (kontrak CRUD Lamaran)
│   └── lamaran_dao_impl.py          # Implementasi DAO untuk Lamaran
│
├── util/                            # Modul pendukung teknis
│   ├── __init__.py
│   ├── database_connection.py       # Helper koneksi database MySQL
│   ├── session.py                   # Menyimpan sesi pengguna yang sedang aktif
│   └── validator.py                 # Validasi input teks, format email, & rentang gaji
│
├── dokumen/                         # Direktori penyimpanan berkas CV terupload (otomatis dibuat)
│   └── <user.email>/
│       └── <nama>.pdf               # Berkas CV user hasil salin dari storage lokal
│
└── main.py                          # Entry point program: navigasi menu dinamis per role
```

---

## 🧩 Use Case Diagram

**Use Case Diagram** memodelkan interaksi antara **4 Aktor** (*User*, *Admin Perusahaan*, *HRD*, dan *Admin Sistem*) dengan beban tugas dan hak akses yang berbeda di dalam batas sistem **GET A JOB**.

![USE CASE DIAGRAM](https://raw.githubusercontent.com/Orchid123-rgb/oop-loker/refs/heads/main/assets/useCase.webp)

> 📄 Untuk melihat detail spesifikasi aktor, batas sistem, dan kode sumber PlantUML, silakan buka [Dokumentasi Use Case Diagram](assets/useCase.md).

---

## 🏛️ Class Diagram

**Class Diagram** memodelkan struktur kelas domain, enkapsulasi atribut, *enum* status sistem, serta relasi antar-entitas (*Generalization*, *Association*, *Aggregation*, dan *Composition*).

![CLASS DIAGRAM](https://raw.githubusercontent.com/Orchid123-rgb/oop-loker/refs/heads/main/assets/classDiagram.webp)

> 📄 Untuk melihat rincian atribut, visibilitas, aturan validasi enkapsulasi, serta kode sumber PlantUML, silakan buka [Dokumentasi Class Diagram](assets/classDiagram.md).

---

## 🔄 Sequence Diagram

**Sequence Diagram** menggambarkan urutan interaksi dinamis antar-objek pada **3 skenario utama** (*Pengajuan Lamaran User*, *Seleksi Lamaran HRD*, dan *Verifikasi Pengajuan Perusahaan oleh Admin Sistem*).

![Sequence Diagram Scenario 1](https://raw.githubusercontent.com/Orchid123-rgb/oop-loker/refs/heads/main/assets/SequenceDiagramScenario1.webp)

![Sequence Diagram Scenario 2](https://raw.githubusercontent.com/Orchid123-rgb/oop-loker/refs/heads/main/assets/SequenceDiagramScenario2.webp)

![Sequence Diagram Scenario 3](https://raw.githubusercontent.com/Orchid123-rgb/oop-loker/refs/heads/main/assets/SequenceDiagramScenario3.webp)

> 📄 Dokumentasi lengkap dan kode sumber PlantUML silakan buka [Dokumentasi Sequence Diagram](assets/SequenceDiagram.md).

---

## ⚡ Activity Diagram

**Activity Diagram** memodelkan alur kerja (*workflow*) proses bisnis sistem lengkap dengan *swimlane* antar aktor, *decision node*, serta aturan validasi.

![ActivityDiagram1](https://raw.githubusercontent.com/Orchid123-rgb/oop-loker/refs/heads/main/assets/ActivityDiagram1.webp)

![ActivityDiagram2](https://raw.githubusercontent.com/Orchid123-rgb/oop-loker/refs/heads/main/assets/ActivityDiagram2.webp)

![ActivityDiagram3](https://raw.githubusercontent.com/Orchid123-rgb/oop-loker/refs/heads/main/assets/ActivityDiagram3.webp)

> 📄 Dokumentasi lengkap dan kode sumber PlantUML silakan buka [Dokumentasi Activity Diagram](assets/ActivityDiagram.md).

---

## 🧠 Implementasi 4 Pilar OOP

| Pilar OOP | Penjelasan Singkat | Implementasi pada Project |
| :--- | :--- | :--- |
| **1. Abstraction** | Menyembunyikan detail teknis melalui kontrak kelas abstrak (`ABC` & `@abstractmethod`) agar kelas turunan wajib mengimplementasikan perilaku intinya. | • `Pengguna(ABC)` pada [`models/pengguna.py`](models/pengguna.py) dengan `@abstractmethod` `get_role()` dan `tampilkan_dashboard()`.<br>• Kontrak DAO abstrak (`PenggunaDAO`, `PerusahaanDAO`, `LowonganDAO`, `LamaranDAO`) pada [`dao/*_dao.py`](dao/). |
| **2. Inheritance** | Kelas anak mewarisi atribut dan method umum dari kelas induk untuk menghindari duplikasi kode. | • `User`, `AdminPerusahaan`, `HRD`, dan `AdminSistem` mewarisi `Pengguna` menggunakan `super().__init__(...)`.<br>• Seluruh kelas `*_dao_impl.py` mewarisi kontrak `*_dao.py`. |
| **3. Polymorphism** | Method dengan *signature* yang sama menghasilkan perilaku berbeda sesuai objek aktor yang menjalankannya. | • *Method overriding* `get_role()` dan `tampilkan_dashboard()` pada [`User`](models/user.py), [`AdminPerusahaan`](models/admin_perusahaan.py), [`HRD`](models/hrd.py), dan [`AdminSistem`](models/admin_sistem.py) saat dipanggil dari [`main.py`](main.py). |
| **4. Encapsulation** | Melindungi data internal objek dari akses langsung agar integritas dan aturan validasi bisnis tetap terjaga. | • Atribut *protected* (`_id_pengguna`, `_nama`, `_email`, `_status_aktif`) pada `Pengguna` dan atribut *private* (`__password_hash`, `__gaji_min`, `__gaji_max`, `__status`, `__cv_path`).<br>• Validasi `@property`/`@setter`: format email di `Pengguna`, ekstensi CV (`.pdf`/`.doc`/`.docx`) di `User`, rentang gaji (`gaji_max >= gaji_min`) di `Lowongan`, serta penguncian status akhir `Lamaran` melalui `ubah_status()`. |

---

