drop table if exists perusahaan;
CREATE TABLE perusahaan (
	id_perusahaan INT AUTO_INCREMENT PRIMARY KEY,
	nama VARCHAR ( 150 ) NOT NULL,
	alamat TEXT NOT NULL,
	deskripsi TEXT NOT NULL,
	email VARCHAR ( 150 ) NOT NULL UNIQUE,
	status_verifikasi ENUM ( 'DIAJUKAN', 'DISETUJUI', 'DITOLAK' ) NOT NULL DEFAULT 'DIAJUKAN' 
);

drop table if exists pengguna;
CREATE TABLE pengguna (
	id_pengguna INT AUTO_INCREMENT PRIMARY KEY,
	nama VARCHAR ( 150 ) NOT NULL,
	email VARCHAR ( 150 ) NOT NULL UNIQUE,
	password_hash VARCHAR ( 255 ) NOT NULL,
	role ENUM ( 'USER', 'ADMIN_PERUSAHAAN', 'HRD', 'ADMIN_SISTEM' ) NOT NULL,
	status_aktif TINYINT ( 1 ) NOT NULL DEFAULT 1,
	nomor_telepon VARCHAR ( 30 ) NULL,
	alamat TEXT NULL,
	cv_path VARCHAR ( 255 ) NULL,
	id_perusahaan int null,
	jabatan VARCHAR ( 100 ) NULL,
	CONSTRAINT fk_pengguna_perusahaan FOREIGN KEY ( id_perusahaan ) REFERENCES perusahaan ( id_perusahaan ) ON DELETE SET NULL 
	);
	
drop table if exists pengajuan_perusahaan;
CREATE TABLE pengajuan_perusahaan (
	id_pengajuan INT AUTO_INCREMENT PRIMARY KEY,
	id_pemohon INT NOT NULL,
	nama_perusahaan VARCHAR ( 150 ) NOT NULL,
	alamat_perusahaan TEXT NOT NULL,
	email_perusahaan VARCHAR ( 150 ) NOT NULL,
	deskripsi_perusahaan TEXT NOT NULL,
	tanggal_pengajuan DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
	STATUS ENUM ( 'DIAJUKAN', 'DISETUJUI', 'DITOLAK' ) NOT NULL DEFAULT 'DIAJUKAN',
	alasan_penolakan TEXT NULL,
	diverifikasi_oleh INT NULL,
	CONSTRAINT fk_pengajuan_pemohon FOREIGN KEY ( id_pemohon ) REFERENCES pengguna ( id_pengguna ),
	CONSTRAINT fk_pengajuan_admin FOREIGN KEY ( diverifikasi_oleh ) REFERENCES pengguna ( id_pengguna ) 
);

drop table if exists lowongan;
CREATE TABLE lowongan (
	id_lowongan INT AUTO_INCREMENT PRIMARY KEY,
	id_perusahaan INT NOT NULL,
	dibuat_oleh INT NOT NULL,
	posisi VARCHAR ( 150 ) NOT NULL,
	deskripsi TEXT NOT NULL,
	persyaratan TEXT NOT NULL,
	lokasi VARCHAR ( 150 ) NOT NULL,
	gaji_min DECIMAL ( 12, 2 ) NOT NULL CHECK ( gaji_min >= 0 ),
	gaji_max DECIMAL ( 12, 2 ) NOT NULL CHECK ( gaji_max >= gaji_min ),
	STATUS ENUM ( 'DRAFT', 'TERBUKA', 'DITUTUP' ) NOT NULL DEFAULT 'DRAFT',
	tanggal_dibuat DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
	tanggal_tutup DATETIME NULL,
	CONSTRAINT fk_lowongan_perusahaan FOREIGN KEY ( id_perusahaan ) REFERENCES perusahaan ( id_perusahaan ),
	CONSTRAINT fk_lowongan_hrd FOREIGN KEY ( dibuat_oleh ) REFERENCES pengguna ( id_pengguna ) 
);

drop table if exists lamaran;
CREATE TABLE lamaran (
	id_lamaran INT AUTO_INCREMENT PRIMARY KEY,
	id_pelamar INT NOT NULL,
	id_lowongan INT NOT NULL,
	tanggal_lamaran DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
	STATUS ENUM ( 'MENUNGGU_REVIEW', 'DITERIMA', 'DITOLAK' ) NOT NULL DEFAULT 'MENUNGGU_REVIEW',
	report_path varchar(255) null,
	CONSTRAINT fk_lamaran_pelamar FOREIGN KEY ( id_pelamar ) REFERENCES pengguna ( id_pengguna ),
	CONSTRAINT fk_lamaran_lowongan FOREIGN KEY ( id_lowongan ) REFERENCES lowongan ( id_lowongan ),
	CONSTRAINT uq_lamaran_user_lowongan UNIQUE ( id_pelamar, id_lowongan ) 
);
