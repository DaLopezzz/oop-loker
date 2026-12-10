# GET A JOB - Activity Diagram

## Deskripsi & Standar Pemodelan

**Activity Diagram** ini memodelkan alur kerja (*workflow*) proses bisnis utama pada sistem **GET A JOB** sesuai implementasi aktual di `main.py`, `models/`, `services/`, `dao/`, dan `util/`:

1. **Swimlane (Partisi Tanggung Jawab):** Memisahkan aktivitas berdasarkan aktor (`User`, `AdminPerusahaan`, `HRD`, `AdminSistem`) dan `Sistem` (`services/`, `models/`, `dao/`, `util/`).
2. **Initial & Final Node:** Setiap alur diawali satu titik mulai (*Initial Node*) dan diakhiri secara tuntas dengan titik akhir (*Final Node*).
3. **Decision Node & Guard Condition:** Setiap percabangan keputusan dilengkapi kondisi penjaga (`[Ya]` / `[Tidak]` atau `[Disetujui]` / `[Ditolak]`).
4. **Kesesuaian Implementasi Aktual:** Menggunakan 3 status lamaran (`MENUNGGU_REVIEW`, `DITERIMA`, `DITOLAK`), pembuatan laporan PDF keputusan otomatis oleh `ReportGenerator`, filter lowongan (`kriteria`, `lokasi`, `gaji_min`), serta promosi `User` menjadi `AdminPerusahaan` melalui `PenggunaDAOImpl.update(AdminPerusahaan)`.

---

## Activity Diagram 1: Pengajuan Lamaran & Seleksi Rekrutmen

### Penjelasan Alur

Diagram ini menggambarkan siklus rekrutmen mulai dari `User` mengajukan lamaran hingga `HRD` menetapkan keputusan akhir beserta pembuatan laporan PDF:

1. **Pencarian & Pengajuan (`User`):** `User` mencari dan memfilter lowongan `TERBUKA` berdasarkan kata kunci (`kriteria`), `lokasi`, dan `gaji_min` (atau langsung memasukkan ID lowongan pada menu *Kirim Lamaran Pekerjaan*), lalu mengajukan lamaran.
2. **Validasi Syarat Lamaran (`Sistem`):** `LamaranService.ajukan_lamaran()` memeriksa tiga syarat secara berurutan:
   * Berkas CV pada profil `User` (`user.cv_path`) sudah terisi.
   * Lowongan ditemukan dan berstatus `TERBUKA`.
   * `User` belum pernah melamar pada lowongan yang sama (`LamaranDAOImpl.cek_sudah_melamar()`).
3. **Percabangan Validasi (`[Tidak]` vs `[Ya]`):**
   * Jika **tidak memenuhi syarat (`[Tidak]`)**, `Sistem` menolak pengajuan dan mengembalikan pesan alasan gagal ke `User`.
   * Jika **memenuhi syarat (`[Ya]`)**, `Sistem` memanggil `user.kirim_lamaran(lowongan)` untuk membuat `Lamaran` berstatus `MENUNGGU_REVIEW` dan menyimpannya ke database melalui `LamaranDAOImpl.insert()`.
4. **Evaluasi, Keputusan Akhir & Laporan PDF (`HRD` & `Sistem`):** `HRD` meninjau detail lamaran serta berkas CV pelamar (dapat membuka file CV lokal), lalu menetapkan keputusan akhir (`DITERIMA` atau `DITOLAK`) beserta catatan evaluasi HRD. `Sistem` memvalidasi kepemilikan perusahaan dan mengunci status melalui `HRD.putuskan_status()` -> `Lamaran.ubah_status()`, membuat Surat Keputusan PDF otomatis via `ReportGenerator.buat_laporan_keputusan()` di `report/{safe_email}/...pdf` (yang mencetak catatan evaluasi HRD ke dalam PDF), menetapkan `lamaran.report_path`, lalu menyimpan `STATUS` dan `report_path` ke database melalui `LamaranDAOImpl.update_status()`. *(Catatan: `catatan_hrd` tidak disimpan ke kolom database oleh `LamaranDAOImpl`.)*
5. **Pemantauan Hasil (`User`):** `User` memantau status lamaran melalui menu *Pantau Status Lamaran* (`LamaranService.daftar_lamaran_user()` dan `detail_lamaran_user()`), serta dapat membuka file PDF Surat Keputusan apabila `report_path` telah tersedia.

### Kode PlantUML (Activity Diagram 1)

Salin kode berikut ke **draw.io** melalui menu **Arrange > Insert > Advanced > PlantUML**:

```plantuml
@startuml
skinparam shadowing false
skinparam activity {
    BackgroundColor #F8FAFC
    BorderColor #334155
    ArrowColor #475569
    DiamondBackgroundColor #E0F2FE
    DiamondBorderColor #0369A1
}

title Activity Diagram 1 - Pengajuan Lamaran & Seleksi Rekrutmen

|User|
start
:Mencari & memfilter lowongan\n(keyword, lokasi, gaji minimal)\natau input ID lowongan;
:Mengajukan lamaran pekerjaan;

|Sistem|
:Memeriksa CV tersedia,\nlowongan berstatus TERBUKA,\ndan belum pernah melamar;

if (Syarat lamaran terpenuhi?) then ([Ya])
    :Membuat Lamaran berstatus\nMENUNGGU_REVIEW & simpan ke MySQL;
    :Menampilkan lamaran pada\ndaftar lamaran masuk HRD;

    |HRD|
    :Meninjau detail lamaran\ndan berkas CV pelamar;
    :Menetapkan keputusan akhir\n(DITERIMA / DITOLAK) & catatan;

    |Sistem|
    :Validasi perusahaan & kunci status\nvia HRD.putuskan_status();
    :Generate Surat Keputusan PDF\nvia ReportGenerator & set report_path;
    :Simpan STATUS & report_path\nke MySQL (LamaranDAOImpl.update_status);

    |User|
    :Memantau status lamaran\n& membuka file PDF keputusan;
    stop
else ([Tidak])
    |Sistem|
    :Menolak pengajuan dan\nmenyiapkan pesan alasan gagal;

    |User|
    :Menerima informasi penolakan\npengajuan lamaran;
    stop
endif
@enduml
```

---

## Activity Diagram 2: Pendaftaran Perusahaan & Verifikasi oleh AdminSistem

### Penjelasan Alur

Diagram ini menjelaskan alur pengajuan pendaftaran perusahaan oleh `User` serta proses verifikasi oleh `AdminSistem`, termasuk promosi role `User` menjadi `AdminPerusahaan`:

1. **Pengajuan Perusahaan (`User`):** `User` memilih menu *Ajukan Pendaftaran Perusahaan* dan mengisi `nama`, `alamat`, `email`, dan `deskripsi` perusahaan.
2. **Validasi & Pencatatan Pengajuan (`Sistem`):** `VerifikasiService.ajukan_perusahaan()` memastikan role pemohon masih `USER`, belum memiliki pengajuan lain berstatus `DIAJUKAN` (`PerusahaanDAOImpl.ada_pengajuan_pending()`), lalu memvalidasi input dan menyimpan `PengajuanPerusahaan` dengan status awal `DIAJUKAN` melalui `PerusahaanDAOImpl.insert_pengajuan()`. Jika sudah ada pengajuan `DIAJUKAN`, pengajuan ganda langsung ditolak.
3. **Pemeriksaan & Keputusan (`AdminSistem`):** `AdminSistem` membuka menu *Verifikasi Pengajuan Perusahaan*, memilih ID pengajuan, dan menentukan keputusan (`Disetujui` atau `Ditolak`):
   * **Jika `[Disetujui]`:** `AdminSistem.verifikasi_pengajuan()` memanggil `PengajuanPerusahaan.setujui()` untuk menghasilkan entitas `Perusahaan` berstatus `DISETUJUI`. `PerusahaanDAOImpl.simpan_perusahaan_dan_pengajuan()` menyimpan perusahaan dan memperbarui pengajuan dalam satu transaksi. Selanjutnya `VerifikasiService` membuat objek `AdminPerusahaan` dari data pemohon dan memanggil `PenggunaDAOImpl.update(admin_pt)` untuk memperbarui `role = 'ADMIN_PERUSAHAAN'` dan `id_perusahaan` tanpa menghapus data profil atau riwayat lamaran lama. Pada sesi login berikutnya, pemohon mengakses dashboard `AdminPerusahaan`.
   * **Jika `[Ditolak]`:** `AdminSistem` mengisi alasan penolakan (wajib tidak kosong), `PengajuanPerusahaan.tolak()` mengubah status menjadi `DITOLAK`, dan `PerusahaanDAOImpl.update_status_pengajuan()` menyimpannya ke database. Role pemohon tetap `USER`.

### Kode PlantUML (Activity Diagram 2)

Salin kode berikut ke **draw.io** melalui menu **Arrange > Insert > Advanced > PlantUML**:

```plantuml
@startuml
skinparam shadowing false
skinparam activity {
    BackgroundColor #F8FAFC
    BorderColor #334155
    ArrowColor #475569
    DiamondBackgroundColor #E0F2FE
    DiamondBorderColor #0369A1
}

title Activity Diagram 2 - Pendaftaran & Verifikasi Perusahaan

|User|
start
:Memilih menu Ajukan Pendaftaran Perusahaan\ndan mengisi data perusahaan;
:Mengirim pengajuan pendaftaran;

|Sistem|
if (Role == USER & belum ada\npengajuan DIAJUKAN?) then ([Ya])
    :Validasi input & simpan PengajuanPerusahaan\nstatus DIAJUKAN ke MySQL;

    |AdminSistem|
:Memeriksa daftar pengajuan\ndan memilih ID pengajuan;

if (Pengajuan disetujui?) then ([Disetujui])
    :Menyetujui pengajuan perusahaan;

    |Sistem|
    :Buat entitas Perusahaan (DISETUJUI)\n& perbarui PengajuanPerusahaan;
    :Promosikan pemohon via\nPenggunaDAOImpl.update(AdminPerusahaan)\ndengan menjaga riwayat lama;

    |User|
    :Login kembali untuk mengakses\ndashboard AdminPerusahaan;
    stop
else ([Ditolak])
    |AdminSistem|
    :Menolak pengajuan dan\nmengisi alasan penolakan;

    |Sistem|
    :Simpan status DITOLAK &\nmempertahankan role tetap USER;

    |User|
    :Tetap menggunakan fitur\ndashboard User;
    stop
    endif
else ([Tidak])
    |Sistem|
    :Tolak pengajuan ganda / role bukan USER;
    stop
endif
@enduml
```

---

## Activity Diagram 3: Pengelolaan Akun HRD & Publikasi Lowongan

### Penjelasan Alur

Diagram ini memodelkan hubungan kerja antara `AdminPerusahaan` dan `HRD` dalam pembuatan akun HRD dan publikasi lowongan perusahaan:

1. **Pembuatan Akun HRD (`AdminPerusahaan`):** `AdminPerusahaan` memilih menu *Buat Akun HRD* dan mengisi `nama`, `email`, `password` awal, serta `jabatan`.
2. **Validasi & Penyimpanan Akun (`Sistem`):** `VerifikasiService.buat_akun_hrd()` memeriksa keunikan email (`PenggunaDAOImpl.find_by_email()`) dan validasi input. Jika valid (`[Ya]`), `AdminPerusahaan.buat_akun_hrd()` membuat objek `HRD` yang terikat ke perusahaan pembuat akun dan menyimpannya melalui `PenggunaDAOImpl.insert()`.
3. **Input Lowongan Pekerjaan (`HRD`):** `HRD` login dengan akun tersebut, memilih menu *Buat Lowongan Baru*, lalu mengisi `posisi`, `deskripsi`, `persyaratan`, `lokasi`, `gaji_min`, `gaji_max`, serta opsi `langsung_buka` (`TERBUKA` atau `DRAFT`).
4. **Validasi & Penyimpanan Lowongan (`Sistem` & `HRD`):** `LowonganService.buat_lowongan()` memvalidasi teks tidak kosong, rentang gaji (`gaji_min >= 0` dan `gaji_max >= gaji_min`), serta status perusahaan harus `DISETUJUI` apabila `langsung_buka = True`. Jika valid (`[Ya]`), lowongan disimpan melalui `LowonganDAOImpl.insert()`. Selanjutnya `HRD` dapat memantau, mengubah detail, membuka, atau menutup lowongan melalui menu *Kelola Lowongan Perusahaan*.

### Kode PlantUML (Activity Diagram 3)

Salin kode berikut ke **draw.io** melalui menu **Arrange > Insert > Advanced > PlantUML**:

```plantuml
@startuml
skinparam shadowing false
skinparam activity {
    BackgroundColor #F8FAFC
    BorderColor #334155
    ArrowColor #475569
    DiamondBackgroundColor #E0F2FE
    DiamondBorderColor #0369A1
}

title Activity Diagram 3 - Pengelolaan Akun HRD & Publikasi Lowongan

|AdminPerusahaan|
start
:Memilih menu Buat Akun HRD dan\nmengisi nama, email, password, jabatan;

|Sistem|
if (Email unik & data HRD valid?) then ([Ya])
    :Buat & simpan akun HRD terikat\nke perusahaan via PenggunaDAOImpl.insert;

    |HRD|
    :Login menggunakan akun HRD;
    :Memilih menu Buat Lowongan Baru\n& mengisi detail serta opsi langsung_buka;

    |Sistem|
    if (Teks, rentang gaji & status\nperusahaan (jika dibuka) valid?) then ([Ya])
        :Simpan lowongan status TERBUKA/DRAFT\nvia LowonganDAOImpl.insert;

        |HRD|
        :Mengelola lowongan perusahaan\n(Lihat / Ubah / Buka / Tutup);
        stop
    else ([Tidak])
        |Sistem|
        :Mengembalikan pesan kesalahan validasi\n(teks/gaji/status perusahaan);
        stop
    endif
else ([Tidak])
    |Sistem|
    :Mengembalikan pesan kesalahan\ndata tidak valid / email sudah terdaftar;
    stop
endif
@enduml
```

---

## Pemetaan Activity Diagram ke Implementasi Kode

Seluruh elemen pada ketiga diagram di atas dipetakan langsung ke struktur kode aktual proyek:

| Elemen Activity Diagram | Translasi pada Struktur Kode Python |
| :--- | :--- |
| **Swimlane (`User`, `AdminPerusahaan`, `HRD`, `AdminSistem`)** | Navigasi menu per peran pada [`main.py`](../main.py) serta kelas aktor di [`models/`](../models/) |
| **Swimlane (`Sistem`)** | Orkestrasi pada [`services/`](../services/) (`auth_service.py`, `lowongan_service.py`, `lamaran_service.py`, `verifikasi_service.py`) & utilitas [`util/`](../util/) (`report_generator.py`, `validator.py`, `cli_theme.py`) |
| **Decision Node (`[Ya]` / `[Tidak]`)** | Percabangan logika `if ... else` pada `services/` serta validasi di `models/` dan `util/validator.py` |
| **Action Simpan / Perbarui Data** | Pemanggilan metode `*_dao_impl.py` (`PenggunaDAOImpl`, `PerusahaanDAOImpl`, `LowonganDAOImpl`, `LamaranDAOImpl`) ke MySQL |

### Traceability Matrix Alur Utama

| Alur Bisnis | Entry Point (`main.py`) | Orkestrasi (`services/`) | Validasi & Aksi (`models/` & `util/`) | Persistensi (`dao/` & DB) |
| :--- | :--- | :--- | :--- | :--- |
| **Login & Dashboard Polimorfik** | `_jalankan_menu_awal()` | `AuthService.login()` | Cek `status_aktif` & `verifikasi_password()`, `tampilkan_dashboard()` | `PenggunaDAOImpl.find_by_email()`, `Session.login()` |
| **Pengajuan Lamaran User** | `_jalankan_dashboard_user()` | `LamaranService.ajukan_lamaran()` | Cek `cv_path`, lowongan `TERBUKA`, PT `DISETUJUI`, `User.kirim_lamaran()` | `LamaranDAOImpl.cek_sudah_melamar()`, `insert()` |
| **Keputusan HRD & Surat PDF** | `_jalankan_dashboard_hrd()` | `LamaranService.proses_keputusan()` | `HRD.putuskan_status()`, `Lamaran.ubah_status()`, `ReportGenerator.buat_laporan_keputusan()` | `LamaranDAOImpl.update_status()` (`STATUS`, `report_path`) |
| **Verifikasi & Promosi Role** | `_jalankan_dashboard_admin_sistem()` | `VerifikasiService.proses_verifikasi()` | Cek `USER` & `ada_pengajuan_pending()`, `PengajuanPerusahaan.setujui()`/`tolak()` | `PerusahaanDAOImpl.simpan_perusahaan_dan_pengajuan()`, `PenggunaDAOImpl.update()` |
| **Pencabutan Status PT** | `_jalankan_dashboard_admin_sistem()` | `VerifikasiService.ubah_status_perusahaan()` | `AdminSistem.kelola_perusahaan()` ke status selain `DISETUJUI` | `PerusahaanDAOImpl.update_perusahaan()`, `LowonganDAOImpl.tutup_semua_by_perusahaan()` |
