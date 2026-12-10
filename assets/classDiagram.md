# GET A JOB — Class Diagram (Panduan Belajar, Presentasi & Demonstrasi PBO)

> **Identitas Diagram**
> * **Jenis Diagram:** UML Class Diagram (*Structural Diagram*)
> * **Topik:** Struktur Kelas, Enkapsulasi, Pewarisan, Polimorfisme, Abstraksi DAO, Relasi Antarkelas, dan Utilitas Sistem **GET A JOB**
> * **File Visual Terkait:** [`assets/diagrams/class.drawio`](diagrams/class.drawio) | [`assets/diagrams/class.webp`](diagrams/class.webp)
> * **Source of Truth Codebase:** `models/`, `services/`, `dao/`, `util/`, `assets/Query.sql`, `main.py`
> * **Keterkaitan Diagram Lain:** Setiap *use case* pada [`useCase.md`](useCase.md) dipetakan ke kelas-kelas pada diagram ini, lalu dijalankan alurnya di [`ActivityDiagram.md`](ActivityDiagram.md) dan [`SequenceDiagram.md`](SequenceDiagram.md).

---

## Daftar Isi

1. [Tujuan Diagram & Arsitektur 4 Lapisan](#tujuan-diagram--arsitektur-4-lapisan)
2. [Standar Presisi Tipe Data (UML – Python – MySQL)](#standar-presisi-tipe-data-uml--python--mysql)
3. [Penerapan 4 Pilar OOP di GET A JOB (Alasan & Implementasi Nyata)](#penerapan-4-pilar-oop-di-get-a-job-alasan--implementasi-nyata)
4. [Penjelasan Detail Kelas Domain Model (`models/`)](#penjelasan-detail-kelas-domain-model-models)
5. [Penjelasan Detail Service, DAO & Utility Layer (`services/`, `dao/`, `util/`)](#penjelasan-detail-service-dao--utility-layer-services-dao-util)
6. [Relasi Antarkelas, Multiplicity & Pola Desain Penting](#relasi-antarkelas-multiplicity--pola-desain-penting)
7. [Skenario Nyata Alur Objek & Keterkaitan Antardiagram](#skenario-nyata-alur-objek--keterkaitan-antardiagram)
8. [Bukti Implementasi Codebase](#bukti-implementasi-codebase)
9. [PlantUML Lengkap](#plantuml-lengkap)
10. [Panduan Cepat Presentasi & Tanya Jawab Dosen](#panduan-cepat-presentasi--tanya-jawab-dosen)

---

## Tujuan Diagram & Arsitektur 4 Lapisan

Jika Use Case Diagram menjelaskan **"apa saja fitur sistem"**, maka **Class Diagram** adalah "cetak biru mesin" di balik aplikasi: ia memperlihatkan semua kelas, atribut, visibility (`+`/`#`/`-`), `@property`/`@setter`, *method*, serta bagaimana objek saling terhubung hingga tersimpan ke MySQL.

Aplikasi **GET A JOB** dirancang memakai **Layered Architecture** agar kode mudah dirawat dan jelas pembagian tugasnya:
1. **Presentation Layer (`main.py`, `util/cli_theme.py`):** Menangani tampilan CLI interaktif (banner, tabel Rich, panah navigasi, autocomplete saran lowongan, serta border animasi gradien per peran) dan meneruskan input ke Service.
2. **Domain Model Layer (`models/`):** Berisi kelas entitas bisnis murni (`Pengguna`, `User`, `AdminPerusahaan`, `HRD`, `AdminSistem`, `Perusahaan`, `Lowongan`, `Lamaran`, `PengajuanPerusahaan`) dan `Enum` status (`models/enums.py`). Model menjaga aturan validasi (*business invariants*) seperti gaji tidak negatif atau status lamaran yang dikunci setelah diputuskan HRD.
3. **Service Layer (`services/`):** Mengorkestrasi alur bisnis lintas model dan DAO (`AuthService`, `LowonganService`, `LamaranService`, `VerifikasiService`) sekaligus menangkap error domain (`ValueError`), error file (`OSError`), dan error MySQL agar UI selalu menerima `(ok, pesan, ...)`.
4. **DAO & Utility Layer (`dao/`, `util/`):** Memisahkan kontrak akses database abstrak (`*DAO`) dari query SQL konkret (`*DAOImpl`), ditambah utilitas pendukung seperti koneksi DB (`DatabaseConnection`), validasi input terpusat (`Validator`), sesi login (`Session`), dan pembuatan PDF (`ReportGenerator`).

---

## Standar Presisi Tipe Data (UML – Python – MySQL)

Seluruh tipe data pada Class Diagram memakai *type hinting* Python aktual yang dipetakan langsung ke kolom tabel MySQL pada [`assets/Query.sql`](Query.sql):

| Tipe pada Diagram | Tipe Python Aktual | Padanan Kolom MySQL (`assets/Query.sql`) | Keterangan |
| :--- | :--- | :--- | :--- |
| `int` | `int` | `INT AUTO_INCREMENT` (`L3, L13, L29, L45, L63`) | Primary Key & Foreign Key |
| `str` | `str` | `VARCHAR` / `TEXT` | Identitas teks, email, deskripsi, `cv_path`, `report_path` |
| `float` | `float` | `DECIMAL(12, 2)` (`L52-L53`) | Nominal gaji (`gaji_min`, `gaji_max`), dicek `>= 0` |
| `bool` | `bool` | `TINYINT(1)` (`L18`) | Status aktif/nonaktif akun (`status_aktif`) |
| `datetime` | `datetime.datetime` | `DATETIME` (`L35, L55, L66`) | Timestamp pengajuan, pembuatan/penutupan lowongan, dan lamaran |
| `StatusVerifikasi` | `Enum` | `ENUM('DIAJUKAN','DISETUJUI','DITOLAK')` (`L8`) | Status legalitas `Perusahaan` |
| `StatusLowongan` | `Enum` | `ENUM('DRAFT','TERBUKA','DITUTUP')` (`L54`) | Siklus hidup `Lowongan` |
| `StatusLamaran` | `Enum` | `ENUM('MENUNGGU_REVIEW','DITERIMA','DITOLAK')` (`L67`) | Tepat 3 nilai status `Lamaran` |
| `StatusPengajuan` | `Enum` | `ENUM('DIAJUKAN','DISETUJUI','DITOLAK')` (`L36`) | Status usulan `PengajuanPerusahaan` |
| `list[T]` | `list[T]` | Relasi One-to-Many via FK | Koleksi anak (`__daftar_hrd`, `__daftar_lowongan`) |
| `Optional[T]` | `Optional[T]` | `NULLABLE` FK / Column | Objek atau nilai yang boleh `None` (`__diverifikasi_oleh`, `__tanggal_tutup`, `__lowongan_dao`) |

---

## Penerapan 4 Pilar OOP di GET A JOB (Alasan & Implementasi Nyata)

Dosen PBO hampir selalu menanyakan **"Di baris mana 4 pilar OOP diterapkan, dan kenapa harus pakai cara itu?"** Berikut penjelasan praktis per pilar:

### 1. Abstraction
* **Implementasi:**
  1. `Pengguna(ABC)` di `models/pengguna.py` (`L9-L87`) tidak boleh diinstansiasi langsung karena punya `@abstractmethod` `get_role()` (`L81-L83`) dan `tampilkan_dashboard()` (`L85-L87`).
  2. Keempat antarmuka DAO (`PenggunaDAO`, `PerusahaanDAO`, `LowonganDAO`, `LamaranDAO`) juga berupa `ABC` di `dao/*_dao.py`.
* **Kenapa dibutuhkan di project ini:** Pengguna di dunia nyata tidak pernah sekadar "Pengguna generik"—ia selalu berupa `User`, `AdminPerusahaan`, `HRD`, atau `AdminSistem`. Begitu juga Service tidak peduli apakah datanya dari MySQL atau mock test; ia cukup bergantung pada kontrak abstrak `*DAO`.

### 2. Inheritance (*Generalization* & *Realization*)
* **Implementasi:** `User`, `AdminPerusahaan`, `HRD`, dan `AdminSistem` semuanya mewarisi `Pengguna` dan memanggil `super().__init__(id_pengguna, nama, email, password_hash, status_aktif)` (mis. `models/user.py` `L29`, `models/hrd.py` `L29`).
* **Kenapa dibutuhkan di project ini:** Keempat peran sama-sama butuh `nama`, `email`, `__password_hash`, `status_aktif`, login/verifikasi password, ubah profil, serta aktivasi/nonaktivasi akun. Dengan inheritance, logika hashing SHA-256 (`Pengguna.hash_password()`) dan validasi email cukup ditulis sekali di kelas induk tanpa duplikasi.

### 3. Polymorphism (*Method Overriding* + *Dynamic Dispatch*)
* **Implementasi:** Keempat subclass meng-override `get_role()` dan `tampilkan_dashboard()` dengan signature identik namun perilaku berbeda (`models/user.py` `L97-L117`, `models/admin_perusahaan.py` `L66-L84`, `models/hrd.py` `L136-L154`, `models/admin_sistem.py` `L52-L70`).
* **Potongan pemanggilan nyata (`main.py` L160, L314, L459, L719, L1111 & `util/cli_theme.py`):** Saat objek `pengguna` dikembalikan oleh `AuthService.login()`, panggilan `pengguna.get_role()` otomatis menentukan warna tema CLI (Hijau untuk `USER`, Biru untuk `ADMIN_PERUSAHAAN`, Ungu untuk `HRD`, Merah untuk `ADMIN_SISTEM`), dan `pengguna.tampilkan_dashboard()` mencetak ringkasan spesifik tiap role (misalnya status CV pada `User`, nama & jabatan perusahaan pada `HRD`).

### 4. Encapsulation (*Visibility* UML & Validasi `@property`/`@setter`)
* **Aturan Visibilitas UML–Python di Diagram:**
  * **Public (`+`):** Tanpa garis bawah di depan atau *dunder* konstruktor `__init__` (mis. `+ ubah_profil(...)`).
  * **Protected (`#`):** Satu garis bawah `_nama` (konvensi Python untuk anggota internal kelas/turunan/package, mis. `# _id_pengguna`, `# _tetapkan_id()`, `# _validasi_perusahaan()`).
  * **Private (`-`):** Dua garis bawah `__nama` (*name mangling* Python agar tidak diakses sembarangan dari luar kelas, mis. `- __password_hash`, `- __status`, `- __gaji_min`, `- __report_path`, `- __pengguna_dao`).
* **Contoh nyata menjaga aturan bisnis lewat `@property` & `@setter`:**
  * Di `models/lowongan.py` (`L99-L111`), mengubah `lowongan.gaji_min` atau `lowongan.gaji_max` otomatis melewati `Validator.cek_rentang_gaji()` sehingga gaji tidak boleh negatif dan `gaji_max >= gaji_min`.
  * Di `models/lamaran.py` (`L55-L80`), atribut `__status` bersifat **read-only** (hanya `@property` tanpa `@setter`) sehingga status tidak bisa diubah sembarangan dari luar (`lamaran.status = ...` ditolak Python!). Perubahan hanya sah melalui `ubah_status()` yang mengunci transisi hanya dari `MENUNGGU_REVIEW` ke `DITERIMA`/`DITOLAK`.
  * Di `models/lowongan.py` (`L117-L123`), `tanggal_dibuat` dan `tanggal_tutup` juga *getter-only* (`tanggal_tutup` otomatis diisi `datetime.now()` saat `tutup()` dipanggil di `L148`).

---

## Penjelasan Detail Kelas Domain Model (`models/`)

### 1. Enumerations (`models/enums.py`)
Keempat `Enum` mencegah kesalahan ketik (*typo string*) pada status bisnis:
* `StatusVerifikasi`: `DIAJUKAN`, `DISETUJUI`, `DITOLAK` (untuk `Perusahaan`).
* `StatusLowongan`: `DRAFT`, `TERBUKA`, `DITUTUP` (untuk `Lowongan`).
* `StatusLamaran`: `MENUNGGU_REVIEW`, `DITERIMA`, `DITOLAK` (tepat 3 nilai status untuk `Lamaran`).
* `StatusPengajuan`: `DIAJUKAN`, `DISETUJUI`, `DITOLAK` (untuk `PengajuanPerusahaan`).

### 2. `Pengguna` (`models/pengguna.py` — `«abstract»`)
* **Atribut:** `# _id_pengguna : int`, `# _nama : str`, `# _email : str`, `- __password_hash : str`, `# _status_aktif : bool`.
* **Fungsi & Method Utama:**
  * `+ {static} hash_password(password : str) : str`: Menghasilkan hash SHA-256.
  * `# _get_password_hash() : str` & `# _tetapkan_id(id_baru : int) : None`: Dipakai internal DAO/Service saat membaca/mengisi `lastrowid` dari MySQL tanpa membuka atribut secara publik.
  * `+ «property» id_pengguna()`, `+ «property/setter» nama`, `+ «property/setter» email`, `+ «property» status_aktif()`.
  * `+ ubah_profil()`, `+ ubah_password()`, `+ verifikasi_password()`, `+ aktifkan_akun()`, `+ nonaktifkan_akun()`.
  * `+ «abstract» get_role() : str`, `+ «abstract» tampilkan_dashboard() : None`.

### 3. Empat Subclass Aktor (`User`, `AdminPerusahaan`, `HRD`, `AdminSistem`)
* **`User` (`models/user.py`):** Menambahkan `- __nomor_telepon : str`, `- __alamat : str`, `- __cv_path : str`. Setter `@cv_path.setter` memvalidasi ekstensi wajib `.pdf`, `.doc`, atau `.docx`. Method bisnis: `unggah_cv()`, `cari_lowongan()`, `kirim_lamaran(lowongan)` (menolak bila CV kosong atau lowongan bukan `TERBUKA`), `pantau_lamaran()`, dan `ajukan_perusahaan()`.
* **`AdminPerusahaan` (`models/admin_perusahaan.py`):** Memegang `- __perusahaan : Perusahaan` (relasi 1:1). Method `# _validasi_hrd_milik_perusahaan(hrd)` menjaga agar admin suatu PT tidak bisa mengubah/menonaktifkan HRD PT lain. Method bisnis: `kelola_profil_perusahaan()`, `buat_akun_hrd()` (`«create» HRD` sekaligus menambahkannya ke `Perusahaan`), `ubah_akun_hrd()`, `nonaktifkan_hrd()`.
* **`HRD` (`models/hrd.py`):** Memegang `- __perusahaan : Perusahaan` dan `- __jabatan : str`. Penjaga internal `# _validasi_perusahaan()` mengecek kepemilikan PT, dan `# _validasi_perusahaan_disetujui()` memastikan hanya PT berstatus `DISETUJUI` yang boleh memublikasikan lowongan. Method bisnis: `buat_lowongan()`, `ubah_lowongan()`, `buka_lowongan()`, `tutup_lowongan()`, `review_lamaran()` (mengembalikan `dict` ringkas data pelamar & CV), `putuskan_status()`.
* **`AdminSistem` (`models/admin_sistem.py`):** Mewarisi seluruh atribut `Pengguna` tanpa atribut tambahan. Method bisnis: `verifikasi_pengajuan()`, `kelola_pengguna()` (aktifkan/nonaktifkan akun), `kelola_perusahaan()` (mengubah `status_verifikasi`), dan `pantau_lowongan_global()`. *(Tidak menyediakan penghapusan akun permanen dari model/CLI).*

### 4. Entitas Bisnis (`Perusahaan`, `Lowongan`, `Lamaran`, `PengajuanPerusahaan`)
* **`Perusahaan` (`models/perusahaan.py`):** Menyimpan `__id_perusahaan`, `__nama`, `__alamat`, `__deskripsi`, `__email`, `__status_verifikasi` (`StatusVerifikasi`), `__daftar_hrd : list[HRD]` (mengembalikan salinan list pada getter `daftar_hrd()` demi proteksi enkapsulasi), dan `__daftar_lowongan : list[Lowongan]`. Menyediakan `ubah_profil()`, `tambah_hrd()`, `tambah_lowongan()`.
* **`Lowongan` (`models/lowongan.py`):** Menyimpan identitas lowongan beserta referensi ke `__perusahaan` dan `__dibuat_oleh : HRD`, rentang gaji tervalidasi (`__gaji_min`, `__gaji_max`), `__status` (`StatusLowongan`), serta getter-only `__tanggal_dibuat` dan `__tanggal_tutup`. Method bisnis: `ubah_detail()`, `buka()`, `tutup()`, dan `sesuai_kriteria(kriteria)` untuk pencocokan kata kunci di `posisi`, `deskripsi`, `persyaratan`, dan `lokasi`.
* **`Lamaran` (`models/lamaran.py`):** Menghubungkan `__pelamar : User` dengan `__lowongan : Lowongan`. Selain `__status` (`StatusLamaran`), menyimpan `__catatan_hrd : str` dan `__report_path : str` (divalidasi wajib `.pdf` pada `@report_path.setter`).
  > **Catatan Penting Persistensi `Lamaran`:** `catatan_hrd` **hanya disimpan in-memory** pada objek `Lamaran` untuk dicetak langsung ke dalam Surat Keputusan PDF oleh `ReportGenerator.buat_laporan_keputusan()`, sedangkan `LamaranDAOImpl.update_status()` hanya memperbarui kolom `STATUS` dan `report_path` di tabel `lamaran` MySQL (`dao/lamaran_dao_impl.py` `L161-L167`).
* **`PengajuanPerusahaan` (`models/pengajuan_perusahaan.py`):** Menyimpan snapshot data PT usulan (`__nama_perusahaan`, `__alamat_perusahaan`, `__email_perusahaan`, `__deskripsi_perusahaan`), `__pemohon : User`, `__status : StatusPengajuan`, `__alasan_penolakan`, dan `__diverifikasi_oleh : Optional[AdminSistem]`. Method `setujui(admin)` memvalidasi status masih `DIAJUKAN`, mengisi verifikator, lalu menginstansiasi & mengembalikan objek `Perusahaan` baru berstatus `DISETUJUI`; `tolak(admin, alasan)` mewajibkan alasan tidak kosong.

---

## Penjelasan Detail Service, DAO & Utility Layer (`services/`, `dao/`, `util/`)

### 1. Service Layer (`services/`)
* **`AuthService` (`services/auth_service.py`):** Berasosiasi ke `PenggunaDAO` dan `Session`; bergantung pada `Validator`, `User`, dan `Pengguna`. Mengelola `sign_up()`, `login()`, `logout()`, `ubah_profil_akun()`, `kelola_profil_user()`, `#/+ {static} simpan_file_cv()` (menyalin berkas ke `dokumen/{safe_email}/{safe_nama}{ext}`), dan `unggah_cv_user()`.
* **`LowonganService` (`services/lowongan_service.py`):** Berasosiasi ke `LowonganDAO`. Menjalankan `daftar_lowongan_global()`, `daftar_lowongan_perusahaan()`, `cari_lowongan(kriteria, lokasi, gaji_min)` (memfilter hanya lowongan `TERBUKA` dari perusahaan `DISETUJUI` di `L52-L62`), `buat_lowongan()`, `ubah_lowongan()`, `buka_lowongan()`, `tutup_lowongan()`.
* **`LamaranService` (`services/lamaran_service.py`):** Berasosiasi ke `LowonganDAO` dan `LamaranDAO`; bergantung ke `ReportGenerator`. Menjalankan `ajukan_lamaran()` (validasi CV, status `TERBUKA`, status PT `DISETUJUI`, dan anti-duplikat), `daftar_lamaran_user()`, `detail_lamaran_user()` (mengamankan kepemilikan pelamar), `daftar_lamaran_perusahaan()`, `review_lamaran()`, dan `proses_keputusan()` (urutan: validasi via `HRD.putuskan_status()` -> buat PDF via `ReportGenerator.buat_laporan_keputusan()` -> set `lamaran.report_path` -> `LamaranDAO.update_status()`).
* **`VerifikasiService` (`services/verifikasi_service.py`):** Berasosiasi ke `PerusahaanDAO`, `PenggunaDAO`, dan opsional `LowonganDAO` (`0..1`); bergantung ke `AdminPerusahaan` & `HRD`. Mengelola pengajuan PT, verifikasi & promosi `User -> AdminPerusahaan` (`L95-L108`), pengelolaan status akun pengguna (mencegah menonaktifkan diri sendiri di `L133`), pencabutan status PT yang memicu `tutup_semua_by_perusahaan()` (`L161-L170`), serta pengelolaan HRD (`buat_akun_hrd`, `daftar_hrd_perusahaan`, `# _cari_hrd_perusahaan`, `ubah_jabatan_hrd`, `nonaktifkan_hrd`). *(Pengelolaan akun di layanan ini dibatasi pada aktivasi dan nonaktivasi status akun).*

### 2. DAO Layer (`dao/`) & Strategi Persistensi
* **Pola Interface + Implementasi (`PenggunaDAO <|.. PenggunaDAOImpl`, dst.):** Setiap service hanya memegang antarmuka abstrak `*DAO` (*dependency inversion*). Semua method DAO interface bertipe `«abstract»`, termasuk `LowonganDAO.tutup_semua_by_perusahaan()` dan `PerusahaanDAO.update_status_pengajuan()`.
* **Single Table Inheritance (STI) di `PenggunaDAOImpl`:** Keempat aktor (`User`, `AdminPerusahaan`, `HRD`, `AdminSistem`) disimpan dalam satu tabel `pengguna` (`assets/Query.sql` `L12-L25`) menggunakan kolom diskriminator `role` lewat `# {static} _extract_sti_fields()` dan `# {static} _map_row_to_pengguna()`. Strategi ini membuat promosi `User -> AdminPerusahaan` cukup mengeksekusi `UPDATE pengguna` dengan `id_pengguna` yang sama tanpa memindahkan riwayat lamaran (`dao/pengguna_dao_impl.py` `L233-L250`).
* **Kolaborasi DAO (`LamaranDAOImpl ..> LowonganDAOImpl`):** `LamaranDAOImpl._map_row()` (`L57`) memanggil `LowonganDAOImpl._map_row()` agar tidak menduplikasi kode mapping objek `Perusahaan`, `HRD`, dan `Lowongan` dari hasil `JOIN`.
* **Transaksi Ganda (`PerusahaanDAOImpl.simpan_perusahaan_dan_pengajuan()`):** Menyimpan baris baru di tabel `perusahaan` sekaligus mengupdate status tabel `pengajuan_perusahaan` sebelum `conn.commit()` (`L237-L279`), atau `conn.rollback()` jika gagal.

### 3. Utility Layer (`util/`)
* **`DatabaseConnection` (`util/database_connection.py`):** Menyediakan `+ {static}` konfigurasi `HOST`, `PORT`, `USER`, `PASSWORD`, `DATABASE` dan `+ {static} get_connection()`.
* **`Validator` (`util/validator.py`):** `+ {static} cek_teks()`, `+ {static} cek_email()`, `+ {static} cek_rentang_gaji()`.
* **`Session` (`util/session.py`):** Menyimpan `- __pengguna_aktif : Optional[Pengguna]` dengan `login()`, `logout()`, `is_authenticated()`.
* **`ReportGenerator` (`util/report_generator.py`):** Membentuk PDF resmi A4 dengan kop surat, tabel status keputusan (`DITERIMA`/`DITOLAK`), catatan HRD (*in-memory*), footer halaman, serta QR Code dinamis (`QR_TARGET_URL`) via `reportlab`. Menggunakan `@classmethod` (`buat_laporan_keputusan`, `render_pdf`, `# _format_tanggal_id`, `# _format_tanggal_lamaran`, `# _buat_nomor_surat`) dan `@staticmethod` (`# _escape_html`, `# _draw_footer`). *(QR Code langsung dibentuk dari `QR_TARGET_URL`, tanpa atribut path file media lokal).*
* **`CLITheme`, `_SaranCompleter`, `_SaranAutoSuggest` (`util/cli_theme.py`):** Mengelola antarmuka terminal berbasis Rich & `prompt_toolkit`, pewarnaan peran (`ROLE_HEX`), banner/panel dengan *rotating border gradient* (`PREAUTH_BORDER_HEX = '#304B8E'` + `#FFFFFF` untuk pra-autentikasi, serta `ROLE_HEX[role]` + `#FFFFFF` pasca-login), pembaruan *sparse* khusus border agar input tidak berkedip (`_ekstrak_span_border()`, `_tulis_span_border()`), fallback statis non-interaktif, dan autocomplete saran pencarian lowongan.

---

## Relasi Antarkelas, Multiplicity & Pola Desain Penting

Berikut peta relasi UML pada [`class.drawio`](diagrams/class.drawio) beserta alasan teknis pemilihannya:

1. **Generalization (`Pengguna <|-- User`, `AdminPerusahaan`, `HRD`, `AdminSistem`):** Pewarisan hierarki aktor.
2. **Realization (`*DAO <|.. *DAOImpl`):** Implementasi kontrak abstrak oleh DAO MySQL konkret.
3. **Association Struktural (`-->` / `--`)**:
   * `AdminPerusahaan "1" --> "1" Perusahaan` (`mengelola`): Satu admin PT memegang satu objek perusahaan.
   * `HRD "1" <-- "0..*" Lowongan` (`dibuat_oleh`): Setiap lowongan mencatat tepat 1 `HRD` pembuat (`__dibuat_oleh`).
   * `Lamaran "0..*" --> "1" User` (`pelamar`) & `Lamaran "0..*" --> "1" Lowongan` (`lowongan`): Setiap lamaran dimiliki tepat 1 pelamar dan merujuk tepat 1 lowongan.
   * `PengajuanPerusahaan "0..*" --> "1" User` (`pemohon`) & `PengajuanPerusahaan "0..*" --> "0..1" AdminSistem` (`diverifikasi_oleh`): `AdminSistem` bernilai `0..1` karena saat pengajuan berstatus `DIAJUKAN`, verifikator masih `None`.
   * `*Service --> *DAO` & `AuthService --> Session`: Service menyimpan referensi ke DAO/Session sebagai field privat (`1`, atau `0..1` untuk `VerifikasiService --> LowonganDAO` karena parameter konstruktornya `Optional[LowonganDAO] = None`).
4. **Aggregation (`Perusahaan "1" o-- "0..*" HRD` — *wajib dibedakan dengan Composition!*):**
   * *Alasan:* `Perusahaan` menampung koleksi `__daftar_hrd`, namun objek akun `HRD` juga tetap dapat ada sebagai catatan pengguna mandiri di sistem (bahkan bisa dinonaktifkan sementara oleh `AdminPerusahaan` tanpa menghancurkan eksistensi akun di tabel `pengguna` karena FK `ON DELETE SET NULL`).
5. **Composition (`Perusahaan "1" *-- "0..*" Lowongan`):**
   * *Alasan:* `Lowongan` tidak bermakna tanpa `Perusahaan` induknya; seluruh siklus hidupnya (`buka`, `tutup`, `tutup_semua_by_perusahaan`) terikat erat ke status verifikasi perusahaan pemilik.
6. **Dependency (`..>`) — *Selalu tanpa Multiplicity!*:**
   * `PengajuanPerusahaan ..> Perusahaan : «create» menghasilkan`: **Tanpa multiplicity**, karena `PengajuanPerusahaan` **tidak** menyimpan atribut `Perusahaan`; method `setujui()` hanya menginstansiasi objek `Perusahaan` baru dan mengembalikannya (*factory/creation dependency*).
   * `AdminPerusahaan ..> HRD : «create»`: `buat_akun_hrd()` menginstansiasi `HRD` baru tanpa `AdminPerusahaan` menyimpan koleksi HRD sendiri.
   * Ketergantungan lintas layer lainnya: `AuthService ..> Validator, User, Pengguna`, `LamaranService ..> ReportGenerator`, `VerifikasiService ..> HRD, AdminPerusahaan`, `LamaranDAOImpl ..> LowonganDAOImpl`, `*DAOImpl ..> DatabaseConnection`, `CLITheme ..> _SaranCompleter, _SaranAutoSuggest`, serta model ke `Enum` (`«use»`).

---

## Skenario Nyata Alur Objek & Keterkaitan Antardiagram

Saat dosen meminta demonstrasi *end-to-end*, ikuti keterkaitan keempat diagram melalui satu skenario konkret (**Pelamar Melamar & Menerima PDF Keputusan**):
1. **Di Use Case Diagram ([`useCase.md`](useCase.md)):** `User` menjalankan *Kirim Lamaran Pekerjaan* (precondition: punya CV), lalu `HRD` menjalankan *Review & Putuskan Lamaran* (`«include»` *Buat Laporan Keputusan PDF*).
2. **Di Class Diagram (dokumen ini):** Aksi tersebut melibatkan kolaborasi kelas `User` -> `Lamaran` -> `Lowongan` <- `Perusahaan`, diorkestrasi oleh `LamaranService` menggunakan `LowonganDAO` & `LamaranDAO`, lalu `HRD.putuskan_status()` mengubah `StatusLamaran` menjadi `DITERIMA`, dan `ReportGenerator.buat_laporan_keputusan()` memproduksi PDF.
3. **Di Activity Diagram ([`ActivityDiagram.md`](ActivityDiagram.md)):** Tercermin alur percabangan keputusannya (cek `cv_path` -> cek `TERBUKA` & belum melamar -> cek perusahaan HRD & `MENUNGGU_REVIEW` -> cetak PDF -> simpan MySQL).
4. **Di Sequence Diagram ([`SequenceDiagram.md`](SequenceDiagram.md)):** Tercermin urutan pemanggilan method dari `:MainApp` -> `:LamaranService` -> `:*DAOImpl` -> `:HRD` -> `:Lamaran` -> `:ReportGenerator` -> `:MySQL` hingga pesan balik ke CLI.

---

## Bukti Implementasi Codebase

| Class / Komponen | Path File Relatif | Nomor Baris Aktual | Bagian Kode Relevan | Hubungan Implementasi dengan Class Diagram |
| :--- | :--- | :--- | :--- | :--- |
| **`StatusVerifikasi`, `StatusLowongan`, `StatusLamaran`, `StatusPengajuan`** | `models/enums.py` | `L4-L25` | 4 kelas turunan `Enum` | Membuktikan nilai pasti tiap enum, termasuk 3 nilai `StatusLamaran` |
| **`Pengguna` (`«abstract»`)** | `models/pengguna.py` | `L9-L87` | `ABC`, `# _id_pengguna..`, `- __password_hash`, `@abstractmethod` (`L81-L87`) | Kelas induk abstrak dengan atribut protected/private & 2 method polimorfik |
| **`User`** | `models/user.py` | `L17-L117` | `- __cv_path`, `@cv_path.setter` (`L56-L61`), `kirim_lamaran()` (`L69-L77`), `ajukan_perusahaan()` (`L82-L95`) | Pewarisan `Pengguna`, validasi CV `.pdf/.doc/.docx`, serta pabrik objek `Lamaran` & `PengajuanPerusahaan` |
| **`AdminPerusahaan`** | `models/admin_perusahaan.py` | `L14-L84` | `- __perusahaan`, `_validasi_hrd_milik_perusahaan()` (`L32-L34`), `buat_akun_hrd()` (`L41-L56`) | Relasi 1:1 `Perusahaan -- AdminPerusahaan` dan dependency `«create»` ke `HRD` |
| **`HRD`** | `models/hrd.py` | `L18-L154` | `- __perusahaan`, `- __jabatan`, `_validasi_perusahaan*()` (`L46-L54`), `buat_lowongan()`, `putuskan_status()` | Menegakkan batas akses PT saat membuat/membuka lowongan dan memutus lamaran |
| **`AdminSistem`** | `models/admin_sistem.py` | `L16-L70` | `verifikasi_pengajuan()`, `kelola_pengguna()`, `kelola_perusahaan()`, `pantau_lowongan_global()` | Aktor regulator global; mengembalikan `Optional[Perusahaan]` saat menyetujui pengajuan |
| **`Perusahaan`** | `models/perusahaan.py` | `L13-L107` | `__status_verifikasi`, `__daftar_hrd` (`L31`), `__daftar_lowongan` (`L33`), `tambah_hrd()`, `tambah_lowongan()` | Mengimplementasikan koleksi Aggregation (`HRD`) & Composition (`Lowongan`) |
| **`Lowongan`** | `models/lowongan.py` | `L14-L157` | `Validator.cek_rentang_gaji()` (`L30, L100, L110, L134`), `tanggal_dibuat`/`tanggal_tutup` getter-only (`L117-L123`), `buka()`, `tutup()` | Enkapsulasi rentang gaji & status `DRAFT`/`TERBUKA`/`DITUTUP` |
| **`Lamaran`** | `models/lamaran.py` | `L13-L83` | `__catatan_hrd` (`L32`), `@report_path.setter` (`L67-L72`), `ubah_status()` (`L74-L80`) | Mengunci transisi status akhir dan menyimpan `catatan_hrd` *in-memory* |
| **`PengajuanPerusahaan`** | `models/pengajuan_perusahaan.py` | `L15-L112` | `__deskripsi_perusahaan`, `__diverifikasi_oleh`, `setujui()` (`L89-L105`), `tolak()` (`L107-L112`) | Relasi `pemohon` (`1`), `diverifikasi_oleh` (`0..1`), dan `«create»` `Perusahaan` tanpa atribut simpan |
| **`AuthService`** | `services/auth_service.py` | `L20-L176` | `__pengguna_dao`, `__session`, `sign_up()`, `login()`, `simpan_file_cv()` (`L144-L163`) | Association ke `PenggunaDAO` & `Session`; dependency ke `Validator`, `User`, `Pengguna` |
| **`LowonganService`** | `services/lowongan_service.py` | `L16-L146` | `__lowongan_dao`, `cari_lowongan()` (`L38-L63`), `buat/ubah/buka/tutup_lowongan()` | Association ke `LowonganDAO`; filter lowongan `TERBUKA` & PT `DISETUJUI` |
| **`LamaranService`** | `services/lamaran_service.py` | `L20-L117` | `__lowongan_dao`, `__lamaran_dao`, `ajukan_lamaran()`, `proses_keputusan()` (`L90-L117`) | Association ke kedua DAO + dependency ke `ReportGenerator` |
| **`VerifikasiService`** | `services/verifikasi_service.py` | `L23-L262` | `__perusahaan_dao`, `__pengguna_dao`, `__lowongan_dao` (`Optional`), `proses_verifikasi()`, `ubah_status_perusahaan()` | Promosi `AdminPerusahaan`, pembuatan `HRD`, dan penutupan massal lowongan aktif |
| **`*DAO` (`«abstract»`)** | `dao/pengguna_dao.py`, `dao/perusahaan_dao.py`, `dao/lowongan_dao.py`, `dao/lamaran_dao.py` | `L10-L33` (`pengguna_dao.py`), `L11-L52` (`perusahaan_dao.py`), `L10-L33` (`lowongan_dao.py`), `L10-L37` (`lamaran_dao.py`) | Seluruh method didekorasi `@abstractmethod` | Menjadi kontrak abstrak DAO termasuk `update_status_pengajuan()` & `tutup_semua_by_perusahaan()` |
| **`PenggunaDAOImpl` (STI)** | `dao/pengguna_dao_impl.py` | `L18-L280` | `_SELECT_BASE`, `_extract_sti_fields()` (`L36-L68`), `_map_row_to_pengguna()` (`L70-L133`), `update()` (`L198-L263`) | Realisasi `PenggunaDAO` dengan pola Single Table Inheritance tabel `pengguna` |
| **`PerusahaanDAOImpl`** | `dao/perusahaan_dao_impl.py` | `L19-L307` | `_SELECT_PENGAJUAN`, `_map_*()`, `simpan_perusahaan_dan_pengajuan()` (`L237-L279`) | Realisasi `PerusahaanDAO` + transaksi atomik PT & pengajuan |
| **`LowonganDAOImpl`** | `dao/lowongan_dao_impl.py` | `L16-L194` | `_SELECT_BASE`, `_map_row()` (`L38-L70`), `tutup_semua_by_perusahaan()` (`L173-L194`) | Realisasi `LowonganDAO`; dipakai ulang juga oleh `LamaranDAOImpl` |
| **`LamaranDAOImpl`** | `dao/lamaran_dao_impl.py` | `L15-L176` | `LowonganDAOImpl._map_row()` (`L57`), `cek_sudah_melamar()` (`L117-L129`), `update_status()` (`L157-L176`) | Dependency ke `LowonganDAOImpl` & update selektif `STATUS` dan `report_path` |
| **`DatabaseConnection`, `Session`, `Validator`** | `util/database_connection.py`, `util/session.py`, `util/validator.py` | `L3-L19` (`database_connection.py`), `L9-L24` (`session.py`), `L1-L21` (`validator.py`) | `get_connection()`, `__pengguna_aktif`, `cek_teks()`/`cek_email()`/`cek_rentang_gaji()` | Utilitas koneksi DB, penyimpanan sesi user aktif, dan validasi global |
| **`ReportGenerator`** | `util/report_generator.py` | `L32-L533` | `QR_TARGET_URL`, `_BULAN_ID`, `@classmethod buat_laporan_keputusan()` (`L100-L157`), `render_pdf()` (`L159-L533`) | Pembentuk PDF Surat Keputusan (`reportlab`) & QR Code dinamis (`QR_TARGET_URL`) |
| **`_SaranCompleter`, `_SaranAutoSuggest`, `CLITheme`** | `util/cli_theme.py` | `L42-L84`, `L87-L101`, `L104-L1149` | `ROLE_HEX`, `PREAUTH_BORDER_HEX`, `_ekstrak_span_border()`, `_tulis_span_border()`, `panel_detail()`, `tabel_*()` | Utilitas antarmuka CLI, autocomplete pencarian, dan animasi border gradient per role / pra-auth |

---

## PlantUML Lengkap

Salin salah satu atau kedua blok PlantUML berikut ke **draw.io** melalui **Arrange > Insert > Advanced > PlantUML**.

### 1. PlantUML — Domain Model & Enumerations (`models/`)

```plantuml
@startuml
top to bottom direction
skinparam classAttributeIconSize 0
skinparam nodesep 65
skinparam ranksep 75
skinparam shadowing false

skinparam class {
    BackgroundColor White
    BorderColor DarkSlateGray
    ArrowColor DimGray
    HeaderBackgroundColor LightCyan
}

skinparam enum {
    BackgroundColor Ivory
    BorderColor DarkGoldenRod
}

' ==========================================
' 1. ABSTRACT SUPERCLASS
' ==========================================
abstract class Pengguna {
    # _id_pengguna : int
    # _nama : str
    # _email : str
    - __password_hash : str
    # _status_aktif : bool
    --
    + __init__(id_pengguna : int, nama : str, email : str, password_hash : str, status_aktif : bool = True) : None
    + {static} hash_password(password : str) : str
    # _get_password_hash() : str
    # _tetapkan_id(id_baru : int) : None
    + <<property>> id_pengguna() : int
    + <<property/setter>> nama : str
    + <<property/setter>> email : str
    + <<property>> status_aktif() : bool
    + ubah_profil(nama : str, email : str) : None
    + ubah_password(password_lama : str, password_baru : str) : bool
    + verifikasi_password(password : str) : bool
    + aktifkan_akun() : None
    + nonaktifkan_akun() : None
    + {abstract} get_role() : str
    + {abstract} tampilkan_dashboard() : None
}

' ==========================================
' 2. SUBCLASSES (AKTOR SISTEM)
' ==========================================
class User {
    - __nomor_telepon : str
    - __alamat : str
    - __cv_path : str
    --
    + __init__(id_pengguna : int, nama : str, email : str, password_hash : str, nomor_telepon : str = "", alamat : str = "", cv_path : str = "", status_aktif : bool = True) : None
    + <<property/setter>> nomor_telepon : str
    + <<property/setter>> alamat : str
    + <<property/setter>> cv_path : str
    + unggah_cv(path : str) : None
    + cari_lowongan(kriteria : str) : list<Lowongan>
    + kirim_lamaran(lowongan : Lowongan) : Lamaran
    + pantau_lamaran() : list<Lamaran>
    + ajukan_perusahaan(nama : str, alamat : str, email : str, deskripsi : str) : PengajuanPerusahaan
    + get_role() : str
    + tampilkan_dashboard() : None
}

class AdminPerusahaan {
    - __perusahaan : Perusahaan
    --
    + __init__(id_pengguna : int, nama : str, email : str, password_hash : str, perusahaan : Perusahaan, status_aktif : bool = True) : None
    # _validasi_hrd_milik_perusahaan(hrd : HRD) : None
    + <<property>> perusahaan() : Perusahaan
    + kelola_profil_perusahaan(nama : str, alamat : str, deskripsi : str, email : str) : None
    + buat_akun_hrd(nama : str, email : str, password : str, jabatan : str) : HRD
    + ubah_akun_hrd(hrd : HRD, jabatan : str) : None
    + nonaktifkan_hrd(hrd : HRD) : None
    + get_role() : str
    + tampilkan_dashboard() : None
}

class HRD {
    - __perusahaan : Perusahaan
    - __jabatan : str
    --
    + __init__(id_pengguna : int, nama : str, email : str, password_hash : str, perusahaan : Perusahaan, jabatan : str, status_aktif : bool = True) : None
    # _validasi_perusahaan(perusahaan_target : Perusahaan) : None
    # _validasi_perusahaan_disetujui() : None
    + <<property>> perusahaan() : Perusahaan
    + <<property/setter>> jabatan : str
    + buat_lowongan(posisi : str, deskripsi : str, persyaratan : str, lokasi : str, gaji_min : float, gaji_max : float, langsung_buka : bool = False) : Lowongan
    + ubah_lowongan(lowongan : Lowongan, posisi : str, deskripsi : str, persyaratan : str, lokasi : str, gaji_min : float, gaji_max : float) : None
    + buka_lowongan(lowongan : Lowongan) : None
    + tutup_lowongan(lowongan : Lowongan) : None
    + review_lamaran(lamaran : Lamaran) : dict
    + putuskan_status(lamaran : Lamaran, status : StatusLamaran, catatan : str) : None
    + get_role() : str
    + tampilkan_dashboard() : None
}

class AdminSistem {
    --
    + __init__(id_pengguna : int, nama : str, email : str, password_hash : str, status_aktif : bool = True) : None
    + verifikasi_pengajuan(pengajuan : PengajuanPerusahaan, disetujui : bool, alasan : str) : Optional<Perusahaan>
    + kelola_pengguna(pengguna : Pengguna, status_aktif : bool) : None
    + kelola_perusahaan(perusahaan : Perusahaan, status : StatusVerifikasi) : None
    + pantau_lowongan_global(daftar_lowongan : Optional<list<Lowongan>> = None) : list<Lowongan>
    + get_role() : str
    + tampilkan_dashboard() : None
}

' ==========================================
' 3. DOMAIN ENTITIES
' ==========================================
class PengajuanPerusahaan {
    - __id_pengajuan : int
    - __pemohon : User
    - __nama_perusahaan : str
    - __alamat_perusahaan : str
    - __email_perusahaan : str
    - __deskripsi_perusahaan : str
    - __tanggal_pengajuan : datetime
    - __status : StatusPengajuan
    - __alasan_penolakan : str
    - __diverifikasi_oleh : Optional<AdminSistem>
    --
    + __init__(id_pengajuan : int, pemohon : User, nama_perusahaan : str, alamat_perusahaan : str, email_perusahaan : str, deskripsi_perusahaan : str, tanggal_pengajuan : Optional<datetime> = None, status : StatusPengajuan = StatusPengajuan.DIAJUKAN, alasan_penolakan : str = "", diverifikasi_oleh : Optional<AdminSistem> = None) : None
    # _tetapkan_id(id_baru : int) : None
    + <<property>> id_pengajuan() : int
    + <<property>> pemohon() : User
    + <<property>> nama_perusahaan() : str
    + <<property>> alamat_perusahaan() : str
    + <<property>> email_perusahaan() : str
    + <<property>> deskripsi_perusahaan() : str
    + <<property>> tanggal_pengajuan() : datetime
    + <<property>> status() : StatusPengajuan
    + <<property>> alasan_penolakan() : str
    + <<property>> diverifikasi_oleh() : Optional<AdminSistem>
    + setujui(admin : AdminSistem) : Perusahaan
    + tolak(admin : AdminSistem, alasan : str) : None
}

class Lamaran {
    - __id_lamaran : int
    - __pelamar : User
    - __lowongan : Lowongan
    - __tanggal_lamaran : datetime
    - __status : StatusLamaran
    - __catatan_hrd : str
    - __report_path : str
    --
    + __init__(id_lamaran : int, pelamar : User, lowongan : Lowongan, tanggal_lamaran : Optional<datetime> = None, status : StatusLamaran = StatusLamaran.MENUNGGU_REVIEW, catatan_hrd : str = "", report_path : str = "") : None
    # _tetapkan_id(id_baru : int) : None
    + <<property>> id_lamaran() : int
    + <<property>> pelamar() : User
    + <<property>> lowongan() : Lowongan
    + <<property>> tanggal_lamaran() : datetime
    + <<property>> status() : StatusLamaran
    + <<property>> catatan_hrd() : str
    + <<property/setter>> report_path : str
    + ubah_status(status : StatusLamaran, catatan : str) : None
    + tambah_catatan(catatan : str) : None
}

class Lowongan {
    - __id_lowongan : int
    - __perusahaan : Perusahaan
    - __dibuat_oleh : HRD
    - __posisi : str
    - __deskripsi : str
    - __persyaratan : str
    - __lokasi : str
    - __gaji_min : float
    - __gaji_max : float
    - __status : StatusLowongan
    - __tanggal_dibuat : datetime
    - __tanggal_tutup : Optional<datetime>
    --
    + __init__(id_lowongan : int, perusahaan : Perusahaan, dibuat_oleh : HRD, posisi : str, deskripsi : str, persyaratan : str, lokasi : str, gaji_min : float, gaji_max : float, status : StatusLowongan = StatusLowongan.DRAFT, tanggal_dibuat : Optional<datetime> = None, tanggal_tutup : Optional<datetime> = None) : None
    # _tetapkan_id(id_baru : int) : None
    + <<property>> id_lowongan() : int
    + <<property>> perusahaan() : Perusahaan
    + <<property>> dibuat_oleh() : HRD
    + <<property/setter>> posisi : str
    + <<property/setter>> deskripsi : str
    + <<property/setter>> persyaratan : str
    + <<property/setter>> lokasi : str
    + <<property/setter>> gaji_min : float
    + <<property/setter>> gaji_max : float
    + <<property>> status() : StatusLowongan
    + <<property>> tanggal_dibuat() : datetime
    + <<property>> tanggal_tutup() : Optional<datetime>
    + ubah_detail(posisi : str, deskripsi : str, persyaratan : str, lokasi : str, gaji_min : float, gaji_max : float) : None
    + buka() : None
    + tutup() : None
    + sesuai_kriteria(kriteria : str) : bool
}

class Perusahaan {
    - __id_perusahaan : int
    - __nama : str
    - __alamat : str
    - __deskripsi : str
    - __email : str
    - __status_verifikasi : StatusVerifikasi
    - __daftar_hrd : list<HRD>
    - __daftar_lowongan : list<Lowongan>
    --
    + __init__(id_perusahaan : int, nama : str, alamat : str, deskripsi : str, email : str, status_verifikasi : StatusVerifikasi = StatusVerifikasi.DIAJUKAN) : None
    # _tetapkan_id(id_baru : int) : None
    + <<property>> id_perusahaan() : int
    + <<property/setter>> nama : str
    + <<property/setter>> alamat : str
    + <<property/setter>> deskripsi : str
    + <<property/setter>> email : str
    + <<property/setter>> status_verifikasi : StatusVerifikasi
    + <<property>> daftar_hrd() : list<HRD>
    + <<property>> daftar_lowongan() : list<Lowongan>
    + ubah_profil(nama : str, alamat : str, deskripsi : str, email : str) : None
    + tambah_hrd(hrd : HRD) : None
    + tambah_lowongan(lowongan : Lowongan) : None
}

' ==========================================
' 4. ENUMERATIONS
' ==========================================
enum StatusPengajuan {
    DIAJUKAN
    DISETUJUI
    DITOLAK
}

enum StatusLamaran {
    MENUNGGU_REVIEW
    DITERIMA
    DITOLAK
}

enum StatusLowongan {
    DRAFT
    TERBUKA
    DITUTUP
}

enum StatusVerifikasi {
    DIAJUKAN
    DISETUJUI
    DITOLAK
}

' --- Generalization ---
Pengguna <|-- AdminSistem
Pengguna <|-- User
Pengguna <|-- HRD
Pengguna <|-- AdminPerusahaan

' --- Association ---
PengajuanPerusahaan "0..*" --> "0..1" AdminSistem : diverifikasi_oleh >
PengajuanPerusahaan "0..*" --> "1" User : pemohon >
Lamaran "0..*" --> "1" User : pelamar >
Lamaran "0..*" --> "1" Lowongan : lowongan >
Lowongan "0..*" --> "1" HRD : dibuat_oleh >
AdminPerusahaan "1" --> "1" Perusahaan : mengelola >

' --- Aggregation & Composition ---
Perusahaan "1" o-- "0..*" HRD : memiliki >
Perusahaan "1" *-- "0..*" Lowongan : menyediakan >

' --- Dependency (Tanpa Multiplicity) ---
AdminPerusahaan ..> HRD : <<create>>
PengajuanPerusahaan ..> Perusahaan : <<create>> menghasilkan
PengajuanPerusahaan ..> StatusPengajuan : <<use>>
Lamaran ..> StatusLamaran : <<use>>
Lowongan ..> StatusLowongan : <<use>>
Perusahaan ..> StatusVerifikasi : <<use>>

@enduml
```

### 2. PlantUML — Service, DAO & Utility Layer (`services/`, `dao/`, `util/`)

```plantuml
@startuml
top to bottom direction
skinparam classAttributeIconSize 0
skinparam nodesep 45
skinparam ranksep 60
skinparam shadowing false

skinparam class {
    BackgroundColor White
    BorderColor DarkSlateGray
    ArrowColor DimGray
    HeaderBackgroundColor #F1F5F9
}

package "services" {
    class AuthService {
        - __pengguna_dao : PenggunaDAO
        - __session : Session
        --
        + __init__(pengguna_dao : PenggunaDAO, session : Session) : None
        + sign_up(nama : str, email : str, password : str, konfirmasi_password : Optional<str> = None, nomor_telepon : str = "", alamat : str = "", cv_path : str = "") : tuple<bool, str, Optional<User>>
        + login(email : str, password : str) : tuple<bool, str, Optional<Pengguna>>
        + logout() : None
        + ubah_profil_akun(pengguna : Pengguna, nama : str, email : str) : tuple<bool, str>
        + kelola_profil_user(user : User, nama : str, email : str, nomor_telepon : str, alamat : str, cv_path : str) : tuple<bool, str>
        + {static} simpan_file_cv(user : User, source_path : str, base_dir : str = "dokumen") : str
        + unggah_cv_user(user : User, source_path : str) : tuple<bool, str>
    }

    class LowonganService {
        - __lowongan_dao : LowonganDAO
        --
        + __init__(lowongan_dao : LowonganDAO) : None
        + daftar_lowongan_global(admin : Optional<AdminSistem> = None) : list<Lowongan>
        + daftar_lowongan_perusahaan(hrd : HRD) : list<Lowongan>
        + cari_lowongan(kriteria : str = "", lokasi : str = "", gaji_min : Optional<float> = None) : list<Lowongan>
        + buat_lowongan(hrd : HRD, posisi : str, deskripsi : str, persyaratan : str, lokasi : str, gaji_min : float, gaji_max : float, langsung_buka : bool = True) : tuple<bool, str, Optional<Lowongan>>
        + ubah_lowongan(hrd : HRD, id_lowongan : int, posisi : str, deskripsi : str, persyaratan : str, lokasi : str, gaji_min : float, gaji_max : float) : tuple<bool, str>
        + buka_lowongan(hrd : HRD, id_lowongan : int) : tuple<bool, str>
        + tutup_lowongan(hrd : HRD, id_lowongan : int) : tuple<bool, str>
    }

    class LamaranService {
        - __lowongan_dao : LowonganDAO
        - __lamaran_dao : LamaranDAO
        --
        + __init__(lowongan_dao : LowonganDAO, lamaran_dao : LamaranDAO) : None
        + ajukan_lamaran(user : User, id_lowongan : int) : tuple<bool, str>
        + daftar_lamaran_user(id_user : int) : list<Lamaran>
        + detail_lamaran_user(user : User, id_lamaran : int) : tuple<bool, str, Optional<Lamaran>>
        + daftar_lamaran_perusahaan(hrd : HRD) : list<Lamaran>
        + review_lamaran(hrd : HRD, id_lamaran : int) : tuple<bool, str, Optional<dict>>
        + proses_keputusan(hrd : HRD, id_lamaran : int, status_baru : StatusLamaran, catatan : str, report_dir : str = "report") : tuple<bool, str>
    }

    class VerifikasiService {
        - __perusahaan_dao : PerusahaanDAO
        - __pengguna_dao : PenggunaDAO
        - __lowongan_dao : Optional<LowonganDAO>
        --
        + __init__(perusahaan_dao : PerusahaanDAO, pengguna_dao : PenggunaDAO, lowongan_dao : Optional<LowonganDAO> = None) : None
        + ajukan_perusahaan(user : User, nama : str, alamat : str, email : str, deskripsi : str) : tuple<bool, str>
        + daftar_pengajuan() : list<PengajuanPerusahaan>
        + proses_verifikasi(admin : AdminSistem, id_pengajuan : int, disetujui : bool, alasan : str = "") : tuple<bool, str>
        + daftar_pengguna() : list<Pengguna>
        + ubah_status_pengguna(admin : AdminSistem, id_pengguna : int, status_aktif : bool) : tuple<bool, str>
        + daftar_perusahaan() : list<Perusahaan>
        + ubah_status_perusahaan(admin : AdminSistem, id_perusahaan : int, status : StatusVerifikasi) : tuple<bool, str>
        + kelola_profil_perusahaan(admin_pt : AdminPerusahaan, nama : str, alamat : str, deskripsi : str, email : str) : tuple<bool, str>
        + buat_akun_hrd(admin_pt : AdminPerusahaan, nama : str, email : str, password : str, jabatan : str) : tuple<bool, str, Optional<HRD>>
        + daftar_hrd_perusahaan(admin_pt : AdminPerusahaan) : list<HRD>
        # _cari_hrd_perusahaan(admin_pt : AdminPerusahaan, id_hrd : int) : Optional<HRD>
        + ubah_jabatan_hrd(admin_pt : AdminPerusahaan, id_hrd : int, jabatan : str) : tuple<bool, str>
        + nonaktifkan_hrd(admin_pt : AdminPerusahaan, id_hrd : int) : tuple<bool, str>
    }
}

package "dao" {
    abstract class PenggunaDAO {
        + {abstract} find_by_id(id_pengguna : int) : Optional<Pengguna>
        + {abstract} find_by_email(email : str) : Optional<Pengguna>
        + {abstract} find_all() : list<Pengguna>
        + {abstract} insert(pengguna : Pengguna) : Pengguna
        + {abstract} update(pengguna : Pengguna) : bool
        + {abstract} delete(id_pengguna : int) : bool
    }

    class PenggunaDAOImpl {
        # {static} _SELECT_BASE : str
        - __get_connection : Callable
        --
        + __init__(connection_factory : Callable = DatabaseConnection.get_connection) : None
        # {static} _extract_sti_fields(pengguna : Pengguna) : tuple
        # {static} _map_row_to_pengguna(row : dict) : Pengguna
        + find_by_id(id_pengguna : int) : Optional<Pengguna>
        + find_by_email(email : str) : Optional<Pengguna>
        + find_all() : list<Pengguna>
        + insert(pengguna : Pengguna) : Pengguna
        + update(pengguna : Pengguna) : bool
        + delete(id_pengguna : int) : bool
    }

    abstract class LowonganDAO {
        + {abstract} find_by_id(id_lowongan : int) : Optional<Lowongan>
        + {abstract} find_all() : list<Lowongan>
        + {abstract} find_by_perusahaan(id_perusahaan : int) : list<Lowongan>
        + {abstract} insert(lowongan : Lowongan) : Lowongan
        + {abstract} update(lowongan : Lowongan) : bool
        + {abstract} tutup_semua_by_perusahaan(id_perusahaan : int) : int
    }

    class LowonganDAOImpl {
        # {static} _SELECT_BASE : str
        - __get_connection : Callable
        --
        + __init__(connection_factory : Callable = DatabaseConnection.get_connection) : None
        # {static} _map_row(row : dict) : Lowongan
        + find_by_id(id_lowongan : int) : Optional<Lowongan>
        + find_all() : list<Lowongan>
        + find_by_perusahaan(id_perusahaan : int) : list<Lowongan>
        + insert(lowongan : Lowongan) : Lowongan
        + update(lowongan : Lowongan) : bool
        + tutup_semua_by_perusahaan(id_perusahaan : int) : int
    }

    abstract class LamaranDAO {
        + {abstract} find_by_id(id_lamaran : int) : Optional<Lamaran>
        + {abstract} find_all() : list<Lamaran>
        + {abstract} find_by_user(id_user : int) : list<Lamaran>
        + {abstract} find_by_perusahaan(id_perusahaan : int) : list<Lamaran>
        + {abstract} cek_sudah_melamar(id_user : int, id_lowongan : int) : bool
        + {abstract} insert(lamaran : Lamaran) : Lamaran
        + {abstract} update_status(lamaran : Lamaran) : bool
    }

    class LamaranDAOImpl {
        # {static} _SELECT_BASE : str
        - __get_connection : Callable
        --
        + __init__(connection_factory : Callable = DatabaseConnection.get_connection) : None
        # {static} _map_row(row : dict) : Lamaran
        + find_by_id(id_lamaran : int) : Optional<Lamaran>
        + find_all() : list<Lamaran>
        + find_by_user(id_user : int) : list<Lamaran>
        + find_by_perusahaan(id_perusahaan : int) : list<Lamaran>
        + cek_sudah_melamar(id_user : int, id_lowongan : int) : bool
        + insert(lamaran : Lamaran) : Lamaran
        + update_status(lamaran : Lamaran) : bool
    }

    abstract class PerusahaanDAO {
        + {abstract} find_by_id(id_perusahaan : int) : Optional<Perusahaan>
        + {abstract} find_all() : list<Perusahaan>
        + {abstract} insert_perusahaan(perusahaan : Perusahaan) : Perusahaan
        + {abstract} update_perusahaan(perusahaan : Perusahaan) : bool
        + {abstract} find_pengajuan_by_id(id_pengajuan : int) : Optional<PengajuanPerusahaan>
        + {abstract} find_all_pengajuan() : list<PengajuanPerusahaan>
        + {abstract} ada_pengajuan_pending(id_pemohon : int) : bool
        + {abstract} insert_pengajuan(pengajuan : PengajuanPerusahaan) : PengajuanPerusahaan
        + {abstract} simpan_perusahaan_dan_pengajuan(perusahaan : Perusahaan, pengajuan : PengajuanPerusahaan) : Perusahaan
        + {abstract} update_status_pengajuan(pengajuan : PengajuanPerusahaan) : bool
    }

    class PerusahaanDAOImpl {
        # {static} _SELECT_PENGAJUAN : str
        - __get_connection : Callable
        --
        + __init__(connection_factory : Callable = DatabaseConnection.get_connection) : None
        # {static} _map_perusahaan(row : dict) : Perusahaan
        # {static} _map_pengajuan(row : dict) : PengajuanPerusahaan
        + find_by_id(id_perusahaan : int) : Optional<Perusahaan>
        + find_all() : list<Perusahaan>
        + insert_perusahaan(perusahaan : Perusahaan) : Perusahaan
        + update_perusahaan(perusahaan : Perusahaan) : bool
        + find_pengajuan_by_id(id_pengajuan : int) : Optional<PengajuanPerusahaan>
        + find_all_pengajuan() : list<PengajuanPerusahaan>
        + ada_pengajuan_pending(id_pemohon : int) : bool
        + insert_pengajuan(pengajuan : PengajuanPerusahaan) : PengajuanPerusahaan
        + simpan_perusahaan_dan_pengajuan(perusahaan : Perusahaan, pengajuan : PengajuanPerusahaan) : Perusahaan
        + update_status_pengajuan(pengajuan : PengajuanPerusahaan) : bool
    }
}

package "util" {
    class Session {
        - __pengguna_aktif : Optional<Pengguna>
        --
        + __init__() : None
        + <<property>> pengguna_aktif() : Optional<Pengguna>
        + login(pengguna : Pengguna) : None
        + logout() : None
        + is_authenticated() : bool
    }

    class Validator {
        + {static} cek_teks(nilai : str, nama_field : str = "Input") : str
        + {static} cek_email(email : str) : str
        + {static} cek_rentang_gaji(gaji_min : float, gaji_max : float) : tuple<float, float>
    }

    class DatabaseConnection {
        + {static} HOST : str = "localhost"
        + {static} PORT : int = 3306
        + {static} USER : str = "root"
        + {static} PASSWORD : str = ""
        + {static} DATABASE : str = "get_a_job_db"
        --
        + {static} get_connection()
    }

    class ReportGenerator {
        + {static} QR_TARGET_URL : str
        # {static} _BULAN_ID : tuple
        # {static} _BULAN_ROMAWI : tuple
        --
        + <<classmethod>> buat_laporan_keputusan(lamaran : Lamaran, hrd : HRD, base_dir : str = "report") : str
        + <<classmethod>> render_pdf(nama_file : str, nomor_surat : str, tanggal : str, nama_perusahaan : str, alamat_perusahaan : str, email_hrd : str, nama_pelamar : str, email_pelamar : str, posisi : str, lokasi : str, tanggal_lamaran : str, nama_hrd : str, jabatan_hrd : str, is_approved : bool, alasan : str) : None
        # <<classmethod>> _format_tanggal_id(dt : datetime) : str
        # <<classmethod>> _format_tanggal_lamaran(nilai : datetime | str) : str
        # <<classmethod>> _buat_nomor_surat(id_lamaran : int, dt : datetime) : str
        # {static} _escape_html(teks : str) : str
        # {static} _draw_footer(canvas, doc) : None
    }

    class _SaranCompleter {
        # _daftar_saran : list<tuple<str, str, str>>
        --
        + __init__(daftar_saran : list<tuple<str, str, str>>) : None
        + get_completions(document, complete_event)
    }

    class _SaranAutoSuggest {
        # _daftar_saran : list<tuple<str, str, str>>
        --
        + __init__(daftar_saran : list<tuple<str, str, str>>) : None
        + get_suggestion(buffer, document)
    }

    class CLITheme {
        + {static} RESET, BOLD, DIM : str
        + {static} RED, GREEN, YELLOW, BLUE, MAGENTA, CYAN, WHITE : str
        + {static} ROLE_COLORS : dict
        + {static} ASCII_LOGO : tuple
        + {static} BORDER_COLOR_A : tuple = (89, 181, 247)
        + {static} BORDER_COLOR_B : tuple = (255, 19, 240)
        + {static} PREAUTH_BORDER_HEX : str = "#304B8E"
        + {static} BORDER_WHITE_HEX : str = "#FFFFFF"
        + {static} MENU_POINTER : str = "⚡"
        + {static} ROLE_HEX : dict
        # {static} _BORDER_CHARS : frozenset
        # {static} _ANSI_RE : re.Pattern
        # {static} _rgb_phase : float = 0.0
        # {static} _active_role : str = "GUEST"
        # {static} _next_row : int = 1
        # {static} _anim_box : Optional<dict> = None
        # {static} _anim_regions : list<dict>
        # {static} _anim_lock : threading.Lock
        --
        + <<classmethod>> warna_role(role : str) : str
        # {static} _is_interactive() : bool
        # <<classmethod>> _supports_truecolor() : bool
        # {static} _hex_ke_rgb(hex_color : str) : tuple<int, int, int>
        # <<classmethod>> _border_palette(role : str) : tuple<tuple<int, int, int>, tuple<int, int, int>>
        # <<classmethod>> _render_rgb_logo(phase : float) : str
        + <<classmethod>> ascii_header() : None
        # <<classmethod>> _interpolasi_border(x : int, y : int, lebar : int, phase : float, tinggi : int = 1, role : Optional<str> = None) : tuple<int, int, int>
        # <<classmethod>> _warnai_garis_tabel(raw_lines : list<str>, phase : float, role : Optional<str> = None) : list<str>
        # <<classmethod>> _render_rich_lines(renderable) : list<str>
        # <<classmethod>> _ekstrak_span_border(raw_lines : list<str>) : tuple<int, int, list<tuple<int, int, int, str>>>
        # <<classmethod>> _hitung_baris(teks : str) : int
        # <<classmethod>> _catat_baris(jumlah : int) : None
        # <<classmethod>> _daftarkan_region_border(raw_lines : list<str>, role : str, abs_row : int, lines_below : int = 0) : None
        # {static} _pastikan_vt100() : None
        # {static} _logo_terlihat_di_atas() : bool
        # <<classmethod>> _tulis_span_border(buf : list<str>, reg : dict, phase : float, base_abs_row : Optional<int> = None, total_up : Optional<int> = None, term_rows : int = 40) : bool
        # <<classmethod>> _rainbow_worker(stop_event : threading.Event, interval : float = 0.085, animate_box : bool = True, allow_relative : bool = True) : None
        # <<classmethod>> _jalankan_animasi(animate_box : bool = True, allow_relative : bool = True)
        + <<classmethod>> input(prompt : str = "") : str
        + <<classmethod>> input_dengan_saran(pesan : str, daftar_saran : list<tuple<str, str, str>>, role : str = "GUEST", placeholder : str = "kosongkan = semua") : str
        # {static} _hapus_layar_penuh() : None
        + <<classmethod>> transisi(label : str = "Berpindah menu") : None
        + <<classmethod>> clear(label_transisi : str = "Berpindah menu") : None
        + <<classmethod>> jeda(pesan : str = "Tekan [Enter] untuk kembali...") : None
        + <<classmethod>> banner(judul : str, info_baris : list<str>, role : str = "GUEST") : None
        + <<classmethod>> menu_opsi(nomor : str, teks : str, role : str = "GUEST") : None
        + <<classmethod>> pilih_menu(pesan : str, opsi : list<tuple<str, str>>, role : str = "GUEST", pointer : Optional<str> = None, tampilkan_opsi_fallback : bool = True) : str
        + <<classmethod>> konfirmasi_panah(pesan : str, role : str = "GUEST", default : bool = True, label_ya : str = "Ya", label_tidak : str = "Tidak") : bool
        + <<classmethod>> section(judul : str, role : str = "GUEST", subjudul : str = "") : None
        + <<classmethod>> kartu(judul : str, baris : list<tuple<str, str>>, role : str = "GUEST") : None
        + <<classmethod>> sukses(pesan : str) : None
        + <<classmethod>> gagal(pesan : str) : None
        + <<classmethod>> info(pesan : str) : None
        + <<classmethod>> tampilkan_hasil(ok : bool, pesan : str) : None
        + <<classmethod>> status_badge(status : str) : str
        # {static} _rich_status(status : str) : str
        # <<classmethod>> _tampilkan_tabel(judul : str, kolom : list<dict>, baris_data : list<tuple<str, ...>>, role : Optional<str> = None) : None
        + <<classmethod>> tabel_lowongan(daftar_lowongan : list<Lowongan>, judul : str = "Daftar Lowongan Tersedia", tampilkan_perusahaan : bool = True) : None
        + <<classmethod>> tabel_lamaran_user(daftar_lamaran : list<Lamaran>, judul : str = "Riwayat & Status Lamaran Saya") : None
        + <<classmethod>> tabel_lamaran_hrd(daftar_lamaran : list<Lamaran>, judul : str = "Daftar Lamaran Masuk") : None
        + <<classmethod>> tabel_hrd(daftar_hrd : list, judul : str = "Daftar Akun HRD") : None
        + <<classmethod>> tabel_pengguna(daftar_pengguna : list, judul : str = "Daftar Pengguna Sistem") : None
        + <<classmethod>> tabel_perusahaan(daftar_pt : list, judul : str = "Daftar Perusahaan") : None
        + <<classmethod>> tabel_pengajuan(daftar_pengajuan : list, judul : str = "Daftar Pengajuan Perusahaan") : None
        + <<classmethod>> panel_detail(judul : str, baris : list<tuple<str, str>>, border_style : str = "green", role : Optional<str> = None) : None
    }
}

' Realization DAO
PenggunaDAO <|.. PenggunaDAOImpl
LowonganDAO <|.. LowonganDAOImpl
LamaranDAO <|.. LamaranDAOImpl
PerusahaanDAO <|.. PerusahaanDAOImpl
LamaranDAOImpl ..> LowonganDAOImpl : <<use>> _map_row()

' Service Associations
AuthService --> "1" PenggunaDAO
AuthService --> "1" Session
LowonganService --> "1" LowonganDAO
LamaranService --> "1" LowonganDAO
LamaranService --> "1" LamaranDAO
VerifikasiService --> "1" PerusahaanDAO
VerifikasiService --> "1" PenggunaDAO
VerifikasiService --> "0..1" LowonganDAO

' Dependencies
AuthService ..> Validator : <<use>>
LamaranService ..> ReportGenerator : <<use>> buat_laporan_keputusan()
CLITheme ..> _SaranCompleter : <<use>>
CLITheme ..> _SaranAutoSuggest : <<use>>
PenggunaDAOImpl ..> DatabaseConnection : <<use>>
LowonganDAOImpl ..> DatabaseConnection : <<use>>
LamaranDAOImpl ..> DatabaseConnection : <<use>>
PerusahaanDAOImpl ..> DatabaseConnection : <<use>>
@enduml
```

---

## Panduan Cepat Presentasi & Tanya Jawab Dosen

### Kartu Hafalan Cepat Saat Demo
1. **Enkapsulasi terkuat di model:** `Lamaran.status` dan `Lowongan.tanggal_dibuat`/`tanggal_tutup` hanya punya `@property` (tanpa `@setter`), sedangkan `gaji_min`/`gaji_max`/`cv_path`/`email` memakai `@setter` tervalidasi lewat `Validator`.
2. **Alasan STI (`PenggunaDAOImpl`):** 4 peran digabung pada 1 tabel `pengguna` dengan kolom `role`, sehingga promosi `User` menjadi `AdminPerusahaan` cukup 1 query `UPDATE pengguna` tanpa memutus FK lamaran yang sudah ada.
3. **Alasan `PengajuanPerusahaan ..> Perusahaan` putus-putus (`«create»`) tanpa multiplicity:** Karena `PengajuanPerusahaan` tidak menyimpan atribut `Perusahaan`; hanya `setujui()` yang menciptakan instans baru lalu diserahkan ke `PerusahaanDAOImpl`.

### Simulasi Tanya Jawab Dosen
* **Q: Kenapa `Perusahaan -> Lowongan` memakai Composition (`*--`), sedangkan `Perusahaan -> HRD` memakai Aggregation (`o--`)?**
  **A:** `Lowongan` hanya ada di bawah konteks sebuah `Perusahaan` dan langsung ditutup massal bila status perusahaan dicabut (`tutup_semua_by_perusahaan()`). Sebaliknya `HRD` adalah entitas akun turunan `Pengguna` yang tercatat di tabel `pengguna`; jika perusahaan terhapus pun FK di `assets/Query.sql` (`L24`) diset `ON DELETE SET NULL`.
* **Q: Mengapa atribut `catatan_hrd` tidak disimpan di kolom tabel `lamaran`?**
  **A:** Pada skema `assets/Query.sql` (`L62-L72`), tabel `lamaran` hanya menyimpan `STATUS` dan `report_path`. Nilai `__catatan_hrd` ditahan sementara di memori saat `HRD.putuskan_status()` dijalankan, lalu langsung dirender permanen ke dalam file Surat Keputusan PDF oleh `ReportGenerator.buat_laporan_keputusan()` (`util/report_generator.py` `L127-L155`).
* **Q: Bagaimana polimorfisme bekerja saat login di Python?**
  **A:** `PenggunaDAOImpl._map_row_to_pengguna()` (`dao/pengguna_dao_impl.py` `L70-L133`) mengembalikan objek konkret (`User`, `AdminPerusahaan`, `HRD`, atau `AdminSistem`) bertipe return kontrak `Optional[Pengguna]`. Di `main.py`, pemanggilan `pengguna.get_role()` dan `pengguna.tampilkan_dashboard()` otomatis menjalankan implementasi kelas turunan tanpa perlu logika cabang terpisah di dalam `Pengguna`.
* **Q: Kenapa di layer Service tidak ada SQL sama sekali?**
  **A:** Sesuai prinsip pemisahan tanggung jawab (*Layered Architecture* + *DAO Pattern*), `services/*_service.py` hanya bergantung pada antarmuka abstrak `*DAO` (`dao/*_dao.py`) untuk menjalankan aturan bisnis dan menangani error, sedangkan query MySQL terisolasi di `dao/*_dao_impl.py`.
