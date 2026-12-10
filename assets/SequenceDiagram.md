# GET A JOB — Sequence Diagram (Panduan Belajar, Presentasi & Demonstrasi PBO)

> **Identitas Diagram**
> * **Jenis Diagram:** UML Sequence Diagram (*Interaction Diagram*)
> * **Topik:** Urutan Pemanggilan Method Antar-Objek, Penanganan Error, dan Query MySQL pada 3 Skenario Inti **GET A JOB**
> * **File Visual Terkait:** [`assets/diagrams/sequence.drawio`](diagrams/sequence.drawio) | [`assets/diagrams/sequence.webp`](diagrams/sequence.webp)
> * **Source of Truth Codebase:** `main.py`, `services/`, `models/`, `dao/`, `util/`, `assets/Query.sql`
> * **Keterkaitan Diagram Lain:** Setiap *lifeline* berasal dari kelas pada [`classDiagram.md`](classDiagram.md), mengeksekusi cabang alur pada [`ActivityDiagram.md`](ActivityDiagram.md), dan merealisasikan *use case* pada [`useCase.md`](useCase.md).

---

## Daftar Isi

1. [Tujuan Diagram & Peran Setiap Lifeline](#tujuan-diagram--peran-setiap-lifeline)
2. [Skenario 1: Pengajuan Lamaran Pekerjaan (`User` -> `MySQL`)](#skenario-1-pengajuan-lamaran-pekerjaan-user---mysql)
3. [Skenario 2: Seleksi, Keputusan Status Lamaran & Pembuatan PDF (`HRD`)](#skenario-2-seleksi-keputusan-status-lamaran--pembuatan-pdf-hrd)
4. [Skenario 3: Verifikasi Pengajuan Perusahaan (`AdminSistem` -> Promosi `AdminPerusahaan`)](#skenario-3-verifikasi-pengajuan-perusahaan-adminsistem---promosi-adminperusahaan)
5. [Kontrak Error Handling & Enkapsulasi Antar-Layer](#kontrak-error-handling--enkapsulasi-antar-layer)
6. [Bukti Implementasi Codebase](#bukti-implementasi-codebase)
7. [PlantUML Lengkap](#plantuml-lengkap)
8. [Panduan Cepat Presentasi & Tanya Jawab Dosen](#panduan-cepat-presentasi--tanya-jawab-dosen)

---

## Tujuan Diagram & Peran Setiap Lifeline

Jika **Activity Diagram** fokus pada *siapa mengerjakan apa secara berurutan*, maka **Sequence Diagram** menjawab pertanyaan teknis paling sering dari dosen penguji PBO: **"Saat user menekan Enter di CLI, method apa yang dipanggil duluan oleh objek mana, parameter apa yang dikirim, kapan query SQL jalan, dan apa nilai kembaliannya (`return`)?"**

Susunan *lifeline* pada ketiga skenario di [`sequence.drawio`](diagrams/sequence.drawio) mencerminkan arsitektur 4 lapis proyek:
1. **Aktor (`User`, `HRD`, `AdminSistem`):** Pengguna CLI di dunia nyata yang memicu skenario.
2. **Presentation Layer (`:MainApp`):** Fungsi pengendali menu di `main.py` (membaca input dan mencetak hasil via `CLITheme.tampilkan_hasil()`).
3. **Service Layer (`:LamaranService`, `:VerifikasiService`):** Lapisan orkestrator yang menerima objek dari `:MainApp`, mengkoordinasikan DAO + Model + Utility, dan mengembalikan tuple `(bool, str)`.
4. **DAO Implementation Layer (`:LowonganDAOImpl`, `:LamaranDAOImpl`, `:PerusahaanDAOImpl`, `:PenggunaDAOImpl`):** Menjalankan SQL terparameterisasi (`%s` untuk anti-SQL Injection) ke `:MySQL` dan memetakan baris tabel menjadi objek OOP (`_map_row()` / `_map_pengajuan()`).
5. **Domain Model & Utility (`:User`, `:HRD`, `:Lamaran`, `:AdminSistem`, `:PengajuanPerusahaan`, `:ReportGenerator`):** Mengeksekusi logika bisnis OOP dan validasi data.
6. **Database (`:MySQL`):** Basis data `get_a_job_db` pada [`assets/Query.sql`](Query.sql).

---

## Skenario 1: Pengajuan Lamaran Pekerjaan (`User` -> `MySQL`)

### Penjelasan Alur Pertukaran Pesan
Skenario ini memodelkan eksekusi tepat saat `LamaranService.ajukan_lamaran(user, id_lowongan)` dipanggil dari `_proses_kirim_lamaran_user()` (`main.py` `L444`) hingga `INSERT INTO lamaran`:
1. `:MainApp` menerima `id_lowongan` dari `User` lalu memanggil `ajukan_lamaran(user, id_lowongan)` ke `:LamaranService` (`services/lamaran_service.py` `L27`).
2. **Guard 1 — Validasi CV (`alt [not user.cv_path]`):** `:LamaranService` mengecek `if not user.cv_path:` (`L28`). Bila kosong, langsung mengembalikan `(False, "CV wajib diunggah sebelum mengajukan lamaran.")` (*early return* tanpa menyentuh database). *(Catatan UX: pada `main.py` `L426-L442`, sebelum memanggil service, CLI juga sudah menawarkan pengunggahan CV apabila `user.cv_path` masih kosong).*
3. **Guard 2 — Validasi Ketersediaan & Status Lowongan (`find_by_id`):** `:LamaranService` memanggil `LowonganDAOImpl.find_by_id(id_lowongan)` (`L32`), yang menjalankan query `JOIN lowongan + perusahaan + pengguna` di `:MySQL`. Jika `None`, lowongan bukan `TERBUKA`, atau perusahaan bukan `DISETUJUI`, gagal dikembalikan ke `:MainApp`.
4. **Guard 3 — Cegah Lamaran Ganda (`cek_sudah_melamar`):** `:LamaranService` memanggil `LamaranDAOImpl.cek_sudah_melamar(user.id_pengguna, id_lowongan)` (`SELECT COUNT(*) FROM lamaran WHERE id_pelamar = %s AND id_lowongan = %s`). Bila `count > 0`, dikembalikan pesan gagal `"Anda sudah pernah melamar pada lowongan ini."` (dilindungi juga oleh constraint `uq_lamaran_user_lowongan` di `assets/Query.sql` `L71`).
5. **Pembuatan Objek & Persistensi (`kirim_lamaran` -> `insert`):** Jika ketiga guard lolos, `:LamaranService` memanggil `user.kirim_lamaran(lowongan)` pada objek `:User` (`models/user.py` `L69-L77`) untuk menginstansiasi objek `Lamaran` dengan status `MENUNGGU_REVIEW`. Selanjutnya `LamaranDAOImpl.insert(lamaran)` mengeksekusi `INSERT INTO lamaran`, mengisi `id_lamaran` dari `cursor.lastrowid` melalui `_tetapkan_id()`, dan mengembalikan `(True, "Lamaran terkirim (Menunggu Review).")`.

---

## Skenario 2: Seleksi, Keputusan Status Lamaran & Pembuatan PDF (`HRD`)

### Penjelasan Alur Pertukaran Pesan
Skenario ini memperlihatkan bagaimana keputusan HRD menjaga aturan domain terlebih dahulu sebelum membuat PDF dan memperbarui database (`services/lamaran_service.py` `L90-L117`):
1. `HRD` memilih keputusan (`DITERIMA` / `DITOLAK`) dan mengetik catatan evaluasi di CLI (`main.py` `L910-L932`), lalu `:MainApp` memanggil `LamaranService.proses_keputusan(hrd, id_lamaran, status_baru, catatan)`.
2. `:LamaranService` memanggil `LamaranDAOImpl.find_by_id(id_lamaran)` (`L99`). Bila `None`, langsung berhenti dan mengembalikan `(False, "Lamaran tidak ditemukan.")`.
3. **Validasi Kepemilikan & Penguncian Status (`putuskan_status` -> `ubah_status`):**
   * `:LamaranService` memanggil `hrd.putuskan_status(lamaran, status_baru, catatan)` (`models/hrd.py` `L130-L134`).
   * `:HRD` memanggil self-method `# _validasi_perusahaan(lamaran.lowongan.perusahaan)` untuk memastikan HRD dari perusahaan A tidak bisa menilai pelamar perusahaan B.
   * `:HRD` memanggil `lamaran.ubah_status(status_baru, catatan)` (`models/lamaran.py` `L74-L80`), yang memvalidasi status saat ini wajib `MENUNGGU_REVIEW`. Jika tidak memenuhi syarat, `ValueError` dilempar berantai dan ditangkap `LamaranService` menjadi `(False, str(exc))`.
   * Jika valid, `__status` dan `__catatan_hrd` (*in-memory*) pada objek `:Lamaran` diperbarui.
4. **Pembuatan Surat Keputusan PDF (`ReportGenerator`):**
   * `:LamaranService` memanggil `ReportGenerator.buat_laporan_keputusan(lamaran, hrd, base_dir="report")` (`L103-L105`), yang merender PDF (`render_pdf`) lengkap dengan catatan HRD dan QR Code lalu mengembalikan `report_path` (`report/{safe_email}/laporan_lamaran_{id}_{nama}_{status}.pdf`).
   * `:LamaranService` menetapkan `lamaran.report_path = report_path` (`L106`, melewati validasi ekstensi `.pdf` di setter).
5. **Persistensi Selektif ke MySQL (`update_status`):** `:LamaranService` memanggil `LamaranDAOImpl.update_status(lamaran)` (`L107`) yang menjalankan `UPDATE lamaran SET STATUS = %s, report_path = %s WHERE id_lamaran = %s`. `catatan_hrd` tidak pernah dikirim ke SQL karena hanya dibutuhkan untuk PDF.

---

## Skenario 3: Verifikasi Pengajuan Perusahaan (`AdminSistem` -> Promosi `AdminPerusahaan`)

### Penjelasan Alur Pertukaran Pesan
Skenario ini menjelaskan bagaimana pengajuan dari seorang `User` disetujui oleh `AdminSistem` hingga akun pemohon dipromosikan lewat pola STI (`services/verifikasi_service.py` `L71-L122`):
1. `AdminSistem` menginput ID pengajuan, keputusan (`disetujui`), dan `alasan` (`main.py` `L186-L205`), memicu `VerifikasiService.proses_verifikasi(admin, id_pengajuan, disetujui, alasan)`.
2. `:VerifikasiService` mengambil data pengajuan melalui `PerusahaanDAOImpl.find_pengajuan_by_id(id_pengajuan)` (`L79`). Bila `None`, dikembalikan `(False, "Pengajuan perusahaan tidak ditemukan.")`.
3. **Penjagaan Anti-Promosi Ganda (`L83-L91`):** Saat `disetujui == True`, `:VerifikasiService` juga memeriksa role terkini pemohon melalui `PenggunaDAOImpl.find_by_id(pengajuan.pemohon.id_pengguna)` agar akun yang sudah bukan `USER` tidak dapat dipromosikan ulang.
4. `:VerifikasiService` mendelegasikan keputusan ke model domain lewat `admin.verifikasi_pengajuan(pengajuan, disetujui, alasan)` (`L93`).
5. **Cabang `[Pengajuan Disetujui]`:**
   * `:AdminSistem` memanggil `pengajuan.setujui(admin)` -> status pengajuan menjadi `DISETUJUI` dan lahir objek sementara `perusahaan_baru` (`StatusVerifikasi.DISETUJUI`).
   * `PerusahaanDAOImpl.simpan_perusahaan_dan_pengajuan(perusahaan_baru, pengajuan)` (`L96-L98`) melakukan `INSERT INTO perusahaan` dan `UPDATE pengajuan_perusahaan` dalam satu `commit()` atomik, menghasilkan `saved_pt` ber-ID MySQL.
   * `:VerifikasiService` menginstansiasi objek `AdminPerusahaan` baru dari identitas `pemohon` yang dihubungkan ke `saved_pt` (`L100-L107`), lalu memanggil `PenggunaDAOImpl.update(admin_pt)` (`L108`) untuk menjalankan `UPDATE pengguna SET ..., role='ADMIN_PERUSAHAAN', id_perusahaan=%s, jabatan=NULL WHERE id_pengguna=%s` sambil mempertahankan `nomor_telepon`, `alamat`, dan `cv_path` lama.
6. **Cabang `[Pengajuan Ditolak]`:**
   * `:AdminSistem` memanggil `pengajuan.tolak(admin, alasan)` (memvalidasi alasan tidak kosong lewat `Validator.cek_teks()`).
   * `PerusahaanDAOImpl.update_status_pengajuan(pengajuan)` memperbarui `STATUS='DITOLAK'`, `alasan_penolakan`, dan `diverifikasi_oleh` ke database. Role pemohon tetap `USER`.

---

## Kontrak Error Handling & Enkapsulasi Antar-Layer

| Skenario | Urutan Guard (Fail-Fast) | Penanganan Exception di `services/` | Perubahan State & Persistensi |
| :--- | :--- | :--- | :--- |
| **1. Ajukan Lamaran** | 1) `user.cv_path` terisi -> 2) Lowongan `TERBUKA` -> 3) PT `DISETUJUI` -> 4) Belum pernah melamar | `ValueError`, `mysql.connector.IntegrityError`, `mysql.connector.Error` ditangkap di `services/lamaran_service.py` (`L44-L49`) menjadi `(False, pesan)` | `INSERT INTO lamaran` (`STATUS='MENUNGGU_REVIEW'`, `report_path=NULL/''`) |
| **2. Keputusan HRD & PDF** | 1) Lamaran ditemukan -> 2) Perusahaan cocok (`_validasi_perusahaan`) -> 3) Status awal `MENUNGGU_REVIEW` -> 4) Status baru `DITERIMA`/`DITOLAK` | `ValueError`, `OSError` (PDF), dan `mysql.connector.Error` ditangkap di `services/lamaran_service.py` (`L112-L117`) | Membuat PDF di `report/<email>/`, lalu `UPDATE lamaran SET STATUS, report_path` (`catatan_hrd` hanya in-memory di PDF) |
| **3. Verifikasi Pengajuan PT** | 1) Pengajuan ada -> 2) Pemohon masih `USER` (saat setuju) -> 3) Status pengajuan `DIAJUKAN` -> 4) Alasan tidak kosong (saat tolak) | `ValueError`, `mysql.connector.IntegrityError` (email PT duplikat), dan `mysql.connector.Error` ditangkap di `services/verifikasi_service.py` (`L117-L122`) | Setuju: transaksi `INSERT perusahaan` + `UPDATE pengajuan` + `UPDATE pengguna` (STI); Tolak: `UPDATE pengajuan_perusahaan` |

---

## Bukti Implementasi Codebase

| Skenario / Langkah Pesan | Path File Relatif | Nomor Baris Aktual | Bagian Kode Relevan | Hubungan dengan Sequence Diagram |
| :--- | :--- | :--- | :--- | :--- |
| **S1: Input User & Service** | `main.py`, `services/lamaran_service.py` | `L415-L445` (`main.py`), `L27-L49` (`lamaran_service.py`) | `_proses_kirim_lamaran_user()`, `ajukan_lamaran()` | Memulai pesan `1-4` termasuk *early return* jika `not user.cv_path` |
| **S1: Query Lowongan & Cek Duplikat** | `dao/lowongan_dao_impl.py`, `dao/lamaran_dao_impl.py` | `L72-L84` (`lowongan_dao_impl.py`), `L117-L129` (`lamaran_dao_impl.py`) | `LowonganDAOImpl.find_by_id()`, `LamaranDAOImpl.cek_sudah_melamar()` | Memetakan pesan `5-16` SQL `SELECT l.* ...` dan `SELECT COUNT(*) FROM lamaran` |
| **S1: Buat Lamaran & Simpan DB** | `models/user.py`, `dao/lamaran_dao_impl.py` | `L69-L77` (`user.py`), `L131-L155` (`lamaran_dao_impl.py`) | `User.kirim_lamaran()`, `LamaranDAOImpl.insert()`, `_tetapkan_id()` | Memetakan pesan `17-24` pembentukan objek `Lamaran` & `INSERT INTO lamaran` |
| **S2: Input HRD & Ambil Lamaran** | `main.py`, `services/lamaran_service.py`, `dao/lamaran_dao_impl.py` | `L910-L932` (`main.py`), `L90-L101` (`lamaran_service.py`), `L67-L79` (`lamaran_dao_impl.py`) | Pilihan keputusan di dashboard HRD, `proses_keputusan()`, `find_by_id()` | Memetakan pesan `1-8` pencarian lamaran target di MySQL |
| **S2: Validasi Perusahaan & Kunci Status** | `models/hrd.py`, `models/lamaran.py` | `L46-L48` (`hrd.py`), `L130-L134` (`hrd.py`), `L74-L80` (`lamaran.py`) | `_validasi_perusahaan()`, `putuskan_status()`, `Lamaran.ubah_status()` | Memetakan pesan `9-17` validasi hak HRD, status `MENUNGGU_REVIEW`, dan `catatan_hrd` |
| **S2: Generate PDF & Update Status DB** | `util/report_generator.py`, `models/lamaran.py`, `dao/lamaran_dao_impl.py` | `L100-L533` (`report_generator.py`), `L67-L72` (`lamaran.py`), `L157-L176` (`lamaran_dao_impl.py`) | `buat_laporan_keputusan()`, `render_pdf()`, `@report_path.setter`, `update_status()` | Memetakan pesan `18-28` cetak PDF, validasi ekstensi `.pdf`, dan SQL `UPDATE lamaran` |
| **S3: Input AdminSistem & Cek Pengajuan** | `main.py`, `services/verifikasi_service.py`, `dao/perusahaan_dao_impl.py` | `L186-L205` (`main.py`), `L71-L94` (`verifikasi_service.py`), `L166-L178` (`perusahaan_dao_impl.py`) | Blok Menu 1 `AdminSistem`, `proses_verifikasi()`, `find_pengajuan_by_id()`, `find_by_id()` (`L84`) | Memetakan pesan `1-9` pemuatan `PengajuanPerusahaan` dan cek role terkini pemohon |
| **S3: Setujui PT, Transaksi & Promosi STI** | `models/admin_sistem.py`, `models/pengajuan_perusahaan.py`, `dao/perusahaan_dao_impl.py`, `services/verifikasi_service.py`, `dao/pengguna_dao_impl.py` | `L27-L34` (`admin_sistem.py`), `L89-L105` (`pengajuan_perusahaan.py`), `L237-L279` (`perusahaan_dao_impl.py`), `L95-L113` (`verifikasi_service.py`), `L198-L263` (`pengguna_dao_impl.py`) | `verifikasi_pengajuan()`, `setujui()`, `simpan_perusahaan_dan_pengajuan()`, `AdminPerusahaan(...)`, `PenggunaDAOImpl.update()` | Memetakan pesan `10-23` transaksi PT baru serta promosi role menjadi `ADMIN_PERUSAHAAN` |
| **S3: Tolak Pengajuan & Simpan Alasan** | `models/pengajuan_perusahaan.py`, `dao/perusahaan_dao_impl.py`, `util/validator.py` | `L107-L112` (`pengajuan_perusahaan.py`), `L281-L307` (`perusahaan_dao_impl.py`), `L2-L6` (`validator.py`) | `PengajuanPerusahaan.tolak()`, `Validator.cek_teks()`, `update_status_pengajuan()` | Memetakan pesan `24-32` pengisian alasan wajib dan SQL `UPDATE pengajuan_perusahaan` (`DITOLAK`) |

---

## PlantUML Lengkap

Ketiga kode PlantUML di bawah selaras dengan [`assets/diagrams/sequence.drawio`](diagrams/sequence.drawio) dan implementasi kode terkini:

### 1. PlantUML — Skenario 1: Pengajuan Lamaran Pekerjaan (`User`)

```plantuml
@startuml
skinparam shadowing false
skinparam sequenceMessageAlign center
skinparam responseMessageBelowArrow true
skinparam participant {
    BackgroundColor #F8FAFC
    BorderColor #334155
}

title Skenario 1 - Pengajuan Lamaran Pekerjaan (User)
autonumber

actor "User" as user
participant ":MainApp" as ui
participant ":LamaranService" as service
participant ":LowonganDAOImpl" as lokerDao
participant ":LamaranDAOImpl" as lamaranDao
participant ":User" as userObj
database ":MySQL" as db

user -> ui : pilih/input id_lowongan
activate ui

ui -> service : ajukan_lamaran(user, id_lowongan)
activate service

alt CV Belum Diunggah [not user.cv_path]
    service --> ui : (False, "CV wajib diunggah sebelum mengajukan lamaran.")
    ui --> user : tampilkan_hasil(False, pesan)
else CV Tersedia [user.cv_path != ""]
    service -> lokerDao : find_by_id(id_lowongan)
    activate lokerDao
    lokerDao -> db : SELECT l.*, pt.*, h.* FROM lowongan l\nJOIN perusahaan pt ... JOIN pengguna h ...\nWHERE l.id_lowongan = %s LIMIT 1
    activate db
    db --> lokerDao : row / None
    deactivate db
    lokerDao --> service : Optional<Lowongan>
    deactivate lokerDao

    alt Lowongan Tidak Ada atau Tidak TERBUKA
        service --> ui : (False, "Lowongan tidak ditemukan atau sudah ditutup.")
        ui --> user : tampilkan_hasil(False, pesan)
    else Lowongan TERBUKA
        service -> lamaranDao : cek_sudah_melamar(user.id_pengguna, id_lowongan)
        activate lamaranDao
        lamaranDao -> db : SELECT COUNT(*) FROM lamaran\nWHERE id_pelamar = %s AND id_lowongan = %s
        activate db
        db --> lamaranDao : count
        deactivate db
        lamaranDao --> service : sudah_melamar (bool)
        deactivate lamaranDao

        alt Sudah Pernah Melamar [sudah_melamar == True]
            service --> ui : (False, "Anda sudah pernah melamar pada lowongan ini.")
            ui --> user : tampilkan_hasil(False, pesan)
        else Belum Pernah Melamar [sudah_melamar == False]
            service -> userObj : kirim_lamaran(lowongan)
            activate userObj
            userObj --> service : lamaran (status=MENUNGGU_REVIEW)
            deactivate userObj

            service -> lamaranDao : insert(lamaran)
            activate lamaranDao
            lamaranDao -> db : INSERT INTO lamaran\n(id_pelamar, id_lowongan, tanggal_lamaran, STATUS, report_path)\nVALUES (%s, %s, %s, %s, %s)
            activate db
            db --> lamaranDao : lastrowid
            deactivate db
            lamaranDao --> service : lamaran (dengan id_lamaran)
            deactivate lamaranDao

            service --> ui : (True, "Lamaran terkirim (Menunggu Review).")
            ui --> user : tampilkan_hasil(True, pesan)
        end
    end
end

deactivate service
deactivate ui
@enduml
```

### 2. PlantUML — Skenario 2: Seleksi, Keputusan Lamaran & PDF (`HRD`)

```plantuml
@startuml
skinparam shadowing false
skinparam sequenceMessageAlign center
skinparam responseMessageBelowArrow true
skinparam participant {
    BackgroundColor #F8FAFC
    BorderColor #334155
}

title Skenario 2 - Seleksi, Keputusan Status Lamaran & Pembuatan PDF (HRD)
autonumber

actor "HRD" as hrdUser
participant ":MainApp" as ui
participant ":LamaranService" as service
participant ":LamaranDAOImpl" as lamaranDao
participant ":HRD" as hrdObj
participant ":Lamaran" as lamaran
participant ":ReportGenerator" as pdf
database ":MySQL" as db

hrdUser -> ui : pilih keputusan & input catatan
activate ui

ui -> service : proses_keputusan(hrd, id_lamaran, status_baru, catatan)
activate service

service -> lamaranDao : find_by_id(id_lamaran)
activate lamaranDao
lamaranDao -> db : SELECT lm.*, u.*, l.*, pt.*, h.* FROM lamaran lm\nJOIN pengguna u ... JOIN lowongan l ...\nWHERE lm.id_lamaran = %s LIMIT 1
activate db
db --> lamaranDao : row / None
deactivate db
lamaranDao --> service : Optional<Lamaran>
deactivate lamaranDao

alt Lamaran Tidak Ditemukan [lamaran is None]
    service --> ui : (False, "Lamaran tidak ditemukan.")
    ui --> hrdUser : tampilkan_hasil(False, pesan)
else Lamaran Ditemukan
    service -> hrdObj : putuskan_status(lamaran, status_baru, catatan)
    activate hrdObj
    hrdObj -> hrdObj : _validasi_perusahaan(lamaran.lowongan.perusahaan)
    hrdObj -> lamaran : ubah_status(status_baru, catatan)
    activate lamaran

    alt Validasi Gagal [Bukan Perusahaan HRD / Status Final]
        lamaran --> hrdObj : raise ValueError
        deactivate lamaran
        hrdObj --> service : raise ValueError
        deactivate hrdObj
        service --> ui : (False, str(exc))
        ui --> hrdUser : tampilkan_hasil(False, pesan)
    else Valid [Status == MENUNGGU_REVIEW]
        lamaran --> hrdObj : status & catatan_hrd (in-memory)
        deactivate lamaran
        hrdObj --> service : None
        deactivate hrdObj

        service -> pdf : buat_laporan_keputusan(lamaran, hrd, base_dir="report")
        activate pdf
        pdf -> pdf : render_pdf(...) -> report/{safe_email}/laporan_lamaran_*.pdf
        pdf --> service : report_path
        deactivate pdf

        service -> lamaran : report_path = report_path
        activate lamaran
        lamaran --> service : path .pdf tervalidasi
        deactivate lamaran

        service -> lamaranDao : update_status(lamaran)
        activate lamaranDao
        lamaranDao -> db : UPDATE lamaran SET STATUS = %s, report_path = %s\nWHERE id_lamaran = %s
        activate db
        db --> lamaranDao : rowcount
        deactivate db
        lamaranDao --> service : bool
        deactivate lamaranDao

        service --> ui : (True, "Keputusan lamaran berhasil disimpan & laporan PDF dibuat: " + report_path)
        ui --> hrdUser : tampilkan_hasil(True, pesan)
    end
end

deactivate service
deactivate ui
@enduml
```

### 3. PlantUML — Skenario 3: Verifikasi Pengajuan Perusahaan (`AdminSistem`)

```plantuml
@startuml
skinparam shadowing false
skinparam sequenceMessageAlign center
skinparam responseMessageBelowArrow true
skinparam participant {
    BackgroundColor #F8FAFC
    BorderColor #334155
}

title Skenario 3 - Verifikasi Pengajuan Perusahaan (AdminSistem)
autonumber

actor "AdminSistem" as adminUser
participant ":MainApp" as ui
participant ":VerifikasiService" as service
participant ":PerusahaanDAOImpl" as ptDao
participant ":AdminSistem" as adminObj
participant ":PengajuanPerusahaan" as pengajuan
participant ":PenggunaDAOImpl" as userDao
database ":MySQL" as db

adminUser -> ui : verifikasi_pengajuan(id_pengajuan, disetujui, alasan)
activate ui

ui -> service : proses_verifikasi(admin, id_pengajuan, disetujui, alasan)
activate service

service -> ptDao : find_pengajuan_by_id(id_pengajuan)
activate ptDao
ptDao -> db : SELECT pg.*, u.*, a.* FROM pengajuan_perusahaan pg\nWHERE pg.id_pengajuan = %s LIMIT 1
activate db
db --> ptDao : row / None
deactivate db
ptDao --> service : Optional<PengajuanPerusahaan>
deactivate ptDao

alt Pengajuan Tidak Ditemukan [pengajuan is None]
    service --> ui : (False, "Pengajuan perusahaan tidak ditemukan.")
    ui --> adminUser : tampilkan_hasil(False, pesan)
else Pengajuan Ditemukan & Role Terkini Pemohon == USER
    service -> adminObj : verifikasi_pengajuan(pengajuan, disetujui, alasan)
    activate adminObj

    alt Pengajuan Disetujui [disetujui == True]
        adminObj -> pengajuan : setujui(admin)
        activate pengajuan
        pengajuan --> adminObj : perusahaan_baru (DISETUJUI)
        deactivate pengajuan
        adminObj --> service : perusahaan_baru
        deactivate adminObj

        service -> ptDao : simpan_perusahaan_dan_pengajuan(perusahaan_baru, pengajuan)
        activate ptDao
        ptDao -> db : INSERT INTO perusahaan & UPDATE pengajuan_perusahaan
        activate db
        db --> ptDao : lastrowid & commit
        deactivate db
        ptDao --> service : saved_pt (Perusahaan)
        deactivate ptDao

        service -> service : buat AdminPerusahaan(pemohon, perusahaan=saved_pt)
        service -> userDao : update(admin_pt)
        activate userDao
        userDao -> db : UPDATE pengguna SET role='ADMIN_PERUSAHAAN',\nid_perusahaan=%s, jabatan=NULL WHERE id_pengguna=%s
        activate db
        db --> userDao : rowcount
        deactivate db
        userDao --> service : bool
        deactivate userDao

        service --> ui : (True, "Perusahaan disetujui & role diperbarui menjadi AdminPerusahaan.")
        ui --> adminUser : tampilkan_hasil(True, pesan)
    else Pengajuan Ditolak [disetujui == False]
        adminObj -> pengajuan : tolak(admin, alasan)
        activate pengajuan
        pengajuan --> adminObj : status = DITOLAK
        deactivate pengajuan
        adminObj --> service : None
        deactivate adminObj

        service -> ptDao : update_status_pengajuan(pengajuan)
        activate ptDao
        ptDao -> db : UPDATE pengajuan_perusahaan\nSET STATUS='DITOLAK', alasan_penolakan=%s, diverifikasi_oleh=%s
        activate db
        db --> ptDao : rowcount
        deactivate db
        ptDao --> service : bool
        deactivate ptDao

        service --> ui : (True, "Pengajuan perusahaan ditolak.")
        ui --> adminUser : tampilkan_hasil(True, pesan)
    end
end

deactivate service
deactivate ui
@enduml
```

---

## Panduan Cepat Presentasi & Tanya Jawab Dosen

### Urutan Menjelaskan Sequence Diagram Secara Mengalir
1. Selalu baca dari **kiri ke kanan** (`Aktor -> :MainApp -> :Service -> :DAOImpl -> :MySQL`), lalu jelaskan **kotak `alt`** sebagai filter kegagalan berurutan (*guard*) agar query berat atau pembuatan PDF hanya terjadi bila syarat sebelumnya lolos.
2. Tekankan **panah putus-putus (`-->`)** sebagai nilai balik (*return*), karena `services/` tidak membuang error ke layar melainkan menangkapnya menjadi tuple `(False, pesan)`.

### Simulasi Pertanyaan Dosen
* **Q: Kenapa di Skenario 2 `HRD.putuskan_status()` dipanggil lebih dulu sebelum `ReportGenerator.buat_laporan_keputusan()` dan `LamaranDAOImpl.update_status()`?**
  **A:** Karena urutan itu mencegah munculnya file PDF atau perubahan status MySQL untuk lamaran ilegal (misalnya lamaran milik PT lain atau yang sudah pernah diputuskan). Jika `HRD.putuskan_status()` melempar `ValueError` (`services/lamaran_service.py` `L102, L112`), pembuatan PDF di `L103` dan `UPDATE` di `L107` tidak pernah tersentuh.
* **Q: Apa bedanya `SELECT` pada Skenario 1 (`cek_sudah_melamar`) dengan proteksi database di `assets/Query.sql`?**
  **A:** `cek_sudah_melamar()` melakukan pengecekan logika aplikasi sebelum membentuk objek `Lamaran`, sementara `uq_lamaran_user_lowongan UNIQUE (id_pelamar, id_lowongan)` di `assets/Query.sql` (`L71`) menjadi benteng terakhir di MySQL (*race-condition safeguard*) yang juga ditangani oleh blok `except mysql.connector.IntegrityError:` di `services/lamaran_service.py` (`L46-L47`).
* **Q: Mengapa di Skenario 3 `:VerifikasiService` memanggil dua DAO berbeda (`:PerusahaanDAOImpl` lalu `:PenggunaDAOImpl`)?**
  **A:** `:PerusahaanDAOImpl.simpan_perusahaan_dan_pengajuan()` bertanggung jawab pada tabel `perusahaan` & `pengajuan_perusahaan` (`L237-L279`), sedangkan perubahan identitas peran akun (`USER` -> `ADMIN_PERUSAHAAN`) merupakan domain tabel `pengguna` yang dikelola oleh `:PenggunaDAOImpl.update()` (`dao/pengguna_dao_impl.py` `L233-L250`).
