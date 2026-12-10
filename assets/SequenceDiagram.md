# GET A JOB - Sequence Diagram

## Deskripsi & Prinsip Desain

**Sequence Diagram** ini memodelkan interaksi dinamis antar-objek berdasarkan implementasi aktual pada `main.py`, `services/`, `models/`, `dao/`, dan `util/`:

1. **Aktor (`User`, `HRD`, `AdminSistem`):** Pihak eksternal yang berinteraksi melalui antarmuka CLI.
2. **Presentation Layer (`:MainApp`):** Titik masuk aplikasi (`main.py`) yang menangani input CLI dan menampilkan hasil melalui `CLITheme`.
3. **Service Layer (`:LamaranService`, `:VerifikasiService`):** Lapisan orkestrasi proses bisnis pada `services/`.
4. **Domain Model Layer (`:User`, `:HRD`, `:AdminSistem`, `:Lamaran`, `:PengajuanPerusahaan`):** Entitas OOP (`models/`) yang menjaga enkapsulasi, validasi, dan transisi status.
5. **Utility Layer (`:ReportGenerator`):** Utilitas `util/report_generator.py` untuk pembuatan Surat Keputusan PDF beserta QR Code.
6. **DAO Implementation Layer (`:*DAOImpl`):** Implementasi akses data MySQL pada `dao/*_dao_impl.py`.
7. **Database (`:MySQL`):** Penyimpanan relasional `get_a_job_db` sesuai skema [`assets/Query.sql`](Query.sql).

---

## Skenario 1: Pengajuan Lamaran Pekerjaan oleh User

### Alur Singkat
1. **User** memilih lowongan yang diminati dan memasukkan `id_lowongan` melalui `:MainApp` (dari menu *Cari & Filter Lowongan* maupun menu *Kirim Lamaran Pekerjaan*).
2. `:MainApp` memanggil `LamaranService.ajukan_lamaran(user, id_lowongan)`.
3. `:LamaranService` menjalankan tiga pemeriksaan secara berurutan:
   * Memastikan `user.cv_path` tidak kosong (*early return* jika CV belum diunggah).
   * Mengambil data lowongan melalui `LowonganDAOImpl.find_by_id(id_lowongan)` dan memastikan lowongan ada serta berstatus `TERBUKA`.
   * Memeriksa apakah `user` sudah pernah melamar lowongan tersebut melalui `LamaranDAOImpl.cek_sudah_melamar(user.id_pengguna, id_lowongan)` (kolom `id_pelamar` dan `id_lowongan`).
4. Jika seluruh validasi terpenuhi, `:LamaranService` memanggil `user.kirim_lamaran(lowongan)` untuk membuat objek `Lamaran` dengan status awal `MENUNGGU_REVIEW`, lalu menyimpannya ke `:MySQL` melalui `LamaranDAOImpl.insert(lamaran)`. Jika salah satu syarat gagal, proses dihentikan dan pesan error dikembalikan ke `:MainApp`.

### Kode PlantUML (Skenario 1)

Salin kode berikut ke **draw.io** melalui menu **Arrange > Insert > Advanced > PlantUML**:

```plantuml
@startuml
skinparam shadowing false
skinparam sequenceMessageAlign center
skinparam responseMessageBelowArrow true
skinparam participant {
    BackgroundColor #F8FAFC
    BorderColor #334155
}

title Sequence Diagram 1 - Pengajuan Lamaran Pekerjaan (User)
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
    else Lowongan Berstatus TERBUKA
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

---

## Skenario 2: Seleksi, Keputusan Status Lamaran & Pembuatan PDF oleh HRD

### Alur Singkat
1. **HRD** meninjau detail lamaran & CV pelamar, lalu memilih keputusan akhir (`DITERIMA` atau `DITOLAK`) beserta catatan evaluasi melalui `:MainApp`.
2. `:MainApp` memanggil `LamaranService.proses_keputusan(hrd, id_lamaran, status_baru, catatan)`.
3. `:LamaranService` mengambil objek `Lamaran` melalui `LamaranDAOImpl.find_by_id(id_lamaran)`. Jika tidak ditemukan, proses mengembalikan `(False, "Lamaran tidak ditemukan.")`.
4. Jika ditemukan, `:LamaranService` memanggil `hrd.putuskan_status(lamaran, status_baru, catatan)` yang:
   * Memvalidasi bahwa lowongan lamaran dimiliki oleh perusahaan tempat `HRD` bekerja (`_validasi_perusahaan()`).
   * Memanggil `lamaran.ubah_status(status_baru, catatan)` yang memvalidasi status saat ini masih `MENUNGGU_REVIEW` dan status baru adalah `DITERIMA` atau `DITOLAK`, lalu mengisi `__status` dan `__catatan_hrd` (in-memory).
5. Jika valid, `:LamaranService` memanggil `ReportGenerator.buat_laporan_keputusan(lamaran, hrd, base_dir="report")` untuk membuat file PDF Surat Keputusan di `report/{safe_email}/laporan_lamaran_{id}_{nama}_{status}.pdf` (mencetak `catatan_hrd` serta QR code verifikasi ke dalam PDF) dan menetapkan `lamaran.report_path = report_path`.
6. `:LamaranService` memanggil `LamaranDAOImpl.update_status(lamaran)` yang menjalankan `UPDATE lamaran SET STATUS = %s, report_path = %s WHERE id_lamaran = %s`. *(Catatan: kolom tabel `lamaran` hanya menyimpan `STATUS` dan `report_path`; `catatan_hrd` tidak disimpan ke database oleh `LamaranDAOImpl`.)*

### Kode PlantUML (Skenario 2)

Salin kode berikut ke **draw.io** melalui menu **Arrange > Insert > Advanced > PlantUML**:

```plantuml
@startuml
skinparam shadowing false
skinparam sequenceMessageAlign center
skinparam responseMessageBelowArrow true
skinparam participant {
    BackgroundColor #F8FAFC
    BorderColor #334155
}

title Sequence Diagram 2 - Seleksi, Keputusan Lamaran & PDF (HRD)
autonumber

actor "HRD" as hrdUser
participant ":MainApp" as ui
participant ":LamaranService" as service
participant ":LamaranDAOImpl" as lamaranDao
participant ":HRD" as hrdObj
participant ":Lamaran" as lamaran
participant ":ReportGenerator" as pdf
database ":MySQL" as db

hrdUser -> ui : pilih keputusan & input catatan(id_lamaran, status_baru, catatan)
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

    alt Validasi Gagal [Bukan Perusahaan HRD / Status Sudah Final]
        lamaran --> hrdObj : raise ValueError
        deactivate lamaran
        hrdObj --> service : raise ValueError
        deactivate hrdObj
        service --> ui : (False, str(exc))
        ui --> hrdUser : tampilkan_hasil(False, pesan)
    else Valid [Perusahaan Sesuai & Status == MENUNGGU_REVIEW]
        lamaran --> hrdObj : status & catatan_hrd (in-memory) diperbarui
        deactivate lamaran
        hrdObj --> service : None
        deactivate hrdObj

        service -> pdf : buat_laporan_keputusan(lamaran, hrd, base_dir="report")
        activate pdf
        pdf -> pdf : render_pdf(...) -> simpan PDF di report/{safe_email}/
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

---

## Skenario 3: Verifikasi Pengajuan Perusahaan oleh AdminSistem

### Alur Singkat
1. **AdminSistem** memeriksa pengajuan pendaftaran perusahaan yang masuk dan memilih keputusan (`disetujui = True` atau `False`) beserta `alasan` (jika menolak) melalui `:MainApp`.
2. `:MainApp` memanggil `VerifikasiService.proses_verifikasi(admin, id_pengajuan, disetujui, alasan)`.
3. `:VerifikasiService` mengambil data pengajuan melalui `PerusahaanDAOImpl.find_pengajuan_by_id(id_pengajuan)`. Jika tidak ditemukan, proses mengembalikan `(False, "Pengajuan perusahaan tidak ditemukan.")`.
4. `:VerifikasiService` memverifikasi bahwa role terkini pemohon di database (`PenggunaDAOImpl.find_by_id()`) masih `USER` (mencegah promosi ganda), lalu memanggil `admin.verifikasi_pengajuan(pengajuan, disetujui, alasan)`:
   * **Jika disetujui (`disetujui == True`):**
     * `AdminSistem` memanggil `pengajuan.setujui(admin)` yang mengubah status pengajuan menjadi `DISETUJUI` dan mengembalikan instans `Perusahaan` baru berstatus `DISETUJUI`.
     * `PerusahaanDAOImpl.simpan_perusahaan_dan_pengajuan(perusahaan_baru, pengajuan)` menyimpan baris `perusahaan` baru dan memperbarui baris `pengajuan_perusahaan` dalam satu transaksi database.
     * `:VerifikasiService` membuat objek `AdminPerusahaan` baru dari data `pemohon` (`id_pengguna`, `nama`, `email`, `password_hash`, `status_aktif`) yang terhubung ke `saved_pt`, lalu memanggil `PenggunaDAOImpl.update(admin_pt)` untuk memperbarui `role = 'ADMIN_PERUSAHAAN'` dan `id_perusahaan` pada `id_pengguna` yang sama (mempertahankan `nomor_telepon`, `alamat`, `cv_path`, serta riwayat lamaran lama).
   * **Jika ditolak (`disetujui == False`):**
     * `AdminSistem` memanggil `pengajuan.tolak(admin, alasan)` yang memvalidasi alasan tidak kosong dan mengubah status menjadi `DITOLAK`.
     * `PerusahaanDAOImpl.update_status_pengajuan(pengajuan)` memperbarui status, alasan penolakan, dan `diverifikasi_oleh` di database (role pemohon tetap `USER`).
   * *(Jika pengajuan sudah pernah diverifikasi sebelumnya atau alasan penolakan kosong saat menolak, `ValueError` ditangkap dan dikembalikan sebagai `(False, str(exc))`.)*

### Kode PlantUML (Skenario 3)

Salin kode berikut ke **draw.io** melalui menu **Arrange > Insert > Advanced > PlantUML**:

```plantuml
@startuml
skinparam shadowing false
skinparam sequenceMessageAlign center
skinparam responseMessageBelowArrow true
skinparam participant {
    BackgroundColor #F8FAFC
    BorderColor #334155
}

title Sequence Diagram 3 - Verifikasi Pengajuan Perusahaan (AdminSistem)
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
ptDao -> db : SELECT pg.*, u.*, a.* FROM pengajuan_perusahaan pg\nJOIN pengguna u ... LEFT JOIN pengguna a ...\nWHERE pg.id_pengajuan = %s LIMIT 1
activate db
db --> ptDao : row / None
deactivate db
ptDao --> service : Optional<PengajuanPerusahaan>
deactivate ptDao

alt Pengajuan Tidak Ditemukan [pengajuan is None]
    service --> ui : (False, "Pengajuan perusahaan tidak ditemukan.")
    ui --> adminUser : tampilkan_hasil(False, pesan)
else Pengajuan Ditemukan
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
        ptDao -> db : INSERT INTO perusahaan (...) &\nUPDATE pengajuan_perusahaan SET STATUS='DISETUJUI', ...
        activate db
        db --> ptDao : lastrowid & commit
        deactivate db
        ptDao --> service : saved_pt (Perusahaan)
        deactivate ptDao

        service -> service : buat AdminPerusahaan(pemohon, perusahaan=saved_pt)
        service -> userDao : update(admin_pt)
        activate userDao
        userDao -> db : UPDATE pengguna SET nama=%s, email=%s, password_hash=%s,\nrole='ADMIN_PERUSAHAAN', status_aktif=%s, id_perusahaan=%s, jabatan=NULL\nWHERE id_pengguna = %s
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
        ptDao -> db : UPDATE pengajuan_perusahaan\nSET STATUS = 'DITOLAK', alasan_penolakan = %s, diverifikasi_oleh = %s\nWHERE id_pengajuan = %s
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

## Ringkasan Kontrak & Penanganan Error Lintas Skenario

| Skenario | Guard / Validasi Domain & Service | Penanganan Error (`services/` $\rightarrow$ `main.py`) | Perubahan State / Persistensi MySQL |
| :--- | :--- | :--- | :--- |
| **1. Ajukan Lamaran** | Wajib memiliki `cv_path`, lowongan berstatus `TERBUKA`, perusahaan `DISETUJUI`, dan belum pernah melamar (`cek_sudah_melamar()`) | `ValueError`, `IntegrityError`, dan `mysql.connector.Error` ditangkap menjadi `(False, pesan)` lalu ditampilkan via `CLITheme.tampilkan_hasil()` | `INSERT INTO lamaran` (status awal `MENUNGGU_REVIEW`) |
| **2. Keputusan HRD & PDF** | `HRD` hanya dapat memutus lamaran milik perusahaannya; `Lamaran.ubah_status()` menolak jika status bukan `MENUNGGU_REVIEW` | `ValueError`, `OSError` (penulisan PDF), dan `mysql.connector.Error` ditangkap menjadi `(False, pesan)` | File PDF disimpan ke `report/<email>/...pdf`, lalu `UPDATE lamaran SET STATUS, report_path` (`catatan_hrd` hanya di PDF) |
| **3. Verifikasi Pengajuan PT** | Pengajuan harus berstatus `DIAJUKAN`, pemohon masih ber-role `USER`, dan penolakan wajib memiliki `alasan` (`Validator.cek_teks`) | `ValueError`, `IntegrityError` (email PT duplikat), dan `mysql.connector.Error` ditangkap menjadi `(False, pesan)` | Jika disetujui: transaksi `simpan_perusahaan_dan_pengajuan()` + `UPDATE pengguna` (promosi ke `ADMIN_PERUSAHAAN`); jika ditolak: `UPDATE pengajuan_perusahaan` (`DITOLAK`) |
