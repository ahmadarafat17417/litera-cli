# 📚 LITERA — Reading Diary & Social Book Tracker (CLI)

> **Catatan Perjalanan Membaca, Ulasan Singkat, dan Katalog Bacaan Bermakna.**  
> Proyek Ujian Akhir Semester (UAS) — Mata Kuliah Dasar Pemrograman & Spesifikasi Kebutuhan Perangkat Lunak (SKPL)  
> **Kelas 1B — Program Studi Rekayasa Perangkat Lunak (Kelompok 7)**

---

## 📖 Tentang Proyek

**Litera** adalah aplikasi berbasis *Command-Line Interface* (CLI) yang dibangun menggunakan **Python 3** dan **SQLite3**, terinspirasi dari platform *Letterboxd* untuk dunia literasi. Aplikasi ini memungkinkan pembaca mencatat riwayat bacaan (*reading diary*), memberikan *rating* serta ulasan singkat, penulis mengelola daftar buku karyanya, dan administrator menjaga master data katalog secara terpusat.

### ✨ Fitur Utama Berdasarkan Peran (*Role-Based Access*)

| Peran (*Role*) | Kemampuan & Fitur Utama |
| :--- | :--- |
| **📖 Pembaca** | • Menjelajahi katalog buku (*Discover*) dan mencari berdasarkan judul atau kategori.<br>• Melihat detail buku beserta sinopsis, rata-rata *rating*, dan ulasan pembaca lain.<br>• Mencatat buku ke dalam *Diary* pribadi (Tanggal baca, status *First Time* / *Re-read*, *rating* 1–5, dan ulasan).<br>• Mengedit atau menghapus riwayat *diary* pribadi serta memantau statistik bacaan di profil. |
| **✍️ Penulis** | • Menerbitkan dan menambahkan buku baru ke dalam katalog Litera.<br>• Melihat daftar seluruh buku karyanya beserta statistik rata-rata *rating* dan jumlah catatan *diary* pembaca.<br>• Memperbarui informasi buku (judul, kategori, sinopsis) dan menghapus buku miliknya sendiri. |
| **🛡️ Admin** | • **Manajemen User:** Menambah, mengubah peran/username, dan menghapus akun pengguna.<br>• **Manajemen Buku:** Mengelola seluruh katalog buku lintas penulis secara terpusat.<br>• **Manajemen Kategori:** Menambah, mengedit, dan menghapus master data kategori/genre bacaan. |

---

## 🗂️ Struktur Direktori Proyek

```text
litera-cli/
├── main.py          # Titik masuk (entry point) utama aplikasi & navigasi menu peran
├── database.py      # Inisialisasi skema tabel SQLite3, Foreign Key, & seeder data dummy
├── auth.py          # Modul registrasi akun, login, profil statistik, & edit profil
├── buku.py          # Modul katalog buku (discover), pencarian, & halaman detail buku
├── diary.py         # Modul pencatatan reading diary, rating, ulasan, & riwayat bacaan
├── penulis.py       # Modul pengelolaan buku khusus peran Penulis
├── admin.py         # Modul CRUD master data User, Buku, dan Kategori untuk Admin
├── .gitignore       # Pengecualian file lokal (database.db & __pycache__) dari Git
└── README.md        # Dokumentasi proyek
```

---

## ⚙️ Prasyarat & Cara Menjalankan

Aplikasi ini hanya menggunakan pustaka bawaan (*standard library*) Python (`sqlite3` dan `datetime`), sehingga **tidak memerlukan instalasi pustaka eksternal (`pip`)**.

### 1. Kloning Repositori
```bash
git clone <url-repositori-github-kalian>
cd <nama-folder-proyek>
```

### 2. Jalankan Aplikasi
Pastikan **Python 3.8+** sudah terpasang di perangkat Anda, lalu jalankan perintah berikut:
```bash
python main.py
```
> *Catatan:* Pada saat pertama kali dijalankan, `database.py` akan otomatis membuat file `database.db` beserta akun bawaan dan data buku *dummy* siap pakai.

---

## 🔑 Akun Bawaan (*Default Dummy Accounts*)

Anda dapat langsung mencoba seluruh fitur aplikasi tanpa harus mendaftar dari awal menggunakan kredensial berikut:

| Peran (*Role*) | Username | Password | Keterangan |
| :--- | :--- | :--- | :--- |
| **Admin** | `admin` | `admin123` | Akun administrator bawaan sistem |
| **Penulis** | `tere_liye` | `123` | Memiliki data buku dummy (*Bumi*, *Pulang*) |
| **Penulis** | `andrea_hirata` | `123` | Memiliki data buku dummy (*Laskar Pelangi*) |
| **Pembaca** | `username` | `password` | Memiliki riwayat *diary* & ulasan awal |
| **Pembaca** | `ahmad` | `123` | Memiliki riwayat *diary* & ulasan awal |

---

## 🗄️ Skema Basis Data (`SQLite3`)

Basis data Litera terdiri dari **4 tabel utama** yang saling berelasi dengan integritas *Foreign Key* aktif:
1. **`users`** — Menyimpan data autentikasi dan peran pengguna (`id`, `username`, `password`, `role`, `bio`).
2. **`categories`** — Menyimpan master data genre/kategori buku (`id`, `nama_kategori`).
3. **`books`** — Menyimpan katalog buku yang terhubung ke kategori dan penulis (`id`, `judul`, `id_kategori`, `sinopsis`, `id_penulis`).
4. **`diaries`** — Menyimpan catatan riwayat bacaan, *rating*, dan ulasan (`id`, `id_user`, `id_buku`, `tanggal_baca`, `status_read`, `rating`, `isi_ulasan`).

---

## 👥 Tim Pengembang — Kelompok 7

* **Ahmad** — *Auth, Profil, Database Seeder, & Integrasi Sistem*
* **Ardhan** — *Katalog Buku (Discover) & Manajemen Reading Diary*
* **Fauzan** — *Workspace Penulis*
* **Radith** — *Panel Manajemen Admin*
