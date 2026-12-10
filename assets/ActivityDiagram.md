# GET A JOB — Activity Diagram (Panduan Belajar, Presentasi & Demonstrasi PBO)

> **Identitas Diagram**
> * **Jenis Diagram:** UML Activity Diagram (*Behavioral Workflow Diagram*)
> * **Topik:** Alur Kerja Proses Bisnis Utama Portal Lowongan Kerja **GET A JOB** (Pelamaran & PDF, Verifikasi PT & Promosi Role, serta HRD & Publikasi Lowongan)
> * **File Visual Terkait:** [`assets/diagrams/activity.drawio`](diagrams/activity.drawio) | [`assets/diagrams/activity.webp`](diagrams/activity.webp)
> * **Source of Truth Codebase:** `main.py`, `models/`, `services/`, `dao/`, `util/`
> * **Keterkaitan Diagram Lain:** Setiap aktivitas mengimplementasikan *use case* pada [`useCase.md`](useCase.md), memanggil kelas/method dari [`classDiagram.md`](classDiagram.md), dan rincian panggilan antar-objeknya dijabarkan pada [`SequenceDiagram.md`](SequenceDiagram.md).

---

## Daftar Isi

1. [Tujuan dan Konsep Dasar Activity Diagram](#tujuan-dan-konsep-dasar-activity-diagram)
2. [Activity 1: Pengajuan Lamaran, Seleksi HRD & Pembuatan Laporan PDF](#activity-1-pengajuan-lamaran-seleksi-hrd--pembuatan-laporan-pdf)
3. [Activity 2: Pendaftaran Perusahaan & Verifikasi (`User` -> `AdminPerusahaan`)](#activity-2-pendaftaran-perusahaan--verifikasi-user---adminperusahaan)
4. [Activity 3: Pengelolaan Akun HRD & Publikasi Lowongan Pekerjaan](#activity-3-pengelolaan-akun-hrd--publikasi-lowongan-pekerjaan)
5. [Penjelasan Konsep OOP di Balik Alur Activity](#penjelasan-konsep-oop-di-balik-alur-activity)
6. [Bukti Implementasi Codebase](#bukti-implementasi-codebase)
7. [PlantUML Lengkap](#plantuml-lengkap)
8. [Panduan Cepat Presentasi & Tanya Jawab Dosen](#panduan-cepat-presentasi--tanya-jawab-dosen)

---

## Tujuan dan Konsep Dasar Activity Diagram

Untuk mahasiswa semester 3, **Activity Diagram** paling mudah dipahami sebagai *flowchart* versi OOP yang dibagi ke dalam kolom tanggung jawab (**Swimlane**). Diagram ini menjawab: **"Langkah demi langkah proses bisnis berjalan dari siapa ke siapa, syarat kondisi apa yang harus dilewati (`Decision Node`), dan kapan data menyentuh database atau PDF?"**

Standar pemodelan yang dipakai pada [`activity.drawio`](diagrams/activity.drawio):
1. **Swimlane (Partisi Tanggung Jawab):** Memisahkan aktivitas antar-aktor (`User`, `AdminPerusahaan`, `HRD`, `AdminSistem`), lapisan orkestrasi (`MainApp`, `services/`), utilitas (`ReportGenerator`), dan persistensi (`DAO` / `MySQL`).
2. **Initial Node (`start`) & Final Node (`stop`):** Setiap skenario dimulai dari satu titik awal dan berakhir tuntas (baik jalur sukses maupun jalur gagal/batal).
3. **Decision Node & Guard Condition (`[Ya]` / `[Tidak]`):** Mewakili percabangan `if ... else` aktual di `main.py`, `services/`, dan validasi `models/`.

---

## Activity 1: Pengajuan Lamaran, Seleksi HRD & Pembuatan Laporan PDF

### Penjelasan Alur Langkah demi Langkah
1. **Pencarian & Pengajuan (`User`):** `User` membuka menu *Cari & Filter Lowongan* (`main.py` `L474-L564`) atau *Kirim Lamaran Pekerjaan* (`L566-L570`), lalu masuk ke fungsi pembantu `_proses_kirim_lamaran_user()` (`L415-L445`).
2. **Pengecekan Precondition CV di CLI (`user.cv_path`):**
   * Jika `not user.cv_path` (`[Tidak]`), CLI memberi opsi *"Ingin upload CV sekarang?"*. Bila setuju, user memilih file lewat `_pilih_file_cv()` dan `AuthService.unggah_cv_user()` menyalin berkas `.pdf/.doc/.docx` ke folder `dokumen/{safe_email}/`. *(Catatan: apabila `LamaranService.ajukan_lamaran()` dipanggil langsung tanpa CV, service tetap menolaknya sebagai precondition wajib di `L28-L29`).*
3. **Validasi Bisnis (`LamaranService.ajukan_lamaran()`):**
   * Mengecek lowongan ada, berstatus `TERBUKA`, perusahaan `DISETUJUI`, dan belum pernah melamar lewat `LamaranDAOImpl.cek_sudah_melamar()`.
   * Jika **gagal (`[Tidak]`)**, pesan gagal ditampilkan dan alur berhenti.
   * Jika **lolos (`[Ya]`)**, `User.kirim_lamaran(lowongan)` membentuk objek `Lamaran` (`STATUS=MENUNGGU_REVIEW`) dan `LamaranDAOImpl.insert()` menyimpannya ke MySQL.
4. **Review, Keputusan & PDF (`HRD`, `ReportGenerator`, `MySQL`):**
   * `HRD` meninjau detail & membuka berkas CV pelamar (`_buka_file_cv()`), lalu menginput keputusan (`DITERIMA` / `DITOLAK`) dan catatan evaluasi (`catatan_hrd`).
   * `LamaranService.proses_keputusan()` memanggil `HRD.putuskan_status()`. Jika kepemilikan perusahaan atau status `MENUNGGU_REVIEW` gagal (`[Tidak]`), error validasi `ValueError` ditampilkan.
   * Jika valid (`[Ya]`), `ReportGenerator.buat_laporan_keputusan()` mencetak Surat Keputusan PDF (memasukkan `catatan_hrd` ke isi PDF) di `report/{safe_email}/...pdf`, mengisi `lamaran.report_path`, lalu `LamaranDAOImpl.update_status()` memperbarui `STATUS` dan `report_path` ke MySQL. *(Ingat: `catatan_hrd` hanya in-memory dan tidak ditulis ke kolom tabel `lamaran`).*

### Skenario Nyata di Demo
Pelamar bernama *Budi* belum mengunggah CV lalu langsung memilih *Kirim Lamaran* ke ID lowongan `3`. Aplikasi langsung menawarkan upload `cv_budi.pdf`, menyimpannya ke `dokumen/`, lalu memasukkan lamaran ke MySQL. Saat *Rina (HRD)* menerima lamaran Budi dengan catatan *"Lolos tahap administrasi"*, file `laporan_lamaran_1_Budi_diterima.pdf` terbit di folder `report/`.

---

## Activity 2: Pendaftaran Perusahaan & Verifikasi (`User` -> `AdminPerusahaan`)

### Penjelasan Alur Langkah demi Langkah
1. **Input Pengajuan (`User`):** `User` memilih Menu 5 (*Ajukan Pendaftaran Perusahaan*) di `_jalankan_dashboard_user()` (`main.py` `L686-L697`) dan mengisi nama, alamat, email, serta deskripsi perusahaan.
2. **Validasi Pengajuan (`VerifikasiService.ajukan_perusahaan()`):**
   * Mengecek bahwa akun masih ber-role `USER` (`L46`) dan tidak memiliki pengajuan lain yang sedang `DIAJUKAN` melalui `PerusahaanDAOImpl.ada_pengajuan_pending()` (`L48`).
   * Jika tidak valid (`[Tidak]`), pesan error dikembalikan. Jika valid (`[Ya]`), `User.ajukan_perusahaan()` membuat `PengajuanPerusahaan(DIAJUKAN)` dan `PerusahaanDAOImpl.insert_pengajuan()` menyimpannya ke tabel `pengajuan_perusahaan`.
3. **Verifikasi oleh `AdminSistem` (`VerifikasiService.proses_verifikasi()`):**
   * `AdminSistem` memeriksa daftar pengajuan dan memilih setujui atau tolak.
   * **Jika `[Tidak / Tolak]`:** Alasan penolakan divalidasi tidak kosong (`Validator.cek_teks()`), `pengajuan.tolak()` mengubah status ke `DITOLAK`, dan `PerusahaanDAOImpl.update_status_pengajuan()` menyimpan ke MySQL. Akun pemohon tetap `USER`.
   * **Jika `[Ya / Setuju]`:** `pengajuan.setujui()` membentuk objek `Perusahaan(DISETUJUI)`, lalu `PerusahaanDAOImpl.simpan_perusahaan_dan_pengajuan()` melakukan **satu transaksi** (`INSERT perusahaan` + `UPDATE pengajuan_perusahaan`). Selanjutnya `VerifikasiService` menginstansiasi objek `AdminPerusahaan` dengan `id_pengguna` yang sama dan memanggil `PenggunaDAOImpl.update(admin_pt)` (`UPDATE pengguna SET role='ADMIN_PERUSAHAAN', id_perusahaan=%s, jabatan=NULL`), sehingga data profil dan lamaran lama pemohon tetap utuh.

### Skenario Nyata di Demo
*Andi* (role `USER`) mendaftarkan *PT Nusantara Tech*. Bila Andi mencoba mengirim pengajuan kedua sebelum diverifikasi, sistem langsung menolaknya. Saat *AdminSistem* menyetujui pengajuan pertama, pada login berikutnya Andi otomatis disambut **Dashboard Admin Perusahaan** berwarna biru.

---

## Activity 3: Pengelolaan Akun HRD & Publikasi Lowongan Pekerjaan

### Penjelasan Alur Langkah demi Langkah
1. **Pembuatan / Pengelolaan Akun HRD (`AdminPerusahaan`):**
   * Melalui Menu 2 & 3 pada `_jalankan_dashboard_admin_perusahaan()` (`main.py` `L353-L400`), `AdminPerusahaan` membuat akun HRD (`buat_akun_hrd()`), mengubah jabatan (`ubah_jabatan_hrd()`), atau menonaktifkan HRD (`nonaktifkan_hrd()`).
   * `VerifikasiService` mengecek keunikan email (`find_by_email()`) serta validasi teks input. Bila valid (`[Ya]`), akun `HRD` disimpan atau diperbarui melalui `PenggunaDAOImpl.insert()` / `update()`.
2. **Publikasi & Pengelolaan Lowongan (`HRD` & `LowonganService`):**
   * `HRD` login dan membuka Menu 1 (*Buat Lowongan Baru*) atau Menu 2 (*Kelola Lowongan Perusahaan*).
   * **Penjagaan Status Perusahaan:** Pada `HRD.buat_lowongan(..., langsung_buka=True)` dan `HRD.buka_lowongan()` (`models/hrd.py` `L69-L70, L103`), sistem mengecek apakah perusahaan berstatus `DISETUJUI`. Jika perusahaan dicabut statusnya oleh `AdminSistem`, pembukaan lowongan ditolak **dan** seluruh lowongan aktif sebelumnya otomatis ditutup oleh `LowonganDAOImpl.tutup_semua_by_perusahaan()`. *(Jika perusahaan belum `DISETUJUI`, `HRD` masih dapat menyimpan lowongan dalam status `DRAFT` saat `langsung_buka=False`).*
   * **Validasi Detail & Gaji:** `LowonganService` memeriksa teks dan rentang gaji (`Validator.cek_rentang_gaji()`: gaji `>= 0` dan `gaji_max >= gaji_min`). Jika valid (`[Ya]`), `LowonganDAOImpl.insert()`/`update()` menyimpan lowongan dengan status `TERBUKA`, `DRAFT`, atau `DITUTUP`.

---

## Penjelasan Konsep OOP di Balik Alur Activity

* **Single Responsibility per Swimlane:** UI (`main.py`) hanya mengurusi interaksi CLI dan pertanyaan konfirmasi seperti *"Ingin upload CV sekarang?"*, sementara aturan bisnis inti (`_validasi_perusahaan()`, `ubah_status()`, `cek_rentang_gaji()`) tetap terjaga di dalam `models/` dan `services/`. Artinya, meski service dipanggil tanpa CLI (misalnya oleh unit test), aturan tetap berlaku.
* **Transactional Consistency & Atomic Update:** Pada Activity 2 (`simpan_perusahaan_dan_pengajuan`), kegagalan memperbarui pengajuan membatalkan insert perusahaan (`conn.rollback()`); dan pada Activity 1 (`proses_keputusan`), apabila `ReportGenerator` melempar `OSError`, database belum terlanjur di-`UPDATE` ke status akhir.
* **Lifecycle Enforcement (State Machine):** Status `Lowongan` (`DRAFT`/`TERBUKA`/`DITUTUP`) dan `Lamaran` (`MENUNGGU_REVIEW` -> `DITERIMA`/`DITOLAK`) dikendalikan lewat method model agar status tidak melompat secara ilegal.

---

## Bukti Implementasi Codebase

| Alur / Node Activity Diagram | Path File Relatif | Nomor Baris Aktual | Bagian Kode Relevan | Hubungan dengan Diagram |
| :--- | :--- | :--- | :--- | :--- |
| **Act 1: Cari & Konfirmasi Lamar** | `main.py` | `L448`, `L474-L570` (`main.py`), `L415-L445` (`main.py`) | `_jalankan_dashboard_user()` Menu 1 & 2, `_proses_kirim_lamaran_user()` | Aksi awal `User` mencari lowongan lalu masuk alur lamar + cek CV di CLI |
| **Act 1: Decision `CV sudah diunggah?` & Upload** | `main.py`, `services/auth_service.py` | `L426-L442` (`main.py`), `L144-L176` (`auth_service.py`) | `if not user.cv_path:`, `auth_service.unggah_cv_user()`, `simpan_file_cv()` | Cabang `[Tidak]` pada Activity 1 saat pelamar mengunggah CV langsung di CLI |
| **Act 1: Validasi & Simpan Lamaran** | `services/lamaran_service.py`, `models/user.py`, `dao/lamaran_dao_impl.py` | `L27-L49` (`lamaran_service.py`), `L69-L77` (`user.py`), `L117-L155` (`lamaran_dao_impl.py`) | `ajukan_lamaran()`, `User.kirim_lamaran()`, `cek_sudah_melamar()`, `insert()` | Decision `Lowongan TERBUKA & belum pernah melamar?` dan `INSERT INTO lamaran` |
| **Act 1: Keputusan HRD, PDF & Update MySQL** | `main.py`, `services/lamaran_service.py`, `models/hrd.py`, `models/lamaran.py`, `util/report_generator.py`, `dao/lamaran_dao_impl.py` | `L849-L932` (`main.py`), `L90-L117` (`lamaran_service.py`), `L130-L134` (`hrd.py`), `L74-L80` (`lamaran.py`), `L100-L157` (`report_generator.py`), `L157-L176` (`lamaran_dao_impl.py`) | `proses_keputusan()`, `putuskan_status()`, `ubah_status()`, `buat_laporan_keputusan()`, `update_status()` | Validasi perusahaan/status, cetak PDF (dengan `catatan_hrd`), lalu `UPDATE` `STATUS` & `report_path` |
| **Act 2: Pengajuan Pendaftaran PT** | `main.py`, `services/verifikasi_service.py`, `dao/perusahaan_dao_impl.py` | `L686-L697` (`main.py`), `L37-L63` (`verifikasi_service.py`), `L192-L235` (`perusahaan_dao_impl.py`) | `ajukan_perusahaan()`, `ada_pengajuan_pending()`, `insert_pengajuan()` | Decision role `USER` & tidak ada pengajuan `DIAJUKAN`, lalu `INSERT` pengajuan |
| **Act 2: Verifikasi, Transaksi PT & Promosi STI** | `services/verifikasi_service.py`, `models/admin_sistem.py`, `models/pengajuan_perusahaan.py`, `dao/perusahaan_dao_impl.py`, `dao/pengguna_dao_impl.py` | `L71-L122` (`verifikasi_service.py`), `L27-L34` (`admin_sistem.py`), `L89-L112` (`pengajuan_perusahaan.py`), `L237-L307` (`perusahaan_dao_impl.py`), `L198-L263` (`pengguna_dao_impl.py`) | `proses_verifikasi()`, `setujui()`/`tolak()`, `simpan_perusahaan_dan_pengajuan()`, `PenggunaDAOImpl.update()` | Percabangan `[Ya / Setuju]` (`AdminPerusahaan` STI update) vs `[Tidak / Tolak]` |
| **Act 3: Kelola & Buat Akun HRD** | `main.py`, `services/verifikasi_service.py`, `models/admin_perusahaan.py`, `dao/pengguna_dao_impl.py` | `L353-L400` (`main.py`), `L194-L262` (`verifikasi_service.py`), `L32-L64` (`admin_perusahaan.py`), `L175-L263` (`pengguna_dao_impl.py`) | `buat_akun_hrd()`, `ubah_jabatan_hrd()`, `nonaktifkan_hrd()`, `insert()`/`update()` | Aktivitas `AdminPerusahaan` membuat, mengubah jabatan, dan menonaktifkan `HRD` |
| **Act 3: Publikasi Loker & Pencabutan Status PT** | `main.py`, `services/lowongan_service.py`, `models/hrd.py`, `models/lowongan.py`, `services/verifikasi_service.py`, `dao/lowongan_dao_impl.py` | `L733-L847` (`main.py`), `L65-L146` (`lowongan_service.py`), `L50-L112` (`hrd.py`), `L125-L148` (`lowongan.py`), `L152-L173` (`verifikasi_service.py`), `L173-L194` (`lowongan_dao_impl.py`) | `_validasi_perusahaan_disetujui()`, `buat/ubah/buka/tutup_lowongan()`, `tutup_semua_by_perusahaan()` | Decision status `Perusahaan == DISETUJUI`, validasi gaji, dan penyimpanan status `DRAFT/TERBUKA/DITUTUP` |

---

## PlantUML Lengkap

Ketiga blok PlantUML berikut selaras dengan seluruh alur dan guard pada [`assets/diagrams/activity.drawio`](diagrams/activity.drawio) serta kode terbaru:

### 1. PlantUML — Activity Diagram 1: Pengajuan Lamaran, Seleksi HRD & PDF

```plantuml
@startuml
skinparam shadowing false
skinparam activity {
    BackgroundColor #F8FAFC
    BorderColor #334155
    ArrowColor #475569
    DiamondBackgroundColor #FEF9C3
    DiamondBorderColor #A16207
}

title Activity 1 - Pengajuan Lamaran, Seleksi HRD & Pembuatan Laporan PDF

|User (Pelamar)|
start
:Cari lowongan (keyword, lokasi, gaji_min);
:Pilih lowongan & ajukan lamaran;

if (CV sudah diunggah?\n(user.cv_path)) then ([Tidak])
    :Unggah CV (.pdf/.doc/.docx)\nAuthService.unggah_cv_user();
else ([Ya])
endif

|MainApp & LamaranService / AuthService|
:LamaranService.ajukan_lamaran()\nfind_by_id & cek_sudah_melamar;

if (Lowongan TERBUKA &\nbelum pernah melamar?) then ([Tidak])
    :Tampilkan pesan gagal &\nbatalkan pengajuan;
    stop
else ([Ya])
    :User.kirim_lamaran(lowongan)\nLamaranDAOImpl.insert();

    |ReportGenerator & MySQL (DAO)|
    :MySQL: INSERT INTO lamaran\n(STATUS=MENUNGGU_REVIEW, report_path='');

    |HRD|
    :HRD: Review lamaran & CV\nInput status & catatan_hrd\n(disimpan in-memory ke PDF);

    |MainApp & LamaranService / AuthService|
    :LamaranService.proses_keputusan()\nHRD.putuskan_status();

    if (Milik perusahaan HRD &\nstatus MENUNGGU_REVIEW?) then ([Tidak])
        :Tampilkan error validasi;
        stop
    else ([Ya])
        |ReportGenerator & MySQL (DAO)|
        :ReportGenerator:\nbuat_laporan_keputusan()\n-> report/{email}/*.pdf;
        :LamaranDAOImpl.update_status()\nMySQL: UPDATE lamaran SET STATUS=%s, report_path=%s;

        |HRD|
        :Tampilkan keputusan berhasil &\npath laporan PDF;
        stop
    endif
endif
@enduml
```

### 2. PlantUML — Activity Diagram 2: Pendaftaran Perusahaan & Verifikasi

```plantuml
@startuml
skinparam shadowing false
skinparam activity {
    BackgroundColor #F8FAFC
    BorderColor #334155
    ArrowColor #475569
    DiamondBackgroundColor #FEF9C3
    DiamondBorderColor #A16207
}

title Activity 2 - Pendaftaran Perusahaan & Verifikasi (Promosi Role User -> AdminPerusahaan)

|User (Pemohon)|
start
:Isi form pengajuan perusahaan\n(nama, alamat, email, deskripsi);

|VerifikasiService & DAO|
:VerifikasiService.ajukan_perusahaan()\nCek role USER & ada_pengajuan_pending();

if (Input valid, role USER &\nbelum ada DIAJUKAN?) then ([Tidak])
    |User (Pemohon)|
    :Tampilkan pesan error pengajuan;
    stop
else ([Ya])
    |VerifikasiService & DAO|
    :Buat PengajuanPerusahaan(DIAJUKAN)\nPerusahaanDAOImpl.insert_pengajuan();

    |MySQL Database|
    :MySQL: INSERT INTO pengajuan_perusahaan (DIAJUKAN);

    |AdminSistem|
    :AdminSistem: Tinjau daftar pengajuan\n& input keputusan;

    |VerifikasiService & DAO|
    :VerifikasiService.proses_verifikasi()\nAdminSistem.verifikasi_pengajuan();

    if (Pengajuan disetujui?) then ([Tidak / Tolak])
        :pengajuan.tolak(admin, alasan)\nPerusahaanDAOImpl.update_status_pengajuan();

        |MySQL Database|
        :MySQL: UPDATE pengajuan_perusahaan\nSET STATUS='DITOLAK', alasan;
        stop
    else ([Ya / Setuju])
        |VerifikasiService & DAO|
        :pengajuan.setujui(admin)\nsimpan_perusahaan_dan_pengajuan()\n& buat AdminPerusahaan(pemohon);

        |MySQL Database|
        :MySQL: INSERT perusahaan (DISETUJUI)\n& UPDATE pengajuan (DISETUJUI);
        :PenggunaDAOImpl.update(admin_pt):\nUPDATE pengguna SET role='ADMIN_PERUSAHAAN',\nid_perusahaan=%s, jabatan=NULL;

        |AdminSistem|
        :Tampilkan sukses & status\npromosi User -> AdminPerusahaan;
        stop
    endif
endif
@enduml
```

### 3. PlantUML — Activity Diagram 3: Pengelolaan Akun HRD & Publikasi Lowongan

```plantuml
@startuml
skinparam shadowing false
skinparam activity {
    BackgroundColor #F8FAFC
    BorderColor #334155
    ArrowColor #475569
    DiamondBackgroundColor #FEF9C3
    DiamondBorderColor #A16207
}

title Activity 3 - Pengelolaan Akun HRD & Publikasi Lowongan Pekerjaan

|AdminPerusahaan|
start
:AdminPerusahaan: Pilih buat /\nubah jabatan / nonaktifkan HRD;

|VerifikasiService & LowonganService|
:VerifikasiService: buat_akun_hrd /\nubah_jabatan_hrd / nonaktifkan_hrd;

if (Perusahaan DISETUJUI &\ndata HRD valid?) then ([Tidak])
    |AdminPerusahaan|
    :Tampilkan pesan error HRD;
    stop
else ([Ya])
    |MySQL Database|
    :PenggunaDAOImpl.insert / update:\nMySQL simpan / update akun HRD;

    |HRD|
    :HRD: Login & buka menu\nKelola Lowongan Perusahaan;

    if (Status Perusahaan DISETUJUI?\n(Cabut -> Tutup Loker)) then ([Tidak])
        |VerifikasiService & LowonganService|
        :Tolak akses pengelolaan lowongan;
        stop
    else ([Ya])
        |HRD|
        :Input detail lowongan\n(posisi, syarat, lokasi, gaji_min..max, langsung_buka);

        |VerifikasiService & LowonganService|
        :LowonganService.buat_lowongan()\n/ ubah / buka / tutup_lowongan();

        if (Rentang gaji & detail valid?) then ([Tidak])
            |AdminPerusahaan|
            :Tampilkan error validasi lowongan;
            stop
        else ([Ya])
            |MySQL Database|
            :LowonganDAOImpl.insert / update:\nMySQL INSERT/UPDATE lowongan\n(Status TERBUKA / DRAFT / DITUTUP);

            |HRD|
            :Tampilkan konfirmasi publikasi /\nperubahan status lowongan;
            stop
        endif
    endif
endif
@enduml
```

---

## Panduan Cepat Presentasi & Tanya Jawab Dosen

### Alur Demo Singkat yang Bisa Ditunjukkan di Terminal
1. **Activity 1:** Login `User` tanpa CV -> klik *Kirim Lamaran* -> langsung terpicu tawaran upload CV -> kirim lamaran -> ganti login `HRD` -> putuskan `DITERIMA` -> buka PDF yang baru muncul di `report/`.
2. **Activity 2:** Login `User` baru -> *Ajukan Pendaftaran Perusahaan* -> ganti login `AdminSistem` -> setujui pengajuan -> login kembali pakai akun pemohon tersebut dan tunjukkan role otomatis menjadi `ADMIN_PERUSAHAAN`.
3. **Activity 3:** Sebagai `AdminPerusahaan`, buat 1 akun `HRD` -> login sebagai `HRD` tersebut -> buat lowongan `TERBUKA` -> (uji ekstra) login `AdminSistem` ubah status PT jadi `DITOLAK` dan tunjukkan lowongan otomatis tertutup.

### Simulasi Pertanyaan Dosen
* **Q: Di Activity 1, kalau `User` memilih `Tidak` saat ditawarkan *"Ingin upload CV sekarang?"*, apakah sistem crash atau tetap melamar?**
  **A:** Tidak crash dan tidak melamar. Pada `main.py` (`L428-L434`), sistem menampilkan pesan informatif *"Pengajuan lamaran dibatalkan..."* lalu `return`. Kalaupun `LamaranService.ajukan_lamaran()` dipanggil langsung tanpa melalui CLI prompt itu, `L28-L29` mengembalikan `(False, "CV wajib diunggah sebelum mengajukan lamaran.")`.
* **Q: Kenapa di Activity 2 promosi role dilakukan lewat `UPDATE pengguna`, bukan buat akun baru?**
  **A:** Karena proyek ini memakai **Single Table Inheritance (STI)** pada tabel `pengguna` (`dao/pengguna_dao_impl.py` `L233-L250`). Kolom `nomor_telepon`, `alamat`, dan `cv_path` serta FK pada `lamaran` dan `pengajuan_perusahaan` yang memakai `id_pengguna` pemohon tetap terjaga utuh.
* **Q: Di Activity 3, kapan `DRAFT` terjadi pada `Lowongan`?**
  **A:** Ketika `HRD` membuat lowongan dengan `langsung_buka=False` (memilih `Tidak` pada pertanyaan konfirmasi *"Langsung buka lowongan (TERBUKA)?"* di `main.py` `L752-L754`), status awalnya disimpan sebagai `StatusLowongan.DRAFT` (`models/lowongan.py` `L26`).
