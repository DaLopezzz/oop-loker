# GET A JOB — Use Case Diagram (Panduan Belajar, Presentasi & Demonstrasi PBO)

> **Identitas Diagram**
> * **Jenis Diagram:** UML Use Case Diagram
> * **Topik:** Peta Kebutuhan Fungsional, Hak Akses Peran (*Role-Based Access*), dan Batas Sistem Portal Lowongan Kerja **GET A JOB**
> * **File Visual Terkait:** [`assets/diagrams/usecase.drawio`](diagrams/usecase.drawio) | [`assets/diagrams/usecase.webp`](diagrams/usecase.webp)
> * **Source of Truth Codebase:** `main.py`, `models/`, `services/`, `dao/`, `util/`
> * **Keterkaitan Diagram Lain:** Setiap *use case* pada dokumen ini dijabarkan struktur kelasnya di [`classDiagram.md`](classDiagram.md), alur kerjanya di [`ActivityDiagram.md`](ActivityDiagram.md), serta pertukaran pesan objeknya di [`SequenceDiagram.md`](SequenceDiagram.md).

---

## Daftar Isi

1. [Tujuan dan Konsep Dasar Use Case Diagram](#tujuan-dan-konsep-dasar-use-case-diagram)
2. [Batas Sistem (System Boundary) & Alur Pra/Pasca-Autentikasi](#batas-sistem-system-boundary--alur-prapasca-autentikasi)
3. [Aktor, Hak Akses, dan Penjelasan Setiap Use Case](#aktor-hak-akses-dan-penjelasan-setiap-use-case)
4. [Relasi Use Case (`«include»`, `«extend»`, Precondition, dan Postcondition)](#relasi-use-case-include-extend-precondition-dan-postcondition)
5. [Skenario Nyata & Keterkaitan dengan Implementasi OOP](#skenario-nyata--keterkaitan-dengan-implementasi-oop)
6. [Bukti Implementasi Codebase](#bukti-implementasi-codebase)
7. [PlantUML Lengkap](#plantuml-lengkap)
8. [Panduan Cepat Presentasi & Tanya Jawab Dosen](#panduan-cepat-presentasi--tanya-jawab-dosen)

---

## Tujuan dan Konsep Dasar Use Case Diagram

Jika dilihat dari sudut pandang mahasiswa semester 3, **Use Case Diagram** adalah "peta menu dan hak akses" sistem dari sisi pengguna. Sebelum membahas isi atribut kelas atau query SQL, diagram ini menjawab pertanyaan paling mendasar: **siapa saja penggunanya (`Actor`), fitur apa saja yang boleh dijalankan (`Use Case`), dan apa batasan tanggung jawab sistem (`System Boundary`)?**

Di aplikasi CLI **GET A JOB**, Use Case Diagram memiliki tiga fungsi utama saat presentasi dan demonstrasi:
1. **Membuktikan pemisahan kewenangan antarperan (*separation of concerns*):** `User` tidak bisa membuka lowongan atau menyetujui lamaran; `AdminPerusahaan` mengelola profil perusahaan dan akun HRD, tetapi tidak merekrut pelamar secara langsung; `HRD` mengelola lowongan dan menyeleksi pelamar; sementara `AdminSistem` bertindak sebagai regulator global yang memverifikasi perusahaan dan menonaktifkan akun.
2. **Menjembatani rancangan OOP dengan menu nyata aplikasi:** Di `main.py`, setiap peran punya loop menu masing-masing (`_jalankan_dashboard_user()`, `_jalankan_dashboard_admin_perusahaan()`, `_jalankan_dashboard_hrd()`, `_jalankan_dashboard_admin_sistem()`) yang dipanggil setelah login.
3. **Menghindari kesalahpahaman fitur fiktif:** Tidak ada fitur *hard delete* akun dari menu `AdminSistem` (hanya aktif/nonaktif akun), dan `Kirim Lamaran Pekerjaan` memakai *precondition* CV valid — bukan `«include»` otomatis dari lapisan model/service.

---

## Batas Sistem (System Boundary) & Alur Pra/Pasca-Autentikasi

Kotak **`GET A JOB (System Boundary)`** menandai batas antara aktor eksternal (di luar kotak) dengan fitur internal yang benar-benar disediakan aplikasi CLI Python (di dalam kotak).

Secara garis besar, alur eksekusi di `main.py` terbagi menjadi dua fase:
1. **Fase Pra-Autentikasi (`Pengunjung` / `GUEST`):**
   * Saat aplikasi dijalankan (`main()` di `main.py`), belum ada objek `Pengguna` di dalam `Session`.
   * Pengunjung hanya disuguhi tiga pilihan di menu awal: **Login** (`1`), **Sign Up (Registrasi User)** (`2`), atau **Keluar** (`0`).
   * Secara visual, semua tampilan pra-autentikasi memakai panel border gradien tetap `#304B8E` + `#FFFFFF` melalui `CLITheme`.
2. **Fase Pasca-Autentikasi (`User`, `AdminPerusahaan`, `HRD`, `AdminSistem`):**
   * Setelah `AuthService.login()` memverifikasi email, `status_aktif`, dan hash password SHA-256 (`Pengguna.verifikasi_password()`), sistem menyimpan objek akun ke `Session` dan menampilkan **Tampil Dashboard (Polimorfik per Role)** melalui `pengguna.tampilkan_dashboard()`.
   * Keempat aktor terautentikasi juga berbagi dua use case umum: **Ubah Profil & Password Akun** (garis putus-putus abu-abu `Ubah Profil & Password Akun` di diagram, pada `User` diakses dari sub-menu *Kelola Profil & Unggah CV*) dan **Logout** (`AuthService.logout()`).

---

## Aktor, Hak Akses, dan Penjelasan Setiap Use Case

### 0. Pengunjung (`GUEST` — Sebelum Autentikasi)
* **`Sign Up (Registrasi User)`**: Membuat akun pencari kerja baru (`User`) lewat `AuthService.sign_up()`. Wajib mengisi `nama`, `email`, `password`, dan `konfirmasi_password`, serta opsional `nomor_telepon` dan `alamat`. Validasi format email dan input kosong berjalan berulang di `_input_email_loop()` / `_input_teks_loop()` dengan opsi mengetik `'0'` untuk batal.
* **`Login`**: Mengautentikasi pengguna ke sistem lewat `AuthService.login()`. Sistem mengecek keberadaan email, status aktif akun (`pengguna.status_aktif`), serta kecocokan password, lalu mengarahkan ke dashboard sesuai kelas turunan `Pengguna` yang aktif.

### 1. User (`User` — Pencari Kerja)
* **`Cari & Filter Lowongan (Keyword, Lokasi, Gaji Min)`**: Menampilkan daftar lowongan berstatus `TERBUKA` dari perusahaan yang berstatus `DISETUJUI` lewat `LowonganService.cari_lowongan()`. Dilengkapi input *autocomplete* (`CLITheme.input_dengan_saran()`) untuk kata kunci posisi/deskripsi serta lokasi, ditambah filter `gaji_min` (`loker.gaji_max >= gaji_min`). Setelah daftar tampil, `User` dapat langsung memilih melamar (*extend*).
* **`Kirim Lamaran Pekerjaan`**: Mengajukan lamaran pada ID lowongan tertentu.
  * *Aturan Bisnis Inti:* Di `LamaranService.ajukan_lamaran()` dan `User.kirim_lamaran()`, `User` **wajib** memiliki `cv_path` yang valid, lowongan harus `TERBUKA`, perusahaan harus `DISETUJUI`, dan `User` belum pernah melamar lowongan yang sama (`uq_lamaran_user_lowongan`).
  * *Kemudahan UX di CLI:* Pada `main.py` (`_proses_kirim_lamaran_user()`), apabila `not user.cv_path`, antarmuka CLI terlebih dahulu menawarkan *"Ingin upload CV sekarang?"* (`CLITheme.konfirmasi_panah()`). Jika `User` menolak atau batal, pengajuan dihentikan sebelum mencapai `LamaranService`.
* **`Kelola Profil & Unggah CV (.pdf / .doc / .docx)`**: Sub-menu 3 berisi **Ubah Profil** (`nama`, `email`, `nomor_telepon`, `alamat`), **Unggah CV** lewat dialog penyimpanan lokal `tkinter.filedialog` (dengan fallback ketik path manual di `_pilih_file_cv()`), dan **Ubah Password**. Berkas CV yang valid disalin `AuthService.simpan_file_cv()` ke folder `dokumen/{safe_email}/{safe_nama}{ext}`.
* **`Pantau Status Lamaran (& Buka Laporan PDF)`**: Menampilkan seluruh lamaran milik pelamar beserta status terbarunya (`MENUNGGU_REVIEW`, `DITERIMA`, `DITOLAK`), rincian lowongan/HRD penanggung jawab, dan konfirmasi untuk membuka berkas PDF Surat Keputusan apabila `report_path` sudah tersedia.
* **`Ajukan Pendaftaran Perusahaan (Maks. 1 Pengajuan DIAJUKAN)`**: Memungkinkan akun ber-role `USER` mengajukan pendirian profil perusahaan lewat `VerifikasiService.ajukan_perusahaan()`. Dibatasi maksimal 1 pengajuan aktif berstatus `DIAJUKAN` (`PerusahaanDAOImpl.ada_pengajuan_pending()`).
* **Use Case Umum (`Tampil Dashboard`, `Ubah Profil & Password Akun`, `Logout`)**: Terhubung via garis putus-putus pasca-login (akses ubah profil & password untuk `User` terpadu di Menu 3).

### 2. Admin Perusahaan (`AdminPerusahaan`)
* **`Lihat & Kelola Profil Perusahaan`**: Menampilkan kartu detail `Perusahaan` terkait (`nama`, `alamat`, `email`, `deskripsi`, `status_verifikasi`) dan memperbaruinya ke database melalui `VerifikasiService.kelola_profil_perusahaan()`.
* **`Buat Akun HRD`**: Membuat akun `HRD` baru yang otomatis terikat ke perusahaan pengelola lewat `AdminPerusahaan.buat_akun_hrd()` (`«create»`) dan menyimpannya dengan `PenggunaDAOImpl.insert()`.
* **`Kelola Akun HRD (Ubah Jabatan / Nonaktifkan)`**: Menampilkan daftar HRD internal perusahaan (`VerifikasiService.daftar_hrd_perusahaan()`), memperbarui jabatan HRD tertentu (`ubah_jabatan_hrd()`), atau menonaktifkan akun HRD (`nonaktifkan_hrd()`). `AdminPerusahaan` tidak berwenang membuat lowongan atau memutus lamaran pelamar.
* **Use Case Umum (`Tampil Dashboard`, `Ubah Profil & Password Akun`, `Logout`)**: Menu 4 (`_menu_ubah_akun_pribadi()`) dan Menu 0 (`Logout`).

### 3. HRD (`HRD`)
* **`Buat & Kelola Lowongan (Buat / Ubah / Buka / Tutup)`**: Mencakup Menu 1 (*Buat Lowongan Baru*) dan Menu 2 (*Kelola Lowongan Perusahaan*). Jika `langsung_buka=True`, sistem memvalidasi bahwa perusahaan HRD berstatus `DISETUJUI` (`_validasi_perusahaan_disetujui()`); jika tidak, lowongan hanya dapat dibuat dalam status `DRAFT`. HRD hanya dapat mengubah, membuka (`TERBUKA`), dan menutup (`DITUTUP`) lowongan milik perusahaannya sendiri.
* **`Review & Putuskan Lamaran (DITERIMA / DITOLAK)`**: HRD melihat tabel lamaran masuk khusus perusahaannya, membuka detail profil serta berkas CV pelamar secara lokal (`_buka_file_cv()`), lalu menetapkan keputusan akhir `DITERIMA` atau `DITOLAK` beserta catatan evaluasi. Begitu diputuskan, status akhir dikunci permanen (`Lamaran.ubah_status()` menolak jika status bukan `MENUNGGU_REVIEW`).
* **`Buat Laporan Keputusan PDF (ReportGenerator)`**: Dipanggil secara wajib setiap keputusan akhir ditetapkan oleh HRD (`«include»`) untuk menerbitkan Surat Keputusan resmi PDF berisi kop surat, identitas pelamar, status keputusan, catatan HRD (*in-memory*), dan QR Code verifikasi.

### 4. Admin Sistem (`AdminSistem`)
* **`Verifikasi Pengajuan Perusahaan (& Promosi AdminPerusahaan)`**: Meninjau daftar pengajuan masuk, lalu menyetujui (`disetujui=True`) atau menolak (`disetujui=False` dengan `alasan` wajib terisi). Jika disetujui: pengajuan menjadi `DISETUJUI`, entitas `Perusahaan` baru dibuat dengan status `DISETUJUI`, dan akun `User` pemohon **dipromosikan** menjadi `AdminPerusahaan` melalui `PenggunaDAOImpl.update(admin_pt)` tanpa kehilangan `id_pengguna` maupun riwayat lamaran lamanya.
* **`Kelola Akun Pengguna (Aktifkan / Nonaktifkan)`**: Melihat seluruh akun terdaftar dan mengaktifkan (`a`) atau menonaktifkan (`n`) akun lewat `VerifikasiService.ubah_status_pengguna()`. Terdapat aturan pengaman: `AdminSistem` **tidak dapat menonaktifkan akunnya sendiri**. *(Catatan: fitur hapus akun dari CLI sudah tidak tersedia di versi terbaru codebase).*
* **`Kelola Status Perusahaan (Ubah dari DISETUJUI -> Tutup Loker Aktif)`**: Mengubah `status_verifikasi` perusahaan menjadi `DIAJUKAN`, `DISETUJUI`, atau `DITOLAK`. Jika status diubah ke selain `DISETUJUI`, sistem memanggil `LowonganDAO.tutup_semua_by_perusahaan()` secara otomatis untuk menutup semua lowongan `TERBUKA` milik perusahaan tersebut.
* **`Pantau Lowongan Global`**: Melihat seluruh data lowongan pekerjaan lintas perusahaan dalam satu tabel pengawasan.

---

## Relasi Use Case (`«include»`, `«extend»`, Precondition, dan Postcondition)

Saat presentasi, dosen sering menguji perbedaan antara `«include»`, `«extend»`, *precondition*, dan *postcondition*. Berikut alasan desain masing-masing pada **GET A JOB**:

1. **`Kirim Lamaran Pekerjaan` `..> «extend» ..>` `Cari & Filter Lowongan`:**
   * *Alasan:* `User` yang memilih Menu 1 (*Cari & Filter Lowongan*) **boleh hanya melihat-lihat hasil pencarian lalu kembali ke dashboard**, atau **secara opsional** menjawab `Ya` pada konfirmasi *"Lamar salah satu lowongan?"* di `main.py` L562 untuk langsung mengeksekusi `_proses_kirim_lamaran_user()`. Karena sifatnya opsional dan memperluas titik akhir use case pencarian, relasi yang tepat adalah `«extend»` (panah putus-putus mengarah dari ekstensi ke base use case `Cari & Filter Lowongan`).
2. **Precondition `Kirim Lamaran Pekerjaan` (Bukan `«include»` ke `Kelola Profil & Unggah CV`):**
   * *Alasan:* `LamaranService.ajukan_lamaran()` (L28-L29) dan `User.kirim_lamaran()` (L73-L74) **tidak** memanggil proses manajemen profil; keduanya langsung menggagalkan permintaan apabila `user.cv_path` kosong. Di `usecase.drawio`, fakta ini ditulis eksplisit sebagai `(Precondition: CV valid terunggah)`. Memang `main.py` (`_proses_kirim_lamaran_user()` L426-L442) memberi jalur pintas ramah pengguna untuk mengunggah CV sebelum memanggil service, tetapi kontrak domain/service tetap mensyaratkan CV terunggah sebagai *precondition* wajib.
3. **`Review & Putuskan Lamaran` `..> «include» ..>` `Buat Laporan Keputusan PDF`:**
   * *Alasan:* Setiap kali `HRD` menetapkan keputusan akhir (`DITERIMA` atau `DITOLAK`) via `LamaranService.proses_keputusan()` (L90-L117), pemanggilan `ReportGenerator.buat_laporan_keputusan()` **pasti** terjadi sebelum `LamaranDAOImpl.update_status()` memperbarui `STATUS` dan `report_path` di MySQL. Karena wajib dieksekusi sebagai bagian tak terpisahkan dari proses keputusan, relasinya adalah `«include»` (panah mengarah dari base ke included use case).
4. **Postcondition `Kelola Status Perusahaan`:**
   * Saat `AdminSistem` menurunkan status verifikasi perusahaan dari `DISETUJUI` ke `DIAJUKAN` atau `DITOLAK` (`VerifikasiService.ubah_status_perusahaan()` L161-L170), sistem otomatis menutup seluruh lowongan aktif (`TERBUKA`) milik perusahaan itu sehingga pelamar tidak dapat lagi melamar ke perusahaan yang dicabut izinnya.

---

## Skenario Nyata & Keterkaitan dengan Implementasi OOP

Bayangkan alur hidup satu lowongan dari nol hingga pelamar mendapat Surat Keputusan PDF:
1. `Pengunjung` melakukan **Sign Up** sebagai kandidat (`User`) dan **Sign Up** lain sebagai perwakilan perusahaan.
2. Perwakilan perusahaan **Ajukan Pendaftaran Perusahaan** (`User.ajukan_perusahaan()` -> `PengajuanPerusahaan` status `DIAJUKAN`).
3. `AdminSistem` membuka **Verifikasi Pengajuan Perusahaan** dan menyetujuinya -> entitas `Perusahaan` terbentuk (`DISETUJUI`) dan pemohon otomatis naik pangkat menjadi `AdminPerusahaan`.
4. `AdminPerusahaan` membuka **Buat Akun HRD** -> tercipta akun `HRD` yang terikat ke perusahaannya.
5. `HRD` login dan menjalankan **Buat & Kelola Lowongan** -> terbit lowongan `Backend Engineer` berstatus `TERBUKA`.
6. Kandidat (`User`) menjalankan **Kelola Profil & Unggah CV**, lalu **Cari & Filter Lowongan**, lalu lewat jalur `«extend»` menjalankan **Kirim Lamaran Pekerjaan**.
7. `HRD` menjalankan **Review & Putuskan Lamaran** -> menetapkan `DITERIMA`, otomatis memicu `«include»` **Buat Laporan Keputusan PDF**, dan kandidat melihat surat PDF resminya melalui **Pantau Status Lamaran**.

**Keterkaitan antardiagram:**
* Kebutuhan fungsional pada **Use Case Diagram** menentukan kelas & method mana yang harus ada di [**Class Diagram**](classDiagram.md) (`User`, `AdminPerusahaan`, `HRD`, `AdminSistem`, `Perusahaan`, `Lowongan`, `Lamaran`, `PengajuanPerusahaan`, `*Service`, `*DAO`, `ReportGenerator`).
* Urutan percabangan kondisi (*guard*) untuk 3 alur utama di atas divisualisasikan pada [**Activity Diagram**](ActivityDiagram.md), dan rincian panggilan antar-objek serta query SQL-nya ditelusuri langkah demi langkah pada [**Sequence Diagram**](SequenceDiagram.md).

---

## Bukti Implementasi Codebase

Tabel berikut memetakan setiap aktor dan *use case* pada [`usecase.drawio`](diagrams/usecase.drawio) langsung ke baris kode aktual:

| Aktor | Use Case | Path File Relatif | Nomor Baris Aktual | Bagian Kode Relevan | Hubungan dengan Diagram |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Pengunjung (`GUEST`)** | `Sign Up` & `Login` (+ `Keluar`) | `main.py` | `L947-L1114` | `main()`, blok `pilih == "0"`, `"2"`, `"1"`, serta dispatch `isinstance(pengguna, ...)` | Titik masuk pra-autentikasi `Pengunjung` -> `Sign Up` / `Login` -> `Tampil Dashboard` |
| **Pengunjung (`GUEST`)** | Logika `Sign Up` & `Login` | `services/auth_service.py` | `L27-L87` | `AuthService.sign_up()`, `login()`, `logout()` | Validasi duplikasi email, kecocokan password, status aktif, dan penyimpanan ke `Session` |
| **Semua Aktor** | `Tampil Dashboard` (Polimorfik) | `models/pengguna.py`, `models/user.py`, `models/admin_perusahaan.py`, `models/hrd.py`, `models/admin_sistem.py` | `L81-L87` (`pengguna.py`), `L97-L117` (`user.py`), `L66-L84` (`admin_perusahaan.py`), `L136-L154` (`hrd.py`), `L52-L70` (`admin_sistem.py`) | Method override `get_role()` dan `tampilkan_dashboard()` | Mendasari use case umum *Tampil Dashboard (Polimorfik per Role)* pasca-login |
| **Semua Aktor** | `Ubah Profil & Password Akun` | `main.py`, `services/auth_service.py`, `models/pengguna.py` | `L115-L147` (`main.py`), `L89-L107` (`auth_service.py`), `L60-L68` (`pengguna.py`) | `_menu_ubah_akun_pribadi()`, `ubah_profil_akun()`, `Pengguna.ubah_password()` | Use case umum pasca-login (`User` lewat Menu 3; role lain lewat Menu 4/5) |
| **User** | `Cari & Filter Lowongan` | `main.py`, `services/lowongan_service.py`, `models/lowongan.py`, `util/cli_theme.py` | `L474-L564` (`main.py`), `L38-L63` (`lowongan_service.py`), `L150-L157` (`lowongan.py`), `L42-L101` (`cli_theme.py`) | `cari_lowongan()`, `sesuai_kriteria()`, `_SaranCompleter`, `_SaranAutoSuggest` | Menyediakan pencarian kata kunci/lokasi/gaji serta titik `«extend»` *"Lamar salah satu lowongan?"* |
| **User** | `Kirim Lamaran Pekerjaan` (*Precondition* CV) | `main.py`, `services/lamaran_service.py`, `models/user.py`, `dao/lamaran_dao_impl.py` | `L415-L445`, `L566-L570` (`main.py`), `L27-L49` (`lamaran_service.py`), `L69-L77` (`user.py`), `L117-L155` (`lamaran_dao_impl.py`) | `_proses_kirim_lamaran_user()`, `ajukan_lamaran()`, `kirim_lamaran()`, `cek_sudah_melamar()`, `insert()` | Menegakkan precondition `cv_path` tidak kosong, status `TERBUKA`, PT `DISETUJUI`, dan anti-duplikat |
| **User** | `Kelola Profil & Unggah CV` | `main.py`, `services/auth_service.py`, `models/user.py` | `L67-L85`, `L572-L626` (`main.py`), `L109-L176` (`auth_service.py`), `L52-L64` (`user.py`) | `_pilih_file_cv()`, `kelola_profil_user()`, `simpan_file_cv()`, `unggah_cv_user()`, `@cv_path.setter` | Menangani pembaruan biodata, password, dan penyalinan file `.pdf/.doc/.docx` ke `dokumen/` |
| **User** | `Pantau Status Lamaran` & Buka PDF | `main.py`, `services/lamaran_service.py` | `L88-L106`, `L628-L684` (`main.py`), `L51-L68` (`lamaran_service.py`) | `_buka_file_lokal()`, `daftar_lamaran_user()`, `detail_lamaran_user()` | Menampilkan tabel riwayat, panel detail, catatan/alasan, serta membuka `report_path` PDF |
| **User** | `Ajukan Pendaftaran Perusahaan` | `main.py`, `services/verifikasi_service.py`, `models/user.py`, `dao/perusahaan_dao_impl.py` | `L686-L697` (`main.py`), `L37-L63` (`verifikasi_service.py`), `L82-L95` (`user.py`), `L192-L235` (`perusahaan_dao_impl.py`) | `ajukan_perusahaan()`, `ada_pengajuan_pending()`, `insert_pengajuan()` | Membatasi role `USER` maksimal 1 pengajuan aktif berstatus `DIAJUKAN` |
| **AdminPerusahaan** | `Lihat & Kelola Profil Perusahaan` | `main.py`, `services/verifikasi_service.py`, `models/admin_perusahaan.py`, `models/perusahaan.py` | `L329-L351` (`main.py`), `L175-L192` (`verifikasi_service.py`), `L36-L39` (`admin_perusahaan.py`), `L93-L99` (`perusahaan.py`) | `kelola_profil_perusahaan()`, `Perusahaan.ubah_profil()`, `PerusahaanDAOImpl.update_perusahaan()` | Melihat detail perusahaan serta memperbarui `nama`, `alamat`, `deskripsi`, `email` |
| **AdminPerusahaan** | `Buat Akun HRD` & `Kelola Akun HRD` | `main.py`, `services/verifikasi_service.py`, `models/admin_perusahaan.py` | `L353-L400` (`main.py`), `L194-L262` (`verifikasi_service.py`), `L32-L64` (`admin_perusahaan.py`) | `buat_akun_hrd()`, `daftar_hrd_perusahaan()`, `ubah_jabatan_hrd()`, `nonaktifkan_hrd()` | Mengelola HRD pada perusahaan yang sama dengan penjagaan `_validasi_hrd_milik_perusahaan()` |
| **HRD** | `Buat & Kelola Lowongan` | `main.py`, `services/lowongan_service.py`, `models/hrd.py`, `models/lowongan.py` | `L733-L847` (`main.py`), `L65-L146` (`lowongan_service.py`), `L46-L112` (`hrd.py`), `L125-L148` (`lowongan.py`) | `buat_lowongan()`, `ubah_lowongan()`, `buka_lowongan()`, `tutup_lowongan()` | Mengontrol siklus `DRAFT`/`TERBUKA`/`DITUTUP`; pembukaan mewajibkan perusahaan `DISETUJUI` |
| **HRD** | `Review & Putuskan Lamaran` + `Buat Laporan Keputusan PDF` (`«include»`) | `main.py`, `services/lamaran_service.py`, `models/hrd.py`, `models/lamaran.py`, `util/report_generator.py`, `dao/lamaran_dao_impl.py` | `L849-L932` (`main.py`), `L76-L117` (`lamaran_service.py`), `L114-L134` (`hrd.py`), `L67-L80` (`lamaran.py`), `L100-L157` (`report_generator.py`), `L157-L176` (`lamaran_dao_impl.py`) | `review_lamaran()`, `proses_keputusan()`, `putuskan_status()`, `ubah_status()`, `buat_laporan_keputusan()`, `update_status()` | Menunjukkan relasi wajib `«include»` ke `ReportGenerator` serta penyimpanan `STATUS` & `report_path` ke DB |
| **AdminSistem** | `Verifikasi Pengajuan Perusahaan` | `main.py`, `services/verifikasi_service.py`, `models/admin_sistem.py`, `models/pengajuan_perusahaan.py`, `dao/perusahaan_dao_impl.py`, `dao/pengguna_dao_impl.py` | `L175-L205` (`main.py`), `L71-L122` (`verifikasi_service.py`), `L27-L34` (`admin_sistem.py`), `L89-L112` (`pengajuan_perusahaan.py`), `L237-L307` (`perusahaan_dao_impl.py`), `L198-L263` (`pengguna_dao_impl.py`) | `proses_verifikasi()`, `setujui()`/`tolak()`, `simpan_perusahaan_dan_pengajuan()`, `PenggunaDAOImpl.update()` | Memvalidasi pengajuan, membuat `Perusahaan`, dan mempromosikan `User` -> `AdminPerusahaan` (STI) |
| **AdminSistem** | `Kelola Akun Pengguna` | `main.py`, `services/verifikasi_service.py`, `models/admin_sistem.py` | `L207-L235` (`main.py`), `L124-L144` (`verifikasi_service.py`), `L36-L40` (`admin_sistem.py`) | `ubah_status_pengguna()`, `AdminSistem.kelola_pengguna()`, `aktifkan_akun()`/`nonaktifkan_akun()` | Mengaktifkan/menonaktifkan akun (tanpa fitur hapus akun) dan menolak menonaktifkan diri sendiri |
| **AdminSistem** | `Kelola Status Perusahaan` | `main.py`, `services/verifikasi_service.py`, `models/admin_sistem.py`, `dao/lowongan_dao_impl.py` | `L237-L277` (`main.py`), `L146-L173` (`verifikasi_service.py`), `L42-L45` (`admin_sistem.py`), `L173-L194` (`lowongan_dao_impl.py`) | `ubah_status_perusahaan()`, `tutup_semua_by_perusahaan()` | Memodelkan *postcondition* penutupan otomatis semua lowongan `TERBUKA` saat status bukan `DISETUJUI` |
| **AdminSistem** | `Pantau Lowongan Global` | `main.py`, `services/lowongan_service.py`, `models/admin_sistem.py` | `L279-L290` (`main.py`), `L21-L30` (`lowongan_service.py`), `L47-L50` (`admin_sistem.py`) | `daftar_lowongan_global()`, `pantau_lowongan_global()` | Mengawasi seluruh lowongan lintas perusahaan tanpa akses mengubah lowongan tersebut |

---

## PlantUML Lengkap

Kode PlantUML di bawah ini selaras 100% dengan [`assets/diagrams/usecase.drawio`](diagrams/usecase.drawio) dan implementasi kode terkini:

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

## Panduan Cepat Presentasi & Tanya Jawab Dosen

### Poin Cepat yang Wajib Dikuasai Saat Demo
1. **Satu aplikasi, 5 peran (`GUEST` + 4 peran terautentikasi):** Jelaskan bahwa akses menu dikunci di `main.py` melalui pengecekan tipe objek (`isinstance(pengguna, ...)` di `L1085-L1110`), dan tampilan header berubah warna otomatis berdasarkan `get_role()` serta gradien border `#304B8E <-> #FFFFFF` untuk `GUEST`.
2. **Kenapa tidak langsung `include` Unggah CV di `Kirim Lamaran`?** Karena di domain (`models/user.py` `L73-L74`) dan service (`services/lamaran_service.py` `L28-L29`), tidak adanya CV adalah kondisi penolakan (*precondition*). Fitur tawaran upload di `_proses_kirim_lamaran_user()` (`main.py` `L426-L442`) hanyalah pembantu UX di CLI.
3. **Kenapa `AdminPerusahaan` tidak punya use case membuat lowongan?** Untuk menjaga pemisahan tanggung jawab PBO: pemilik perusahaan (`AdminPerusahaan`) mengelola struktur organisasi & SDM HRD, sedangkan operasional rekrutmen berada pada `HRD`.

### Simulasi Pertanyaan Dosen & Jawaban Berbasis Codebase
* **Q: Kenapa aktor `Pengunjung` dipisahkan dari `User`?**
  **A:** Sebelum `Login` atau `Sign Up` berhasil, belum ada objek akun di `Session`. Setelah login berhasil (`AuthService.login()`), pengguna baru mendapat identitas konkret apakah ia `User`, `AdminPerusahaan`, `HRD`, atau `AdminSistem`.
* **Q: Apa bedanya `«extend»` pada `Cari Lowongan` dengan `«include»` pada `Review & Putuskan Lamaran`?**
  **A:** Pada `Cari Lowongan`, pengguna bisa berhenti hanya melihat tabel lalu selesai (`main.py` `L562` memberi opsi konfirmasi default `False`), sehingga melamar adalah *extend* opsional. Sebaliknya pada `Review & Putuskan Lamaran`, setiap keputusan final (`DITERIMA`/`DITOLAK`) di `LamaranService.proses_keputusan()` (`L103-L107`) **pasti** memanggil `ReportGenerator.buat_laporan_keputusan()` lalu menyimpan `report_path` ke MySQL, sehingga wajib memakai `«include»`.
* **Q: Bagaimana mekanisme promosi `User` menjadi `AdminPerusahaan` saat pengajuan disetujui?**
  **A:** `VerifikasiService.proses_verifikasi()` (`L96-L108`) menyimpan `Perusahaan` baru sekaligus memperbarui status pengajuan dalam satu transaksi, lalu memperbarui baris `pengguna` milik pemohon dengan `role='ADMIN_PERUSAHAAN'` dan `id_perusahaan=<baru>` lewat `PenggunaDAOImpl.update()` (`dao/pengguna_dao_impl.py` `L233-L250`) tanpa menghapus `nomor_telepon`, `alamat`, `cv_path`, atau lamaran lamanya.
* **Q: Bagaimana jika `AdminSistem` mencabut status `DISETUJUI` suatu perusahaan yang sedang punya lowongan terbuka?**
  **A:** Di `VerifikasiService.ubah_status_perusahaan()` (`L161-L170`), apabila status baru bukan `StatusVerifikasi.DISETUJUI`, service otomatis memanggil `LowonganDAOImpl.tutup_semua_by_perusahaan()` (`dao/lowongan_dao_impl.py` `L173-L194`) agar semua lowongan `TERBUKA` milik perusahaan tersebut langsung menjadi `DITUTUP`.
