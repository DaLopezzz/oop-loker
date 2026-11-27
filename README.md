# GET A JOB SISTEM MENCARI LOWONGAN KERJA

Untuk Tugas Akhir Pemrograman Berbasis Objek (PBO). Kelompok 5, yang beranggotakan :

| NPM | Nama |
|---|---|
| 2513030126 | Ilham Wahyu Utama |
| 2513030127 | Aqliza Junior Hikam Ramadhan |


## Latar Belakang

Proses pencarian kerja dan rekrutmen sering kali terhambat karena informasi lowongan, berkas pelamar, serta proses seleksi masih tersebar dan sulit dipantau secara terstruktur. **GET A JOB** dibangun sebagai sistem portal lowongan kerja berbasis *Object-Oriented Programming* (OOP) yang memisahkan hak akses dan alur kerja secara jelas untuk empat aktor utama (**User / Pencari Kerja**, **Admin Perusahaan**, **HRD**, dan **Admin Sistem**) agar proses publikasi lowongan, pendaftaran perusahaan, hingga seleksi pelamar berjalan rapi, tervalidasi, dan mudah dikembangkan.

## Penerapan 4 Pilar OOP

1. **Abstraction (Abstraksi):** Menyembunyikan detail teknis melalui kontrak kelas abstrak (`ABC` dan `@abstractmethod`) sehingga kelas turunan wajib mengimplementasikan perilaku intinya.
   * *Implementasi:* `Pengguna(ABC)` di `models/pengguna.py` (`get_role()`, `tampilkan_dashboard()`), serta interface DAO (`PenggunaDAO`, `PerusahaanDAO`, `LowonganDAO`, `LamaranDAO`) di `dao/*_dao.py`.
2. **Inheritance (Pewarisan):** Kelas anak mewarisi atribut dan method umum dari kelas induk untuk menghindari duplikasi kode.
   * *Implementasi:* `User`, `AdminPerusahaan`, `HRD`, dan `AdminSistem` mewarisi `Pengguna` via `super().__init__(...)`, serta setiap `*_dao_impl.py` mewarisi kontrak `*_dao.py`.
3. **Polymorphism (Polimorfisme):** Method dengan *signature* yang sama menghasilkan perilaku berbeda sesuai objek aktor yang menjalankannya.
   * *Implementasi:* *Method overriding* `get_role()` dan `tampilkan_dashboard()` pada `User` (`models/user.py`), `AdminPerusahaan` (`models/admin_perusahaan.py`), `HRD` (`models/hrd.py`), dan `AdminSistem` (`models/admin_sistem.py`).
4. **Encapsulation (Enkapsulasi):** Melindungi data internal objek dari akses langsung agar integritas dan validasi bisnis tetap terjaga.
   * *Implementasi:* Atribut *protected* (`_id_pengguna`, `_nama`, `_email`, `_status_aktif`) pada `Pengguna`, atribut *private* (`__password_hash`, `__gaji_min`, `__gaji_max`, `__status`, `__cv_path`), serta validasi `@property`/`@setter` (format email di `Pengguna`, ekstensi CV di `User`, rentang gaji di `Lowongan`, dan penguncian status akhir `Lamaran` melalui `ubah_status()`).

## Arsitektur Program

Proyek ini menerapkan pola arsitektur berlapis (*Layered Architecture*) dan pola *Data Access Object* (DAO) untuk memisahkan entitas domain, logika bisnis, kontrak serta implementasi akses data (saat ini berbasis `list` in-memory sebelum integrasi MySQL), dan antarmuka program:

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
│   ├── auth_service.py              # Autentikasi login, registrasi, & manajemen sesi
│   ├── lowongan_service.py          # Pengelolaan lowongan & filter pencarian
│   ├── lamaran_service.py           # Pengajuan lamaran & keputusan seleksi 3 tahap
│   └── verifikasi_service.py        # Pengajuan & verifikasi pendaftaran perusahaan
│
├── dao/                             # Lapisan akses data MySQL (Interface & Implementasi)
│   ├── __init__.py
│   ├── pengguna_dao.py              # Abstract class (kontrak CRUD Pengguna)
│   ├── pengguna_dao_impl.py         # Implementasi query MySQL untuk Pengguna
│   ├── perusahaan_dao.py            # Abstract class (kontrak CRUD Perusahaan & Pengajuan)
│   ├── perusahaan_dao_impl.py       # Implementasi query MySQL untuk Perusahaan
│   ├── lowongan_dao.py              # Abstract class (kontrak CRUD Lowongan)
│   ├── lowongan_dao_impl.py         # Implementasi query MySQL untuk Lowongan
│   ├── lamaran_dao.py               # Abstract class (kontrak CRUD Lamaran)
│   └── lamaran_dao_impl.py          # Implementasi query MySQL untuk Lamaran
│
├── util/                            # Modul pendukung teknis
│   ├── __init__.py
│   ├── database_connection.py       # Helper koneksi database MySQL
│   ├── session.py                   # Menyimpan sesi pengguna yang sedang aktif
│   └── validator.py                 # Validasi input teks, format email, & rentang gaji
│
└── main.py                          # Entry point program: navigasi menu dinamis per role
```

## USE CASE DIAGRAM

USE CASE DIAGRAM, 4 Aktor dengan beban tugas yang berbeda

![USE CASE DIAGRAM](https://raw.githubusercontent.com/Orchid123-rgb/oop-loker/refs/heads/main/assets/useCase.webp)

Untuk melihat detail spesifikasi aktor, batas sistem, dan kode sumber PlantUML, silakan buka [Dokumentasi Use Case Diagram](assets/useCase.md).

## CLASS DIAGRAM

CLASS DIAGRAM, pemodelan struktur kelas, enkapsulasi atribut, serta relasi antar-entitas sistem.

![CLASS DIAGRAM](https://raw.githubusercontent.com/Orchid123-rgb/oop-loker/refs/heads/main/assets/classDiagram.webp)

Untuk melihat rincian atribut, visibilitas, aturan validasi enkapsulasi, serta kode sumber PlantUML, silakan buka [Dokumentasi Class Diagram](assets/classDiagram.md).

## Sequence Diagram

Sequence diagram dengan 3 skenario yang berbeda-beda

![Sequence Diagram Scenario 1](https://raw.githubusercontent.com/Orchid123-rgb/oop-loker/refs/heads/main/assets/SequenceDiagramScenario1.webp)

![Sequence Diagram Scenario 2](https://raw.githubusercontent.com/Orchid123-rgb/oop-loker/refs/heads/main/assets/SequenceDiagramScenario2.webp)

![Sequence Diagram Scenario 3](https://raw.githubusercontent.com/Orchid123-rgb/oop-loker/refs/heads/main/assets/SequenceDiagramScenario3.webp)

Dokumentasi Sequence Diagram silahkan buka [Dokumentasi Sequence Diagram](assets/SequenceDiagram.md)

## Activity Diagram

![ActivityDiagram1](https://raw.githubusercontent.com/Orchid123-rgb/oop-loker/refs/heads/main/assets/ActivityDiagram1.webp)

![ActivityDiagram3](https://raw.githubusercontent.com/Orchid123-rgb/oop-loker/refs/heads/main/assets/ActivityDiagram2.webp)

![ActivityDiagram3](https://raw.githubusercontent.com/Orchid123-rgb/oop-loker/refs/heads/main/assets/ActivityDiagram3.webp)

Dokumentasi Activity Diagram silahkan buka [Dokumentasi Activity Diagram](assets/ActivityDiagram.md)
