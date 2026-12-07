# GET A JOB - Use Case Diagram

## Deskripsi

Use Case Diagram ini menggambarkan interaksi fungsional antara empat jenis aktor dengan sistem **GET A JOB** berdasarkan implementasi aktual pada `main.py`, `models/`, `services/`, `dao/`, dan `util/`. Sistem berfungsi sebagai portal pencarian lowongan kerja dan rekrutmen berbasis CLI yang menghubungkan pencari kerja (`User`), admin perusahaan (`AdminPerusahaan`), HRD (`HRD`), dan admin sistem (`AdminSistem`) dalam satu alur kerja yang tervalidasi.

## Aktor dan Tanggung Jawab

### 1. User (`User` — Pencari Kerja)
* Melakukan Sign Up (registrasi akun `User` dengan nama, email, password, konfirmasi password, nomor telepon opsional, dan alamat opsional), Login (keduanya dilengkapi validasi loop email & teks wajib serta opsi `0` untuk batal), dan Logout.
* Melihat dashboard User (`User.tampilkan_dashboard()`).
* Mencari dan memfilter lowongan pekerjaan berstatus `TERBUKA` berdasarkan **kata kunci** (mencocokkan `posisi`, `deskripsi`, `persyaratan`, dan `lokasi`), **lokasi**, serta **gaji minimal** (`gaji_max >= gaji_min`), lalu dapat langsung memilih ID lowongan untuk dilamar.
* Mengirim lamaran pekerjaan pada lowongan berstatus `TERBUKA` (wajib memiliki berkas CV dan belum pernah melamar pada lowongan yang sama).
* Mengelola profil pribadi (`nama`, `email`, `nomor_telepon`, `alamat`), mengubah password akun, dan mengunggah berkas CV (`.pdf`, `.doc`, atau `.docx`) melalui dialog file lokal (`tkinter.filedialog`, dengan *fallback* input path manual) yang disalin ke direktori `dokumen/{safe_email}/{safe_nama}{ext}`.
* Memantau riwayat dan detail status lamaran (`MENUNGGU_REVIEW`, `DITERIMA`, atau `DITOLAK`), serta membuka file PDF Surat Keputusan (`report_path`) melalui aplikasi sistem lokal apabila laporan telah diterbitkan.
* Mengajukan pendaftaran perusahaan baru (`PengajuanPerusahaan` berstatus awal `DIAJUKAN`).

### 2. Admin Perusahaan (`AdminPerusahaan`)
* Melakukan Login, melihat dashboard Admin Perusahaan (`AdminPerusahaan.tampilkan_dashboard()`), dan Logout.
* Melihat dan mengelola profil perusahaan (`nama`, `alamat`, `email`, `deskripsi`).
* Membuat akun `HRD` baru yang terhubung ke perusahaannya.
* Melihat daftar akun `HRD` pada perusahaannya, mengubah jabatan `HRD`, dan menonaktifkan akun `HRD` (tidak berwenang membuat lowongan atau menyeleksi pelamar).
* Mengubah profil (`nama`, `email`) dan password akun pribadinya.

### 3. HRD (`HRD`)
* Melakukan Login, melihat dashboard HRD (`HRD.tampilkan_dashboard()`), dan Logout.
* Membuat lowongan pekerjaan baru pada perusahaannya, baik langsung dibuka sebagai `TERBUKA` (jika perusahaan berstatus `DISETUJUI`) maupun disimpan sebagai `DRAFT`.
* Melihat daftar lowongan perusahaannya, mengubah detail lowongan, membuka lowongan (`TERBUKA`, mensyaratkan perusahaan berstatus `DISETUJUI`), dan menutup lowongan (`DITUTUP`).
* Meninjau daftar dan detail lamaran masuk, membuka berkas CV pelamar secara lokal, menetapkan keputusan akhir lamaran (`DITERIMA` atau `DITOLAK`) beserta catatan evaluasi HRD, memicu pembuatan Surat Keputusan PDF otomatis via `ReportGenerator` ke direktori `report/{safe_email}/...pdf` dengan menyimpan `report_path` ke database, serta membuka file PDF hasil keputusan tersebut.
* Mengubah profil (`nama`, `email`) dan password akun pribadinya.

### 4. Admin Sistem (`AdminSistem`)
* Melakukan Login, melihat dashboard Admin Sistem (`AdminSistem.tampilkan_dashboard()`), dan Logout.
* Memverifikasi pengajuan pendaftaran perusahaan dari `User`: menyetujui pengajuan (membentuk `Perusahaan` berstatus `DISETUJUI`, memperbarui status pengajuan menjadi `DISETUJUI`, dan mempromosikan akun pemohon menjadi `AdminPerusahaan` melalui `PenggunaDAOImpl.update(AdminPerusahaan)`) atau menolak pengajuan (`DITOLAK` beserta alasan penolakan).
* Mengelola akun seluruh pengguna (melihat daftar, mengaktifkan, menonaktifkan, atau menghapus akun pengguna; tidak dapat menonaktifkan atau menghapus akunnya sendiri).
* Mengelola status verifikasi perusahaan (melihat daftar dan mengubah `status_verifikasi`: `DIAJUKAN`, `DISETUJUI`, `DITOLAK`).
* Memantau seluruh data lowongan pekerjaan secara global.
* Mengubah profil (`nama`, `email`) dan password akun pribadinya.

## Alur Utama

Seluruh aktor melakukan **Login** terlebih dahulu sebelum mengakses layanan sesuai peran masing-masing. Setelah autentikasi berhasil, `main.py` memanggil method polimorfik **Tampil Dashboard** sesuai objek peran yang aktif dan menyediakan navigasi menu interaktif hingga aktor memilih **Logout**.

1. **User** melengkapi profil serta mengunggah CV, mencari/memfilter lowongan `TERBUKA`, mengirim lamaran, memantau status lamaran serta membuka laporan PDF keputusan, atau mengajukan pendaftaran perusahaan baru.
2. **Admin Perusahaan** mengelola identitas perusahaan, membuat akun `HRD`, dan mengelola jabatan atau menonaktifkan akun `HRD` di bawah perusahaannya.
3. **HRD** membuat serta mengelola lowongan kerja perusahaannya, meninjau CV pelamar, menetapkan keputusan akhir (`DITERIMA` atau `DITOLAK`), dan menghasilkan laporan keputusan PDF otomatis.
4. **Admin Sistem** memverifikasi pengajuan perusahaan baru (termasuk promosi `User` menjadi `AdminPerusahaan`), mengelola akun pengguna dan status perusahaan, serta memantau lowongan secara global.

## Relasi Include dan Extend

* **`Kirim Lamaran Pekerjaan` `<<include>>` `Kelola Profil & Unggah CV`:** Pengiriman lamaran mewajibkan `User` memiliki berkas CV yang valid (`cv_path` tidak kosong dengan ekstensi `.pdf`, `.doc`, atau `.docx`).
* **`Kirim Lamaran Pekerjaan` `<<extend>>` `Cari & Filter Lowongan`:** Setelah melihat hasil pencarian lowongan, `User` dapat secara opsional langsung memilih ID lowongan untuk mengirim lamaran.
* **`Review & Putuskan Status Lamaran` `<<include>>` `Buat Laporan Keputusan PDF`:** Setiap penetapan keputusan akhir (`DITERIMA` atau `DITOLAK`) oleh `HRD` secara otomatis memicu `ReportGenerator.buat_laporan_keputusan()` untuk membuat Surat Keputusan PDF dan menyimpan `report_path` ke database.

## Batas Sistem

Kotak **`GET A JOB`** merupakan batas sistem (*system boundary*). Seluruh *use case* di dalam kotak merupakan layanan aktual pada aplikasi CLI, sedangkan keempat aktor berada di luar kotak sebagai pihak yang berinteraksi dengan sistem.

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

actor "User (Pencari Kerja)" as User
actor "Admin Perusahaan" as AP
actor "HRD" as HRD
actor "Admin Sistem" as AS

rectangle "GET A JOB" {
    ' Use Case Autentikasi & Umum
    usecase "Sign Up\n(Registrasi User)" as UC_Reg
    usecase "Login" as UC_Login
    usecase "Tampil Dashboard" as UC_Dash
    usecase "Ubah Profil & Password Akun" as UC_Akun
    usecase "Logout" as UC_Logout

    ' Use Case User
    usecase "Cari & Filter Lowongan\n(Keyword, Lokasi, Gaji Min)" as UC_Cari
    usecase "Kirim Lamaran Pekerjaan" as UC_Lamar
    usecase "Kelola Profil & Unggah CV" as UC_Profil
    usecase "Pantau Status Lamaran\n(& Buka Laporan PDF)" as UC_Status
    usecase "Ajukan Pendaftaran Perusahaan" as UC_AjukanPT

    ' Use Case Admin Perusahaan
    usecase "Lihat & Kelola Profil Perusahaan" as UC_ProfilPT
    usecase "Buat Akun HRD" as UC_BuatHRD
    usecase "Kelola Akun HRD\n(Ubah Jabatan / Nonaktifkan)" as UC_KelolaHRD

    ' Use Case HRD
    usecase "Buat & Kelola Lowongan\n(Buat/Ubah/Buka/Tutup)" as UC_KelolaLoker
    usecase "Review & Putuskan Status Lamaran\n(Diterima/Ditolak)" as UC_Putuskan
    usecase "Buat Laporan Keputusan PDF\n(ReportGenerator)" as UC_PDF

    ' Use Case Admin Sistem
    usecase "Verifikasi Pengajuan Perusahaan\n(& Promosi AdminPerusahaan)" as UC_VerifPT
    usecase "Kelola Akun Pengguna\n(Aktifkan/Nonaktifkan/Hapus)" as UC_KelolaPengguna
    usecase "Kelola Status Perusahaan" as UC_KelolaPT
    usecase "Pantau Lowongan Global" as UC_PantauLoker
}

' Relasi Autentikasi & Umum
User --> UC_Reg
User --> UC_Login
User --> UC_Dash
User --> UC_Logout

AP --> UC_Login
AP --> UC_Dash
AP --> UC_Akun
AP --> UC_Logout

HRD --> UC_Login
HRD --> UC_Dash
HRD --> UC_Akun
HRD --> UC_Logout

AS --> UC_Login
AS --> UC_Dash
AS --> UC_Akun
AS --> UC_Logout

' Relasi User (Pencari Kerja)
User --> UC_Cari
User --> UC_Lamar
User --> UC_Profil
User --> UC_Status
User --> UC_AjukanPT

' Relasi Include & Extend
UC_Lamar .> UC_Cari : <<extend>>
UC_Lamar .> UC_Profil : <<include>>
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
