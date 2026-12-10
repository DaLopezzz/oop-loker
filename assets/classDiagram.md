# GET A JOB - Class Diagram

## Deskripsi & Ruang Lingkup

**Class Diagram** ini menggambarkan struktur statis implementasi aktual sistem **GET A JOB** pada seluruh paket inti:
1. **Domain Model (`models/`):** Kelas abstrak `Pengguna`, empat subclass aktor (`User`, `AdminPerusahaan`, `HRD`, `AdminSistem`), entitas domain (`Perusahaan`, `Lowongan`, `Lamaran`, `PengajuanPerusahaan`), serta enumerasi status (`enums.py`).
2. **Service, DAO & Utility Layer (`services/`, `dao/`, `util/`):** Lapisan orkestrasi layanan (`AuthService`, `LowonganService`, `LamaranService`, `VerifikasiService`), kontrak serta implementasi akses database MySQL (`*DAO` / `*DAOImpl`), dan utilitas (`ReportGenerator`, `Validator`, `Session`, `DatabaseConnection`, `CLITheme`).

---

## Standar Presisi Tipe Data (UML – Python – MySQL)

Seluruh tipe data pada diagram menggunakan *type hinting* Python yang presisi dan selaras dengan skema tabel MySQL pada [`assets/Query.sql`](Query.sql):

| Tipe pada Diagram | Tipe Python | Padanan Kolom MySQL | Keterangan |
| :--- | :--- | :--- | :--- |
| `int` | `int` | `INT AUTO_INCREMENT` | Primary Key & Foreign Key |
| `str` | `str` | `VARCHAR` / `TEXT` | Identitas teks, email, deskripsi, `cv_path`, `report_path` |
| `float` | `float` | `DECIMAL(12, 2)` | Nominal gaji (`gaji_min`, `gaji_max`), wajib $\ge 0.0$ |
| `bool` | `bool` | `TINYINT(1)` | Status aktif/nonaktif akun |
| `datetime` | `datetime.datetime` | `DATETIME` | Waktu pembuatan lowongan, lamaran, dan pengajuan |
| `StatusVerifikasi` | `Enum` | `ENUM(...)` | `DIAJUKAN`, `DISETUJUI`, `DITOLAK` |
| `StatusLowongan` | `Enum` | `ENUM(...)` | `DRAFT`, `TERBUKA`, `DITUTUP` |
| `StatusLamaran` | `Enum` | `ENUM(...)` | `MENUNGGU_REVIEW`, `DITERIMA`, `DITOLAK` |
| `StatusPengajuan` | `Enum` | `ENUM(...)` | `DIAJUKAN`, `DISETUJUI`, `DITOLAK` |
| `list<T>` | `list[T]` | Relasi One-to-Many | Koleksi objek anak (mis. `list[HRD]`, `list[Lowongan]`) |
| `Optional<T>` | `Optional[T]` | `NULLABLE FK / Column` | Referensi objek yang dapat bernilai `None` |

---

## Penerapan 4 Pilar OOP & Enkapsulasi

### 1. Abstraction & Inheritance
* **`Pengguna`** didefinisikan sebagai **Abstract Base Class (`ABC`)** menggunakan modul `abc`, sehingga tidak dapat diinstansiasi secara langsung.
* Keempat kelas aktor (**`User`**, **`AdminPerusahaan`**, **`HRD`**, **`AdminSistem`**) mewarisi atribut dan perilaku dasar dari `Pengguna` menggunakan `super().__init__(...)`.
* Kontrak akses data didefinisikan sebagai *abstract base class* (`PenggunaDAO`, `PerusahaanDAO`, `LowonganDAO`, `LamaranDAO`) dan diimplementasikan oleh kelas `*_dao_impl.py`.

### 2. Polymorphism
* `Pengguna` mendeklarasikan dua *abstract method* (`@abstractmethod`): `get_role() : str` dan `tampilkan_dashboard() : None`.
* Masing-masing subclass melakukan *method overriding* dengan *signature* yang identik tetapi menghasilkan peran dan tampilan menu dashboard CLI yang berbeda.
* Pemanggilan dinamis terjadi di [`main.py`](../main.py) (pemilihan dashboard & `pengguna.tampilkan_dashboard()`) serta [`util/cli_theme.py`](../util/cli_theme.py) melalui `CLITheme.warna_role(pengguna.get_role())` untuk pewarnaan banner dan menu sesuai peran aktif.

### 3. Encapsulation (Konvensi Python & `@property`)
* **Protected (`#` $\rightarrow$ `_atribut` / `_method`):** Diterapkan pada atribut `Pengguna` (`_id_pengguna`, `_nama`, `_email`, `_status_aktif`) serta helper internal seperti `_tetapkan_id()`, `_get_password_hash()`, `_validasi_hrd_milik_perusahaan()` (`AdminPerusahaan`), serta `_validasi_perusahaan()` dan `_validasi_perusahaan_disetujui()` (`HRD`).
* **Private (`-` $\rightarrow$ `__atribut`):** Diterapkan pada data kredensial (`__password_hash`), seluruh atribut entitas domain (`__cv_path`, `__gaji_min`, `__gaji_max`, `__status`, `__report_path`, `__catatan_hrd`, `__perusahaan`), serta dependensi internal pada `services/` dan `dao/`.
* **Getter & Setter Tervalidasi (`@property` & `@setter`):**
  * **`Pengguna`:** Setter `nama` & `email` memvalidasi teks dan format email via `Validator.cek_teks()` dan `Validator.cek_email()`; `__password_hash` tidak memiliki setter publik dan hanya dapat diubah melalui `ubah_password()` (min. 6 karakter).
  * **`User`:** Setter `cv_path` memastikan path CV tidak kosong dan berekstensi `.pdf`, `.doc`, atau `.docx`; saat diunggah melalui `AuthService.simpan_file_cv()`, berkas disalin ke `dokumen/{safe_email}/{safe_nama}{ext}`.
  * **`Perusahaan` & `PengajuanPerusahaan`:** Setter `nama`, `alamat`, `deskripsi`, `email` tervalidasi via `Validator`; `PengajuanPerusahaan.tolak()` memvalidasi alasan penolakan tidak boleh kosong melalui `Validator.cek_teks()`.
  * **`Lowongan`:** Setter `gaji_min`, `gaji_max`, dan `ubah_detail()` memvalidasi via `Validator.cek_rentang_gaji()` bahwa gaji tidak bernilai negatif dan `gaji_max >= gaji_min`.
  * **`Lamaran`:** Atribut `__status` bersifat *read-only* dari luar dan hanya berubah melalui `ubah_status()` yang mengunci transisi dari `MENUNGGU_REVIEW` ke `DITERIMA` atau `DITOLAK`. Setter `report_path` memvalidasi ekstensi `.pdf`.
    > **Catatan Persistensi `Lamaran`:** `LamaranDAOImpl` menyimpan kolom `STATUS` dan `report_path` ke tabel `lamaran` di MySQL. Atribut `catatan_hrd` hanya disimpan di memori pada objek `Lamaran` untuk dicetak ke dalam PDF oleh `ReportGenerator.buat_laporan_keputusan()` dan tidak disimpan ke kolom database oleh `LamaranDAOImpl`.

---

## Struktur Class Domain Model (`models/`)

### 1. Enum (`models/enums.py`)
* **`StatusVerifikasi`:** `DIAJUKAN`, `DISETUJUI`, `DITOLAK`
* **`StatusLowongan`:** `DRAFT`, `TERBUKA`, `DITUTUP`
* **`StatusLamaran`:** `MENUNGGU_REVIEW`, `DITERIMA`, `DITOLAK`
* **`StatusPengajuan`:** `DIAJUKAN`, `DISETUJUI`, `DITOLAK`

### 2. Pengguna (`models/pengguna.py` — Abstract Superclass)
* **Atribut:**
  * `# _id_pengguna : int`
  * `# _nama : str`
  * `# _email : str`
  * `- __password_hash : str`
  * `# _status_aktif : bool`
* **Method:**
  * `+ {static} hash_password(password : str) : str`
  * `# _get_password_hash() : str`
  * `# _tetapkan_id(id_baru : int) : None`
  * `+ <<property>> id_pengguna() : int`
  * `+ <<property>> nama() : str`
  * `+ <<setter>> nama(nilai : str) : None`
  * `+ <<property>> email() : str`
  * `+ <<setter>> email(nilai : str) : None`
  * `+ <<property>> status_aktif() : bool`
  * `+ ubah_profil(nama : str, email : str) : None`
  * `+ ubah_password(password_lama : str, password_baru : str) : bool`
  * `+ verifikasi_password(password : str) : bool`
  * `+ aktifkan_akun() : None`
  * `+ nonaktifkan_akun() : None`
  * `+ {abstract} get_role() : str`
  * `+ {abstract} tampilkan_dashboard() : None`

### 3. User (`models/user.py`)
* **Atribut:**
  * `- __nomor_telepon : str`
  * `- __alamat : str`
  * `- __cv_path : str`
* **Method:**
  * `+ <<property>> nomor_telepon() : str`
  * `+ <<setter>> nomor_telepon(nilai : str) : None`
  * `+ <<property>> alamat() : str`
  * `+ <<setter>> alamat(nilai : str) : None`
  * `+ <<property>> cv_path() : str`
  * `+ <<setter>> cv_path(nilai : str) : None`
  * `+ unggah_cv(path : str) : None`
  * `+ cari_lowongan(kriteria : str) : list<Lowongan>`
  * `+ kirim_lamaran(lowongan : Lowongan) : Lamaran`
  * `+ pantau_lamaran() : list<Lamaran>`
  * `+ ajukan_perusahaan(nama : str, alamat : str, email : str, deskripsi : str) : PengajuanPerusahaan`
  * `+ get_role() : str` *(override)*
  * `+ tampilkan_dashboard() : None` *(override)*

### 4. AdminPerusahaan (`models/admin_perusahaan.py`)
* **Atribut:**
  * `- __perusahaan : Perusahaan`
* **Method:**
  * `# _validasi_hrd_milik_perusahaan(hrd : HRD) : None`
  * `+ <<property>> perusahaan() : Perusahaan`
  * `+ kelola_profil_perusahaan(nama : str, alamat : str, deskripsi : str, email : str) : None`
  * `+ buat_akun_hrd(nama : str, email : str, password : str, jabatan : str) : HRD`
  * `+ ubah_akun_hrd(hrd : HRD, jabatan : str) : None`
  * `+ nonaktifkan_hrd(hrd : HRD) : None`
  * `+ get_role() : str` *(override)*
  * `+ tampilkan_dashboard() : None` *(override)*

### 5. HRD (`models/hrd.py`)
* **Atribut:**
  * `- __perusahaan : Perusahaan`
  * `- __jabatan : str`
* **Method:**
  * `# _validasi_perusahaan(perusahaan_target : Perusahaan) : None`
  * `# _validasi_perusahaan_disetujui() : None`
  * `+ <<property>> perusahaan() : Perusahaan`
  * `+ <<property>> jabatan() : str`
  * `+ <<setter>> jabatan(nilai : str) : None`
  * `+ buat_lowongan(posisi : str, deskripsi : str, persyaratan : str, lokasi : str, gaji_min : float, gaji_max : float, langsung_buka : bool = False) : Lowongan`
  * `+ ubah_lowongan(lowongan : Lowongan, posisi : str, deskripsi : str, persyaratan : str, lokasi : str, gaji_min : float, gaji_max : float) : None`
  * `+ buka_lowongan(lowongan : Lowongan) : None`
  * `+ tutup_lowongan(lowongan : Lowongan) : None`
  * `+ review_lamaran(lamaran : Lamaran) : dict`
  * `+ putuskan_status(lamaran : Lamaran, status : StatusLamaran, catatan : str) : None`
  * `+ get_role() : str` *(override)*
  * `+ tampilkan_dashboard() : None` *(override)*

### 6. AdminSistem (`models/admin_sistem.py`)
* **Atribut:** *(Menggunakan atribut warisan dari `Pengguna`)*
* **Method:**
  * `+ verifikasi_pengajuan(pengajuan : PengajuanPerusahaan, disetujui : bool, alasan : str) : Optional<Perusahaan>`
  * `+ kelola_pengguna(pengguna : Pengguna, status_aktif : bool) : None`
  * `+ kelola_perusahaan(perusahaan : Perusahaan, status : StatusVerifikasi) : None`
  * `+ pantau_lowongan_global(daftar_lowongan : Optional<list<Lowongan>> = None) : list<Lowongan>`
  * `+ get_role() : str` *(override)*
  * `+ tampilkan_dashboard() : None` *(override)*

### 7. Perusahaan (`models/perusahaan.py`)
* **Atribut:**
  * `- __id_perusahaan : int`
  * `- __nama : str`
  * `- __alamat : str`
  * `- __deskripsi : str`
  * `- __email : str`
  * `- __status_verifikasi : StatusVerifikasi`
  * `- __daftar_hrd : list<HRD>`
  * `- __daftar_lowongan : list<Lowongan>`
* **Method:**
  * `# _tetapkan_id(id_baru : int) : None`
  * `+ <<property>> id_perusahaan() : int`
  * `+ <<property>> nama() : str`
  * `+ <<setter>> nama(nilai : str) : None`
  * `+ <<property>> alamat() : str`
  * `+ <<setter>> alamat(nilai : str) : None`
  * `+ <<property>> deskripsi() : str`
  * `+ <<setter>> deskripsi(nilai : str) : None`
  * `+ <<property>> email() : str`
  * `+ <<setter>> email(nilai : str) : None`
  * `+ <<property>> status_verifikasi() : StatusVerifikasi`
  * `+ <<setter>> status_verifikasi(nilai : StatusVerifikasi) : None`
  * `+ <<property>> daftar_hrd() : list<HRD>`
  * `+ <<property>> daftar_lowongan() : list<Lowongan>`
  * `+ ubah_profil(nama : str, alamat : str, deskripsi : str, email : str) : None`
  * `+ tambah_hrd(hrd : HRD) : None`
  * `+ tambah_lowongan(lowongan : Lowongan) : None`

### 8. Lowongan (`models/lowongan.py`)
* **Atribut:**
  * `- __id_lowongan : int`
  * `- __perusahaan : Perusahaan`
  * `- __dibuat_oleh : HRD`
  * `- __posisi : str`
  * `- __deskripsi : str`
  * `- __persyaratan : str`
  * `- __lokasi : str`
  * `- __gaji_min : float`
  * `- __gaji_max : float`
  * `- __status : StatusLowongan`
  * `- __tanggal_dibuat : datetime`
  * `- __tanggal_tutup : Optional<datetime>`
* **Method:**
  * `# _tetapkan_id(id_baru : int) : None`
  * `+ <<property>> id_lowongan() : int`
  * `+ <<property>> perusahaan() : Perusahaan`
  * `+ <<property>> dibuat_oleh() : HRD`
  * `+ <<property>> posisi() : str`
  * `+ <<setter>> posisi(nilai : str) : None`
  * `+ <<property>> deskripsi() : str`
  * `+ <<setter>> deskripsi(nilai : str) : None`
  * `+ <<property>> persyaratan() : str`
  * `+ <<setter>> persyaratan(nilai : str) : None`
  * `+ <<property>> lokasi() : str`
  * `+ <<setter>> lokasi(nilai : str) : None`
  * `+ <<property>> gaji_min() : float`
  * `+ <<setter>> gaji_min(nilai : float) : None`
  * `+ <<property>> gaji_max() : float`
  * `+ <<setter>> gaji_max(nilai : float) : None`
  * `+ <<property>> status() : StatusLowongan`
  * `+ <<property>> tanggal_dibuat() : datetime`
  * `+ <<property>> tanggal_tutup() : Optional<datetime>`
  * `+ ubah_detail(posisi : str, deskripsi : str, persyaratan : str, lokasi : str, gaji_min : float, gaji_max : float) : None`
  * `+ buka() : None`
  * `+ tutup() : None`
  * `+ sesuai_kriteria(kriteria : str) : bool`

### 9. Lamaran (`models/lamaran.py`)
* **Atribut:**
  * `- __id_lamaran : int`
  * `- __pelamar : User`
  * `- __lowongan : Lowongan`
  * `- __tanggal_lamaran : datetime`
  * `- __status : StatusLamaran`
  * `- __catatan_hrd : str`
  * `- __report_path : str`
* **Method:**
  * `# _tetapkan_id(id_baru : int) : None`
  * `+ <<property>> id_lamaran() : int`
  * `+ <<property>> pelamar() : User`
  * `+ <<property>> lowongan() : Lowongan`
  * `+ <<property>> tanggal_lamaran() : datetime`
  * `+ <<property>> status() : StatusLamaran`
  * `+ <<property>> catatan_hrd() : str`
  * `+ <<property>> report_path() : str`
  * `+ <<setter>> report_path(nilai : str) : None`
  * `+ ubah_status(status : StatusLamaran, catatan : str) : None`
  * `+ tambah_catatan(catatan : str) : None`

### 10. PengajuanPerusahaan (`models/pengajuan_perusahaan.py`)
* **Atribut:**
  * `- __id_pengajuan : int`
  * `- __pemohon : User`
  * `- __nama_perusahaan : str`
  * `- __alamat_perusahaan : str`
  * `- __email_perusahaan : str`
  * `- __deskripsi_perusahaan : str`
  * `- __tanggal_pengajuan : datetime`
  * `- __status : StatusPengajuan`
  * `- __alasan_penolakan : str`
  * `- __diverifikasi_oleh : Optional<AdminSistem>`
* **Method:**
  * `# _tetapkan_id(id_baru : int) : None`
  * `+ <<property>> id_pengajuan() : int`
  * `+ <<property>> pemohon() : User`
  * `+ <<property>> nama_perusahaan() : str`
  * `+ <<property>> alamat_perusahaan() : str`
  * `+ <<property>> email_perusahaan() : str`
  * `+ <<property>> deskripsi_perusahaan() : str`
  * `+ <<property>> tanggal_pengajuan() : datetime`
  * `+ <<property>> status() : StatusPengajuan`
  * `+ <<property>> alasan_penolakan() : str`
  * `+ <<property>> diverifikasi_oleh() : Optional<AdminSistem>`
  * `+ setujui(admin : AdminSistem) : Perusahaan`
  * `+ tolak(admin : AdminSistem, alasan : str) : None`

---

## Relasi Antarclass & Multiplicity (Domain Model)

1. **`Pengguna <|-- User`, `AdminPerusahaan`, `HRD`, `AdminSistem` (*Generalization*):** Keempat aktor mewarisi kontrak atribut dan method dari kelas induk abstrak `Pengguna`.
2. **`Perusahaan "1" -- "1" AdminPerusahaan` (*Association*):** Satu perusahaan dikelola oleh akun `AdminPerusahaan` terkait (`AdminPerusahaan.__perusahaan`).
3. **`Perusahaan "1" o-- "0..*" HRD` (*Aggregation*):** Satu perusahaan memiliki nol hingga banyak `HRD`; saat `Perusahaan` pertama kali disetujui, daftar `HRD` dimulai dari kosong (`[]`) hingga `AdminPerusahaan` membuat akun `HRD`.
4. **`Perusahaan "1" *-- "0..*" Lowongan` (*Composition*):** Satu perusahaan menyediakan nol hingga banyak `Lowongan`.
5. **`HRD "1" -- "0..*" Lowongan` (*Association*):** Satu `HRD` membuat dan mengelola nol hingga banyak `Lowongan` di perusahaannya (`Lowongan.__dibuat_oleh`).
6. **`User "1" -- "0..*" Lamaran` (*Association*):** Satu `User` dapat mengajukan nol hingga banyak `Lamaran` (`Lamaran.__pelamar`).
7. **`Lowongan "1" -- "0..*" Lamaran` (*Association*):** Satu `Lowongan` dapat menerima nol hingga banyak `Lamaran` (`Lamaran.__lowongan`).
8. **`User "1" -- "0..*" PengajuanPerusahaan` (*Association*):** Satu `User` dapat memiliki riwayat nol hingga banyak `PengajuanPerusahaan` (`PengajuanPerusahaan.__pemohon`), namun dibatasi maksimal **1 pengajuan aktif berstatus `DIAJUKAN`** pada satu waktu dan tidak boleh diajukan lagi setelah dipromosikan menjadi `AdminPerusahaan` agar relasi 1:1 `Perusahaan -- AdminPerusahaan` tidak bertabrakan.
9. **`AdminSistem "0..1" -- "0..*" PengajuanPerusahaan` (*Association*):** `AdminSistem` memverifikasi `PengajuanPerusahaan` (`__diverifikasi_oleh` bernilai `None` saat masih `DIAJUKAN`).
10. **`PengajuanPerusahaan "0..1" ..> "0..1" Perusahaan` (*Dependency / Creation*):** Saat `PengajuanPerusahaan.setujui(admin)` dijalankan, method tersebut mengembalikan instans `Perusahaan` baru berstatus `DISETUJUI`.

---

## PlantUML — Domain Model (`models/`)

Salin kode PlantUML berikut ke **draw.io** melalui menu **Arrange > Insert > Advanced > PlantUML**:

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
    + {static} hash_password(password : str) : str
    # _get_password_hash() : str
    # _tetapkan_id(id_baru : int) : None
    + <<property>> id_pengguna() : int
    + <<property>> nama() : str
    + <<setter>> nama(nilai : str) : None
    + <<property>> email() : str
    + <<setter>> email(nilai : str) : None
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
class AdminSistem {
    --
    + verifikasi_pengajuan(pengajuan : PengajuanPerusahaan, disetujui : bool, alasan : str) : Optional<Perusahaan>
    + kelola_pengguna(pengguna : Pengguna, status_aktif : bool) : None
    + kelola_perusahaan(perusahaan : Perusahaan, status : StatusVerifikasi) : None
    + pantau_lowongan_global(daftar_lowongan : Optional<list<Lowongan>> = None) : list<Lowongan>
    + get_role() : str
    + tampilkan_dashboard() : None
}

class User {
    - __nomor_telepon : str
    - __alamat : str
    - __cv_path : str
    --
    + <<property>> nomor_telepon() : str
    + <<setter>> nomor_telepon(nilai : str) : None
    + <<property>> alamat() : str
    + <<setter>> alamat(nilai : str) : None
    + <<property>> cv_path() : str
    + <<setter>> cv_path(nilai : str) : None
    + unggah_cv(path : str) : None
    + cari_lowongan(kriteria : str) : list<Lowongan>
    + kirim_lamaran(lowongan : Lowongan) : Lamaran
    + pantau_lamaran() : list<Lamaran>
    + ajukan_perusahaan(nama : str, alamat : str, email : str, deskripsi : str) : PengajuanPerusahaan
    + get_role() : str
    + tampilkan_dashboard() : None
}

class HRD {
    - __perusahaan : Perusahaan
    - __jabatan : str
    --
    # _validasi_perusahaan(perusahaan_target : Perusahaan) : None
    # _validasi_perusahaan_disetujui() : None
    + <<property>> perusahaan() : Perusahaan
    + <<property>> jabatan() : str
    + <<setter>> jabatan(nilai : str) : None
    + buat_lowongan(posisi : str, deskripsi : str, persyaratan : str, lokasi : str, gaji_min : float, gaji_max : float, langsung_buka : bool = False) : Lowongan
    + ubah_lowongan(lowongan : Lowongan, posisi : str, deskripsi : str, persyaratan : str, lokasi : str, gaji_min : float, gaji_max : float) : None
    + buka_lowongan(lowongan : Lowongan) : None
    + tutup_lowongan(lowongan : Lowongan) : None
    + review_lamaran(lamaran : Lamaran) : dict
    + putuskan_status(lamaran : Lamaran, status : StatusLamaran, catatan : str) : None
    + get_role() : str
    + tampilkan_dashboard() : None
}

class AdminPerusahaan {
    - __perusahaan : Perusahaan
    --
    # _validasi_hrd_milik_perusahaan(hrd : HRD) : None
    + <<property>> perusahaan() : Perusahaan
    + kelola_profil_perusahaan(nama : str, alamat : str, deskripsi : str, email : str) : None
    + buat_akun_hrd(nama : str, email : str, password : str, jabatan : str) : HRD
    + ubah_akun_hrd(hrd : HRD, jabatan : str) : None
    + nonaktifkan_hrd(hrd : HRD) : None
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
    # _tetapkan_id(id_baru : int) : None
    + <<property>> id_lamaran() : int
    + <<property>> pelamar() : User
    + <<property>> lowongan() : Lowongan
    + <<property>> tanggal_lamaran() : datetime
    + <<property>> status() : StatusLamaran
    + <<property>> catatan_hrd() : str
    + <<property>> report_path() : str
    + <<setter>> report_path(nilai : str) : None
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
    # _tetapkan_id(id_baru : int) : None
    + <<property>> id_lowongan() : int
    + <<property>> perusahaan() : Perusahaan
    + <<property>> dibuat_oleh() : HRD
    + <<property>> posisi() : str
    + <<setter>> posisi(nilai : str) : None
    + <<property>> deskripsi() : str
    + <<setter>> deskripsi(nilai : str) : None
    + <<property>> persyaratan() : str
    + <<setter>> persyaratan(nilai : str) : None
    + <<property>> lokasi() : str
    + <<setter>> lokasi(nilai : str) : None
    + <<property>> gaji_min() : float
    + <<setter>> gaji_min(nilai : float) : None
    + <<property>> gaji_max() : float
    + <<setter>> gaji_max(nilai : float) : None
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
    # _tetapkan_id(id_baru : int) : None
    + <<property>> id_perusahaan() : int
    + <<property>> nama() : str
    + <<setter>> nama(nilai : str) : None
    + <<property>> alamat() : str
    + <<setter>> alamat(nilai : str) : None
    + <<property>> deskripsi() : str
    + <<setter>> deskripsi(nilai : str) : None
    + <<property>> email() : str
    + <<setter>> email(nilai : str) : None
    + <<property>> status_verifikasi() : StatusVerifikasi
    + <<setter>> status_verifikasi(nilai : StatusVerifikasi) : None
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

' ==========================================
' 5. RELASI ANTAR CLASS & MULTIPLICITY
' ==========================================

' --- Generalization (Inheritance) ---
Pengguna <|-- AdminSistem
Pengguna <|-- User
Pengguna <|-- HRD
Pengguna <|-- AdminPerusahaan

' --- Association ---
AdminSistem "0..1" -- "0..*" PengajuanPerusahaan : memverifikasi >
User "1" -- "0..*" PengajuanPerusahaan : mengajukan >
User "1" -- "0..*" Lamaran : mengajukan >
Lowongan "1" -- "0..*" Lamaran : menerima >
HRD "1" -- "0..*" Lowongan : membuat >
Perusahaan "1" -- "1" AdminPerusahaan : dikelola oleh >
PengajuanPerusahaan "0..1" ..> "0..1" Perusahaan : menghasilkan >

' --- Aggregation (Whole-Part Longgar) ---
Perusahaan "1" o-- "0..*" HRD : memiliki >

' --- Composition (Whole-Part Kuat) ---
Perusahaan "1" *-- "0..*" Lowongan : menyediakan >

' --- Dependency (Penggunaan Enum & Pembuatan HRD) ---
AdminPerusahaan ..> HRD : <<create>>
PengajuanPerusahaan ..> StatusPengajuan : <<use>>
Lamaran ..> StatusLamaran : <<use>>
Lowongan ..> StatusLowongan : <<use>>
Perusahaan ..> StatusVerifikasi : <<use>>

@enduml
```

---

## Struktur Lapisan Service, DAO & Utility (`services/`, `dao/`, `util/`)

Untuk melengkapi gambaran arsitektur berlapis aktual di kode program:
* **Service Layer (`services/`):**
  * `AuthService`: `sign_up()`, `login()`, `logout()`, `ubah_profil_akun()`, `kelola_profil_user()`, `simpan_file_cv()` *(static)*, `unggah_cv_user()`.
  * `LowonganService`: `daftar_lowongan_global()`, `daftar_lowongan_perusahaan()`, `cari_lowongan(kriteria, lokasi, gaji_min)`, `buat_lowongan()`, `ubah_lowongan()`, `buka_lowongan()`, `tutup_lowongan()`.
  * `LamaranService`: `ajukan_lamaran()`, `daftar_lamaran_user()`, `detail_lamaran_user()`, `daftar_lamaran_perusahaan()`, `review_lamaran()`, `proses_keputusan()` *(memanggil `ReportGenerator.buat_laporan_keputusan()` lalu `LamaranDAOImpl.update_status()`)*.
  * `VerifikasiService`: `ajukan_perusahaan()`, `daftar_pengajuan()`, `proses_verifikasi()` *(promosi `User` $\rightarrow$ `AdminPerusahaan` via `PenggunaDAOImpl.update(admin_pt)`)*, `daftar_pengguna()`, `ubah_status_pengguna()`, `daftar_perusahaan()`, `ubah_status_perusahaan()` *(otomatis menutup lowongan aktif jika status diubah ke selain `DISETUJUI`)*, `kelola_profil_perusahaan()`, `buat_akun_hrd()`, `daftar_hrd_perusahaan()`, `_cari_hrd_perusahaan()`, `ubah_jabatan_hrd()`, `nonaktifkan_hrd()`.
* **DAO Layer (`dao/`):**
  * `PenggunaDAO` / `PenggunaDAOImpl`: `find_by_id()`, `find_by_email()`, `find_all()`, `insert()`, `update()`, `delete()`.
  * `PerusahaanDAO` / `PerusahaanDAOImpl`: `find_by_id()`, `find_all()`, `insert_perusahaan()`, `update_perusahaan()`, `find_pengajuan_by_id()`, `find_all_pengajuan()`, `ada_pengajuan_pending()`, `insert_pengajuan()`, `simpan_perusahaan_dan_pengajuan()`, `update_status_pengajuan()`.
  * `LowonganDAO` / `LowonganDAOImpl`: `find_by_id()`, `find_all()`, `find_by_perusahaan()`, `insert()`, `update()`, `tutup_semua_by_perusahaan()`.
  * `LamaranDAO` / `LamaranDAOImpl`: `find_by_id()`, `find_all()`, `find_by_user()`, `find_by_perusahaan()`, `cek_sudah_melamar()`, `insert()`, `update_status()`.
* **Utility Layer (`util/`):**
  * `ReportGenerator` (`util/report_generator.py`): membuat PDF Surat Keputusan Hasil Seleksi Lamaran Kerja (`report/{safe_email}/laporan_lamaran_{id}_{nama}_{status}.pdf`) menggunakan `reportlab` lengkap dengan QR Code (`QR_TARGET_URL`).
  * `Validator` (`util/validator.py`): `cek_teks()`, `cek_email()`, `cek_rentang_gaji()`.
  * `Session` (`util/session.py`): `pengguna_aktif`, `login()`, `logout()`, `is_authenticated()`.
  * `DatabaseConnection` (`util/database_connection.py`): `HOST`, `PORT`, `USER`, `PASSWORD`, `DATABASE`, `get_connection()`.
  * `CLITheme`, `_SaranCompleter`, `_SaranAutoSuggest` (`util/cli_theme.py`): helper ANSI truecolor, ASCII logo RGB & rotating border gradient per role / pra-auth (`#304B8E` + `#FFFFFF`), banner, kartu, panel detail, tabel Rich, menu interaktif arrow-key, konfirmasi panah, serta dropdown saran teks otomatis.

### PlantUML — Service, DAO & Utility Layer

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
        - __get_connection : Callable
        --
        + find_by_id(id_pengguna : int) : Optional<Pengguna>
        + find_by_email(email : str) : Optional<Pengguna>
        + find_all() : list<Pengguna>
        + insert(pengguna : Pengguna) : Pengguna
        + update(pengguna : Pengguna) : bool
        + delete(id_pengguna : int) : bool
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
        - __get_connection : Callable
        --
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

    abstract class LowonganDAO {
        + {abstract} find_by_id(id_lowongan : int) : Optional<Lowongan>
        + {abstract} find_all() : list<Lowongan>
        + {abstract} find_by_perusahaan(id_perusahaan : int) : list<Lowongan>
        + {abstract} insert(lowongan : Lowongan) : Lowongan
        + {abstract} update(lowongan : Lowongan) : bool
        + {abstract} tutup_semua_by_perusahaan(id_perusahaan : int) : int
    }

    class LowonganDAOImpl {
        - __get_connection : Callable
        --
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
        - __get_connection : Callable
        --
        + find_by_id(id_lamaran : int) : Optional<Lamaran>
        + find_all() : list<Lamaran>
        + find_by_user(id_user : int) : list<Lamaran>
        + find_by_perusahaan(id_perusahaan : int) : list<Lamaran>
        + cek_sudah_melamar(id_user : int, id_lowongan : int) : bool
        + insert(lamaran : Lamaran) : Lamaran
        + update_status(lamaran : Lamaran) : bool
    }
}

package "util" {
    class ReportGenerator {
        + {static} QR_TARGET_URL : str
        # {static} _BULAN_ID : tuple
        # {static} _BULAN_ROMAWI : tuple
        --
        # <<classmethod>> _format_tanggal_id(dt : datetime) : str
        # <<classmethod>> _format_tanggal_lamaran(nilai : datetime | str) : str
        # <<classmethod>> _buat_nomor_surat(id_lamaran : int, dt : datetime) : str
        # {static} _escape_html(teks : str) : str
        # {static} _draw_footer(canvas, doc) : None
        + <<classmethod>> buat_laporan_keputusan(lamaran : Lamaran, hrd : HRD, base_dir : str = "report") : str
        + <<classmethod>> render_pdf(nama_file : str, nomor_surat : str, tanggal : str, nama_perusahaan : str, alamat_perusahaan : str, email_hrd : str, nama_pelamar : str, email_pelamar : str, posisi : str, lokasi : str, tanggal_lamaran : str, nama_hrd : str, jabatan_hrd : str, is_approved : bool, alasan : str) : None
    }

    class Validator {
        + {static} cek_teks(nilai : str, nama_field : str = "Input") : str
        + {static} cek_email(email : str) : str
        + {static} cek_rentang_gaji(gaji_min : float, gaji_max : float) : tuple<float, float>
    }

    class Session {
        - __pengguna_aktif : Optional<Pengguna>
        --
        + <<property>> pengguna_aktif() : Optional<Pengguna>
        + login(pengguna : Pengguna) : None
        + logout() : None
        + is_authenticated() : bool
    }

    class DatabaseConnection {
        + {static} HOST : str
        + {static} PORT : int
        + {static} USER : str
        + {static} PASSWORD : str
        + {static} DATABASE : str
        --
        + {static} get_connection()
    }

    class _SaranCompleter {
        - _daftar_saran : list<tuple<str, str, str>>
        --
        + __init__(daftar_saran : list<tuple<str, str, str>>) : None
        + get_completions(document : Document, complete_event)
    }

    class _SaranAutoSuggest {
        - _daftar_saran : list<tuple<str, str, str>>
        --
        + __init__(daftar_saran : list<tuple<str, str, str>>) : None
        + get_suggestion(buffer : Buffer, document : Document) : Optional<Suggestion>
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
        # {static} _anim_box : dict | None = None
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
PerusahaanDAO <|.. PerusahaanDAOImpl
LowonganDAO <|.. LowonganDAOImpl
LamaranDAO <|.. LamaranDAOImpl
LamaranDAOImpl ..> LowonganDAOImpl

' Service & Util Dependencies
AuthService --> PenggunaDAO
AuthService --> Session
AuthService ..> Validator
AuthService ..> User
AuthService ..> Pengguna
LowonganService --> LowonganDAO
LamaranService --> LowonganDAO
LamaranService --> LamaranDAO
LamaranService ..> ReportGenerator
VerifikasiService --> PerusahaanDAO
VerifikasiService --> PenggunaDAO
VerifikasiService --> LowonganDAO
VerifikasiService ..> AdminPerusahaan
VerifikasiService ..> HRD
CLITheme ..> _SaranCompleter
CLITheme ..> _SaranAutoSuggest

' DAO -> DatabaseConnection
PenggunaDAOImpl ..> DatabaseConnection
PerusahaanDAOImpl ..> DatabaseConnection
LowonganDAOImpl ..> DatabaseConnection
LamaranDAOImpl ..> DatabaseConnection
@enduml
```

---

## Pola Desain & Strategi Persistensi

* **Layered Architecture:** Memisahkan presentasi CLI (`main.py`, `util/cli_theme.py`), entitas domain OOP (`models/`), orkestrasi logika bisnis (`services/`), dan query MySQL (`dao/`).
* **DAO Pattern (*Interface* + *Implementation*):** Kontrak abstrak pada `dao/*_dao.py` dipisahkan dari implementasi konkret `dao/*_dao_impl.py`, sehingga lapisan `services/` tidak terikat langsung pada SQL mentah.
* **Single Table Inheritance (STI) pada `PenggunaDAOImpl`:** Keempat subclass aktor (`User`, `AdminPerusahaan`, `HRD`, `AdminSistem`) disimpan pada satu tabel MySQL `pengguna` dengan kolom diskriminator `role` melalui `_extract_sti_fields()` dan `_map_row_to_pengguna()`. Strategi ini membuat promosi `USER` $\rightarrow$ `AdminPerusahaan` cukup dilakukan lewat `UPDATE` tanpa mengubah `id_pengguna`.
* **Persistensi Selektif `catatan_hrd`:** Atribut `catatan_hrd` pada `Lamaran` bersifat *in-memory* untuk dicetak langsung ke PDF oleh `ReportGenerator.buat_laporan_keputusan()`, sedangkan `LamaranDAOImpl.update_status()` hanya memperbarui kolom `STATUS` dan `report_path` di tabel `lamaran`.
