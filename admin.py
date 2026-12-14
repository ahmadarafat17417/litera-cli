import sqlite3

from database import get_connection

DAFTAR_ROLE = {"1": "Pembaca", "2": "Penulis", "3": "Admin"}


# ---------- fungsi bantu umum ----------

def _input_id(prompt):
    """Meminta input ID berupa angka. Mengembalikan int atau None."""
    nilai = input(prompt).strip()
    if not nilai.isdigit():
        print("\nID harus berupa angka.")
        return None
    return int(nilai)


def _konfirmasi(prompt):
    """Mengembalikan True hanya jika admin menjawab 'y'."""
    jawaban = input(prompt).strip().lower()
    if jawaban == "y":
        return True
    if jawaban == "n":
        print("\nPenghapusan dibatalkan.")
    else:
        print("\nKonfirmasi tidak valid. Penghapusan dibatalkan.")
    return False


def _input_role(role_lama=None):
    """Meminta pilihan role. Jika role_lama ada, Enter berarti tetap."""
    while True:
        print("Pilih Role:")
        print("1. Pembaca")
        print("2. Penulis")
        print("3. Admin")
        if role_lama:
            pilihan = input(
                f"Pilih (1-3, Enter untuk tetap {role_lama}): "
            ).strip()
            if not pilihan:
                return role_lama
        else:
            pilihan = input("Pilih (1-3): ").strip()

        if pilihan in DAFTAR_ROLE:
            return DAFTAR_ROLE[pilihan]
        print("\nPilihan role tidak valid.\n")


# ---------- 1. MANAJEMEN USER ----------

def _tampilkan_user():
    conn = get_connection()
    try:
        users = conn.execute(
            "SELECT id, username, role FROM users ORDER BY id"
        ).fetchall()
    finally:
        conn.close()

    print("\n{:<5} {:<25} {}".format("ID", "Username", "Role"))
    print("-" * 45)
    if not users:
        print("Belum ada user.")
    for u in users:
        print("{:<5} {:<25} {}".format(u["id"], u["username"], u["role"]))


def _tambah_user():
    print("\n--- TAMBAH USER BARU ---")
    username = input("Username: ").strip()
    password = input("Password: ").strip()
    if not username or not password:
        print("\nError: Username dan password tidak boleh kosong!")
        return
    role = _input_role()

    conn = get_connection()
    try:
        conn.execute(
            "INSERT INTO users (username, password, role) VALUES (?, ?, ?)",
            (username, password, role)
        )
        conn.commit()
        print(f"\nUser '{username}' sebagai {role} berhasil ditambahkan.")
    except sqlite3.IntegrityError:
        print(f"\nError: Username '{username}' sudah digunakan!")
    finally:
        conn.close()


def _edit_user(id_admin_aktif):
    print("\n--- EDIT DATA USER ---")
    id_user = _input_id("Masukkan ID user yang akan diedit: ")
    if id_user is None:
        return

    conn = get_connection()
    try:
        user = conn.execute(
            "SELECT * FROM users WHERE id = ?", (id_user,)
        ).fetchone()
        if user is None:
            print("\nUser tidak ditemukan.")
            return

        print("(Tekan Enter jika tidak ingin mengubah data tersebut)")
        username_baru = input(f"Username baru [{user['username']}]: ").strip()
        if not username_baru:
            username_baru = user["username"]

        if id_user == id_admin_aktif:
            # supaya admin tidak mengunci dirinya sendiri dari menu Admin
            print("Role akun yang sedang login tidak bisa diubah.")
            role_baru = user["role"]
        else:
            role_baru = _input_role(user["role"])

        if user["role"] == "Penulis" and role_baru != "Penulis":
            jumlah_buku = conn.execute(
                "SELECT COUNT(*) FROM books WHERE id_penulis = ?", (id_user,)
            ).fetchone()[0]
            if jumlah_buku > 0:
                print(f"\nError: User '{user['username']}' masih memiliki "
                      f"{jumlah_buku} buku. Hapus bukunya dulu sebelum mengubah role.")
                return

        try:
            conn.execute(
                "UPDATE users SET username = ?, role = ? WHERE id = ?",
                (username_baru, role_baru, id_user)
            )
            conn.commit()
            print("\nData user berhasil diperbarui.")
        except sqlite3.IntegrityError:
            print(f"\nError: Username '{username_baru}' sudah dipakai akun lain!")
    finally:
        conn.close()


def _hapus_user(id_admin_aktif):
    print("\n--- HAPUS USER ---")
    id_user = _input_id("Masukkan ID user yang akan dihapus: ")
    if id_user is None:
        return

    conn = get_connection()
    try:
        user = conn.execute(
            "SELECT * FROM users WHERE id = ?", (id_user,)
        ).fetchone()
        if user is None:
            print("\nUser tidak ditemukan.")
            return

        if id_user == id_admin_aktif:
            print("\nError: Akun admin yang sedang aktif tidak bisa dihapus!")
            return
        if id_admin_aktif is None and user["role"] == "Admin":
            print("\nError: Akun Admin tidak bisa dihapus!")
            return

        jumlah_buku = conn.execute(
            "SELECT COUNT(*) FROM books WHERE id_penulis = ?", (id_user,)
        ).fetchone()[0]
        if jumlah_buku > 0:
            print(f"\nError: User '{user['username']}' masih punya "
                  f"{jumlah_buku} buku. Hapus atau pindahkan bukunya dulu "
                  "lewat Manajemen Buku.")
            return

        if _konfirmasi(f"Yakin ingin menghapus user '{user['username']}'? (y/n): "):
            # hapus dulu diary milik user supaya tidak ada data yatim
            conn.execute("DELETE FROM diaries WHERE id_user = ?", (id_user,))
            conn.execute("DELETE FROM users WHERE id = ?", (id_user,))
            conn.commit()
            print("\nUser berhasil dihapus.")
    finally:
        conn.close()


def manajemen_user(user_id=None):
    """Menu CRUD user untuk Admin. user_id = ID admin yang sedang login."""
    while True:
        _tampilkan_user()
        print("\n--- MANAJEMEN USER ---")
        print("1. Tambah User Baru")
        print("2. Edit Data User")
        print("3. Hapus User")
        print("4. Kembali")
        pilihan = input("Pilih menu (1-4): ").strip()

        if pilihan == "1":
            _tambah_user()
        elif pilihan == "2":
            _edit_user(user_id)
        elif pilihan == "3":
            _hapus_user(user_id)
        elif pilihan == "4":
            return
        else:
            print("\nPilihan tidak valid!")


# ---------- 2. MANAJEMEN BUKU ----------

def _tampilkan_buku():
    conn = get_connection()
    try:
        buku = conn.execute(
            """SELECT books.id, books.judul,
                      categories.nama_kategori,
                      users.username AS nama_penulis
               FROM books
               JOIN categories ON books.id_kategori = categories.id
               JOIN users ON books.id_penulis = users.id
               ORDER BY books.id"""
        ).fetchall()
    finally:
        conn.close()

    print("\n{:<5} {:<30} {:<20} {}".format(
        "ID", "Judul", "Kategori", "Penulis"
    ))
    print("-" * 85)
    if not buku:
        print("Belum ada buku.")
    for b in buku:
      judul = b["judul"][:27] + "..." if len(b["judul"]) > 30 else b["judul"]
      print("{:<5} {:<30} {:<20} {}".format(
          b["id"], judul, b["nama_kategori"], b["nama_penulis"]
      ))


def _tampilkan_kategori_singkat(conn):
    kategori = conn.execute(
        "SELECT id, nama_kategori FROM categories ORDER BY id"
    ).fetchall()
    print("\nDaftar Kategori:")
    for k in kategori:
        print(f"  {k['id']}. {k['nama_kategori']}")
    return kategori


def _kategori_ada(conn, id_kategori):
    return conn.execute(
        "SELECT id FROM categories WHERE id = ?", (id_kategori,)
    ).fetchone() is not None


def _tambah_buku(id_admin_aktif):
    print("\n--- TAMBAH BUKU BARU ---")
    conn = get_connection()
    try:
        # Pastikan kategori sudah tersedia sebelum mulai input
        kategori = conn.execute(
            "SELECT id, nama_kategori FROM categories ORDER BY id"
        ).fetchall()
        if not kategori:
            print("\nError: Belum ada kategori. Tambah kategori dulu.")
            return

        # 1. Input Judul Buku
        judul = input("Judul buku: ").strip()
        if not judul:
            print("\nError: Judul tidak boleh kosong!")
            return

        # 2. Input Username Penulis (Wajib role 'Penulis')
        username_input = input("Username penulis: ").strip()
        if not username_input:
            print("\nError: Username penulis tidak boleh kosong!")
            return

        penulis = conn.execute(
            "SELECT id, username, role FROM users WHERE LOWER(username) = LOWER(?)",
            (username_input,)
        ).fetchone()

        if penulis is None:
            print(f"\nError: User dengan username '{username_input}' tidak ditemukan.")
            return

        if penulis["role"] != "Penulis":
            print(f"\nError: '{penulis['username']}' memiliki role {penulis['role']}. Buku hanya dapat dimiliki oleh user dengan role Penulis.")
            return

        id_penulis = penulis["id"]
        username_penulis = penulis["username"]

        # Cek duplikat judul pada penulis yang sama
        duplikat = conn.execute(
            "SELECT 1 FROM books WHERE id_penulis = ? AND LOWER(judul) = LOWER(?)",
            (id_penulis, judul)
        ).fetchone()
        if duplikat:
            print(f"\nError: Penulis '{username_penulis}' sudah memiliki buku berjudul '{judul}'.")
            return

        # 3. Pilih ID Kategori
        print("\nDaftar Kategori:")
        for k in kategori:
            print(f"  {k['id']}. {k['nama_kategori']}")

        id_kategori = _input_id("Pilih ID kategori: ")
        if id_kategori is None:
            return
        if not _kategori_ada(conn, id_kategori):
            print("\nError: ID kategori tidak valid.")
            return

        # 4. Input Sinopsis
        sinopsis = input("Sinopsis: ").strip()

        conn.execute(
            """INSERT INTO books (judul, id_kategori, sinopsis, id_penulis)
               VALUES (?, ?, ?, ?)""",
            (judul, id_kategori, sinopsis, id_penulis)
        )
        conn.commit()
        print(f"\nBerhasil! Buku '{judul}' (penulis: {username_penulis}) telah ditambahkan.")
    finally:
        conn.close()


def _edit_buku():
    print("\n--- EDIT BUKU ---")
    id_buku = _input_id("Masukkan ID buku yang akan diedit: ")
    if id_buku is None:
        return

    conn = get_connection()
    try:
        buku = conn.execute(
            "SELECT * FROM books WHERE id = ?", (id_buku,)
        ).fetchone()
        if buku is None:
            print("\nBuku tidak ditemukan.")
            return

        _tampilkan_kategori_singkat(conn)
        print("\n(Tekan Enter jika tidak ingin mengubah data tersebut)")

        judul_baru = input(f"Judul baru [{buku['judul']}]: ").strip()
        if not judul_baru:
            judul_baru = buku["judul"]
            
        duplikat = conn.execute(
            "SELECT 1 FROM books WHERE id_penulis = ? AND LOWER(judul) = LOWER(?) AND id != ?",
            (buku["id_penulis"], judul_baru, id_buku)
        ).fetchone()
        if duplikat:
            print(f"\nError: Penulis buku ini sudah memiliki buku lain berjudul '{judul_baru}'.")
            return

        teks = input(f"ID kategori baru [{buku['id_kategori']}]: ").strip()
        if not teks:
            id_kategori_baru = buku["id_kategori"]
        elif teks.isdigit() and _kategori_ada(conn, int(teks)):
            id_kategori_baru = int(teks)
        else:
            print("\nKategori tidak valid. Perubahan dibatalkan.")
            return

        sinopsis_baru = input("Sinopsis baru (Enter untuk tetap): ").strip()
        if not sinopsis_baru:
            sinopsis_baru = buku["sinopsis"]

        conn.execute(
            """UPDATE books SET judul = ?, id_kategori = ?, sinopsis = ?
               WHERE id = ?""",
            (judul_baru, id_kategori_baru, sinopsis_baru, id_buku)
        )
        conn.commit()
        print("\nData buku berhasil diperbarui.")
    finally:
        conn.close()


def _hapus_buku():
    print("\n--- HAPUS BUKU ---")
    id_buku = _input_id("Masukkan ID buku yang akan dihapus: ")
    if id_buku is None:
        return

    conn = get_connection()
    try:
        buku = conn.execute(
            "SELECT id, judul FROM books WHERE id = ?", (id_buku,)
        ).fetchone()
        if buku is None:
            print("\nBuku tidak ditemukan.")
            return

        if _konfirmasi(f"Yakin ingin menghapus buku '{buku['judul']}'? (y/n): "):
            # hapus diary yang merujuk buku ini agar tidak ada data yatim
            conn.execute("DELETE FROM diaries WHERE id_buku = ?", (id_buku,))
            conn.execute("DELETE FROM books WHERE id = ?", (id_buku,))
            conn.commit()
            print("\nBuku berhasil dihapus.")
    finally:
        conn.close()


def manajemen_buku(user_id=None):
    """Menu CRUD seluruh buku untuk Admin. user_id = ID admin yang login."""
    while True:
        _tampilkan_buku()
        print("\n--- MANAJEMEN BUKU ---")
        print("1. Tambah Buku Baru")
        print("2. Edit Buku")
        print("3. Hapus Buku")
        print("4. Kembali")
        pilihan = input("Pilih menu (1-4): ").strip()

        if pilihan == "1":
            _tambah_buku(user_id)
        elif pilihan == "2":
            _edit_buku()
        elif pilihan == "3":
            _hapus_buku()
        elif pilihan == "4":
            return
        else:
            print("\nPilihan tidak valid!")


# ---------- 3. MANAJEMEN KATEGORI ----------

def _tampilkan_kategori():
    conn = get_connection()
    try:
        kategori = conn.execute(
            "SELECT id, nama_kategori FROM categories ORDER BY id"
        ).fetchall()
    finally:
        conn.close()

    print("\n{:<5} {}".format("ID", "Nama Kategori"))
    print("-" * 35)
    if not kategori:
        print("Belum ada kategori.")
    for k in kategori:
        print("{:<5} {}".format(k["id"], k["nama_kategori"]))


def _tambah_kategori():
    print("\n--- TAMBAH KATEGORI BARU ---")
    nama = input("Nama kategori: ").strip()
    if not nama:
        print("\nError: Nama kategori tidak boleh kosong!")
        return

    conn = get_connection()
    try:
        conn.execute(
            "INSERT INTO categories (nama_kategori) VALUES (?)", (nama,)
        )
        conn.commit()
        print(f"\nKategori '{nama}' berhasil ditambahkan.")
    except sqlite3.IntegrityError:
        print(f"\nError: Kategori '{nama}' sudah ada!")
    finally:
        conn.close()


def _edit_kategori():
    print("\n--- EDIT NAMA KATEGORI ---")
    id_kategori = _input_id("Masukkan ID kategori yang akan diedit: ")
    if id_kategori is None:
        return

    conn = get_connection()
    try:
        kategori = conn.execute(
            "SELECT * FROM categories WHERE id = ?", (id_kategori,)
        ).fetchone()
        if kategori is None:
            print("\nKategori tidak ditemukan.")
            return

        nama_baru = input(
            f"Nama baru [{kategori['nama_kategori']}]: "
        ).strip()
        if not nama_baru:
            print("\nTidak ada perubahan.")
            return

        try:
            conn.execute(
                "UPDATE categories SET nama_kategori = ? WHERE id = ?",
                (nama_baru, id_kategori)
            )
            conn.commit()
            print("\nNama kategori berhasil diperbarui.")
        except sqlite3.IntegrityError:
            print(f"\nError: Kategori '{nama_baru}' sudah ada!")
    finally:
        conn.close()


def _hapus_kategori():
    print("\n--- HAPUS KATEGORI ---")
    id_kategori = _input_id("Masukkan ID kategori yang akan dihapus: ")
    if id_kategori is None:
        return

    conn = get_connection()
    try:
        kategori = conn.execute(
            "SELECT * FROM categories WHERE id = ?", (id_kategori,)
        ).fetchone()
        if kategori is None:
            print("\nKategori tidak ditemukan.")
            return

        jumlah_buku = conn.execute(
            "SELECT COUNT(*) FROM books WHERE id_kategori = ?", (id_kategori,)
        ).fetchone()[0]
        if jumlah_buku > 0:
            print(f"\nError: Kategori '{kategori['nama_kategori']}' masih "
                  f"dipakai {jumlah_buku} buku. Ubah kategori bukunya dulu.")
            return

        if _konfirmasi(
            f"Yakin ingin menghapus kategori '{kategori['nama_kategori']}'? (y/n): "
        ):
            conn.execute("DELETE FROM categories WHERE id = ?", (id_kategori,))
            conn.commit()
            print("\nKategori berhasil dihapus.")
    finally:
        conn.close()


def manajemen_kategori():
    """Menu CRUD kategori/genre untuk Admin."""
    while True:
        _tampilkan_kategori()
        print("\n--- MANAJEMEN KATEGORI ---")
        print("1. Tambah Kategori Baru")
        print("2. Edit Nama Kategori")
        print("3. Hapus Kategori")
        print("4. Kembali")
        pilihan = input("Pilih menu (1-4): ").strip()

        if pilihan == "1":
            _tambah_kategori()
        elif pilihan == "2":
            _edit_kategori()
        elif pilihan == "3":
            _hapus_kategori()
        elif pilihan == "4":
            return
        else:
            print("\nPilihan tidak valid!")
