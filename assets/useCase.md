# GET A JOB - Use Case Diagram

## Deskripsi

Use Case Diagram ini menggambarkan interaksi fungsional antara aktor sebelum autentikasi (`Pengunjung`) dan empat peran terautentikasi (`User`, `AdminPerusahaan`, `HRD`, `AdminSistem`) dengan sistem **GET A JOB** berdasarkan implementasi aktual pada `main.py`, `models/`, `services/`, `dao/`, dan `util/`.

## Aktor dan Tanggung Jawab

### 0. Pengunjung (`GUEST` — Sebelum Autentikasi)
* **Sign Up (Registrasi User):** Mendaftarkan akun `User` baru (`AuthService.sign_up`) dengan input wajib nama, email, password, konfirmasi password, serta opsional nomor telepon dan alamat (dilengkapi validasi loop dan opsi `'0'` untuk batal).
* **Login:** Melakukan autentikasi menggunakan email dan password (`AuthService.login`) untuk masuk ke dashboard sesuai peran objek `Pengguna` aktif (`User`, `AdminPerusahaan`, `HRD`, atau `AdminSistem`).

### 1. User (`User` — Pencari Kerja)
* Melihat dashboard User (`User.tampilkan_dashboard()`), mengelola profil & password akun pribadi (melalui menu `Kelola Profil & Unggah CV` -> `Ubah Profil` / `Ubah Password`), dan melakukan Logout (`AuthService.logout()`).
* **Cari & Filter Lowongan:** Mencari dan memfilter lowongan pekerjaan berstatus `TERBUKA` dari perusahaan berstatus `DISETUJUI` berdasarkan **kata kunci** (dengan fitur saran otomatis pada posisi dan lokasi, mencocokkan `posisi`, `deskripsi`, `persyaratan`, dan `lokasi`), **lokasi**, serta **gaji minimal** (`gaji_max >= gaji_min`), lalu dapat secara opsional langsung memilih ID lowongan untuk melamar.
* **Kirim Lamaran Pekerjaan:** Mengajukan lamaran pada lowongan berstatus `TERBUKA` (`LamaranService.ajukan_lamaran`).
  * *Precondition:* `User` wajib sudah mengunggah berkas CV yang valid (`cv_path` tidak kosong berekstensi `.pdf`, `.doc`, atau `.docx`), perusahaan berstatus `DISETUJUI`, dan `User` belum pernah melamar pada lowongan yang sama.
* **Kelola Profil & Unggah CV:** Mengelola profil pribadi (`nama`, `email`, `nomor_telepon`, `alamat`), mengubah password akun, dan mengunggah berkas CV (`.pdf`, `.doc`, atau `.docx`) melalui dialog file lokal (`tkinter.filedialog`, dengan *fallback* input path manual) yang disalin ke `dokumen/{safe_email}/{safe_nama}{ext}`.
* **Pantau Status Lamaran:** Memantau riwayat dan detail status lamaran (`MENUNGGU_REVIEW`, `DITERIMA`, atau `DITOLAK`), serta membuka file PDF Surat Keputusan (`report_path`) melalui aplikasi lokal sistem apabila laporan telah diterbitkan.
* **Ajukan Pendaftaran Perusahaan:** Mengajukan pendaftaran perusahaan baru (`PengajuanPerusahaan` berstatus awal `DIAJUKAN`).
  * *Precondition:* Akun masih ber-role `USER` dan tidak memiliki pengajuan lain yang sedang berstatus `DIAJUKAN` (maks. 1 pengajuan aktif berstatus `DIAJUKAN`).

### 2. Admin Perusahaan (`AdminPerusahaan`)
* Melihat dashboard Admin Perusahaan (`AdminPerusahaan.tampilkan_dashboard()`), mengubah profil (`nama`, `email`) dan password akun pribadinya, serta melakukan Logout.
* **Lihat & Kelola Profil Perusahaan:** Melihat detail profil perusahaan dan mengubah identitas perusahaan (`nama`, `alamat`, `email`, `deskripsi`).
* **Buat Akun HRD:** Membuat akun `HRD` baru yang terhubung ke perusahaannya.
* **Kelola Akun HRD:** Melihat daftar akun `HRD` pada perusahaannya, mengubah jabatan `HRD`, dan menonaktifkan akun `HRD` (tidak berwenang membuat lowongan atau menyeleksi pelamar).

### 3. HRD (`HRD`)
* Melihat dashboard HRD (`HRD.tampilkan_dashboard()`), mengubah profil (`nama`, `email`) dan password akun pribadinya, serta melakukan Logout.
* **Buat & Kelola Lowongan:** Membuat lowongan baru (langsung dibuka sebagai `TERBUKA` jika perusahaan berstatus `DISETUJUI`, atau disimpan sebagai `DRAFT`), melihat daftar lowongan perusahaannya, mengubah detail lowongan, membuka lowongan (`TERBUKA`, mensyaratkan perusahaan berstatus `DISETUJUI`), dan menutup lowongan (`DITUTUP`).
* **Review & Putuskan Lamaran:** Meninjau daftar dan detail lamaran masuk, membuka berkas CV pelamar secara lokal, menetapkan keputusan akhir lamaran (`DITERIMA` atau `DITOLAK`) beserta catatan evaluasi HRD, serta membuka file PDF hasil keputusan apabila sudah final (status akhir dikunci setelah diputuskan).
  * *Postcondition:* Setiap keputusan akhir oleh `HRD` memicu `LamaranService.proses_keputusan()` untuk membuat Surat Keputusan PDF otomatis via `ReportGenerator.buat_laporan_keputusan()` di `report/{safe_email}/...pdf` dan menyimpan `report_path` beserta `STATUS` ke MySQL (`catatan_hrd` hanya dicetak ke PDF dan tidak disimpan ke kolom DB).

### 4. Admin Sistem (`AdminSistem`)
* Melihat dashboard Admin Sistem (`AdminSistem.tampilkan_dashboard()`), mengubah profil (`nama`, `email`) dan password akun pribadinya, serta melakukan Logout.
* **Verifikasi Pengajuan Perusahaan:** Menyetujui pengajuan (membentuk `Perusahaan` berstatus `DISETUJUI`, memperbarui status pengajuan menjadi `DISETUJUI`, dan mempromosikan akun pemohon ber-role `USER` menjadi `AdminPerusahaan` melalui `PenggunaDAOImpl.update(admin_pt)`) atau menolak pengajuan (`DITOLAK` beserta alasan penolakan).
* **Kelola Akun Pengguna:** Melihat daftar seluruh pengguna serta mengaktifkan atau menonaktifkan akun pengguna (`AdminSistem.kelola_pengguna()` melalui `VerifikasiService.ubah_status_pengguna()` dengan penjagaan Admin Sistem tidak dapat menonaktifkan akunnya sendiri).
* **Kelola Status Perusahaan:** Melihat daftar perusahaan dan mengubah `status_verifikasi` (`DIAJUKAN`, `DISETUJUI`, `DITOLAK`).
  * *Postcondition:* Perubahan status perusahaan dari `DISETUJUI` menjadi selain `DISETUJUI` (`DIAJUKAN` atau `DITOLAK`) **secara otomatis menutup seluruh lowongan aktif (`TERBUKA`)** milik perusahaan tersebut melalui `LowonganDAO.tutup_semua_by_perusahaan()`.
* **Pantau Lowongan Global:** Memantau seluruh data lowongan pekerjaan lintas perusahaan secara global.

## Alur Utama

1. **Pra-Autentikasi (`Pengunjung`):** Pengunjung memilih **Sign Up** untuk registrasi akun `User` baru atau **Login** untuk mengautentikasi akun yang sudah ada.
2. **Pasca-Autentikasi (`User`, `AdminPerusahaan`, `HRD`, `AdminSistem`):** Setelah `Login` berhasil, `main.py` memanggil method polimorfik **Tampil Dashboard** sesuai tipe objek peran aktif, menyediakan fitur spesifik peran serta menu umum **Ubah Profil & Password Akun**, hingga aktor memilih **Logout**.

## Relasi Include, Extend, dan Precondition

* **`Kirim Lamaran Pekerjaan` `<<extend>>` `Cari & Filter Lowongan`:** Setelah melihat hasil pencarian lowongan, `User` dapat secara opsional langsung memilih ID lowongan untuk mengirim lamaran.
* **Precondition `Kirim Lamaran Pekerjaan` (bukan `<<include>>`):** `User` wajib sudah memiliki berkas CV valid (`cv_path` tidak kosong dengan ekstensi `.pdf`, `.doc`, atau `.docx`). Jika belum ada, sistem menolak pengajuan lamaran tanpa otomatis menjalankan flow `Kelola Profil & Unggah CV`.
* **`Review & Putuskan Lamaran` `<<include>>` `Buat Laporan Keputusan PDF`:** Setiap penetapan keputusan akhir (`DITERIMA` atau `DITOLAK`) oleh `HRD` secara otomatis mengeksekusi `ReportGenerator.buat_laporan_keputusan()` untuk membuat Surat Keputusan PDF dan menyimpan `report_path` ke database.

## Batas Sistem

Kotak **`GET A JOB (System Boundary)`** merupakan batas sistem. Seluruh *use case* di dalam kotak merupakan layanan aktual pada aplikasi CLI, sedangkan `Pengunjung` (pra-autentikasi) serta keempat aktor peran terautentikasi berada di luar kotak.

## PlantUML

Salin kode PlantUML berikut ke **draw.io** melalui menu **Arrange > Insert > Advanced > PlantUML**:

```plantuml
@startuml
left to right direction
skinparam packageStyle rectangle
skinparam nodesep 35
skinparam ranksep 60
skinparam shadowing false
skinparam usecase {
    BackgroundColor #E0F2FE
    BorderColor #0369A1
    ArrowColor #334155
}

actor "Pengunjung\n(Sebelum Login)" as Guest
actor "User (Pencari Kerja)" as User
actor "Admin Perusahaan" as AP
actor "HRD" as HRD
actor "Admin Sistem" as AS

rectangle "GET A JOB (System Boundary)" {
    ' Use Case Pra-Autentikasi & Umum Pasca-Login
    usecase "Sign Up\n(Registrasi User)" as UC_Reg
    usecase "Login" as UC_Login
    usecase "Tampil Dashboard\n(Polimorfik per Role)" as UC_Dash
    usecase "Ubah Profil & Password Akun" as UC_Akun
    usecase "Logout" as UC_Logout

    ' Use Case User
    usecase "Cari & Filter Lowongan\n(Keyword, Lokasi, Gaji Min)" as UC_Cari
    usecase "Kirim Lamaran Pekerjaan\n(Precondition: CV valid terunggah)" as UC_Lamar
    usecase "Kelola Profil & Unggah CV\n(.pdf / .doc / .docx)" as UC_Profil
    usecase "Pantau Status Lamaran\n(& Buka Laporan PDF)" as UC_Status
    usecase "Ajukan Pendaftaran Perusahaan\n(Maks. 1 Pengajuan DIAJUKAN)" as UC_AjukanPT

    ' Use Case Admin Perusahaan
    usecase "Lihat & Kelola Profil Perusahaan" as UC_ProfilPT
    usecase "Buat Akun HRD" as UC_BuatHRD
    usecase "Kelola Akun HRD\n(Ubah Jabatan / Nonaktifkan)" as UC_KelolaHRD

    ' Use Case HRD
    usecase "Buat & Kelola Lowongan\n(Buat / Ubah / Buka / Tutup)" as UC_KelolaLoker
    usecase "Review & Putuskan Lamaran\n(DITERIMA / DITOLAK)" as UC_Putuskan
    usecase "Buat Laporan Keputusan PDF\n(ReportGenerator)" as UC_PDF

    ' Use Case Admin Sistem
    usecase "Verifikasi Pengajuan Perusahaan\n(& Promosi AdminPerusahaan)" as UC_VerifPT
    usecase "Kelola Akun Pengguna\n(Aktifkan / Nonaktifkan)" as UC_KelolaPengguna
    usecase "Kelola Status Perusahaan\n(Ubah dari DISETUJUI -> Tutup Loker Aktif)" as UC_KelolaPT
    usecase "Pantau Lowongan Global" as UC_PantauLoker
}

' Relasi Pra-Autentikasi
Guest --> UC_Reg
Guest --> UC_Login

' Relasi Pasca-Autentikasi Umum
User ..> UC_Dash
User ..> UC_Akun
User ..> UC_Logout

AP ..> UC_Dash
AP ..> UC_Akun
AP ..> UC_Logout

HRD ..> UC_Dash
HRD ..> UC_Akun
HRD ..> UC_Logout

AS ..> UC_Dash
AS ..> UC_Akun
AS ..> UC_Logout

' Relasi User (Pencari Kerja)
User --> UC_Cari
User --> UC_Lamar
User --> UC_Profil
User --> UC_Status
User --> UC_AjukanPT

' Relasi Include & Extend
UC_Lamar .> UC_Cari : <<extend>>
UC_Putuskan .> UC_PDF : <<include>>

' Relasi Admin Perusahaan
AP --> UC_ProfilPT
AP --> UC_BuatHRD
AP --> UC_KelolaHRD

' Relasi HRD
HRD --> UC_KelolaLoker
HRD --> UC_Putuskan

' Relasi Admin Sistem
AS --> UC_VerifPT
AS --> UC_KelolaPengguna
AS --> UC_KelolaPT
AS --> UC_PantauLoker

@enduml
```

---

## Pemetaan Use Case ke Implementasi Kode

| Aktor | Use Case | Entry Point (`main.py`) | Service (`services/`) | Model (`models/`) | DAO / Utility (`dao/`, `util/`) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Pengunjung** | `Sign Up` & `Login` | `_jalankan_menu_awal()` | `AuthService.sign_up()`, `AuthService.login()` | `User(...)`, `Pengguna.verifikasi_password()` | `PenggunaDAOImpl.insert()`, `find_by_email()`, `Session.login()` |
| **User** | `Cari & Filter Lowongan` *(autocomplete)* | `_jalankan_dashboard_user()` Menu 1 | `LowonganService.cari_lowongan()` | `Lowongan.sesuai_kriteria()` | `LowonganDAOImpl.find_all()`, `CLITheme.input_dengan_saran()`, `tabel_lowongan()` |
| **User** | `Kirim Lamaran Pekerjaan` | `_jalankan_dashboard_user()` Menu 1/2 | `LamaranService.ajukan_lamaran()` | `User.kirim_lamaran()` $\rightarrow$ `Lamaran` | `LamaranDAOImpl.cek_sudah_melamar()`, `LamaranDAOImpl.insert()` |
| **User** | `Kelola Profil & Unggah CV` | `_jalankan_dashboard_user()` Menu 3 | `AuthService.kelola_profil_user()`, `simpan_file_cv()`, `unggah_cv_user()` | `User.ubah_profil()`, `unggah_cv()`, `@cv_path.setter` | `PenggunaDAOImpl.update()`, `dokumen/<email>/` |
| **User** | `Pantau Status Lamaran` & Buka PDF | `_jalankan_dashboard_user()` Menu 4 | `LamaranService.daftar_lamaran_user()`, `detail_lamaran_user()` | `User.pantau_lamaran()` | `LamaranDAOImpl.find_by_user()`, `find_by_id()`, `CLITheme.tabel_lamaran_user()` |
| **User** | `Ajukan Pendaftaran Perusahaan` | `_jalankan_dashboard_user()` Menu 5 | `VerifikasiService.ajukan_perusahaan()` | `User.ajukan_perusahaan()` $\rightarrow$ `PengajuanPerusahaan` | `PerusahaanDAOImpl.ada_pengajuan_pending()`, `insert_pengajuan()` |
| **AdminPerusahaan** | `Lihat & Kelola Profil Perusahaan` | `_jalankan_dashboard_admin_perusahaan()` Menu 1 | `VerifikasiService.kelola_profil_perusahaan()` | `AdminPerusahaan.kelola_profil_perusahaan()` | `PerusahaanDAOImpl.update_perusahaan()`, `CLITheme.panel_detail()` |
| **AdminPerusahaan** | `Buat Akun HRD` & `Kelola Akun HRD` | `_jalankan_dashboard_admin_perusahaan()` Menu 2–3 | `VerifikasiService.buat_akun_hrd()`, `ubah_jabatan_hrd()`, `nonaktifkan_hrd()` | `AdminPerusahaan.buat_akun_hrd()`, `ubah_akun_hrd()`, `nonaktifkan_hrd()` | `PenggunaDAOImpl.insert()`, `update()`, `CLITheme.tabel_hrd()` |
| **HRD** | `Buat & Kelola Lowongan` | `_jalankan_dashboard_hrd()` Menu 1–2 | `LowonganService.buat_lowongan()`, `ubah_lowongan()`, `buka_lowongan()`, `tutup_lowongan()` | `HRD.buat_lowongan()`, `ubah_lowongan()`, `buka_lowongan()`, `tutup_lowongan()` | `LowonganDAOImpl.insert()`, `update()`, `CLITheme.tabel_lowongan()` |
| **HRD** | `Review & Putuskan Lamaran` + `Buat PDF` | `_jalankan_dashboard_hrd()` Menu 3 | `LamaranService.review_lamaran()`, `proses_keputusan()` | `HRD.review_lamaran()`, `putuskan_status()`, `Lamaran.ubah_status()` | `ReportGenerator.buat_laporan_keputusan()`, `LamaranDAOImpl.update_status()` |
| **AdminSistem** | `Verifikasi Pengajuan Perusahaan` | `_jalankan_dashboard_admin_sistem()` Menu 1 | `VerifikasiService.proses_verifikasi()` | `AdminSistem.verifikasi_pengajuan()`, `PengajuanPerusahaan.setujui()`/`tolak()` | `PerusahaanDAOImpl.simpan_perusahaan_dan_pengajuan()`, `PenggunaDAOImpl.update()` |
| **AdminSistem** | `Kelola Akun Pengguna` | `_jalankan_dashboard_admin_sistem()` Menu 2 | `VerifikasiService.daftar_pengguna()`, `ubah_status_pengguna()` | `AdminSistem.kelola_pengguna()` | `PenggunaDAOImpl.find_all()`, `update()`, `CLITheme.tabel_pengguna()` |
| **AdminSistem** | `Kelola Status Perusahaan` | `_jalankan_dashboard_admin_sistem()` Menu 3 | `VerifikasiService.ubah_status_perusahaan()` | `AdminSistem.kelola_perusahaan()` | `PerusahaanDAOImpl.update_perusahaan()`, `LowonganDAOImpl.tutup_semua_by_perusahaan()` |
| **AdminSistem** | `Pantau Lowongan Global` | `_jalankan_dashboard_admin_sistem()` Menu 4 | `LowonganService.daftar_lowongan_global()` | `AdminSistem.pantau_lowongan_global()` | `LowonganDAOImpl.find_all()`, `CLITheme.tabel_lowongan()` |
