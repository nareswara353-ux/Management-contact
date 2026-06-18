# Sistem Manajemen Kontak Berbasis Django

Aplikasi manajemen kontak dengan fitur lengkap untuk mengelola data kontak pribadi atau organisasi. Sistem ini mendukung operasi CRUD, hapus lunak, penandaan, favorit, pengingat ulang tahun, impor/ekspor Excel, unduhan vCard, integrasi email, aksi massal, dasbor dengan grafik, penggabungan duplikat, dan riwayat perubahan.

## Fitur Utama

### Manajemen Kontak
- Tambah, lihat, edit, dan hapus kontak.
- Hapus lunak (soft delete) memindahkan kontak ke tempat sampah, tidak hilang permanen.
- Pulihkan kontak dari tempat sampah.
- Hapus permanen dari database.

### Organisasi Kontak
- Tag (label) dengan relasi Many-to-Many, satu kontak dapat memiliki banyak tag.
- Tandai kontak sebagai favorit untuk akses cepat.
- Kolom tanggal lahir untuk pengingat ulang tahun.

### Pencarian dan Filter
- Pencarian teks bebas pada nama, telepon, dan email.
- Filter berdasarkan tag.
- Tampilan grid atau daftar (list) yang dapat diubah pengguna.

### Aksi Massal (Bulk Actions)
- Pilih beberapa kontak sekaligus dengan checkbox.
- Pindahkan ke sampah, pulihkan, atau hapus permanen secara massal.
- Tambah atau hapus tag secara massal pada kontak terpilih.
- Ekspor kontak terpilih ke Excel.

### Impor dan Ekspor
- Ekspor kontak ke file Excel (.xlsx) dengan menerapkan filter yang sedang aktif.
- Impor kontak dari file Excel (.xlsx) dengan format header khusus.
- Saat impor, sistem mendeteksi duplikat berdasarkan nomor telepon dan melewatinya.
- Tag baru akan dibuat otomatis jika belum ada.

### Komunikasi
- Unduh kontak dalam format vCard (.vcf) untuk diimpor ke perangkat atau aplikasi email.
- Kirim email cepat melalui tautan mailto dengan subjek dan isi otomatis.

### Dasbor dan Analitik
- Statistik total kontak, jumlah favorit, kontak baru bulan ini.
- Daftar kontak yang berulang tahun dalam 7 hari ke depan.
- Grafik batang distribusi kontak berdasarkan tag menggunakan Chart.js.

### Deteksi dan Penggabungan Duplikat
- Mendeteksi kontak duplikat berdasarkan nomor telepon.
- Pilih kontak utama dan satu atau lebih duplikat untuk digabung.
- Data dari duplikat akan dipindahkan ke kontak utama jika field utama kosong.
- Tag dari duplikat ditambahkan ke kontak utama.
- Duplikat dihapus lunak setelah penggabungan.

### Riwayat Perubahan
- Setiap perubahan pada kontak tercatat secara otomatis (create, update, delete).
- Riwayat dapat dilihat di panel admin Django.

### Keamanan dan Autentikasi
- Semua halaman memerlukan login (menggunakan decorator `@login_required`).
- Login menggunakan panel admin Django (`/admin/login/`).
- Logout menggunakan form POST untuk keamanan CSRF.
- Validasi duplikat nomor telepon dan email saat menambah atau mengedit kontak.

## Teknologi yang Digunakan

- Python 3.14+
- Django 6.0.6
- SQLite (default, dapat diganti dengan database lain)
- openpyxl untuk impor/ekspor Excel
- django-simple-history untuk riwayat perubahan
- Bootstrap 5 untuk antarmuka pengguna
- Chart.js untuk grafik dasbor

## Instalasi dan Menjalankan Aplikasi

1. Clone repositori atau salin semua file proyek ke direktori lokal.

2. Buat dan aktifkan virtual environment:
   ```bash
   python -m venv venv
   source venv/Scripts/activate   # Windows Git Bash
   # atau
   venv\Scripts\activate          # Windows CMD
Instal dependensi:

bash
pip install django openpyxl django-simple-history Pillow
Atur SECRET_KEY:

Buat file .env dengan variabel SECRET_KEY (disarankan) atau langsung di settings.py untuk pengembangan.

Jalankan migrasi database:

bash
python manage.py makemigrations
python manage.py migrate
Buat akun superuser (admin):

bash
python manage.py createsuperuser
Jalankan server pengembangan:

bash
python manage.py runserver
Buka http://127.0.0.1:8000/ di peramban. Anda akan diarahkan ke halaman login admin. Masukkan kredensial superuser.

Struktur Proyek
text
django-contact/
├── manage.py
├── db.sqlite3
├── venv/
├── contact_project/
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
└── contacts/
    ├── models.py          # Tag dan Contact (dengan soft delete)
    ├── forms.py           # Form dengan validasi duplikat
    ├── views.py           # Seluruh logika fitur
    ├── urls.py            # Routing aplikasi
    ├── admin.py           # Registrasi model admin
    ├── templates/
    │   └── contacts/
    │       ├── base.html
    │       ├── list.html
    │       ├── detail.html
    │       ├── form.html
    │       ├── delete.html
    │       ├── trash.html
    │       ├── hard_delete.html
    │       ├── import.html
    │       ├── dashboard.html
    │       └── merge.html
    └── migrations/
Panduan Penggunaan Singkat
Login: akses /admin/login/.

Tambah Kontak: klik tombol "Tambah" di navbar.

Edit/Hapus: pada kartu kontak di daftar, klik tombol Edit atau Hapus (soft delete).

Sampah: menu "Sampah" menampilkan kontak yang dihapus. Di sini Anda bisa memulihkan atau menghapus permanen.

Tag: saat menambah/edit kontak, pilih tag yang sudah ada atau buat tag baru melalui admin panel.

Favorit: centang kotak "Favorite" pada form.

Cari dan Filter: gunakan form pencarian di halaman daftar.

Aksi Massal: centang beberapa kontak, pilih aksi di dropdown, lalu klik Jalankan.

Ekspor: klik tombol Ekspor di halaman daftar. File Excel akan mengikuti filter yang aktif.

Impor: menu "Import", upload file Excel dengan format yang benar.

Dasbor: menu "Dashboard" menampilkan statistik dan grafik.

Gabung Duplikat: menu "Gabung Duplikat" untuk menemukan dan menggabungkan kontak duplikat.

Catatan Penting
Aplikasi ini dirancang untuk pengembangan. Untuk produksi, ubah DEBUG = False dan gunakan database production seperti PostgreSQL.

SECRET_KEY harus dijaga kerahasiaannya. Gunakan variabel lingkungan.

Pastikan LOGOUT_REDIRECT_URL dan LOGIN_URL sudah diset di settings.py.

Lisensi
Proyek ini open-source dan dapat digunakan untuk keperluan pribadi atau komersial.